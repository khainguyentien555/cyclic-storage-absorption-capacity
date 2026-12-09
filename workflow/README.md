# Canonical computational workflow

Every Python file in this directory is **byte-identical** to the final research snapshot (12–15 September 2026) that produced the submitted manuscript; integrity is protected by `checksums/REFERENCE_SHA256SUMS.txt`. Do not edit these files — corrections are proposed in `docs/DISCREPANCY_REGISTER.md` and, once authorised, released as a new package version.

| Path | Role | Manuscript |
|---|---|---|
| `code/csac_engine.py` | topology, LinDistFlow background state, headrooms, CSAC, background gate | Sec. II, Eqs. (1)–(10) |
| `code/fbs_solver.py` | forward–backward-sweep AC power flow | Sec. IV-A, IV-F |
| `code/ieee33_data.py`, `code/ieee69_data.py` | feeder data and study constants | Table I |
| `code/evcs_scenario.py` | single definition of the station profile, derived cap and duty | Eq. (13) |
| `code/evcs_duty.py` | station duty and verdicts at the representative buses | Sec. IV-E |
| `code/monitored_set_benchmark_v2.py` | closed-form screens + 1,002-solve AC bisection benchmark | Sec. IV-B, IV-F |
| `code/sensitivity_33bus_ms.py` | sensitivity study | Table II |
| `code/run_csac_69bus_v2.py` | IEEE 69-bus validation and gate stress | Sec. IV-D (see D1) |
| `data_export/export_all_data.py` | writes every figure table from the engine | Fig. 1–6 |
| `fig01/` … `fig06/` | figure scripts (`fig02a.py`: Fig. 2(a) panel) | Fig. 1–6 |
| `figstyle.py` | shared figure style | — |
| `build_all_figures.py` | canonical one-command build (benchmark → tables → figures → validation) | — |
| `validate_package.py` | canonical anchor validator (122 checks) | — |

Recommended use: `python python/reproduce.py` from the repository root, which runs this workflow in a disposable copy. Running `python build_all_figures.py` here also works; its outputs are git-ignored.
