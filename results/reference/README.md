# Frozen reference results

Canonical numerical outputs of the final research snapshot. **Read-only:** no script in this repository writes here, and integrity is protected by `checksums/REFERENCE_SHA256SUMS.txt`. Fresh outputs of `python/reproduce.py` go to `results/reproduced/` and are compared with these files by `python/compare_reproduced_results.py`.

| Path | Content |
|---|---|
| `figure_data/fig01/` … `fig06/` | the 13 tidy tables plotted in Fig. 1–6 (column definitions: `docs/DATA_DICTIONARY.md`) |
| `benchmark/bench_arrays.npz` | closed-form screens and AC-benchmark arrays for the 32 IEEE 33-bus candidates (1,002 FBS solves) |
| `canonical_build/clean_build_log_2026-09-12.txt` | console log of the canonical clean build of 12 Sep 2026 |
| `canonical_build/validation_report_2026-09-12.json` | canonical validator report of that build (122/122) |

Table II and the IEEE 69-bus text values are not stored as separate frozen files in the canonical snapshot; their reference values are the manuscript-transcribed anchors in `data/published/manuscript_anchors.csv`.
