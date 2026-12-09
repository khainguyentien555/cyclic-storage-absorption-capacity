# Numerical lineage

How each published number is produced from raw inputs. Every transformation that can change a printed value is listed.

## 1. Inputs

| Input | Source | Canonical definition | Transformations before use |
|---|---|---|---|
| IEEE 33-bus branch R/X and peak loads | Baran and Wu (1989) [28] | `workflow/code/ieee33_data.py` | Ω → p.u. with $Z_{\mathrm{base}} = 12.66^2/10 = 16.0276\ \Omega$; kW/kvar → p.u. on 10 MVA |
| IEEE 69-bus branch R/X and peak loads | MATPOWER `case69.m` (v2), after Baran and Wu [22], [29], [30] | `workflow/code/ieee69_data.py` | same conversions |
| Branch apparent-power limits | **adopted planning limit**, uniform 10 MVA (1.0 p.u.) for every branch of both feeders; the benchmarks specify no ampacities | both data modules | none |
| Source-transformer rating | adopted: 20 MVA (33-bus), 30 MVA (69-bus) | both data modules | none |
| 24-h background-load multiplier α(t) | declared normalized profile (identical for both feeders) | both data modules | multiplied by λ in the load-scaling studies |
| Station utilisation u(t), 06:00–21:00 | declared deterministic two-peak shape | `workflow/code/evcs_scenario.py` | $P_{\mathrm{EVCS}}(t) = 0.90\,\mathrm{MW} \times u(t)$ |

Machine-readable mirrors of these inputs are in `data/` and `config/study_settings.json`; `python/export_network_data.py --check` proves they are identical to the canonical modules.

## 2. Screening model (LinDistFlow, A1–A7)

1. **Topology.** Breadth-first search from the slack bus gives each bus's root path $P(i)$ and each branch's downstream set $D(\ell)$ (`build_topology`).
2. **Background state, every hour t ∈ 0…23.** Branch flows are lossless downstream sums of $\alpha(t)\lambda p^0, \alpha(t)\lambda q^0$ (Eq. 1); squared voltages follow Eq. (2) from $V_0^2$ (`compute_background_state`).
3. **Headrooms for each candidate i and hour t ∈ Ω_rec.** Thermal on $P(i)$ (Eq. 7), transformer (common to all candidates), converter $P^B$, and voltage: full monitored set (Eq. 6, minimum over all monitors with $R_{\mathrm{com}} > 0$; the minimizer is stored as the *binding monitor*) or candidate-only (path resistance), (`compute_headroom`, `compute_voltage_headroom_ms`).
4. **Absorption and CSAC.** $\bar P^{abs}_{i,t} = \max\{0, \min(\cdot)\}$ and $E^{CSAC}_i = \sum_t \eta_c \bar P^{abs}_{i,t}\,\Delta t$, Δt = 1 h (`compute_csac`). The binding constraint is the arg-min (0 thermal, 1 voltage, 2 transformer, 3 converter, 4 zero absorption).
5. **Gate.** Background voltage ≥ $V_{\min}$ at all monitored buses, branch and transformer limits, all hours of Ω_rec (`background_feasibility_check`). On failure CSAC is reported as undefined.

## 3. Derived statistics

| Statistic | Definition used in code and manuscript |
|---|---|
| Spread | $(E_{\max} - E_{\min}) / \mathrm{median}(E) \times 100\,\%$ (Table II note). At the baseline the median equals the ceiling. |
| Voltage-/converter-bound bus-hours | share of the 32 × \|Ω_rec\| bus-hours whose arg-min is voltage / converter |
| $n_{\neq}$ | number of candidates with $E^{cand}_i - E^{full}_i > 10^{-6}$ MWh |
| Relaxation gap ΔE | $E^{cand}_i - E^{full}_i$ |
| OR (Eq. 12) | $(E_{\mathrm{dis}} - E_i^{CSAC}) / E_i^{CSAC} \times 100\,\%$, monitored-set CSAC |
| δE (Eq. 15) | $(E_{\mathrm{screen}} - E_{\mathrm{AC}}) / E_{\mathrm{screen}} \times 100\,\%$ |
| Charger-limited bus | $E^{CSAC}_i$ within 1 kWh of the ceiling $\eta_c P^B \|\Omega_{rec}\|$ |
| Relaxation / linearization shares (bus 16, Fig. 6b) | relaxation = δE(candidate) − δE(monitored); linearization = δE(monitored) |

