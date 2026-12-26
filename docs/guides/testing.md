# Testing

Tests live under `tests/` and run with:

```bash
uv run python scripts/run_tests.py
```

CI in `.github/workflows/` invokes the test suite. Keep tests deterministic,
offline, and based on real files or crafted temporary fixtures.
