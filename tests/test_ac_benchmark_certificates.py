"""
Ex-post audit of the frozen AC benchmark (results/reference/benchmark/bench_arrays.npz).

For every one of the 32 x 8 candidate-bus/recovery-hour pairs the stored
AC-feasible charging power P_ac is re-checked with the canonical FBS solver:

* feasibility certificate: at P_ac the full feeder satisfies V >= V_min at every
  bus and every branch/transformer loading <= 100 %;
* maximality certificate: where P_ac < P^B, P_ac + 0.5 kW (the bisection
  tolerance stated in Sec. IV-F) is AC-infeasible;
* the stored E_ac equals eta_c * sum_t P_ac;
* the AC-corrected trajectories keep branch loading below 38 % (Sec. IV-F);
* the screen is never pessimistic relative to AC (E_screen >= E_AC).
"""
from __future__ import annotations

import numpy as np

import ieee33_data as d
from fbs_solver import fbs_power_flow
from conftest import ROOT

BUS_NO = [int(r[0]) for r in d.BUS_LOAD_KW]
TOL_MW = 0.0005


def _state(bus, t, p):
    bp = {BUS_NO[i]: d.BUS_LOAD_KW[i, 1] / 1000.0 * d.ALPHA[t] for i in range(len(BUS_NO))}
    bq = {BUS_NO[i]: d.BUS_LOAD_KW[i, 2] / 1000.0 * d.ALPHA[t] for i in range(len(BUS_NO))}
    bp[bus] += p
    r = fbs_power_flow(d.BRANCH_DATA, bp, bq, slack_bus=d.SLACK_BUS, v_slack=d.V0_PU, s_base_mva=d.S_BASE_MVA)
    assert r["converged"]
    vmin = min(r["V_mag"].values())
    load = max(100.0 * r["S_branch"][k] / (d.BRANCH_DATA[k, 4] * d.S_BASE_MVA) for k in r["S_branch"])
    tr = 100.0 * r["S_branch"].get(0, 0.0) / (d.S_TR_MAX_PU * d.S_BASE_MVA)
    return vmin, load, tr


def test_ac_feasibility_and_maximality_certificates():
    z = np.load(ROOT / "results/reference/benchmark/bench_arrays.npz")
    buses, P_ac, E_ac, E_ms = z["buses"], z["P_ac"], z["E_ac"], z["E_ms"]
    max_load = 0.0
    for k, b in enumerate(buses):
        for j, t in enumerate(d.OMEGA_REC):
            p = float(P_ac[k, j])
            vmin, load, tr = _state(int(b), t, p)
            assert vmin >= d.V_MIN_PU and load <= 100.0 and tr <= 100.0, f"bus {b}, hour {t} infeasible"
            max_load = max(max_load, load)
            if p < d.P_B_MAX_MW - 1e-12:
                v2, l2, t2 = _state(int(b), t, p + TOL_MW)
                assert not (v2 >= d.V_MIN_PU and l2 <= 100.0 and t2 <= 100.0), \
                    f"bus {b}, hour {t}: P_ac + 0.5 kW still feasible (bisection not maximal)"
    assert np.allclose(E_ac, d.ETA_C * P_ac.sum(axis=1), atol=1e-12)
    assert max_load < 38.0, f"maximum branch loading {max_load:.2f}% is not below 38%"
    assert np.all(E_ms >= E_ac - 1e-12), "screen pessimistic relative to AC somewhere"
    assert int(z["fbs_calls"]) == 1002
