# docs/api — agent notes

- `index.md` is generated from `src/` by `scripts/build_api_docs.py --write`;
  never hand-edit it. Keep `README.md` linking the generated index and format/
  architecture guides.
- Run `uv run python scripts/build_api_docs.py --check` after public API changes.
- Keep docs links relative and valid in standalone checkouts.
