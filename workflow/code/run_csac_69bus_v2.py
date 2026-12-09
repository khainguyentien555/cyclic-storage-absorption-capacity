"""
IEEE 69-bus (CORRECTED branched topology) — validation + lambda-stress sweep
=============================================================================
Replaces run_csac_69bus.py. Roles:
  (1) Dataset validation against canonical base case
      (V0=1.00, full load -> min V ~ 0.9092 pu at bus 65, losses ~ 225 kW).
  (2) Cross-feeder CSAC consistency at nominal load (lambda = 1.0).
  (3) Background-feasibility-gate stress under load growth
      (lambda in {1.0, 1.2, 1.4}), reporting BOTH the candidate-only gate
      and the full monitored-set (feeder-level) gate.
IMPORTANT (Proposition 3): when the full monitored-set gate FAILS, the
monitored-set CSAC is UNDEFINED for every candidate bus and must not be
reported as a truncated number; only the explicitly-labeled relaxed
candidate-screen values may be shown, with the remediation caveat.
"""
import os
import numpy as np
import ieee69_data as d
from fbs_solver import fbs_power_flow
from csac_engine import run_csac, build_topology

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

bus_no = [int(d.BUS_LOAD_KW[i, 0]) for i in range(len(d.BUS_LOAD_KW))]

def run_fbs(scale, v0):
    bp = {bus_no[i]: d.BUS_LOAD_KW[i, 1] / 1000.0 * scale for i in range(len(bus_no))}
    bq = {bus_no[i]: d.BUS_LOAD_KW[i, 2] / 1000.0 * scale for i in range(len(bus_no))}
    r = fbs_power_flow(d.BRANCH_DATA, bp, bq, slack_bus=d.SLACK_BUS,
                       v_slack=v0, s_base_mva=d.S_BASE_MVA)
    assert r["converged"], f"FBS diverged (scale={scale}, v0={v0})"
    return r

# ── (1) Canonical validation ─────────────────────────────────────
r = run_fbs(1.0, 1.00)
vmin = min(r["V_mag"].values())
amin = [b for b, v in r["V_mag"].items() if v == vmin][0]
loss_kw = (r["P_branch"][0] - d.BUS_LOAD_KW[:, 1].sum() / 1000.0) * 1000
print(f"VALIDATION (V0=1.00, full load): min V = {vmin:.5f} pu at bus {amin} | "
      f"losses = {loss_kw:.1f} kW | FBS iters = {r['n_iter']}")
assert abs(vmin - 0.9092) < 5e-4 and amin == 65, "canonical min-voltage check failed"
assert abs(loss_kw - 225.0) < 2.0, "canonical loss check failed"

_, _, path, _, _ = build_topology(d.BRANCH_DATA, d.SLACK_BUS)
v_min_sq = d.V_MIN_PU ** 2

# ── (2)+(3) lambda sweep ─────────────────────────────────────────
for lam in [1.0, 1.2, 1.4]:
    res = run_csac(d.BRANCH_DATA, d.BUS_LOAD_KW, d.ALPHA * lam, d.OMEGA_REC,
                   d.S_BASE_MVA, d.V0_PU, d.V_MIN_PU, d.S_TR_MAX_PU,
                   d.P_B_MAX_MW, d.ETA_C, d.SLACK_BUS)
    v_sq, bi, cb = res["v_sq"], res["bus_index"], res["candidate_buses"]
    vw = np.sqrt(np.maximum(v_sq[:, d.OMEGA_REC], 0))
    ac_min = min(min(run_fbs(d.ALPHA[t] * lam, d.V0_PU)["V_mag"].values())
                 for t in d.OMEGA_REC)
    pass_c = [b for b in cb
              if all(v_sq[bi[b], t] >= v_min_sq for t in d.OMEGA_REC)]
    full_ok = (len(pass_c) == len(cb))
    print(f"\nlambda = {lam}: min bg V (LD/AC) = {vw.min():.4f}/{ac_min:.4f} | "
          f"candidate-only gate: {len(pass_c)}/{len(cb)} | "
          f"full-MS gate: {'PASS' if full_ok else 'FAIL'}")
    if full_ok:
        # monitored-set CSAC valid: compute and report
        ps = {b: set(path[b]) for b in bi}
        rbr = {k: d.BRANCH_DATA[k, 2] for k in range(d.BRANCH_DATA.shape[0])}
        E_ms = {}
        for ib in pass_c:
            ci = res["cand_idx"][ib]
            vals = np.full(len(d.OMEGA_REC), np.inf)
            for m in bi:
                if m == d.SLACK_BUS:
                    continue
                Rc = sum(rbr[k] for k in (ps[m] & ps[ib]))
                if Rc <= 0:
                    continue
                for j, t in enumerate(d.OMEGA_REC):
                    vals[j] = min(vals[j], (v_sq[bi[m], t] - v_min_sq) / (2 * Rc))
            st = np.stack([res["P_th_mw"][ci], vals * d.S_BASE_MVA,
                           res["P_tr_mw"][ci],
                           np.full(len(d.OMEGA_REC), d.P_B_MAX_MW)], axis=-1)
            E_ms[ib] = d.ETA_C * np.maximum(0, st.min(axis=-1)).sum()
        E = np.array([E_ms[b] for b in pass_c])
        nceil = int(np.sum(np.isclose(E, 3.8, atol=1e-3)))
        vl = sorted(b for b in pass_c if E_ms[b] < 3.799)
        print(f"  MS CSAC: min {E.min():.3f} MWh (bus {pass_c[int(E.argmin())]}), "
              f"median {np.median(E):.3f}, {nceil}/{len(pass_c)} at ceiling; "
              f"voltage-limited: {vl}")
    else:
        fail = sorted(set(cb) - set(pass_c))
        pb = np.array([res["E_CSAC_mwh"][res["cand_idx"][b]] for b in pass_c])
        print(f"  gate-FAIL buses: {fail}")
        print(f"  MS CSAC: UNDEFINED for all buses (Prop. 3 — remediation, not sizing)")
        print(f"  relaxed candidate-screen values on pass set "
              f"(diagnostic only): min {pb.min():.3f}, median {np.median(pb):.3f} MWh")
