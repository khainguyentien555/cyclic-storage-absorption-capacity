# Figures

| Path | Content | Regenerable? |
|---|---|---|
| `reference/generated/` | figures produced by the canonical figure scripts (Fig. 1, 3–6 and the two Fig. 2 panels; SVG, PDF, 600-dpi PNG) | yes — data identical; image bytes depend on fonts |
| `reference/manuscript_final/Fig1.svg` … `Fig6.svg` | the six figures exactly as submitted (exported from PowerPoint, 29 Sep 2026) | data yes; manual layout no |
| `source/figure_composition_source.pptx` | editable PowerPoint file used to compose the final figures from the script outputs | — |
| `regenerated/` | written by `python/reproduce.py` (git-ignored) | — |

Colour semantics, notation and the per-figure message are documented in the figure scripts and `docs/PAPER_TO_CODE_MAP.md`. Figures are validated through their data tables, never by image hashes.
