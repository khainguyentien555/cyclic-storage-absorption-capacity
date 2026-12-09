"""
Compute every manuscript-level quantity directly from the canonical engine.

This module is deliberately independent of the canonical figure-export layer
(``workflow/data_export``) and of the canonical anchor validator
(``workflow/validate_package.py``): it calls the canonical numerical engine
(``csac_engine.run_csac``, ``csac_engine.background_feasibility_check``,
``fbs_solver.fbs_power_flow``) directly, derives every statistic itself, and
re-runs its own instrumented AC bisection. The expected values it is compared
against are transcribed from the final manuscript, not from any code output
(see ``data/published/manuscript_anchors.csv``).
"""
from __future__ import annotations

import numpy as np

WINDOWS = {
    "6h": [22, 23, 0, 1, 2, 3],
    "8h": [22, 23, 0, 1, 2, 3, 4, 5],
    "10h": [22, 23, 0, 1, 2, 3, 4, 5, 6, 7],
}
REP_BUSES = (27, 16, 18)
TABLE2_SCENARIOS = {
    # key: (window, load multiplier lambda, P_B [MW], V0 [p.u.])
    "w6": ("6h", 1.00, 0.50, 1.02),
    "w8": ("8h", 1.00, 0.50, 1.02),
    "w10": ("10h", 1.00, 0.50, 1.02),
    "l70": ("8h", 0.70, 0.50, 1.02),
    "l100": ("8h", 1.00, 0.50, 1.02),
    "l115": ("8h", 1.15, 0.50, 1.02),
    "pb025": ("8h", 1.00, 0.25, 1.02),
    "pb050": ("8h", 1.00, 0.50, 1.02),
    "pb100": ("8h", 1.00, 1.00, 1.02),
    "v0100": ("8h", 1.00, 0.50, 1.00),
}
N_DIFF_THRESHOLD_MWH = 1e-6   # identical to the canonical sensitivity script


def _ranges(buses) -> str:
    """Format a sorted bus list as compact ranges, e.g. [57..65] -> '57-65'."""
    b = sorted(int(x) for x in buses)
    if not b:
        return ""
    out, start, prev = [], b[0], b[0]
    for x in b[1:]:
        if x == prev + 1:
            prev = x
            continue
        out.append(f"{start}-{prev}" if prev != start else f"{start}")
        start = prev = x
    out.append(f"{start}-{prev}" if prev != start else f"{start}")
    return ";".join(out)