## 4. Nonlinear AC layer

* FBS power flow (`fbs_solver.py`) with constant-power loads, convergence and non-finite-iterate checks.
* For each candidate and recovery hour, the BESS charging power is bisected on [0, $P^B$] (≤ 30 iterations, stop when the bracket < 0.5 kW) to the largest value for which all bus voltages ≥ 0.95 p.u., all branch loadings ≤ 100 % and the transformer loading ≤ 100 % (`monitored_set_benchmark_v2.py`). Each feasibility check is one counted FBS solve: 1,002 in total.
* $E^{AC}_i = \eta_c \sum_t P^{AC}_{i,t}$. Bisection resolution implies $E^{AC}$ is a lower bound of the true AC maximum by at most $\eta_c \times 0.5\,\mathrm{kW} \times 8\,\mathrm{h} = 3.8$ kWh; the maximality certificate in `tests/test_ac_benchmark_certificates.py` confirms that $P^{AC}+0.5$ kW is infeasible in every non-saturated bus-hour.
* 69-bus AC window minima: one FBS solve per hour and λ (no BESS).

## 5. Station duty (Eq. 13)

$P_{\mathrm{peak}} = \max_t P_{\mathrm{EVCS}}(t) = 0.855$ MW (18:00); $P_{\mathrm{cap}} = P_{\mathrm{peak}} - P^B = 0.355$ MW (rounded to 1e-6 MW in code to remove binary noise); $E_{\mathrm{dis}} = \eta_D^{-1} \sum_t \max\{0, P_{\mathrm{EVCS}}(t) - P_{\mathrm{cap}}\} = 2.821053$ MWh. The duty period 06:00–21:00 is disjoint from Ω_rec (asserted in code).

## 6. Rounding and storage

* Engine values are IEEE-754 double precision; nothing is rounded before a statistic is formed.
* The figure tables store energies and powers to 6 decimal places (`round(x, 6)`); OR values in `fig05_panel_b_data.csv` are stored to 1 decimal place, as printed. Earlier interim tables rounded to 4 decimal places and produced a half-even artefact (2.659 vs 2.660 for bus 18); the canonical export was corrected before the final build (archived figure-package changelog, audit item B.2). The exact bus-18 value is 2.6595321047 MWh.
* The manuscript prints energies to 3 decimals, percentages to 1–2 decimals and voltages to 4–5 decimals. The anchor validator accepts a value when it rounds to the printed digits.

## 7. Lineage of the main manuscript numbers

| Printed value | Chain |
|---|---|
| 3.800 MWh (ceiling) | 0.95 × 0.50 MW × 8 h; converter binds at 17 buses in all hours |
| 2.660 MWh (bus 18) | voltage headroom of bus 18 (a leaf bus, hence its own binding monitor) binds in all eight recovery hours, with admissible absorption between 0.159 MW (22:00) and 0.427 MW (03:00); 0.95 × Σ = 2.6595 MWh. Fig. 1(b) plots this profile from `fig01_headroom_data.csv` |
| 0.182 MWh at bus 12 | $E^{cand}_{12} - E^{full}_{12}$ = 3.800 − 3.618: at 22:00 the descendant monitor bus 18 binds (full set) while the candidate-only screen sees no binding voltage at bus 12 |
| 2.821 MWh | Eq. (13) with the declared utilisation vector and the derived cap |
| 1.25–7.78 % | δE of the 15 voltage-limited buses from the AC bisection of §4 |
| 3.457 / 3.420 MWh (69-bus) | minimum **candidate-only** CSAC over the buses admitted by the candidate-only gate at λ = 1.2 / 1.4 (see DISCREPANCY_REGISTER D1) |

## 8. Superseded numbers (not used in the final manuscript)

Earlier drafts reported path-based (candidate-only) values as primary results — e.g. binding shares 89.1 % / 10.9 % and spreads 49.5 %, 65.0 %, 36.7 %. They were superseded when the full monitored set became the primary definition (archived closure package, July 2026). They appear nowhere in the final manuscript and are not reproduced as results by this package.
