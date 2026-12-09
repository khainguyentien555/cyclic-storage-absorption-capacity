# Paper-to-code and paper-to-data map

Manuscript: *Cyclic Storage Absorption Capacity Bounds for Feeder-Constrained BESS Sizing in EV Fast-Charging Stations* (version submitted 30 September 2026).

Paths to scripts are relative to `workflow/` (the canonical workflow, run inside the replay workspace by `python/reproduce.py`). "Anchors" refers to rows of `data/published/manuscript_anchors.csv`, validated by `python/validate_manuscript_anchors.py`. Status values: **PASS** = executed and verified in the v1.0.0 release validation; **NOT_REGENERABLE** = preserved but not produced by code.

## 1. Mathematical statements → implementation → numerical evidence

Numerical tests illustrate and check the statements on the study feeders; they do not replace the proofs in the manuscript.

| Manuscript item | Implementation (`workflow/code/csac_engine.py`) | Numerical evidence | Status |
|---|---|---|---|
| Eq. (1)–(2) lossless background flows and squared voltages | `compute_background_state` | second implementation `tests/test_independent_reimplementation.py` (agreement ≤ 1e-9 MWh) | PASS |
| Definition 1 common-path resistance $R_{\mathrm{com}}(m,i)$, influence set | `compute_voltage_headroom_ms` (path intersection) | matrix form $A\,\mathrm{diag}(r)\,A^\top$ in the second implementation | PASS |
| Definition 2 monitored set (full / candidate-only) | `run_csac(..., monitored_set="full"/"candidate")` | both modes cross-checked in the second implementation | PASS |
| Definition 3 background-feasibility gate | `background_feasibility_check` | Table II gate column; IEEE 69-bus λ sweep (anchors) | PASS |
| Proposition 1 gate necessity | gate evaluated before CSAC in all scripts | `test_proposition1_gate_failure_at_v0_100` | PASS |
| Eq. (4)–(6), Lemma 1 exact monitored-set voltage headroom | `compute_voltage_headroom_ms` | `test_lemma1_voltage_bound_is_tight` (equality at the binding monitor; violation at +ε) | PASS |
| Eq. (5) multi-BESS coupling | not implemented (A5: one candidate at a time) | — | out of scope (documented limitation) |
| Lemma 2, Eq. (7) thermal headroom on $P(i)$; transformer headroom | `compute_headroom` | second implementation; AC benchmark monitors all branches | PASS |
| Eq. (8)–(10), Definition 4 per-hour absorption and CSAC | `compute_csac` | second implementation | PASS |
| Theorem 1 closed form = maximum recoverable energy | `compute_csac` (sum of per-hour maxima) | `test_theorem1_closed_form_equals_multiperiod_lp` (HiGHS LP over all hours and constraints, 32 buses, ≤ 1e-7 MWh) | PASS |
| Corollary 1 candidate-only screen is an upper-bound relaxation | `monitored_set="candidate"` | `test_corollary1_candidate_only_is_upper_bound` (5 operating points) | PASS |
| Proposition 2, Eq. (12) recovery-infeasibility certificate, OR | `code/evcs_duty.py`; `code/monitored_set_benchmark_v2.py` (sizing table); `data_export/export_all_data.py` (Fig. 5) | anchors `size.*` | PASS |
| Proposition 3 monotonicity (λ, window, $P^B$) and saturation | engine | `test_proposition3_*` (14 load levels, 3 windows, 8 converter ratings) | PASS |
| Eq. (13) station-driven duty, $P_{\mathrm{cap}} = P_{\mathrm{peak}} - P^B$ | `code/evcs_scenario.py` (single definition) | anchors `evcs.*` | PASS |
| Eq. (14) AC-correction trigger | `code/monitored_set_benchmark_v2.py`, `data_export/export_all_data.py` (`binding_regime`) | anchors `ac.n_charger_limited`, `ac.n_voltage_limited` | PASS |
| Eq. (15) screening accuracy $\delta E$ | `code/monitored_set_benchmark_v2.py` (`d_screen`) | anchors `ac.*` | PASS |
| FBS AC solver with non-finite-iterate check (Sec. IV-A) | `code/fbs_solver.py` | 69-bus canonical base case (0.90919 p.u., 225.0 kW); every solve asserts convergence | PASS |

## 2. Tables

| Item | Input data | Script | Reference output | Validation | Tolerance | Status |
|---|---|---|---|---|---|---|
| Table I (systems and settings) | `code/ieee33_data.py`, `code/ieee69_data.py`, `code/evcs_scenario.py` (mirrors: `data/`, `config/study_settings.json`) | — (declared constants) | `config/study_settings.json` | anchors A001–A023; mirror check S6 | printed precision | PASS |
| Table II (sensitivity, full monitored set) | as above | `code/sensitivity_33bus_ms.py` | `data/published/manuscript_anchors.csv` (Table II rows); replay: `results/reproduced/tables/table2_sensitivity_ms.csv` | 102 anchors + 2 for the V0 row; canonical validator (30 sensitivity checks) | printed precision | PASS (see DISCREPANCY_REGISTER D2 for the V0-row n≠ cell) |

## 3. Figures

