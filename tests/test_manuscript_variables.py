"""Tests for manuscript variable generation."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.analysis import run_benchmark_pipeline
from src.manuscript_variables import generate_variables, save_variables

_DOC_ONLY = frozenset({"AGENTS.md", "README.md", "SYNTAX.md"})
_TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


def test_generate_variables_after_analysis(
    fast_benchmark_project: tuple[Path, object],
) -> None:
    root, cfg = fast_benchmark_project
    run_benchmark_pipeline(root, config=cfg)
    variables = generate_variables(root, require_analysis_outputs=True, config=cfg)
    assert variables["FORMAT_VERSION"] == "0.5.0"
    assert variables["FORMAT_DEFAULT_HEADER_BYTES"] == "28"
    assert variables["FORMAT_DEFAULT_PADS"] == "yes"
    assert variables["FORMAT_AAD_TEMPLATE"] == (
        "ento:0.5.0:manifest:{manifest_binding}:track:{track_id}"
    )
    assert variables["FORMAT_BINDING_DESCRIPTION"] == (
        "canonical SHA-256 of the exported manifest context in every track tag"
    )
    assert variables["RESULT_BENCHMARK_ROWS"] != "N/A"
    assert variables["RESULT_AVG_UNPACK_SECONDS"] != "N/A"
    assert variables["FIXTURE_EEG_SHA256"] != "N/A"
    assert variables["BENCHMARK_CSV_SHA256"] != "N/A"
    assert variables["RESULT_MANIFEST_BYTES_L3"] != "N/A"
    assert variables["SBOM_STATUS"] in {"present", "missing"}
    assert "SBOM_PATH" in variables
    assert variables["NO_MOCK_STATUS"] != "N/A"
    assert variables["FIXTURE_INPUT_CLASSIFICATION"] == "committed deterministic fixture inputs"
    assert variables["BENCHMARK_STRESS_INPUT_CLASSIFICATION"] == "generated synthetic throughput stress track"
    assert variables["CONFORMANCE_INPUT_CLASSIFICATION"] == "deterministic test-vector containers"
    assert variables["EXECUTION_EVIDENCE_CLASSIFICATION"] == "real ZIP, crypto, filesystem, and render execution outputs"
    assert "CONFORMANCE_REPORT_STATUS" in variables
    assert "ARTIFACT_MANIFEST_STATUS" in variables
    assert "RELEASE_MANIFEST_STATUS" in variables
    assert variables["COUNT_SUPPORTED_FORMATS"] == "1"
    assert variables["CONFIG_BENCHMARK_REPETITIONS"] == "3"
    assert variables["CONFIG_BENCHMARK_PILOT_REPETITIONS"] == "3"
    assert variables["CONFIG_BENCHMARK_REPETITION_SCALE"] == "1"
    assert variables["RESULT_ROWS_PER_REPETITION"] == "16"
    assert variables["RESULT_EXPECTED_BENCHMARK_ROWS"] == "48"
    assert variables["RESULT_BENCHMARK_ROWS"] == "48"
    out = root / "output" / "data" / "manuscript_variables.json"
    save_variables(variables, out)
    assert out.exists()


def test_throughput_dispersion_tokens_present_and_consistent(
    fast_benchmark_project: tuple[Path, object],
) -> None:
    """The dispersion layer's tokens are produced and the CI brackets the mean."""
    root, cfg = fast_benchmark_project
    run_benchmark_pipeline(root, config=cfg)
    v = generate_variables(root, require_analysis_outputs=True, config=cfg)
    for token in (
        "RESULT_THROUGHPUT_N",
        "RESULT_THROUGHPUT_SD_MIB_S",
        "RESULT_THROUGHPUT_CV_PERCENT",
        "RESULT_THROUGHPUT_DF",
        "RESULT_THROUGHPUT_CI_METHOD",
        "RESULT_THROUGHPUT_CI95_LO_MIB_S",
        "RESULT_THROUGHPUT_CI95_HI_MIB_S",
    ):
        assert v[token] != "N/A", f"{token} not produced"
    lo = float(v["RESULT_THROUGHPUT_CI95_LO_MIB_S"])
    hi = float(v["RESULT_THROUGHPUT_CI95_HI_MIB_S"])
    mean = float(v["RESULT_AVG_THROUGHPUT_MIB_S"])
    assert lo <= mean <= hi  # CI brackets the mean
    assert int(v["RESULT_THROUGHPUT_N"]) >= 2
    assert int(v["RESULT_THROUGHPUT_DF"]) == int(v["RESULT_THROUGHPUT_N"]) - 1
    assert "Student-t" in v["RESULT_THROUGHPUT_CI_METHOD"]


