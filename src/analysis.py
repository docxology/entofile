"""ENTO analysis pipeline orchestration."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

from .artifact_manifest import write_artifact_manifest
from .benchmarks import run_all_benchmarks, write_benchmark_csv, write_validation_report
from .errors import PipelineError
from .experiment_config import ExperimentConfig, load_experiment_config
from .figure_registry import (
    generate_all_figures,
    register_with_infrastructure,
    write_figure_registry,
)
from .figures import configure_viz
from .output_gates import validate_all_outputs
from .paths import ProjectPaths
from .structured_data import atomic_write_json
from .verification_report import write_container_verification_report

try:
    from infrastructure.core.logging.utils import (
        get_logger,  # type: ignore[import-not-found]  # template infra, runtime-only
    )

    logger = get_logger(__name__)
except ImportError:
    import logging

    logger = logging.getLogger(__name__)


def run_benchmark_pipeline(
    project_root: Path | None = None,
    *,
    config: ExperimentConfig | None = None,
    strict: bool = False,
) -> Path:
    """Execute the full ENTO benchmark pipeline and generate all registered artifacts."""
    paths = ProjectPaths.from_root(project_root)
    paths.ensure_output_dirs()
    root = paths.root
    cfg = config or load_experiment_config(root)
    configure_viz(cfg.viz)
    rows = run_all_benchmarks(
        root,
        repetitions=cfg.benchmark_repetitions,
        observability_levels=cfg.observability_levels,
        medium_track_bytes=cfg.medium_track_bytes,
        large_track_bytes=cfg.large_track_bytes,
        include_mixed_container=cfg.include_mixed_container,
        creator=cfg.creator,
    )
    csv_path = paths.data / "ento_benchmark_results.csv"
    write_benchmark_csv(rows, csv_path)
    write_validation_report(
        rows, root / "output" / "reports" / "benchmark_validation.json"
    )
    outputs = generate_all_figures(csv_path, root / "output" / "figures")
    register_with_infrastructure(root, outputs)
    write_figure_registry(root, outputs)
    write_container_verification_report(root)
    # Standalone release-evidence artifacts (no template checkout required):
    _run_stage("SBOM", lambda: _write_standalone_sbom(root), strict=strict)
    _run_stage(
        "manuscript variables",
        lambda: _write_standalone_manuscript_variables(root, cfg),
        strict=strict,
    )
    _run_stage(
        "figure layout",
        lambda: _write_standalone_figure_layout_report(root, csv_path),
        strict=strict,
    )
    _run_stage(
        "standalone validation",
        lambda: _write_standalone_validation_report(root),
        strict=strict,
    )
    # The manifest is the final stable-output inventory. Writing it earlier made
    # successful analysis runs omit SBOM, manuscript-variable, and figure-QA files.
    _run_stage(
        "artifact manifest",
        lambda: write_artifact_manifest(root),
        strict=strict,
    )

    logger.info("Wrote benchmark CSV to %s", csv_path)
    return csv_path


def _run_stage(label: str, operation: Callable[[], object], *, strict: bool) -> None:
    """Run an artifact stage with explicit certifying vs exploratory semantics."""
    try:
        operation()
    except (
        OSError,
        TypeError,
        ValueError,
        subprocess.SubprocessError,
    ) as exc:
        if strict:
            raise PipelineError(f"certifying pipeline stage failed: {label}: {exc}") from exc
        logger.warning("Exploratory pipeline stage skipped: %s: %s", label, exc)


def _write_standalone_sbom(root: Path) -> None:
    """Generate the CycloneDX SBOM skeleton from the resolved dependency tree.

    Falls back gracefully if ``uv export`` is unavailable — the SBOM is an
    optional release artifact, not a pipeline gate.
    """
    result = subprocess.run(
        ["uv", "export", "--no-dev", "--no-hashes"],
        capture_output=True,
        text=True,
        check=True,
        cwd=str(root),
        timeout=30,
    )
    from .sbom import build_cyclonedx_skeleton

    bom = build_cyclonedx_skeleton(root, result.stdout)
    out = root / "output" / "reports" / "sbom.cyclonedx.json"
    atomic_write_json(out, bom)
    logger.info("Wrote SBOM to %s", out)


def _write_standalone_manuscript_variables(
    root: Path, cfg: ExperimentConfig
) -> None:
    """Generate manuscript variables JSON without the template rendering pipeline.

    The template-based ``z_generate_manuscript_variables.py`` script also
    resolves ``{{TOKEN}}`` injection and writes the resolved manuscript tree,
    which requires ``infrastructure.rendering``. This standalone path writes
    only the variables JSON — enough for the release manifest to record the
    file and for downstream consumers to inspect the measured values.
    """
    from .manuscript_variables import generate_variables, save_variables

    variables = generate_variables(root, require_analysis_outputs=True, config=cfg)
    out = root / "output" / "data" / "manuscript_variables.json"
    save_variables(variables, out)
    logger.info("Wrote manuscript variables to %s", out)


def _write_standalone_figure_layout_report(root: Path, csv_path: Path) -> None:
    """Run the renderer-aware figure text layout QA.

    Writes ``output/reports/figure_layout_report.json`` so the release
    manifest can record the file as present.
    """
    from .figure_qa import validate_registered_figure_layout

    report = validate_registered_figure_layout(csv_path)
    out = root / "output" / "reports" / "figure_layout_report.json"
    atomic_write_json(out, report)
    logger.info("Wrote figure layout report to %s", out)


def _write_standalone_validation_report(root: Path) -> None:
    """Write a standalone manuscript validation report.

    The template-based validation pipeline (``infrastructure.validation``)
    performs full content diagnostics. This standalone version checks:
    - All manuscript markdown files exist and are non-empty
    - No unresolved ``{{TOKEN}}`` placeholders remain
    - References.bib exists and is non-empty
    - Config.yaml has required fields (paper.title, paper.version)

    Writes ``output/reports/validation_report.json``.
    """
    import yaml

    manuscript_dir = root / "docs" / "manuscript"
    issues: list[str] = []
    warnings: list[str] = []
    checked_files: list[dict[str, object]] = []

    # Check manuscript markdown files
    md_files = sorted(manuscript_dir.glob("*.md"))
    if not md_files:
        issues.append("No manuscript markdown files found in docs/manuscript/")
    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8")
        file_issues: list[str] = []
        if not content.strip():
            file_issues.append("empty file")
        # Template tokens are expected before hydration and must not fail analysis.
        import re

        file_warnings: list[str] = []
        tokens = re.findall(r"\{\{[A-Z_]+\}\}", content)
        if tokens:
            file_warnings.append(f"template tokens pending hydration: {', '.join(set(tokens))}")
        checked_files.append({
            "file": md_file.name,
            "lines": len(content.splitlines()),
            "issues": file_issues,
            "warnings": file_warnings,
        })
        issues.extend(f"{md_file.name}: {i}" for i in file_issues)
        warnings.extend(f"{md_file.name}: {warning}" for warning in file_warnings)

    # Check references.bib
    bib_path = manuscript_dir / "references.bib"
    if not bib_path.is_file():
        warnings.append("docs/manuscript/references.bib not found")
    elif not bib_path.read_text(encoding="utf-8").strip():
        warnings.append("docs/manuscript/references.bib is empty")

    # Check config.yaml
    config_path = manuscript_dir / "config.yaml"
    if not config_path.is_file():
        issues.append("docs/manuscript/config.yaml not found")
    else:
        try:
            config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
            paper = config.get("paper") or {}
            if not paper.get("title"):
                issues.append("docs/manuscript/config.yaml: paper.title missing")
            if not paper.get("version"):
                issues.append("docs/manuscript/config.yaml: paper.version missing")
        except (OSError, TypeError, ValueError, yaml.YAMLError) as exc:
            issues.append(f"docs/manuscript/config.yaml parse error: {exc}")

    report = {
        "ok": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "checked_files": checked_files,
        "validator": "standalone",
        "note": (
            "Standalone validation (no template infrastructure). "
            "Full content diagnostics require the template rendering pipeline."
        ),
    }
    out = root / "output" / "reports" / "validation_report.json"
    atomic_write_json(out, report)
    logger.info("Wrote validation report to %s", out)


def validate_generated_outputs(
    project_root: Path, *, live_containers: bool = False
) -> dict[str, object]:
    """Validate the generated output tree.

    ``live_containers=True`` re-runs the container-verification crypto this call rather
    than trusting the on-disk report — pass it on the *certifying* path (mirrors the
    live-test re-derivation) so a stale/forged container_verification.json cannot
    certify the crypto core."""
    return validate_all_outputs(project_root, live_containers=live_containers)


def main() -> int:
    """Run the benchmark pipeline and return a validation-derived exit status."""
    root = Path(__file__).resolve().parent.parent
    run_benchmark_pipeline(root, strict=True)
    result = validate_generated_outputs(root)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] is True else 1


if __name__ == "__main__":
    raise SystemExit(main())
