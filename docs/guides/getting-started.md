# Getting started

ENTO (ENcrypted, Typed, Omnitrack) format 0.5.0 reference implementation: a flat ZIP archive that bundles many independently typed research tracks — time series, genomics slices, spectrograms, provenance proofs — each sealed under per-track AES-256-GCM authenticated encryption, w

## Run the local checks

```bash
uv run python scripts/run_tests.py
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract.
