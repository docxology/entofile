# Versioning and releases

`entofile` uses Semantic Versioning for package metadata and the ENTO wire
format version. The current version is `0.5.0`, aligned across:

- `pyproject.toml` `[project].version`
- `src/__init__.py` `__version__`
- `CITATION.cff` `version`
- `CHANGELOG.md` newest released heading (`[0.5.0]`)
- `docs/manuscript/config.yaml` `paper.version`

Verify consistency with:

```bash
uv run python scripts/check_versioning.py
```

The repository uses a flat `src/` package, so the general fleet compliance
checker reports its expected `versioning.package` warning for the absent
`src/<package>/__init__.py`; `scripts/check_versioning.py` and
`src/__init__.py` carry the version for this layout.

Before release: run the checks in [../verification.md](../verification.md),
regenerate derived docs (`scripts/build_api_docs.py --write`), add or update
release notes under `docs/releases/v<version>.md`, and tag only with
maintainer authorization. Never move or delete tags or minted DOIs.