| Item | Script | Data table(s) (reference) | Regenerated | Final submitted figure | Status |
|---|---|---|---|---|---|
| Fig. 1 CSAC concept, bus-18 admissible profile, certificate logic | `fig01/fig01.py` | `fig01/fig01_headroom_data.csv`, `fig01_certificate_data.csv` | `figures/regenerated/fig01_final.*` | `figures/reference/manuscript_final/Fig1.svg` | data PASS; layout NOT_REGENERABLE |
| Fig. 2 spatial CSAC and binding map | `fig02/fig02a.py` (a), `fig02/fig02.py` (b) | `fig02/fig02_panel_a_data.csv`, `fig02_panel_b_data.csv` | `fig02_panel_a_only.*`, `fig02_panel_b_only.*` | `Fig2.svg` (panels composed manually) | data PASS; layout NOT_REGENERABLE |
| Fig. 3 sensitivity | `fig03/fig03.py` | `fig03/fig03_data.csv` | `fig03_final.*` | `Fig3.svg` | data PASS |
| Fig. 4 IEEE 69-bus gate stress | `fig04/fig04.py` | `fig04/fig04_panel_a_data.csv`, `fig04_panel_b_data.csv` | `fig04_final.*` | `Fig4.svg` | data PASS |
| Fig. 5 recovery-aware sizing | `fig05/fig05.py` | `fig05/*.csv` (4 tables) | `fig05_final.*` | `Fig5.svg` | data PASS |
| Fig. 6 fidelity boundary | `fig06/fig06.py` | `fig06/fig06_data.csv`, `fig06_solve_counts.csv` | `fig06_final.*` | `Fig6.svg` (identical bytes to the archived `Fig6ab.svg`) | data PASS |

Figure images are not compared byte-for-byte: renderer and font availability legitimately change the bytes. The scientific content (every plotted value) is compared through the data tables.

## 4. Numerical claims in the text

| Manuscript statement | Location | Anchor key(s) | Status |
|---|---|---|---|
| CSAC 3.800 → 2.660 MWh, 30.0 % spread, median 3.800 MWh | Abstract, IV-B, V | `t2.w8.E_max/E_min/spread_pct/E_median` | PASS |
| converter binds 85.2 %, voltage 14.8 %, thermal/transformer never | IV-B | `t2.w8.*_bound_*` | PASS |
| candidate-only optimistic at 13/32 buses, max 0.182 MWh at bus 12; bus 16: 3.334 vs 3.216 (0.118) | Abstract, I-B, IV-B, Fig. 2 | `t2.w8.n_diff`, `t2.w8.max_delta_E`, `b33.max_gap_bus`, `t2.w8.E16*`, `b33.gap_bus16` | PASS |
| binding monitor bus 18 (main feeder) / bus 33 (26–33 lateral), always a descendant | IV-B, Fig. 2(b) | `b33.binding_monitors_*`, `b33.binding_monitor_is_descendant` | PASS |
| ceilings 2.850/3.800/4.750 and 1.900/3.800/7.600 MWh; bus 27 leaves the ceiling (3.486, 7.416) while the candidate screen does not | IV-C | Sec. IV-C anchors | PASS |
| V0 = 1.00 p.u.: gate fails, 5.5 % bus-hours violate | IV-C, Table II | `t2.v0100.*` | PASS |
| 69-bus base case 0.90919 p.u. at bus 65, 225.0 kW | IV-A, Table I | `b69.base_*` | PASS |
| 69-bus λ = 1.0: gate PASS 68/68, min V 0.9595 (LD) / 0.9578 (AC), 59/68 at ceiling, min 3.393 MWh on buses 57–65 | IV-D | `b69.lam1.0.*` | PASS |
| 69-bus λ = 1.2 / 1.4: gate FAIL, exclusions 61–65 / 59–65, candidate-screen minima 3.457 / 3.420 MWh | IV-D, Fig. 4 | `b69.lam1.2.*`, `b69.lam1.4.*` | PASS (see D1) |
| station 6 × 150 kW, P_peak 0.855 MW at 18:00, 8.10 MWh/day, P_cap 0.355 MW, E_dis 2.821 MWh, peak discharge 0.500 MW, 2.158 MWh at 0.40 MW cap | IV-E | `evcs.*` | PASS |
| E_dis recoverable at buses 27, 16; infeasible at 18 (OR +6.1 %) | Abstract, IV-E, V | `size.evcs.*` | PASS |
| 3.2 MWh duty: pass/pass at 27, pass/fail at 16 (3.216 vs 3.004, by 0.5 %), fail/fail at 18 | IV-E, Fig. 5 | `size.3.2.*`, `ac.E_ac_bus16` | PASS |
| 5.0 MWh duty: OR 31.6–88.0 % | I-B, IV-E, V | `size.5.0.*` | PASS |
| 1,002 AC solves vs 0; 17 charger-limited ≤ 0.26 %; 15 voltage-limited 1.25–7.78 %, mean 1.44 %, max at bus 17; candidate-only mean 2.50 %, max 9.90 % at bus 16; bus 16 = 3.30 + 6.60 pp; bus 18 7.65 % pure linearization | Abstract, I-B, IV-F, Fig. 6 | `ac.*` | PASS |
| AC-corrected trajectories satisfy V_min; max branch loading < 38 % | IV-F | `ac.traj_min_voltage_pu`, `ac.max_branch_loading_pct` (37.42 %); `tests/test_ac_benchmark_certificates.py` | PASS |
| "evaluates both feeders in under 10 ms"; "well under a second" | II-C, IV-F | timing only (hardware-dependent) | reported, not validated |
| "on the order of 10^4 AC solves" for the ten-scenario study | IV-F | arithmetic estimate in the text | not executed |

## 5. Manuscript items without computational support in this package

| Item | Reason |
|---|---|
| Literature review, references [1]–[35] | non-computational |
| Consistency of the station profile with NHTS-derived arrival data [32]–[35] | literature statement; the utilisation vector itself is declared in `code/evcs_scenario.py` and mirrored in `data/profiles/evcs_station_utilisation.csv` |
| Extensions in Sec. V (P–Q converters, degradation, unbalance, PV, multi-BESS) | stated as future work; not implemented |
