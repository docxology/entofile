# Changelog

All notable changes to `entofile` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
calendar versions for new software and manuscript revisions.

## [Unreleased]

## [2026.12.30] (planned)

### Development version

- Use calendar versions for the package and the working manuscript. The supported wire format remains 0.5.0.
- Keep the v0.4 publication citation with its archived DOI and leave the working paper unassigned.
- Check software and wire versions separately in CI. Clarify the generated API guide.

### Added

- docxology public-repository standard surfaces: the `docs/` documentation tree
  (`documentation-index.md`, `repository-standard.md`, `verification.md`,
  `guides/`, `releases/`), `codemeta.json`, and `compliance_profile.yaml`.
- Generated API reference in `docs/api/index.md` built from `src/` by
  `scripts/build_api_docs.py`.
- Offline manuscript validation/rendering via `scripts/render_manuscript.py`
  and version consistency checking via `scripts/check_versioning.py`.
- CI checks for version consistency, API-doc freshness, and manuscript
  validation/render manifest.

### Changed

- Aligned `CITATION.cff` and `docs/manuscript/config.yaml` version to `0.5.0`,
  matching `pyproject.toml` and `src.__version__`.
- Documented the placeholder-free repository-standard manuscript view
  (`standard/repository_overview.md`, `99_references.md`) beside the full tokenized
  manuscript sources, and updated `docs/manuscript/config.yaml` `files` to the
  placeholder-free view.

## [0.5.0] - 2026-05-31

### Added

- ENTO 0.5.0 wire format reference implementation: flat ZIP container with
  typed tracks sealed by per-track AES-256-GCM, manifest-binding AAD, PADMÉ
  length padding, graded observability levels, and optional proof export.
- `entofile` CLI (`genkey`, `pack`, `verify`, `unpack`, `inspect`),
  conformance fixtures, benchmark analysis, dashboard/SBOM/verification
  reports, and the 0.5.0 manuscript sources.

## [0.4.0] - archived

### Changed

- Superseded archived wire-format revision; its historical manuscript is retained
  under the repository archive and is not the supported interchange format.
- 0.5.0 is the only supported ENTO wire format in this release line; migration
  requires packing/unpacking through the 0.5.0 implementation and regenerated
  conformance fixtures.
