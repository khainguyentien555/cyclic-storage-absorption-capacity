# Provenance, canonical-source determination and exclusions

## 1. Source archive

The package was built from the authors' complete working archive for this study (431 files, ≈ 83 MB, including nested ZIP copies). Every file was hashed (SHA-256) and classified before any packaging decision. The original archive was not modified; all packaging and testing were performed on copies. A complete, file-level internal audit (with original paths) is kept by the authors outside this public repository; this document is its public-safe summary.

Byte-level duplicate analysis: 431 files, 254 distinct contents; 94 contents occur more than once (iterative snapshots of the same package, extracted ZIPs next to their archives, figure copies).

## 2. Development history reconstructed from the archive

| Snapshot | Date (2026) | Content | Classification |
|---|---|---|---|
| S0 | 28 Jun | first engine (`csac_engine.py`), 33-bus checkpoint, 69-bus checkpoint (uncorrected topology), first sensitivity and AC-validation scripts, early figures | SUPERSEDED |
| S1–S2 | 8 Jul | audit and continuation plan; corrected 69-bus data (`ieee69_data_corrected.py`), monitored-set benchmark v2, 69-bus v2 script | DEVELOPMENTAL |
| S3 | 8–9 Jul | closure package: station-duty script, internal checksum list | DEVELOPMENTAL |
| S4–S5 | 9–10 Jul | first complete submission package: integrated engine with full monitored set, LaTeX manuscript drafts, figure set v1 | SUPERSEDED |
| S6–S7 | 24–25 Aug | figure redesign (v6) | SUPERSEDED |
| S8 | 12 Sep | final figure package, first build | SUPERSEDED by S9 |
| **S9** | **12–15 Sep** | **final figure package: engine + shared station-duty module + one-command build + 122-check validator + panel-only Fig. 2 scripts** | **CONFIRMED_CANONICAL** |
| Manuscript | 30 Sep | final submitted manuscript (Word/PDF) and final composite figures (SVG, exported from PowerPoint, 29 Sep) | reference for anchors and final figures |

## 3. Evidence for the canonical status of S9

1. **Numerical agreement.** Re-executing S9 from source reproduces all 214 numbers transcribed from the final manuscript (Table I, Table II, Sections IV-A–IV-F, figure captions), including the bus-12 attribution of the maximum relaxation gap that was corrected in the manuscript after an earlier draft attributed it to bus 16.
2. **Byte agreement with its own frozen outputs.** Clean replays on three Python versions regenerate all 13 S9 figure tables and the AC benchmark arrays bit-identically.
3. **Figure agreement.** The final manuscript figure `Fig6.svg` is byte-identical to the S9 figure asset `Fig6ab.svg`; the other final figures were composed from S9 panel outputs (same data tables).
4. **Supersession record.** The S9 change log documents each change relative to S6–S8 (figure redesign, removal of hard-coded gate sets and duty constants, validator as build gate) and states that no scientific result was changed.
5. **Code identity.** The engine (`csac_engine.py`), FBS solver and feeder data modules are byte-identical in S4–S9; only the station-duty code (refactored into `evcs_scenario.py`), the figure layer and the validator changed after S5.

No file was selected for being the newest; S8 (newer than parts of S9's content) was rejected because S9 contains its successor scripts.

## 4. What was included, and in what form

| Released path | Origin | Transformation |
|---|---|---|
| `workflow/` (20 Python files) | S9 | **none** — byte-identical; verified by SHA-256 |
| `results/reference/figure_data/` (13 CSV) | S9 | none |
| `results/reference/benchmark/bench_arrays.npz` | S9 | none |
| `results/reference/canonical_build/` | S9 build log and validator report of 12 Sep | renamed with the build date; content unchanged |
| `figures/reference/generated/` | S9 script outputs (Fig. 1, 3–6 composites; Fig. 2 panels) | none |
| `figures/reference/manuscript_final/Fig1–6.svg` | final manuscript figures (29 Sep) | none |
| `figures/source/figure_composition_source.pptx` | PowerPoint file used to compose the final figures (29 Sep version) | renamed (original name contained a typo); content unchanged |
| `data/`, `config/study_settings.json` | generated from the S9 data modules | packaging transformation (CSV/JSON mirrors), verified identical by `python/export_network_data.py --check` |
| `data/published/manuscript_anchors.csv` | transcribed from the final manuscript | new |
| `python/`, `tests/`, `docs/`, CI, metadata | — | new in v1.0.0 |

No canonical source code was modified for portability: the S9 workflow already uses repository-relative paths only.

## 5. Excluded material

| Excluded | Reason |
|---|---|
| S0–S8 snapshots, nested ZIP copies, duplicate extractions | superseded, developmental or exact duplicates; their scientific content is either reproduced by S9 or explicitly superseded (see `docs/NUMERICAL_LINEAGE.md` §8) |
| `code/make_figures_ms.py` (in S9) | superseded figure generator of the July figure set; not called by the S9 build |
| `code/SHA256SUMS.txt` (in S9) | stale internal checksum list (see DISCREPANCY_REGISTER D4); replaced by `checksums/REFERENCE_SHA256SUMS.txt` |
| `code/outputs/bench_arrays.npz` location, `__pycache__/` | the archive is kept under `results/reference/benchmark/`; caches are never released |
| S9 `fig02/fig02_final.*` | produced by an earlier version of `fig02.py`; the current script produces the panel-only outputs that were used for the final Fig. 2 |
| S9 intermediate SVG exports (`Fig2 all.svg`, `Fig04.svg`, `Fig4.svg`, `Fig1.svg`, `Fig3.svg`, `Fig5.svg`, `Fig6a.svg`) | intermediate PowerPoint exports, superseded by the final manuscript figures |
| Manuscript (DOCX/PDF), LaTeX drafts, cover letter, IEEE templates | publisher/review material; the article will be cited by DOI |
| Third-party article PDFs and reference-audit workbooks | third-party literature / internal administration |
| Internal AI-assisted audit and planning notes | internal working records |
| PowerWorld cases and network image (16-bus, 22-kV feeder) | no evidence of use in this manuscript (IEEE 33/69-bus only); not part of this study |
| Office lock/temporary files (`~$*.docx`, `~WRL*.tmp`), screenshots | non-research files |

## 6. Redistribution review

* All released code and numerical outputs were produced by the authors.
* The IEEE 33-bus and 69-bus feeder parameters are published benchmark data (Baran and Wu, 1989; MATPOWER `case69.m`, distributed under the BSD 3-clause license). They are redistributed here as numerical tables with attribution.
* No credentials, license keys, personal records, e-mail addresses or private absolute paths are contained in the released files (checked by `python/validate_repository.py`, check S10). The canonical build log records the absolute path of the build sandbox in which it was produced; it is preserved verbatim as an execution record and contains no personal data.
* `figures/source/figure_composition_source.pptx` carries the author's name in its document properties (normal for an author-created file; relevant only for anonymous review copies).
