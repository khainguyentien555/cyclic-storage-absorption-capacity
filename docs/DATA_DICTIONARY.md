# Data dictionary

Conventions used throughout:

* **Bus numbering** is 1-based; bus 1 is the substation (slack/root) bus and is never a candidate. Candidates are buses 2–33 (IEEE 33-bus) and 2–69 (IEEE 69-bus).
* **Hours** are clock hours 0–23; `hour = 22` denotes the interval 22:00–23:00. The recovery window Ω_rec is 22, 23, 0, 1, 2, 3, 4, 5 (22:00–06:00, eight 1-h intervals); `hour_index` is the 0-based position inside Ω_rec.
* **Sign convention.** Loads and BESS charging are positive consumption; BESS charging is at unity power factor (ΔQ = 0). Discharge energy $E_{\mathrm{dis}}$ is referred to the stored-energy basis (divided by η_D).
* **Per unit**: S_base = 10 MVA, V_base = 12.66 kV (both feeders). Voltages in p.u. are magnitudes; the engine works with squared magnitudes internally.
* **Missing values**: empty cell = not applicable (e.g. `rep_label` for non-representative buses, `violating_buses` when the gate passes). No numerical sentinel values are used.
* Energies in MWh, powers in MW (unless the column name says kW/kvar), percentages in %.

## 1. Input data (`data/`, `config/`)

### `data/network/ieee33_branches.csv`, `ieee69_branches.csv`

| Column | Type | Unit | Description | Valid range |
|---|---|---|---|---|
| `branch_id` | int | — | 1-based row index (the engine uses the 0-based row) | 1 … n−1 |
| `from_bus`, `to_bus` | int | — | branch end buses (radial tree rooted at bus 1) | 1 … n |
| `r_ohm`, `x_ohm` | float | Ω | series resistance / reactance $r_\ell, x_\ell$ (source data) | > 0 / ≥ 0 |
| `r_pu`, `x_pu` | float | p.u. | values used by the engine (Ω / 16.0276) | > 0 |
| `s_max_mva` | float | MVA | adopted branch apparent-power planning limit $S_\ell^{\max}$ (uniform 10 MVA; not a conductor rating) | > 0 |

### `data/network/ieee33_bus_loads.csv`, `ieee69_bus_loads.csv`

| Column | Type | Unit | Description |
|---|---|---|---|
| `bus` | int | — | bus number |
| `p_peak_kw`, `q_peak_kvar` | float | kW, kvar | peak background active / reactive demand $p^0_m, q^0_m$ (≥ 0, assumption A7); hourly value = peak × α(t) × λ |

### `data/profiles/background_load_profile_24h.csv`

| Column | Type | Unit | Description |
|---|---|---|---|
| `hour`, `clock_time` | int, str | — | hour 0–23 |
| `load_multiplier_alpha` | float | — | normalized background-load multiplier α(t), 0.49–1.00 (peak 1.00 at 18:00) |
| `in_recovery_window_8h` | 0/1 | — | 1 if the hour belongs to Ω_rec (22:00–06:00) |

### `data/profiles/evcs_station_utilisation.csv`

| Column | Type | Unit | Description |
|---|---|---|---|
| `hour`, `clock_time` | int, str | — | duty-period hour, 06:00–21:00 |
| `utilisation_fraction` | float | — | u(t), fraction of the 0.90-MW installed station power |
| `station_power_mw` | float | MW | $P_{\mathrm{EVCS}}(t) = 0.90 \times u(t)$ |

### `config/study_settings.json`
Feeder-level constants (buses, branches, bases, V0, V_min, transformer rating, uniform branch rating, slack bus, Ω_rec, η_c, P^B) and the station definition (6 × 150 kW, duty hours, η_D, reference cap, cap rule).

### `config/experiments.json`
Machine-readable experiment manifest: script, parameters, outputs, reference and manuscript items of experiments E1–E6.

### `data/published/manuscript_anchors.csv`

