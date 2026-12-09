# Known limitations

## 1. Scientific scope (inherited from the article)

* **Screening model.** CSAC is exact only within the lossless, balanced, radial LinDistFlow model under assumptions A1–A7 (single source, unity-power-factor charging, known hourly background loads, one candidate at a time, no intertemporal network coupling, non-negative background loads). Nonlinear AC is used as an ex-post benchmark; no AC exactness is claimed.
* **Single-candidate certificate.** Simultaneous recovery of several BESSs (Eq. 5) is not computed; individually computed CSAC values are not additive.
* **Benchmark feeders.** IEEE 33-bus and IEEE 69-bus are balanced positive-sequence benchmarks without PV, unbalance, tap changers or reverse flow.
* **Adopted ratings.** Branch apparent-power limits (uniform 10 MVA) and source-transformer ratings (20 MVA, 30 MVA) are adopted planning values, not conductor or nameplate data. At nominal loading the thermal and transformer limits never bind, so the reported CSAC values do not depend on them; under heavier loading they would.
* **Declared profiles.** The 24-h background-load multiplier and the station utilisation vector are declared deterministic profiles (stated in the article as consistent with published arrival patterns), not measured time series.
* **Constant efficiencies and converter ceiling.** Battery-health limits (C-rate, SoC, temperature) are outside the certificate, as discussed in Sec. V.

## 2. Reproducibility boundary of this package

| Item | Status |
|---|---|
| Re-execution of every computation behind the article | executed, bit-identical on CPython 3.11/3.12/3.13 (Linux) |
| Windows execution | covered by the CI matrix; confirmed only once the repository's first GitHub Actions run completes |
| Final composite figures | preserved as submitted; layout assembled manually in PowerPoint, not regenerable by code |
| Figure images | regenerated from data; bytes differ with installed fonts (Times New Roman is requested by the figure style and replaced by DejaVu Serif if absent) |
| Runtimes ("under 10 ms", "well under a second", "≈ 0.44 s" for the benchmark) | hardware-dependent; reported, not validated |
| "On the order of 10^4 AC solves" for the ten-scenario study | arithmetic estimate in the text; not executed |
| Original computing environment of the authors | not recorded in the archive (no package versions were saved). The package documents the environments in which it was re-executed instead; because results are bit-identical across them, sensitivity to library versions is not indicated |
| Independent third-party reproduction (Level 5) | not assessed |

## 3. Package-level issues

* Four minor inconsistencies (code labels, docstrings, one Table II cell, a stale internal checksum list) and one excluded stale figure set are documented in `docs/DISCREPANCY_REGISTER.md`. None affects a reported number.
* The canonical in-workflow validator (`workflow/validate_package.py`) contains some engine-derived expected values; it is treated as a regression test. Independent evidence is provided by the manuscript-anchor validator and the test suite.
* Publication metadata are incomplete until the article is accepted (no DOI, volume, pages); see `docs/PUBLICATION_METADATA.md`.
* Figures are not openly licensed until the article is published (`LICENSE_NOTICE.md`); code is MIT and data/documentation CC BY 4.0.
