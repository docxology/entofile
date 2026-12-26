# API reference — entofile

This directory documents the public Python API exposed by the flat `src/`
package (`src/__init__.py` re-exports the container, crypto, model, proof, and
security entry points; the CLI entry point is `src.cli:main`).

- [index.md](index.md) — generated module, class, and function index with
  signatures and summaries for every module under `src/`.
- Regenerate with `uv run python scripts/build_api_docs.py --write`.
- Verify freshness with `uv run python scripts/build_api_docs.py --check`
  (fails when `index.md` differs from generator output). Never hand-edit
  `index.md`.

The wire format is specified in [`../format_0_5_0.md`](../format_0_5_0.md),
with architecture and operator guidance in [`../architecture.md`](../architecture.md)
and [`../operator_checklist.md`](../operator_checklist.md).
