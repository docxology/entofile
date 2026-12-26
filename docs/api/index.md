# API index — ENTO (entofile)

The maintained interface overview is [`README.md`](README.md) in this
directory. The reference implementation lives under `src/` (flat modules) and
is driven by the `entofile` CLI (pyproject `[project.scripts]`).

| Surface | Location |
| --- | --- |
| Container packing/unpacking and verification | `src/container.py`, `src/track.py`, `src/manifest.py`, `src/manifest_binding.py` |
| Cryptography and key management | `src/crypto.py`, `src/crypto_gcm.py`, `src/security.py` |
| Observability, telemetry, SBOM | `src/observability.py`, `src/telemetry.py`, `src/sbom.py` |
| Benchmarking and analysis | `src/analysis.py`, `src/benchmark_*.py`, `src/figure_qa.py` |
| Reporting and release bundling | `src/verification_report.py`, `src/release_bundle.py` |
| Manuscript variables/dashboard | `src/manuscript_variables.py`, `src/dashboard.py`, `src/documentation.py` |

## CLI quick start

```bash
uv run entofile genkey -o master.key
uv run entofile pack -k master.key -o example.ento.zip
uv run entofile verify -i example.ento.zip -k master.key
uv run entofile unpack -i example.ento.zip -k master.key -o decrypted
```

See [`../format_0_5_0.md`](../format_0_5_0.md) for the wire format,
[`../methods.md`](../methods.md) for methods, and [`../operator_checklist.md`](../operator_checklist.md)
for operational checks.
