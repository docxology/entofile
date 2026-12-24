"""Release manifest and checksum bundle tests."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from src import crypto
from src.artifact_manifest import compute_sha256
from src.release_bundle import RELEASE_FILES, build_release_bundle

EXPECTED_RELEASE_PATHS = {
    "output/pdf/entofile_combined.pdf",
    "output/web/index.html",
    "output/reports/sbom.cyclonedx.json",
    "output/reports/artifact_manifest.json",
    "output/reports/validation_report.json",
    "output/reports/benchmark_validation.json",
    "output/reports/container_verification.json",
    "output/reports/conformance_report.json",
    "output/reports/figure_layout_report.json",
    "output/data/ento_benchmark_results.csv",
    "output/data/manuscript_variables.json",
    "output/data/transmission_manifest.json",
    "output/conformance/conformance_manifest.json",
    "docs/manuscript/config.yaml",
    "docs/manuscript/references.bib",
    "docs/evidence_provenance.md",
    "docs/publication_checklist.md",
    "docs/public_release_checklist.md",
    "docs/public_ci_dry_run.md",
    "docs/provenance_signing.md",
    "docs/methods.md",
    "docs/format_0_5_0.md",
    "docs/research/agenda.md",
    "experiment_plan.yaml",
    "docs/figure_registry.md",
    "docs/output_inventory.md",
    "docs/research/reproducible_figures_crypto_vectors.md",
    "docs/redteam_publish_0.4.md",
    "docs/redteam_publish_0.5.md",
    "docs/redteam_claim_scholarship_audit_0.4.md",
    "docs/redteam_repo_visual_audit_0.4.md",
    "README.md",
    "TODO.md",
    "docs/TODO.md",
    "LICENSE",
    "SECURITY.md",
    "CITATION.cff",
    "CONTRIBUTING.md",
}


def _write_release_fixture(root: Path) -> None:
    (root / "docs" / "manuscript").mkdir(parents=True)
    (root / "docs" / "manuscript" / "config.yaml").write_text(
        """
paper:
  title: "ENTO test release"
  version: "0.4"
publication:
  doi: "10.5281/zenodo.20396329"
""".lstrip(),
        encoding="utf-8",
    )
    for release_file in RELEASE_FILES:
        path = root / release_file.path
        if path.name == "config.yaml":
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{release_file.path}\n", encoding="utf-8")


def test_release_file_registry_is_complete_required_and_unique() -> None:
    paths = [release_file.path for release_file in RELEASE_FILES]
    assert set(paths) == EXPECTED_RELEASE_PATHS
    assert len(paths) == len(set(paths))
    assert all(release_file.required for release_file in RELEASE_FILES)


def test_release_bundle_manifest_and_checksums(tmp_path: Path) -> None:
    _write_release_fixture(tmp_path)
    manifest_path = build_release_bundle(tmp_path)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["ok"] is True
    assert payload["release_label"] == "0.4"
    assert payload["planned_public_home"] == "https://github.com/docxology/entofile"
    assert payload["wire_format_default"] == crypto.FORMAT_VERSION
    assert payload["supported_wire_formats"] == ["0.5.0"]
    assert "source_dirty" not in payload
    assert payload["source_dirty_project"] is False
    assert payload["source_dirty_repository"] is False
    paths = {entry["path"] for entry in payload["entries"]}
    assert "output/pdf/entofile_combined.pdf" in paths
    assert "docs/evidence_provenance.md" in paths
    assert "docs/publication_checklist.md" in paths
    assert "docs/public_release_checklist.md" in paths
    assert "docs/public_ci_dry_run.md" in paths
    assert "docs/provenance_signing.md" in paths
    assert "docs/methods.md" in paths
    assert "docs/figure_registry.md" in paths
    assert "docs/output_inventory.md" in paths
    assert "docs/research/reproducible_figures_crypto_vectors.md" in paths
    assert "docs/redteam_claim_scholarship_audit_0.4.md" in paths
    assert "docs/redteam_repo_visual_audit_0.4.md" in paths
    assert "SECURITY.md" in paths
    checksums = (tmp_path / "release" / "SHA256SUMS").read_text(
        encoding="utf-8"
    )
    assert "output/pdf/entofile_combined.pdf" in checksums
    assert "output/release/release_manifest.json" not in checksums
    assert manifest_path == tmp_path / "release" / "release_manifest.json"
    assert not (tmp_path / "output" / "release").exists()


def test_release_bundle_dirty_status_is_project_scoped(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    project = repo / "project"
    project.mkdir(parents=True)
    _write_release_fixture(project)
    subprocess.run(
        ["git", "init"], cwd=repo, check=True, capture_output=True, text=True
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.invalid"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        ["git", "add", "project"], cwd=repo, check=True, capture_output=True, text=True
    )
    subprocess.run(
        ["git", "commit", "-m", "fixture"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )
    (repo / "dirty-sibling.txt").write_text("not part of project\n", encoding="utf-8")

    manifest_path = build_release_bundle(project)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert payload["source_dirty_project"] is False
    assert payload["source_dirty_repository"] is True


def test_release_bundle_reports_missing_required_artifacts(tmp_path: Path) -> None:
    (tmp_path / "docs" / "manuscript").mkdir(parents=True)
    (tmp_path / "docs" / "manuscript" / "config.yaml").write_text(
        "paper:\n  version: '0.4'\n", encoding="utf-8"
    )
    manifest_path = build_release_bundle(tmp_path)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["ok"] is False
    assert "output/pdf/entofile_combined.pdf" in payload["missing_required"]
    assert "LICENSE" in payload["missing_required"]


def test_release_bundle_refuses_symlink_output(tmp_path: Path) -> None:
    symlink_out = tmp_path / "link_release"
    target_out = tmp_path / "target_release"
    target_out.mkdir()
    symlink_out.symlink_to(target_out)
    with pytest.raises(OSError, match="refusing to write release bundle through symlink"):
        build_release_bundle(tmp_path, output_dir=symlink_out)


def test_release_envelope_does_not_mutate_the_attested_output_tree(tmp_path: Path) -> None:
    _write_release_fixture(tmp_path)
    output = tmp_path / "output"
    before = {path.relative_to(output): compute_sha256(path) for path in output.rglob("*") if path.is_file()}
    for _ in range(2):
        manifest = build_release_bundle(tmp_path)
        payload = json.loads(manifest.read_text(encoding="utf-8"))
        assert payload["ok"] is True
        for entry in payload["entries"]:
            assert compute_sha256(tmp_path / entry["path"]) == entry["sha256"]
    after = {path.relative_to(output): compute_sha256(path) for path in output.rglob("*") if path.is_file()}
    assert after == before


def test_release_bundle_accepts_output_dir_outside_project(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _write_release_fixture(project)
    outside = tmp_path / "release-out"
    manifest_path = build_release_bundle(project, output_dir=outside)
    assert manifest_path == outside.resolve() / "release_manifest.json"
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["checksum_file"] == (outside / "SHA256SUMS").resolve().as_posix()
    assert "SHA256SUMS" in payload["signing_note"]
    assert (outside / "SHA256SUMS").is_file()


def test_release_bundle_resolves_relative_output_dir_against_project_root(
    tmp_path: Path,
) -> None:
    project = tmp_path / "project"
    project.mkdir()
    _write_release_fixture(project)
    manifest_path = build_release_bundle(project, output_dir=Path("release-out"))
    assert manifest_path == project / "release-out" / "release_manifest.json"
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert payload["checksum_file"] == "release-out/SHA256SUMS"
