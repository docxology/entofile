# Testing

Tests live under `tests/` and run with the project's zero-mock test gate:

```bash
uv run python scripts/run_tests.py
# or a focused subset:
uv run pytest tests/test_container.py -q
```

`scripts/run_tests.py` enforces the 90% coverage floor and writes the
contextual `output/reports/test_results.json` summary. `./run.sh no-mocks`
rejects mock-based test doubles; conformance-critical tests use real files or
temporary fixtures.

CI in `.github/workflows/ci.yml` installs the locked environment, runs the
repository-standard version/API/manuscript checks, lint and type checks, the
analysis/conformance/figure gates, the release bundle gate, and the full test
suite with coverage. Keep tests deterministic, offline, and based on real
files or crafted temporary fixtures.
