# Verification — entofile

Run from a clean checkout with Python 3.15 and uv:

```bash
uv sync --locked --extra dev
uv run ruff check src/ scripts/ tests/
uv run mypy src/
./run.sh no-mocks
uv run python scripts/ento_analysis.py
uv run python scripts/run_tests.py
```

| Surface | Verified by |
| --- | --- |
| Tests | `uv run python scripts/run_tests.py` and `./run.sh no-mocks` |
| Lint/types | `ruff check src/ scripts/ tests/` and `mypy src/` |
| Analysis/figure QA | `scripts/ento_analysis.py`, `scripts/check_figure_layout.py` |
| Manuscript | `docs/manuscript/config.yaml` files list (overview, references), placeholder-free |
| Versioning | `0.5.0` across `pyproject.toml`, `CITATION.cff`, manuscript config, and `CHANGELOG.md` |
| CI | `.github/workflows/ci.yml` runs the gates above |

## Expected results

All gates exit 0 and `check_compliance.py --root .` reports all required checks passed.
