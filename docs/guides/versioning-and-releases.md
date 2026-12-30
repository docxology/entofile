# Versioning and releases

The software and working manuscript use calendar versions in `YYYY.MM.DD`
format. The planned version is `2026.12.30`. It has no release tag or DOI.

The wire format uses an independent version. Readers and writers still
support only ENTO `0.5.0`. Changing the package date has no effect on the
wire header. Use `entofile --version` to see both values.

The development date appears in the package metadata, `src.__version__`,
`CITATION.cff`, CodeMeta, the manuscript configuration and the planned
changelog heading. Keep the [v0.4 citation](../releases/v0.4/CITATION.cff)
bound to the archived publication. The [README](../../README.md) distinguishes
the two deposits of the v0.4 paper.

Run the version check before rendering.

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
