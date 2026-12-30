# entofile (ENTO 0.5.0) — repository overview (resolved source summary)

**ENTO** (**EN**crypted, **T**yped, **O**mnitrack) format **0.5.0** is a flat
ZIP archive that bundles independently typed research tracks — time series,
genomics slices, spectrograms, provenance proofs — each sealed under per-track
AES-256-GCM authenticated encryption with graded observability levels and
optional hash-chained proof export. ENTO 0.5.0 is the only supported wire
format: 12-byte GCM nonce, mandatory PADMÉ length padding, and authenticated
exported-manifest context in every track tag. Always verify before unpack.

## Interface

The `entofile` CLI provides `genkey`, `pack`, `verify`, and `unpack`. The
reference implementation covers container, track, crypto, manifest binding,
observability, telemetry, SBOM, security, benchmark, verification-report, and
release-bundle modules under `src/`, with a local test runner and release
tooling under `scripts/`.

## Verification

```bash
uv sync --locked --extra dev
uv run ruff check src/ scripts/ tests/
uv run mypy src/
./run.sh no-mocks
uv run python scripts/ento_analysis.py
uv run python scripts/run_tests.py
```

CI (`.github/workflows/ci.yml`) runs these gates plus figure-layout and
release-bundle checks. The archived v0.4 manuscript has Zenodo version DOI
10.5281/zenodo.20396329 (concept DOI 10.5281/zenodo.20396328); the current
source documents ENTO 0.5.0. The full hydrated manuscript stays under
`docs/manuscript/`; this overview and references are the
placeholder-free repository-standard view. The development version is 2026.12.30. The wire format remains 0.5.0.
