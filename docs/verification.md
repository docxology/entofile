# Verification — entofile

Run from a clean checkout with Python 3.15 and uv:

```bash
uv sync --locked --extra dev

# Repository-standard checks
uv run python scripts/check_versioning.py
uv run python scripts/build_api_docs.py --check
uv run python scripts/render_manuscript.py --root . --validate-only
uv run python scripts/render_manuscript.py --root . --formats md,html
uv run python scripts/render_manuscript.py --root . --check

# Repository gates
./run.sh no-mocks
uv run ruff check src/ scripts/ tests/
uv run mypy src/
uv run python scripts/ento_analysis.py
uv run python scripts/generate_conformance_fixtures.py
uv run python scripts/verify_conformance_fixtures.py
uv run python scripts/check_figure_layout.py
uv run python scripts/run_tests.py
```

| Surface | Verified by | What it proves |
| --- | --- | --- |
| Tests | `uv run python scripts/run_tests.py`, `./run.sh no-mocks` | Pytest suite passes at the 90% coverage floor with no mock-based tests; writes contextual `output/reports/test_results.json` |
| Lint/types | `ruff check src/ scripts/ tests/`, `mypy src/` | Source, scripts, and tests satisfy lint/type gates |
| Versioning | `uv run python scripts/check_versioning.py` | The software CalVer matches across `pyproject.toml`, `src/__init__.py`, `CITATION.cff`, and the newest `CHANGELOG.md` heading. The wire format stays at `0.5.0`. |
| API docs | `uv run python scripts/build_api_docs.py --check` | `docs/api/index.md` matches AST-generated output for every module under `src/` |
| Manuscript validation | `uv run python scripts/render_manuscript.py --root . --validate-only` | `config.yaml` fields, authors, bibliography, listed sections, and placeholder-free view are valid |
| Manuscript render | `uv run python scripts/render_manuscript.py --root . --formats md,html` then `--check` | `output/manuscript/render_manifest.json` records matching SHA-256 digests of sources, bibliography, config, and rendered outputs |
| Analysis/figure QA | `scripts/ento_analysis.py`, `scripts/check_figure_layout.py` | Benchmarks, figures, and renderer-aware layout QA run through real outputs |
| Conformance | `scripts/generate_conformance_fixtures.py`, `scripts/verify_conformance_fixtures.py` | Known-good and negative fixture containers are generated and checked |
| CI | `.github/workflows/ci.yml` | Runs the repository-standard checks plus the repo pipeline, release bundle gate, and tests |
| Standard conformance | `check_compliance.py --root .` from the docxology standard tooling | All required docxology public-repository standard checks pass (flat `src/` layout records the expected `versioning.package` recommendation warning) |

The manuscript `files` list is the placeholder-free repository-standard view
(`standard/repository_overview.md`, `99_references.md`); the full tokenized manuscript
sources remain under `docs/manuscript/` for template hydration as documented in
[`manuscript/README.md`](manuscript/README.md).

## Expected results

All commands exit 0; `render_manifest.json` is written under ignored
`output/manuscript/`; and the compliance checker reports all required checks
passed. Record edited outputs and command evidence when changing results,
figures, or manuscript claims.