| Column | Description |
|---|---|
| `anchor_id` | A001 … A214 |
| `paper_item`, `manuscript_location` | table/figure/section and exact location(s) of the printed number |
| `quantity` | plain-language description |
| `quantity_key` | key computed by `python/csac_quantities.py` |
| `expected` | value as printed in the final manuscript (string, printed digits preserved) |
| `unit` | unit of the printed value |
| `printed_decimals` | number of printed decimals (for `num` comparisons) |
| `comparison` | `num` (must round to the printed value), `exact` (integers, verdicts, bus sets), `lt` / `ge` (stated bounds) |
| `notes` | cross-references to the discrepancy register where relevant |

## 2. Frozen reference outputs (`results/reference/`)

### `figure_data/fig01/fig01_headroom_data.csv` (Fig. 1b; IEEE 33-bus, bus 18, full monitored set)

| Column | Unit | Description |
|---|---|---|
| `hour` | — | recovery hour |
| `p_volt_mw` | MW | monitored-set voltage headroom $\bar P^{volt}_{18,t}$ (Eq. 6) |
| `p_th_mw` | MW | thermal headroom on $P(18)$ (Eq. 7) |
| `p_tr_mw` | MW | transformer headroom $\bar P^{tr}_t$ |
| `p_charger_mw` | MW | converter rating $P^B$ |
| `p_abs_mw` | MW | admissible absorption $\bar P^{abs}_{18,t}$ (Eq. 9) |
| `binding_type` | — | `voltage` / `charger` / `other` |

### `figure_data/fig01/fig01_certificate_data.csv`
`quantity`, `value_mwh` (MWh), `role`: bus-18 CSAC, two illustrative duties (2.0 recoverable, 3.2 infeasible) and the converter ceiling.

### `figure_data/fig02/fig02_panel_a_data.csv` (Fig. 2a; one row per candidate)

| Column | Unit | Description |
|---|---|---|
| `bus`, `parent_bus` | — | candidate and its parent |
| `x`, `y` | — | schematic drawing coordinates (x = electrical depth; y = lateral lane) |
| `electrical_depth` | branches | number of branches from the substation |
| `csac_mwh` | MWh | full monitored-set CSAC |
| `csac_candidate_only_mwh` | MWh | candidate-only (relaxed) CSAC |
| `relaxation_gap_mwh` | MWh | difference of the two |
| `relaxation_diff_flag` | 0/1 | 1 if gap > 1e-6 MWh |
| `is_rep_bus`, `rep_label` | — | representative buses 27 (charger-limited), 16 (transition), 18 (voltage-limited) |
| `n_voltage_binding_hours` | h | recovery hours in which voltage binds |
| `is_max_relaxation_gap` | 0/1 | 1 for the bus with the largest gap (bus 12) |

### `figure_data/fig02/fig02_panel_b_data.csv` (Fig. 2b; 32 × 8 rows)
`candidate_bus`, `hour`, `hour_index`, `binding_type` (`charger`/`voltage`/`other`), `binding_monitor_bus` (bus whose voltage limits the absorption; 0 when the hour is not voltage-bound).

### `figure_data/fig03/fig03_data.csv` (Fig. 3; 9 scenarios × 32 buses)
`scenario_family` (`recovery_window`, `load_scaling`, `charger_rating`), `scenario` (`6 h`/`8 h`/`10 h`, `70%`/`100%`/`115%`, `0.25 MW`/`0.50 MW`/`1.00 MW`), `candidate_bus`, `csac_mwh` (full monitored set).

### `figure_data/fig04/fig04_panel_a_data.csv` (Fig. 4a; IEEE 69-bus, 3 λ × 68 buses)

| Column | Unit | Description |
|---|---|---|
| `lam` | — | uniform background-load scaling λ ∈ {1.0, 1.2, 1.4} |
| `bus`, `electrical_depth` | —, branches | bus and depth |
| `min_background_voltage_ld` | p.u. | minimum background voltage over Ω_rec, LinDistFlow |
| `min_background_voltage_ac` | p.u. | same, AC (FBS) |
| `on_main_path_to_65` | 0/1 | bus lies on the root path of bus 65 |
| `in_heavy_lateral` | 0/1 | bus in 57–65 |
| `bus_gate_violation` | 0/1 | background voltage below V_min in some recovery hour |

### `figure_data/fig04/fig04_panel_b_data.csv` (Fig. 4b; one row per λ)
`lam`, `full_ms_gate` (PASS/FAIL), `domain` (`sizing`/`remediation`), `n_candidate_gate_pass`, `n_candidates`, `violating_buses` (range string), `min_background_voltage_ld`, `min_background_voltage_ac` (p.u.).

