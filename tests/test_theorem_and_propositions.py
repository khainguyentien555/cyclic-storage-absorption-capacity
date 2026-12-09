"""
Numerical evidence for the analytical statements of Section II.

These tests do not replace the proofs. They check, on the two study feeders,
that the implementation behaves exactly as the stated results require:

* Theorem 1  — the closed-form CSAC equals the optimum of the full multi-period
  linear program (all monitors, all path branches, transformer, converter)
  solved by an independent LP solver (SciPy/HiGHS), without using the
  hour-by-hour decomposition.
* Lemma 1    — the voltage bound is tight: injecting P^volt keeps every monitor
  at or above V_min^2, and P^volt + epsilon violates the binding monitor.
* Corollary 1 — candidate-only CSAC >= full monitored-set CSAC at every bus.
* Proposition 1 — at V0 = 1.00 p.u. the background gate fails (p = 0 already
  violates V_min), so no CSAC value may be reported.
* Proposition 3 — monotonicity in load scaling, recovery window and P^B, with
  saturation at the network-limited value.
"""
from __future__ import annotations

import numpy as np
import pytest

import ieee33_data as d
from csac_engine import background_feasibility_check, build_topology, run_csac

W6, W8, W10 = [22, 23, 0, 1, 2, 3], d.OMEGA_REC, [22, 23, 0, 1, 2, 3, 4, 5, 6, 7]


def run(lam=1.0, window=W8, v0=d.V0_PU, p_b=d.P_B_MAX_MW, ms="full"):
    return run_csac(d.BRANCH_DATA, d.BUS_LOAD_KW, d.ALPHA * lam, window, d.S_BASE_MVA, v0, d.V_MIN_PU,
                    d.S_TR_MAX_PU, p_b, d.ETA_C, d.SLACK_BUS, monitored_set=ms)


def _rcom():
    _, _, path, _, buses = build_topology(d.BRANCH_DATA, d.SLACK_BUS)
    r = d.BRANCH_DATA[:, 2]
    return {(m, i): float(sum(r[k] for k in set(path[m]) & set(path[i]))) for m in buses for i in buses}, path


def test_theorem1_closed_form_equals_multiperiod_lp():
    linprog = pytest.importorskip("scipy.optimize").linprog
    res = run()
    rc, path = _rcom()
    vmin2, sb = d.V_MIN_PU ** 2, d.S_BASE_MVA
    worst = 0.0
    for i in res["candidate_buses"]:
        nT = len(W8)
        A_ub, b_ub = [], []
        for j, t in enumerate(W8):
            row = np.zeros(nT)
            for m in res["all_buses"]:
                if m == d.SLACK_BUS or rc[(m, i)] <= 0:
                    continue
                vm = res["v_sq"][res["bus_index"][m], t]
                rr = row.copy(); rr[j] = 2.0 * rc[(m, i)]
                A_ub.append(rr); b_ub.append(vm - vmin2)                      # v_m(p) >= V_min^2
            for k in path[i]:
                Pk = res["P_branch"][k, t] / sb; Qk = res["Q_branch"][k, t] / sb
                rr = row.copy(); rr[j] = 1.0
                A_ub.append(rr); b_ub.append(np.sqrt(d.BRANCH_DATA[k, 4] ** 2 - Qk ** 2) - Pk)   # thermal
            rr = row.copy(); rr[j] = 1.0
            A_ub.append(rr); b_ub.append(res["P_tr_mw"][0, j] / sb)              # transformer
        lp = linprog(-d.ETA_C * sb * np.ones(nT), A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                     bounds=[(0.0, d.P_B_MAX_MW / sb)] * nT, method="highs")
        assert lp.status == 0, f"LP failed at bus {i}: {lp.message}"
        e_lp = -lp.fun
        e_cf = float(res["E_CSAC_mwh"][res["cand_idx"][i]])
        worst = max(worst, abs(e_lp - e_cf))
    assert worst <= 1e-7, f"max |E_LP - E_closed-form| = {worst:.3e} MWh"


