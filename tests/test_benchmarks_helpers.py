"""Benchmark helper coverage."""

from __future__ import annotations

from dataclasses import replace

from src.benchmarks import manifest_size_for_level
from src.crypto import FORMAT_VERSION
from src.manifest_binding import compute_manifest_binding
from src.models import Manifest, ObservabilityLevel, TrackDescriptor


def test_manifest_size_for_level() -> None:
    template = Manifest(
        format_version=FORMAT_VERSION,
        created="2026-01-01T00:00:00Z",
        creator="test",
        observability_level=ObservabilityLevel.AUDITABLE,
        tracks=(
            TrackDescriptor(
                id="a",
                type="ento:timeseries.eeg",
                sha256_plaintext="1" * 64,
                sha256_ciphertext="2" * 64,
                byte_length=1,
            ),
        ),
    )
    manifest = replace(
        template, manifest_binding=compute_manifest_binding(template)
    )
    size = manifest_size_for_level(manifest, ObservabilityLevel.SEALED)
    assert size > 0


def _manifest_from_benchmark_zip(path) -> dict:
    import json
    import zipfile

    with zipfile.ZipFile(path, "r") as zf:
        return json.loads(zf.read("manifest.json").decode("utf-8"))


def test_benchmark_track_creator_reaches_manifest(tmp_path) -> None:
    import zipfile

    from src.benchmarks import benchmark_track
    from src.crypto import generate_master_key
    from src.models import PlainTrack

    key = generate_master_key()
    track = PlainTrack(
        track_id="alpha", track_type="ento:blockchain.proof", payload=b"data"
    )
    benchmark_track(
        key,
        track,
        condition="custom",
        observability_level=ObservabilityLevel.AUDITABLE,
        tmp_dir=tmp_path,
        creator="custom-creator",
    )
    container = next(tmp_path.glob("*.ento.zip"))
    assert zipfile.is_zipfile(container)
    assert _manifest_from_benchmark_zip(container)["creator"] == "custom-creator"


def test_benchmark_track_default_creator_is_entofile(tmp_path) -> None:
    from src.benchmarks import benchmark_track
    from src.crypto import generate_master_key
    from src.models import PlainTrack

    key = generate_master_key()
    track = PlainTrack(
        track_id="alpha", track_type="ento:blockchain.proof", payload=b"data"
    )
    benchmark_track(
        key,
        track,
        condition="default",
        observability_level=ObservabilityLevel.AUDITABLE,
        tmp_dir=tmp_path,
    )
    container = next(tmp_path.glob("*.ento.zip"))
    assert _manifest_from_benchmark_zip(container)["creator"] == "entofile"


def test_run_all_benchmarks_forwards_creator(tmp_path) -> None:
    import shutil
    from pathlib import Path

    from src.benchmarks import run_all_benchmarks

    repo = Path(__file__).resolve().parent.parent
    shutil.copytree(repo / "data" / "fixtures", tmp_path / "data" / "fixtures")
    rows = run_all_benchmarks(
        tmp_path,
        repetitions=1,
        observability_levels=(3,),
        medium_track_bytes=512,
        creator="profile-creator",
    )
    assert rows
    benchmark_dir = tmp_path / "output" / "data" / "_bench_tmp"
    manifests = [
        _manifest_from_benchmark_zip(path) for path in sorted(benchmark_dir.glob("*.ento.zip"))
    ]
    assert manifests
    assert {manifest["creator"] for manifest in manifests} == {"profile-creator"}
