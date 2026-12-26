# Getting started

ENTO (**EN**crypted, **T**yped, **O**mnitrack) format **0.5.0** reference
implementation: a flat ZIP archive that bundles independently typed research
tracks — time series, genomics slices, spectrograms, provenance proofs — each
sealed under per-track AES-256-GCM authenticated encryption, with graded
observability levels and optional hash-chained proof export. Always verify
before unpack.

## Setup

Use Python 3.15 and [uv](https://docs.astral.sh/uv/):

```bash
uv sync --locked --extra dev
```

## Quick run

```bash
uv run entofile genkey -o master.key
uv run entofile pack -k master.key -o example.ento.zip
uv run entofile verify -i example.ento.zip -k master.key
uv run entofile unpack -i example.ento.zip -k master.key -o decrypted
```

## Run the local checks

```bash
uv run python scripts/check_versioning.py
uv run python scripts/build_api_docs.py --check
uv run python scripts/render_manuscript.py --root . --validate-only
uv run python scripts/run_tests.py
```

Inspect [../verification.md](../verification.md) for what each check proves
and [../repository-standard.md](../repository-standard.md) for the repository
contract. For task-oriented details see [testing.md](testing.md),
[manuscript-rendering.md](manuscript-rendering.md), and
[versioning-and-releases.md](versioning-and-releases.md).
