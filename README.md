# Cyclic Storage Absorption Capacity (CSAC) — Reproducibility Package

[![Computational reproduction and validation](https://github.com/khainguyentien555/cyclic-storage-absorption-capacity/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/khainguyentien555/cyclic-storage-absorption-capacity/actions/workflows/validate.yml)

**Code, input data, frozen numerical reference results, figure-generation scripts and validation tooling for a feeder-side recovery certificate for battery energy storage at EV fast-charging stations.**

Package version **v1.0.0** · Python · deterministic · no proprietary software required

> **Status.** The associated article has been submitted to *IEEE Transactions on Smart Grid* and is under peer review (single-anonymous, as for all IEEE PES Transactions). The package is released before the editorial decision so that the computational evidence can be inspected; if the revision changes any reported number, the package will be updated and the change recorded in [CHANGELOG.md](CHANGELOG.md). Bibliographic fields that do not exist yet (volume, pages, DOI) are deliberately omitted rather than invented.

---

## Associated publication

T.-K. Nguyen, T.-M.-C. Le, T.-N. Le and H.-M.-V. Nguyen, “Cyclic Storage Absorption Capacity Bounds for Feeder-Constrained BESS Sizing in EV Fast-Charging Stations,” submitted to *IEEE Transactions on Smart Grid*, 30 September 2026 (under review).

Verified metadata and its status: [docs/PUBLICATION_METADATA.md](docs/PUBLICATION_METADATA.md).

## Overview

A battery that shaves an EV fast-charging peak must recover the discharged energy **through the same feeder** before the next peak. Discharge-side sizing does not certify that recovery. The article introduces the **cyclic storage absorption capacity** $E_i^{\mathrm{CSAC}}$: the maximum energy a radial feeder can restore to a BESS at candidate bus $i$ over a recovery window $\Omega_{\mathrm{rec}}$ while respecting voltage (full monitored bus set), branch, transformer and converter limits. Under lossless LinDistFlow assumptions the hourly admissible charging interval has a closed form, which yields

* a **background-feasibility gate** — if the feeder is infeasible before any charging, CSAC is undefined and the problem is network remediation, not storage sizing;
* a **duty-conditioned recovery certificate** — $E_{\mathrm{dis}} > E_i^{\mathrm{CSAC}}$ proves that no feasible recovery profile exists within the screening model;
* an **AC-correction trigger** — validated against a 1,002-solve nonlinear forward–backward-sweep benchmark.

This package lets an external researcher trace every number, table and figure of the article back to the exact code, data and configuration that produced it, re-execute the complete computation, and detect any modification of the archived artifacts.

## Reproducibility scope and boundary

| Claim | Status in v1.0.0 |
|---|---|
| Archival integrity of all canonical artifacts (SHA-256 manifest with coverage check) | **Verified** |
| Every reported number of Sections IV-A–IV-F, Table I and Table II (214 manuscript-transcribed anchors) | **Re-computed and verified** |
| End-to-end re-execution of the complete numerical workflow from source (incl. 1,002 nonlinear AC solves) | **Executed** in clean environments: CPython 3.11, 3.12, 3.13 on Linux; numerical outputs **bit-identical** to the frozen references |
| Regeneration of all six figures from data | **Executed**; image bytes differ by font availability (data identical) |
| Final composite manuscript figures (`figures/reference/manuscript_final/`) | Preserved as submitted; panels were assembled manually in PowerPoint and are **not** byte-regenerable |
| Independent check of the closed form (second implementation, LP optimum, propositions) | **Executed** (`tests/`) |
| Independent reproduction by a third party | **Not assessed** |

Internal reporting level (see [docs/VALIDATION_PROTOCOL.md](docs/VALIDATION_PROTOCOL.md)): **Level 4 — end-to-end computational reproduction within the declared scope.** This is an internal framework, not an external certification or artifact badge. Full details: [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

## Quick start (≈ 1 minute)

```bash
git clone https://github.com/khainguyentien555/cyclic-storage-absorption-capacity.git
cd cyclic-storage-absorption-capacity
python -m pip install -r requirements.txt      # or environment/requirements-lock.txt for the exact environment

python python/verify_checksums.py              # archival integrity (cross-platform sha256sum --check)
python python/validate_manuscript_anchors.py   # 214 manuscript numbers recomputed from the engine
```

## Full computational reproduction (≈ 15 s of computation)

```bash
python python/reproduce.py          # clean-copy replay of the entire workflow + comparison with frozen references
python -m pytest -q tests           # independent re-implementation, theorem checks, AC certificates, negative controls
```

`reproduce.py` copies `workflow/` into a disposable workspace, runs the canonical one-command build (`build_all_figures.py`: 1,002 AC solves → figure tables → six figures → 122 canonical anchor checks), runs the Table II, IEEE 69-bus and station-duty scripts, and compares every reproduced number with `results/reference/` (tolerance 1e-9, fixed in advance). It **never writes** to `workflow/` or `results/reference/`. Step-by-step instructions, expected console output and troubleshooting: [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md).

## Validation layers

| Layer | Command | Independent of the canonical code path? |
|---|---|---|
| Archival integrity + manifest coverage | `python python/verify_checksums.py` | yes (bytes only) |
| Structure, metadata, data invariants, hygiene | `python python/validate_repository.py` | yes |
| Full replay vs frozen references | `python python/reproduce.py` | replay of canonical code |
| Canonical anchor validator (122 checks) | run inside `reproduce.py` | canonical (as archived) |
| **Manuscript anchors (214)** — expected values typed from the final manuscript, observed values from a fresh engine run with its own statistics and its own AC bisection | `python python/validate_manuscript_anchors.py` | expected values: yes |
| **Second implementation** of Eqs. (1)–(10) from the CSV data mirrors | `tests/test_independent_reimplementation.py` | yes |
| **Theorem 1 vs multi-period LP** (HiGHS), Lemma 1 tightness, Corollary 1, Propositions 1 and 3 | `tests/test_theorem_and_propositions.py` | yes |
| **AC feasibility and maximality certificates** for all 256 bus-hours; branch loading < 38 % | `tests/test_ac_benchmark_certificates.py` | yes |
| **Negative controls** — corrupted copies must fail every validator; clean copies must pass | `tests/test_negative_controls.py` | — |

## Expected numerical results (selection)

| Quantity (IEEE 33-bus, $V_0$ = 1.02 p.u., 8 h window, $P^B$ = 0.50 MW) | Manuscript | Acceptance |
|---|---|---|
| CSAC range across 32 candidates | 3.800 – 2.660 MWh (bus 18) | rounds to printed value |
| Spread / median | 30.0 % / 3.800 MWh | rounds to printed value |
| Converter-bound / voltage-bound bus-hours | 85.2 % / 14.8 % | rounds to printed value |
| Candidate-only relaxation: buses affected, maximum gap | 13 of 32, 0.182 MWh at bus 12 | exact count; rounds |
| Station-driven duty $E_{\mathrm{dis}}$ ($P_{\mathrm{cap}} = P_{\mathrm{peak}} - P^B$ = 0.355 MW) | 2.821 MWh | rounds to printed value |
| Verdicts for $E_{\mathrm{dis}}$ at buses 27 / 16 / 18 | pass / pass / fail (OR = +6.1 %) | exact |
| AC benchmark solves (screen vs benchmark) | 0 vs 1,002 | exact |
| Screen optimism, charger-limited (17 buses) / voltage-limited (15 buses) | ≤ 0.26 % / 1.25–7.78 % | rounds to printed value |
| IEEE 69-bus canonical base case | 0.90919 p.u. at bus 65, 225.0 kW losses | rounds to printed value |
| IEEE 69-bus gate at λ = 1.0 / 1.2 / 1.4 | PASS / FAIL (61–65) / FAIL (59–65) | exact |

All 214 anchors with manuscript locations: [data/published/manuscript_anchors.csv](data/published/manuscript_anchors.csv).

## Paper-to-code map (summary)

| Manuscript item | Script (in `workflow/`) | Reference output |
|---|---|---|
| Table I | `code/ieee33_data.py`, `code/ieee69_data.py`, `code/evcs_scenario.py` | `config/study_settings.json` |
| Sec. IV-B, Fig. 1, Fig. 2 | `code/csac_engine.py` via `data_export/export_all_data.py` | `results/reference/figure_data/fig01/`, `fig02/` |
| Table II, Sec. IV-C, Fig. 3 | `code/sensitivity_33bus_ms.py`; `data_export/export_all_data.py` | `data/published/manuscript_anchors.csv`; `fig03/` |
| Sec. IV-D, Fig. 4 | `code/run_csac_69bus_v2.py`; `data_export/export_all_data.py` | `fig04/` |
| Sec. IV-E, Eq. (13), Fig. 5 | `code/evcs_scenario.py`, `code/evcs_duty.py` | `fig05/` |
| Sec. IV-F, Fig. 6 | `code/monitored_set_benchmark_v2.py` | `results/reference/benchmark/bench_arrays.npz`, `fig06/` |

Complete map including equations, lemmas, theorem and propositions: [docs/PAPER_TO_CODE_MAP.md](docs/PAPER_TO_CODE_MAP.md). Number provenance: [docs/NUMERICAL_LINEAGE.md](docs/NUMERICAL_LINEAGE.md). Column definitions and units: [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Repository structure

```
.
├── workflow/                 canonical computational workflow, byte-identical to the frozen research snapshot
│   ├── code/                 CSAC engine, FBS AC solver, feeder data, manuscript scripts
│   ├── data_export/          exports every figure table from the engine
│   ├── fig01/ … fig06/       figure scripts
│   ├── build_all_figures.py  canonical one-command build (4 stages)
│   └── validate_package.py   canonical anchor validator (122 checks)
├── data/
│   ├── network/              IEEE 33/69-bus branch and load tables (CSV mirrors of the canonical modules)
│   ├── profiles/             24-h background-load profile; EVCS utilisation vector
│   └── published/            214 manuscript-transcribed numerical anchors
├── config/                   study settings and machine-readable experiment manifest
├── results/
│   ├── reference/            FROZEN canonical outputs (figure tables, AC benchmark arrays, 2026-09-12 build record)
│   ├── reproduced/           written by python/reproduce.py (git-ignored)
│   └── validation/           comparison/anchor reports (runtime) and the release-validation evidence
├── figures/
│   ├── reference/            script-generated reference figures and the final submitted figures
│   ├── source/               editable figure-composition source (PowerPoint)
│   └── regenerated/          written by python/reproduce.py (git-ignored)
├── python/                   replay, comparison, integrity and validation tooling
├── tests/                    independent numerical tests and negative controls
├── environment/              environment record and exact lock file
├── checksums/                REFERENCE_SHA256SUMS.txt, FILE_INVENTORY.csv
├── docs/                     reproducibility, mapping, lineage, provenance, limitations, release documents
└── .github/workflows/        CI: replay on 3 Python versions + Windows; CFF schema; manual checksum maintenance
```

## Computational environment

Pure Python; no commercial solver, MATLAB or PowerWorld is needed. Tested: CPython 3.11.18 / 3.12.3 / 3.13.18 with NumPy 2.4–2.5, pandas 3.0–3.1, Matplotlib 3.11, SciPy 1.17–1.18 (tests only). The complete workflow runs in about 15 s on a laptop-class CPU. Details: [environment/ENVIRONMENT.md](environment/ENVIRONMENT.md).

## Known limitations

The screening model is a balanced, lossless, single-phase-equivalent LinDistFlow model (assumptions A1–A7); AC is used as an ex-post benchmark only. Branch ratings of the IEEE 33-bus and 69-bus feeders are adopted planning limits (uniform 10 MVA), not conductor data. The station profile is a declared deterministic shape, not measured data. Runtimes are hardware-dependent and are not validated. Minor inconsistencies found during the audit — a misleading console label in the 69-bus script, one Table II cell, outdated docstring cross-references and stale files in the research snapshot — are documented in [docs/DISCREPANCY_REGISTER.md](docs/DISCREPANCY_REGISTER.md); none changes a reported number. Full list: [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

## Citation

Please cite the article and the package version you used; GitHub's “Cite this repository” reads [CITATION.cff](CITATION.cff). BibTeX: [citation.bib](citation.bib). An archival DOI (Zenodo) will be added after the first public release.

## License

Source code: **MIT** ([LICENSE](LICENSE)). Author-generated data, numerical results and documentation: **CC BY 4.0** ([LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md)). Figures: all rights reserved until the article is published (they can be regenerated from the CC BY 4.0 data with the MIT-licensed scripts). Third-party benchmark data retain their original terms. Component-by-component scope: [LICENSE_NOTICE.md](LICENSE_NOTICE.md).

## Contact

Tien-Khai Nguyen — Department of Electrical and Electronics Engineering, Ho Chi Minh City University of Technology and Engineering (HCMUTE), Vietnam. Please use the repository's issue tracker for questions about the package once it is public.
