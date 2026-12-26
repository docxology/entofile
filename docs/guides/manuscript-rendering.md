# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — paper title/version, authors, publication metadata, and the
  ordered `files` list used by the offline standard renderer
- `references.bib` — non-empty bibliography
- sections listed in `files` (`standard/repository_overview.md`, `99_references.md` for
  the placeholder-free repository-standard view)
- `figures/` — figure assets or registry

The full scientific manuscript also keeps its tokenized sections
(`00_abstract.md` through `08_limitations_and_threat_model.md`, plus
`preamble.md`) intact for template hydration; see
[`../manuscript/README.md`](../manuscript/README.md).

Validate sources, render offline, and verify the deterministic digest manifest:

```bash
uv run python scripts/render_manuscript.py --root . --validate-only
uv run python scripts/render_manuscript.py --root . --formats md,html
uv run python scripts/render_manuscript.py --root . --check
```

Validation requires every listed section to exist, be non-empty, and contain
no unresolved placeholders (`{{token}}` or `<<TOKEN>>`). Rendering writes
`output/manuscript/` (git-ignored) including `render_manifest.json` with
SHA-256 digests of sources, bibliography, config, and outputs; PDF rendering is
attempted when Pandoc and XeLaTeX are available and otherwise reported as
skipped. Never hand-edit rendered outputs.