### `figure_data/fig05/` (Fig. 5)

| File | Columns |
|---|---|
| `fig05_panel_a_data.csv` | `bus`, `bus_type`, `e_csac_mwh` (monitored-set screen), `e_ac_mwh` (AC-corrected) |
| `fig05_duties.csv` | `duty_name`, `duty_value_mwh`, `duty_class` (`controlled` / `EVCS-driven`) |
| `fig05_panel_b_data.csv` | `bus`, `bus_type`, `duty_name`, `duty_value_mwh`, `or_percent` (Eq. 12, 1 decimal), `screen_verdict`, `ac_verdict` (`pass`/`fail`), `outcome` (`pass`, `fail`, `screen-pass / AC-fail`) |
| `fig05_station_duty.csv` | `quantity`, `value`: station power, P_peak, P^B, P_cap (MW), peak BESS discharge (MW), η_D, daily station energy and E_dis (MWh) |

### `figure_data/fig06/` (Fig. 6)

| File | Columns |
|---|---|
| `fig06_data.csv` | `bus`, `e_screen_monitored_mwh`, `e_screen_candidate_mwh`, `e_ac_mwh` (MWh), `delta_e_percent`, `delta_e_candidate_percent` (Eq. 15, %), `binding_regime` (`charger-limited`/`voltage-limited`) |
| `fig06_solve_counts.csv` | `method`, `nonlinear_ac_solves` |

### `benchmark/bench_arrays.npz` (NumPy archive, no pickle)

| Array | Shape | Unit | Description |
|---|---|---|---|
| `buses` | (32,) | — | candidate buses 2…33 (row order of all other arrays) |
| `E_path` | (32,) | MWh | candidate-only CSAC |
| `E_ms` | (32,) | MWh | full monitored-set CSAC |
| `E_ac` | (32,) | MWh | AC-corrected recovery energy |
| `P_ac` | (32, 8) | MW | AC-feasible charging power per recovery hour (bisection, 0.5 kW) |
| `P_abs_ms` | (32, 8) | MW | screen absorption power, monitored set |
| `t_path`, `t_ms`, `t_ac` | () | s | wall-clock timings of the archived run (hardware-dependent) |
| `fbs_calls` | () | — | number of FBS solves (1,002) |

### `canonical_build/`
`clean_build_log_2026-09-12.txt` — console log of the canonical clean build of 12 Sep 2026; `validation_report_2026-09-12.json` — the canonical validator report of that build (122/122). Both are preserved verbatim as execution records.

## 3. Relationship to manuscript notation

| Manuscript | Code / column |
|---|---|
| $E_i^{\mathrm{CSAC}}$ | `E_CSAC_mwh`, `csac_mwh`, `e_csac_mwh`, `E_ms`, `e_screen_monitored_mwh` |
| $E_i^{\mathrm{CSAC}}(\{i\})$ (candidate-only) | `csac_candidate_only_mwh`, `E_path`, `e_screen_candidate_mwh` |
| $E_i^{\mathrm{AC}}$ | `E_ac`, `e_ac_mwh` |
| $\bar P^{volt}_{i,t}, \bar P^{th}_{i,t}, \bar P^{tr}_t, P^B, \bar P^{abs}_{i,t}$ | `P_volt_mw`, `P_th_mw`, `P_tr_mw`, `P_B_mw`, `P_abs_mw` (engine) / `p_*_mw` (tables) |
| $R_{\mathrm{com}}(m,i)$ | computed in `compute_voltage_headroom_ms` |
| λ | `lam`; multiplies `ALPHA` |
| $\Omega_{\mathrm{rec}}$ | `OMEGA_REC` |
| $\eta_c, \eta_D$ | `ETA_C`, `ETA_D` |
| OR_i | `or_percent` |
| δE | `delta_e_percent`, `delta_e_candidate_percent` |
| $V_0, V_{\min}$ | `V0_PU`, `V_MIN_PU` |
| $S_\ell^{\max}, S_{tr}^{\max}$ | branch column 5 (p.u.), `S_TR_MAX_PU` |
