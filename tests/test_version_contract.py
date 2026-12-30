"""Check development metadata against the wire format and archived publication."""

import json
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path

import yaml

from src import __version__
from src.crypto import FORMAT_VERSION
from src.public_promotion import check_public_promotion_metadata

ROOT = Path(__file__).resolve().parents[1]


def test_software_date_and_wire_version_are_independent() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    meta = json.loads((ROOT / "codemeta.json").read_text())
    config = yaml.safe_load((ROOT / "docs/manuscript/config.yaml").read_text())
    version = project["version"]
    assert __version__ == version == citation["version"] == meta["version"]
    assert version == config["paper"]["version"]
    day = date.fromisoformat(config["paper"]["date"])
    assert day.isoformat() == meta["dateModified"]
    assert day.strftime("%Y.%m.%d") == version
    assert FORMAT_VERSION == "0.5.0"
    output = subprocess.check_output(
        [sys.executable, "scripts/ento_cli.py", "--version"], cwd=ROOT, text=True
    )
    assert output.strip() == f"entofile {version} (ENTO format {FORMAT_VERSION})"


def test_archived_citation_is_separate_from_planned_paper() -> None:
    archived = yaml.safe_load((ROOT / "docs/releases/v0.4/CITATION.cff").read_text())
    assert archived["version"] == "0.4"
    assert archived["doi"] == "10.5281/zenodo.20396329"
    assert archived["date-released"] == date(2026, 5, 31)
    config = yaml.safe_load((ROOT / "docs/manuscript/config.yaml").read_text())
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    assert config["publication"]["release_status"] == "unreleased"
    assert config["publication"]["intended_version"] == __version__
    assert config["publication"]["doi"] == ""
    assert "doi" not in citation and "date-released" not in citation


def test_unreleased_metadata_rejects_reused_publication_doi(tmp_path: Path) -> None:
    config = tmp_path / "docs/manuscript/config.yaml"
    config.parent.mkdir(parents=True)
    config.write_text((ROOT / "docs/manuscript/config.yaml").read_text())
    cff = tmp_path / "CITATION.cff"
    draft = (ROOT / cff.name).read_text()
    cff.write_text(draft)
    assert check_public_promotion_metadata(tmp_path)["checks"]["cff_doi"]
    old = "10.5281/zenodo.20396329"
    cff.write_text(draft + f'doi: "{old}"\n')
    assert not check_public_promotion_metadata(tmp_path)["checks"]["cff_doi"]
    config.write_text(config.read_text().replace('doi: ""', f'doi: "{old}"'))
    assert not check_public_promotion_metadata(tmp_path)["checks"]["cff_doi"]
