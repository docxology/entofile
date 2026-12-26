# Manuscript directory

These editable sources describe the ENTO **0.5.0** wire format and its Python
3.15 reference implementation. Use the [Zenodo version
record](https://doi.org/10.5281/zenodo.20396329) for the archived **v0.4** PDF
and accompanying source ZIP. To cite these editable sources, link to the
specific Git commit.

## Read in render order

1. [Abstract](00_abstract.md) and [introduction](01_introduction.md)
2. [Methods](02_methodology.md), [ontology and fixtures](02a_ontology_and_fixtures.md), [proof and observability](02b_proof_and_observability.md), [security verification](02c_security_verification.md), and [formal model](02d_formal_model.md)
3. [Results](03_results.md) and [benchmark interpretation](03a_benchmark_interpretation.md)
4. [Conclusion](04_conclusion.md), [experimental setup](05_experimental_setup.md), and [reproducibility](06_reproducibility.md)
5. [Scope and related work](07_scope_and_related_work.md), [limitations](08_limitations_and_threat_model.md), and [references](99_references.md)

The [configuration](config.yaml), [preamble](preamble.md), and
[bibliography](references.bib) travel with the editable sections. The figure
registry links to analysis-generated images. Hydrated sources and generated
assets live under `output/`.

## Variables

Numeric claims use `{{TOKEN}}` placeholders resolved by `scripts/z_generate_manuscript_variables.py` from `src/manuscript_variables.py`. See [`AGENTS.md`](AGENTS.md) for the full token catalog.

## Repository-standard render view

The full scientific manuscript remains the tokenized sections
`00_abstract.md` through `08_limitations_and_threat_model.md` plus
`preamble.md`, hydrated through the template rendering pipeline documented in
[`../rendering_pipeline.md`](../rendering_pipeline.md). For the standalone
docxology public-repository standard, `config.yaml` `files` lists the
placeholder-free view instead:

- [`standard/repository_overview.md`](standard/repository_overview.md) — concise factual summary
  of ENTO 0.5.0, the CLI/module surfaces, and verification commands.
- [`99_references.md`](99_references.md) — existing placeholder-free
  references section.

The overview lives in the `standard/` subdirectory so the template renderer's
top-level discovery does not include it as a duplicate unnumbered section in
the full hydrated manuscript; no duplicate adopter-created narrative sections
remain at the manuscript root. The tokenized
sources stay intact and single-authored, and this equivalence is recorded in
[`../../compliance_profile.yaml`](../../compliance_profile.yaml). Validate and
render offline with `scripts/render_manuscript.py`; rendered outputs belong
under `output/manuscript/` and are never hand-edited.

## Agent docs

- [`AGENTS.md`](AGENTS.md) — token registry and workflow
- [`SYNTAX.md`](SYNTAX.md) — citation, figure, table syntax
- [Rendering pipeline](../rendering_pipeline.md) — PDF pipeline