def compute_all() -> dict[str, object]:
    """Return {quantity_key: value}. Requires the canonical code on sys.path."""
    import ieee33_data as d33
    import ieee69_data as d69
    import evcs_scenario as ev
    from csac_engine import run_csac, background_feasibility_check
    from fbs_solver import fbs_power_flow

    Q: dict[str, object] = {}

    # ── Table I: systems and study settings ─────────────────────────────
    for tag, d in (("b33", d33), ("b69", d69)):
        Q[f"{tag}.n_buses"] = int(d.BUS_LOAD_KW.shape[0])
        Q[f"{tag}.n_branches"] = int(d.BRANCH_DATA.shape[0])
        Q[f"{tag}.s_base_mva"] = float(d.S_BASE_MVA)
        Q[f"{tag}.v_base_kv"] = float(d.V_BASE_KV)
        Q[f"{tag}.v0_pu"] = float(d.V0_PU)
        Q[f"{tag}.v_min_pu"] = float(d.V_MIN_PU)
        Q[f"{tag}.transformer_mva"] = float(d.S_TR_MAX_PU * d.S_BASE_MVA)
        Q[f"{tag}.window_hours"] = len(d.OMEGA_REC)
        Q[f"{tag}.window_start"] = int(d.OMEGA_REC[0])
        Q[f"{tag}.p_b_mw"] = float(d.P_B_MAX_MW)
        Q[f"{tag}.eta_c"] = float(d.ETA_C)
    Q["evcs.eta_d"] = float(ev.ETA_D)

    # ── IEEE 33-bus scenarios (Table II and Section IV-B) ───────────────
    def run33(window, lam, pb, v0, ms):
        return run_csac(d33.BRANCH_DATA, d33.BUS_LOAD_KW, d33.ALPHA * lam, WINDOWS[window],
                        d33.S_BASE_MVA, v0, d33.V_MIN_PU, d33.S_TR_MAX_PU, pb, d33.ETA_C,
                        d33.SLACK_BUS, monitored_set=ms)

    for key, (window, lam, pb, v0) in TABLE2_SCENARIOS.items():
        rf = run33(window, lam, pb, v0, "full")
        rc = run33(window, lam, pb, v0, "candidate")
        gate, rep = background_feasibility_check(rf, d33.BRANCH_DATA, WINDOWS[window],
                                                 d33.V_MIN_PU, d33.S_BASE_MVA)
        E, Ec = rf["E_CSAC_mwh"], rc["E_CSAC_mwh"]
        ci = rf["cand_idx"]
        b = rf["binding"]
        p = f"t2.{key}"
        Q[f"{p}.gate"] = "PASS" if gate else "FAIL"
        Q[f"{p}.bg_voltage_violation_pct"] = float(rep["bg_viol_v_pct"])
        Q[f"{p}.n_diff"] = int(np.sum((Ec - E) > N_DIFF_THRESHOLD_MWH))
        if gate:
            med = float(np.median(E))
            Q[f"{p}.E_max"] = float(E.max())
            Q[f"{p}.E_min"] = float(E.min())
            Q[f"{p}.E_median"] = med
            Q[f"{p}.spread_pct"] = float((E.max() - E.min()) / med * 100.0)
            Q[f"{p}.voltage_bound_pct"] = float(np.mean(b == 1) * 100.0)
            Q[f"{p}.charger_bound_pct"] = float(np.mean(b == 3) * 100.0)
            Q[f"{p}.thermal_bound_count"] = int(np.sum(b == 0))
            Q[f"{p}.transformer_bound_count"] = int(np.sum(b == 2))
            Q[f"{p}.max_delta_E"] = float(np.max(Ec - E))
            Q[f"{p}.n_diff_1mWh"] = int(np.sum((Ec - E) > 1e-3))
            for bus in REP_BUSES:
                Q[f"{p}.E{bus}"] = float(E[ci[bus]])
                Q[f"{p}.E{bus}_candidate"] = float(Ec[ci[bus]])

    # Baseline details (Section IV-B, Fig. 1, Fig. 2)
    rf = run33("8h", 1.0, 0.50, 1.02, "full")
    rc = run33("8h", 1.0, 0.50, 1.02, "candidate")
    E, Ec, ci = rf["E_CSAC_mwh"], rc["E_CSAC_mwh"], rf["cand_idx"]
    buses = rf["candidate_buses"]
    Q["b33.n_candidates"] = len(buses)
    Q["b33.gate_pass_candidates"] = int(sum(
        all(rf["v_sq"][rf["bus_index"][bb], t] >= d33.V_MIN_PU ** 2 for t in d33.OMEGA_REC) for bb in buses))
    Q["b33.E_min_bus"] = int(buses[int(np.argmin(E))])
    gap = Ec - E
    Q["b33.max_gap_bus"] = int(buses[int(np.argmax(gap))])
    Q["b33.gap_bus16"] = float(gap[ci[16]])
    Q["b33.ceiling"] = float(d33.ETA_C * d33.P_B_MAX_MW * len(d33.OMEGA_REC))
    bm = rf["binding_monitor"]
    Q["b33.binding_monitors"] = ";".join(str(m) for m in sorted(set(int(x) for x in bm[rf["binding"] == 1])))
    lateral = [bb for bb in buses if 26 <= bb <= 33]
    main = [bb for bb in buses if bb not in lateral]
    def mons(group):
        s = set()
        for bb in group:
            row = ci[bb]
            s |= {int(bm[row, j]) for j in range(bm.shape[1]) if rf["binding"][row, j] == 1}
        return ";".join(map(str, sorted(s)))
    Q["b33.binding_monitors_lateral_26_33"] = mons(lateral)
    Q["b33.binding_monitors_main_feeder"] = mons(main)
    # Every voltage-bound binding monitor is the candidate or a descendant of it
    path = rf["path"]
    desc_ok = True
    for bb in buses:
        row = ci[bb]
        for j in range(bm.shape[1]):
            if rf["binding"][row, j] == 1:
                m = int(bm[row, j])
                if not set(path[bb]).issubset(set(path[m])):
                    desc_ok = False
    Q["b33.binding_monitor_is_descendant"] = desc_ok

    # ── IEEE 69-bus (Section IV-D, Fig. 4) ──────────────────────────────
    bus69 = [int(r[0]) for r in d69.BUS_LOAD_KW]
    def fbs69(scale, v0):
        bp = {bus69[i]: d69.BUS_LOAD_KW[i, 1] / 1000.0 * scale for i in range(len(bus69))}
        bq = {bus69[i]: d69.BUS_LOAD_KW[i, 2] / 1000.0 * scale for i in range(len(bus69))}
        r = fbs_power_flow(d69.BRANCH_DATA, bp, bq, slack_bus=d69.SLACK_BUS, v_slack=v0,
                           s_base_mva=d69.S_BASE_MVA)
        if not r["converged"]:
            raise RuntimeError(f"69-bus FBS did not converge (scale={scale}, v0={v0})")
        return r
    base = fbs69(1.0, 1.00)
    Q["b69.base_min_v"] = float(min(base["V_mag"].values()))
    Q["b69.base_min_v_bus"] = int(min(base["V_mag"], key=lambda k: base["V_mag"][k]))
    Q["b69.base_losses_kw"] = float((base["P_branch"][0] - d69.BUS_LOAD_KW[:, 1].sum() / 1000.0) * 1000.0)
    ceil69 = d69.ETA_C * d69.P_B_MAX_MW * len(d69.OMEGA_REC)
    for lam in (1.0, 1.2, 1.4):
        p = f"b69.lam{lam:.1f}"
        rf = run_csac(d69.BRANCH_DATA, d69.BUS_LOAD_KW, d69.ALPHA * lam, d69.OMEGA_REC, d69.S_BASE_MVA,
                      d69.V0_PU, d69.V_MIN_PU, d69.S_TR_MAX_PU, d69.P_B_MAX_MW, d69.ETA_C,
                      d69.SLACK_BUS, monitored_set="full")
        rc = run_csac(d69.BRANCH_DATA, d69.BUS_LOAD_KW, d69.ALPHA * lam, d69.OMEGA_REC, d69.S_BASE_MVA,
                      d69.V0_PU, d69.V_MIN_PU, d69.S_TR_MAX_PU, d69.P_B_MAX_MW, d69.ETA_C,
                      d69.SLACK_BUS, monitored_set="candidate")
        vsq, bi, cb = rf["v_sq"], rf["bus_index"], rf["candidate_buses"]
        ok = [bb for bb in cb if all(vsq[bi[bb], t] >= d69.V_MIN_PU ** 2 for t in d69.OMEGA_REC)]
        gate, _ = background_feasibility_check(rf, d69.BRANCH_DATA, d69.OMEGA_REC, d69.V_MIN_PU, d69.S_BASE_MVA)
        Q[f"{p}.n_candidates"] = len(cb)
        Q[f"{p}.candidate_gate_pass"] = len(ok)
        Q[f"{p}.violating_buses"] = _ranges(sorted(set(cb) - set(ok)))
        Q[f"{p}.full_gate"] = "PASS" if gate else "FAIL"
        Q[f"{p}.min_bg_v_ld"] = float(np.sqrt(np.min(vsq[[bi[bb] for bb in cb]][:, d69.OMEGA_REC])))
        Q[f"{p}.min_bg_v_ac"] = float(min(min(fbs69(d69.ALPHA[t] * lam, d69.V0_PU)["V_mag"].values())
                                          for t in d69.OMEGA_REC))
        if gate:
            E = rf["E_CSAC_mwh"]
            Q[f"{p}.n_at_ceiling"] = int(np.sum(np.isclose(E, ceil69, atol=1e-3)))
            Q[f"{p}.E_min"] = float(E.min())
            Q[f"{p}.voltage_limited_buses"] = _ranges([cb[k] for k in range(len(cb)) if E[k] < ceil69 - 1e-3])
        else:
            Ec = rc["E_CSAC_mwh"]
            Q[f"{p}.candidate_screen_min_on_pass_set"] = float(min(Ec[rc["cand_idx"][bb]] for bb in ok))

    # ── EVCS station-driven duty (Section IV-E, Eq. 13) ─────────────────
    D = ev.station_duty()
    Q["evcs.p_station_mw"] = float(D["p_station_mw"])
    Q["evcs.p_peak_mw"] = float(D["p_peak_mw"])
    Q["evcs.peak_hour"] = int(D["peak_hour"])
    Q["evcs.daily_energy_mwh"] = float(D["daily_station_energy_mwh"])
    Q["evcs.p_cap_mw"] = float(D["p_cap_mw"])
    Q["evcs.e_dis_mwh"] = float(D["e_dis_mwh"])
    Q["evcs.peak_bess_discharge_mw"] = float(D["peak_bess_discharge_mw"])
    Q["evcs.duty_disjoint_from_window"] = not (set(D["duty_hours"]) & set(d33.OMEGA_REC))
    Q["evcs.e_dis_reference_cap_mwh"] = float(ev.station_duty(p_cap_mw=ev.REFERENCE_CAP_MW)["e_dis_mwh"])

    # ── Full-feeder AC bisection benchmark (Section IV-F), re-implemented ─
    rf = run33("8h", 1.0, 0.50, 1.02, "full")
    rc = run33("8h", 1.0, 0.50, 1.02, "candidate")
    E_ms, E_c, ci, buses = rf["E_CSAC_mwh"], rc["E_CSAC_mwh"], rf["cand_idx"], rf["candidate_buses"]
    bus33 = [int(r[0]) for r in d33.BUS_LOAD_KW]
    calls = {"n": 0}

    def ac_state(bus, t, p_inj):
        bp = {bus33[i]: d33.BUS_LOAD_KW[i, 1] / 1000.0 * d33.ALPHA[t] for i in range(len(bus33))}
        bq = {bus33[i]: d33.BUS_LOAD_KW[i, 2] / 1000.0 * d33.ALPHA[t] for i in range(len(bus33))}
        bp[bus] += p_inj
        r = fbs_power_flow(d33.BRANCH_DATA, bp, bq, slack_bus=d33.SLACK_BUS, v_slack=d33.V0_PU,
                           s_base_mva=d33.S_BASE_MVA)
        if not r["converged"]:
            raise RuntimeError(f"FBS nonconvergence at bus {bus}, hour {t}, p={p_inj}")
        vmin = min(r["V_mag"].values())
        load = max(100.0 * r["S_branch"][k] / (d33.BRANCH_DATA[k, 4] * d33.S_BASE_MVA) for k in r["S_branch"])
        tr = 100.0 * r["S_branch"].get(0, 0.0) / (d33.S_TR_MAX_PU * d33.S_BASE_MVA)
        return vmin, load, tr

    def ac_ok(bus, t, p_inj):
        calls["n"] += 1
        vmin, load, tr = ac_state(bus, t, p_inj)
        return vmin >= d33.V_MIN_PU and load <= 100.0 and tr <= 100.0

    def bisect(bus, t, tol=0.0005):
        if not ac_ok(bus, t, 0.0):
            return 0.0
        if ac_ok(bus, t, d33.P_B_MAX_MW):
            return d33.P_B_MAX_MW
        lo, hi = 0.0, d33.P_B_MAX_MW
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            if ac_ok(bus, t, mid):
                lo = mid
            else:
                hi = mid
            if hi - lo < tol:
                break
        return lo

    P_ac = np.array([[bisect(bb, t) for t in d33.OMEGA_REC] for bb in buses])
    n_bench = calls["n"]
    # Post-hoc audit of the AC-corrected trajectories (not counted as benchmark solves)
    traj = [ac_state(bb, t, P_ac[k, j]) for k, bb in enumerate(buses) for j, t in enumerate(d33.OMEGA_REC)]
    Q["ac.traj_min_voltage_pu"] = float(min(v for v, _, _ in traj))
    Q["ac.max_branch_loading_pct"] = float(max(l for _, l, _ in traj))
    Q["ac.max_transformer_loading_pct"] = float(max(tr for _, _, tr in traj))
    E_ac = d33.ETA_C * P_ac.sum(axis=1)
    Q["ac.n_solves"] = int(n_bench)
    Q["ac.screen_solves"] = 0
    dE = (E_ms - E_ac) / E_ms * 100.0
    dEc = (E_c - E_ac) / E_c * 100.0
    ceil = Q["b33.ceiling"]
    chg = np.isclose(E_ms, ceil, atol=1e-3)
    Q["ac.n_charger_limited"] = int(chg.sum())
    Q["ac.n_voltage_limited"] = int((~chg).sum())
    Q["ac.charger_max_abs_dE_pct"] = float(np.max(np.abs(dE[chg])))
    Q["ac.voltage_min_dE_pct"] = float(np.min(dE[~chg]))
    Q["ac.voltage_max_dE_pct"] = float(np.max(dE[~chg]))
    Q["ac.ms_mean_dE_pct"] = float(np.mean(dE))
    Q["ac.ms_max_dE_bus"] = int(buses[int(np.argmax(dE))])
    Q["ac.cand_mean_dE_pct"] = float(np.mean(dEc))
    Q["ac.cand_max_dE_pct"] = float(np.max(dEc))
    Q["ac.cand_max_dE_bus"] = int(buses[int(np.argmax(dEc))])
    Q["ac.bus16_relaxation_share_pct"] = float(dEc[ci[16]] - dE[ci[16]])
    Q["ac.bus16_linearization_share_pct"] = float(dE[ci[16]])
    Q["ac.bus18_dE_pct"] = float(dE[ci[18]])
    Q["ac.bus18_relaxation_share_pct"] = float(dEc[ci[18]] - dE[ci[18]])
    for bus in REP_BUSES:
        Q[f"ac.E_ac_bus{bus}"] = float(E_ac[ci[bus]])

    # ── Recovery-aware sizing (Section IV-E, Fig. 5) ────────────────────
    duties = {"2.0": 2.0, "evcs": Q["evcs.e_dis_mwh"], "3.2": 3.2, "5.0": 5.0}
    for dname, edis in duties.items():
        for bus in REP_BUSES:
            e_ms, e_ac = float(E_ms[ci[bus]]), float(E_ac[ci[bus]])
            Q[f"size.{dname}.bus{bus}.or_pct"] = (edis - e_ms) / e_ms * 100.0
            Q[f"size.{dname}.bus{bus}.screen"] = "pass" if edis <= e_ms else "fail"
            Q[f"size.{dname}.bus{bus}.ac"] = "pass" if edis <= e_ac else "fail"
    return Q