def test_lemma1_voltage_bound_is_tight():
    res = run()
    rc, _ = _rcom()
    vmin2 = d.V_MIN_PU ** 2
    for i in res["candidate_buses"]:
        ci = res["cand_idx"][i]
        for j, t in enumerate(W8):
            pv = res["P_volt_mw"][ci, j] / d.S_BASE_MVA
            vm = {m: res["v_sq"][res["bus_index"][m], t] - 2 * rc[(m, i)] * pv
                  for m in res["all_buses"] if m != d.SLACK_BUS}
            assert min(vm.values()) >= vmin2 - 1e-12
            mb = int(res["binding_monitor"][ci, j])
            assert abs(vm[mb] - vmin2) <= 1e-12                     # equality at the binding monitor
            eps = 1e-6
            assert res["v_sq"][res["bus_index"][mb], t] - 2 * rc[(mb, i)] * (pv + eps) < vmin2


@pytest.mark.parametrize("kw", [dict(), dict(lam=1.15), dict(window=W10), dict(p_b=1.0), dict(lam=0.7)])
def test_corollary1_candidate_only_is_upper_bound(kw):
    full, cand = run(ms="full", **kw)["E_CSAC_mwh"], run(ms="candidate", **kw)["E_CSAC_mwh"]
    assert np.all(cand >= full - 1e-12)


def test_proposition1_gate_failure_at_v0_100():
    res = run(v0=1.00)
    gate, rep = background_feasibility_check(res, d.BRANCH_DATA, W8, d.V_MIN_PU, d.S_BASE_MVA)
    assert not gate
    assert rep["bg_viol_v_pct"] > 0
    # with p = 0 the background voltage already violates V_min at some bus-hour
    vb = res["v_sq"][:, W8]
    assert np.min(vb[1:]) < d.V_MIN_PU ** 2


def test_proposition3_monotone_in_load_within_admissible_domain():
    lams = np.round(np.arange(0.50, 1.151, 0.05), 2)
    prev = None
    for lam in lams:
        res = run(lam=lam)
        gate, _ = background_feasibility_check(res, d.BRANCH_DATA, W8, d.V_MIN_PU, d.S_BASE_MVA)
        assert gate, f"lambda={lam} expected to be admissible"
        e = res["E_CSAC_mwh"]
        if prev is not None:
            assert np.all(e <= prev + 1e-12), f"CSAC increased when lambda rose to {lam}"
        prev = e


def test_proposition3_monotone_in_window_inclusion():
    e6, e8, e10 = run(window=W6)["E_CSAC_mwh"], run(window=W8)["E_CSAC_mwh"], run(window=W10)["E_CSAC_mwh"]
    assert np.all(e6 <= e8 + 1e-12) and np.all(e8 <= e10 + 1e-12)


def test_proposition3_monotone_and_saturating_in_pb():
    pbs = [0.10, 0.25, 0.50, 0.75, 1.00, 2.00, 5.00, 10.0]
    es = [run(p_b=pb)["E_CSAC_mwh"] for pb in pbs]
    for a, b in zip(es, es[1:]):
        assert np.all(b >= a - 1e-12)
    res = run(p_b=10.0)
    net = np.minimum(np.minimum(res["P_th_mw"], res["P_volt_mw"]), res["P_tr_mw"])
    e_net = d.ETA_C * np.maximum(net, 0).sum(axis=1)
    assert np.allclose(es[-1], e_net, atol=1e-12), "CSAC must saturate at the network-limited value"


def test_charger_ceiling_identity():
    res = run()
    ceiling = d.ETA_C * d.P_B_MAX_MW * len(W8)
    assert np.max(res["E_CSAC_mwh"]) <= ceiling + 1e-12
    assert abs(np.max(res["E_CSAC_mwh"]) - ceiling) <= 1e-12
