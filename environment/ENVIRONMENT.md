# Computational environment

## Software required by the study

| Component | Requirement | Notes |
|---|---|---|
| Language | Python ≥ 3.11 | standard library + NumPy, pandas, Matplotlib |
| Optimisation solver | none | CSAC is closed form; Theorem 1 is cross-checked with SciPy's HiGHS LP in the test suite only |
| Power-flow software | none | AC benchmark uses the included forward–backward-sweep solver (`workflow/code/fbs_solver.py`) |
| MATLAB / PowerWorld / CPLEX / Gurobi | not used | — |
| Random numbers | not used | every experiment is deterministic; no seeds are needed |
| Parallelism / threads | single-threaded Python loops | results do not depend on the thread count |

## Numerical settings (fixed in the canonical code)

| Setting | Value | Location |
|---|---|---|
| FBS convergence | max change of voltage magnitude between sweeps < 1e-6 p.u., ≤ 50 iterations; non-finite iterates are treated as non-convergence; non-convergence raises an error | `workflow/code/fbs_solver.py` |
| AC bisection | interval [0, P^B], ≤ 30 iterations, stop when bracket < 0.5 kW | `workflow/code/monitored_set_benchmark_v2.py` |
| Feasibility limits in the AC benchmark | V ≥ 0.95 p.u. at all buses; all branches and transformer ≤ 100 % | same |
| n≠ threshold | 1e-6 MWh | `workflow/code/sensitivity_33bus_ms.py`, `workflow/data_export/export_all_data.py` |

## Original research environment

The archive does not record the package versions used when the results were first produced (the canonical snapshot contains compiled-bytecode caches for CPython 3.11 and 3.13 only). The environments below are the verified re-execution environments.

## Verified re-execution environments (v1.0.0 release validation, 9 Dec 2026)

| Python | NumPy | pandas | Matplotlib | SciPy | pytest | OS | Result |
|---|---|---|---|---|---|---|---|
| CPython 3.11.18 | 2.4.6 | 3.1.2 | 3.11.2 | 1.17.1 | 9.2.0 | Linux x86_64 (glibc 2.39) | PASS, outputs bit-identical to references |
| CPython 3.12.3 | 2.5.5 | 3.1.2 | 3.11.2 | 1.18.1 | 9.2.0 | Linux x86_64 | PASS, bit-identical (exact lock: `requirements-lock.txt`) |
| CPython 3.13.18 | 2.5.5 | 3.1.2 | 3.11.2 | 1.18.1 | 9.2.0 | Linux x86_64 | PASS, bit-identical |
| CPython 3.13.18 | 2.5.3 | 3.0.5 | 3.11.2 | 1.18.1 | — | Linux x86_64 | canonical build only (exploratory audit run): bit-identical |

Windows (CPython 3.12) is part of the CI matrix; its result is available after the first GitHub Actions run.

## Hardware

Any modern CPU. The complete replay (1,002 AC solves, 13 tables, figures, validation) takes ≈ 15 s; the closed-form screen for all 32 candidates takes a few milliseconds. Timings are reported in `results/reproduced/run_manifest.json` and in `bench_arrays.npz` but are never used as acceptance criteria.

## Recording a new environment

```bash
python --version
python -m pip freeze
python python/reproduce.py      # writes results/reproduced/run_manifest.json with versions and timings
```