def test_require_analysis_outputs_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        generate_variables(tmp_path, require_analysis_outputs=True)


def test_removed_compatibility_tokens_are_absent() -> None:
    project_root = Path(__file__).resolve().parent.parent
    produced = set(generate_variables(project_root))
    removed = {
        "FORMAT_VERSION_HARDENED_FIRST",
        "FORMAT_VERSION_LATEST",
        "FORMAT_VERSION_PREVIOUS",
        "FORMAT_VERSION_NEXT",
        "FORMAT_NEXT_AAD_TEMPLATE",
        "FORMAT_NEXT_BINDING_DESCRIPTION",
        "FORMAT_VERSIONS_HARDENED",
        "FORMAT_VERSIONS_COMPATIBILITY",
        "FORMAT_VERSIONS_FORWARD",
        "NONCE_BYTES_HARDENED",
        "FORMAT_LATEST_PADS",
        "COUNT_HARDENED_FORMATS",
        "COUNT_COMPATIBILITY_FORMATS",
        "COUNT_FORWARD_FORMATS",
    }
    assert produced.isdisjoint(removed)


def test_all_manuscript_tokens_are_generated() -> None:
    """Every {{TOKEN}} in docs/manuscript/*.md must be produced by generate_variables()."""
    project_root = Path(__file__).resolve().parent.parent
    produced = set(generate_variables(project_root))
    manuscript_dir = project_root / "docs" / "manuscript"
    if not manuscript_dir.is_dir():
        pytest.skip("docs/manuscript/ directory not found")

    unresolved: dict[str, list[str]] = {}
    for md_file in sorted(manuscript_dir.glob("*.md")):
        if md_file.name in _DOC_ONLY:
            continue
        text = md_file.read_text(encoding="utf-8")
        for token in _TOKEN_RE.findall(text):
            if token not in produced:
                unresolved.setdefault(token, []).append(md_file.name)

    assert not unresolved, (
        "Manuscript tokens not produced by generate_variables():\n"
        + "\n".join(
            f"  {{{{{{t}}}}}}: {files}" for t, files in sorted(unresolved.items())
        )
    )


def test_artifact_manifest_status_reflects_issues(tmp_path: Path) -> None:
    import json

    from src.manuscript_variables import _json_status

    valid = tmp_path / "valid.json"
    valid.write_text(json.dumps({"entries": [], "issues": []}), encoding="utf-8")
    invalid = tmp_path / "invalid.json"
    invalid.write_text(
        json.dumps({"entries": [], "issues": ["missing artifact"]}), encoding="utf-8"
    )
    assert _json_status(valid, ok_field="valid") == "pass"
    assert _json_status(invalid, ok_field="valid") == "fail"


def test_json_status_handles_non_object_and_non_utf8_roots(tmp_path: Path) -> None:
    from src.manuscript_variables import _json_status

    cases = {
        "list.json": b"[1, 2]",
        "number.json": b"5",
        "string.json": b'"x"',
        "null.json": b"null",
        "non_utf8.json": b"\xff\xfe\x00",
    }
    for name, payload in cases.items():
        path = tmp_path / name
        path.write_bytes(payload)
        assert _json_status(path) == "invalid JSON", name


def test_generate_variables_tolerates_non_object_reports(
    fast_benchmark_project: tuple[Path, object],
) -> None:
    root, cfg = fast_benchmark_project
    run_benchmark_pipeline(root, config=cfg)
    reports = root / "output" / "reports"
    for name in (
        "test_results.json",
        "conformance_report.json",
        "artifact_manifest.json",
    ):
        (reports / name).write_text("[]", encoding="utf-8")
    release_manifest = root / "release" / "release_manifest.json"
    release_manifest.parent.mkdir(parents=True, exist_ok=True)
    release_manifest.write_text("null", encoding="utf-8")

    variables = generate_variables(root, require_analysis_outputs=True, config=cfg)
    assert variables["MEASURED_COVERAGE_PERCENT"] == "N/A"
    assert variables["CONFORMANCE_REPORT_STATUS"] == "invalid JSON"
    assert variables["ARTIFACT_MANIFEST_STATUS"] == "invalid JSON"
    assert variables["RELEASE_MANIFEST_STATUS"] == "invalid JSON"
