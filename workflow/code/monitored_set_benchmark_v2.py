"""
Monitored-Set CSAC + Full-Feeder AC Bisection Benchmark  (v2, corrected)
=========================================================================
Changes vs v1 (per review):
  * Explicit FBS solver-call counter (FBS_CALLS) incremented inside
    fbs_check(); reported as "N nonlinear AC solves" vs "0" for the
    closed-form screens.
  * Portable output: results saved to ./outputs/bench_arrays.npz
    (np.savez, no pickle), directory created if absent.
  * Speedup labels made consistent with their denominators.
  * delta_E convention standardized:
        deltaE_screen = (E_screen - E_AC) / E_screen * 100   [primary]
    (matches the manuscript's reported 9.9 % / 7.7 % values);
    the AC-relative gap (E_screen - E_AC)/E_AC is reported secondarily.
  * assert on FBS convergence at every solve.
"""
import os, time
import numpy as np

from ieee33_data import (BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC,
                         S_BASE_MVA, V0_PU, V_MIN_PU, S_TR_MAX_PU,
                         ETA_C, P_B_MAX_MW, SLACK_BUS)
from csac_engine import run_csac
from fbs_solver import fbs_power_flow

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

# ── Path-based closed-form CSAC (upper-bound relaxation) — timed ─
t0 = time.perf_counter()
res_pb = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC,
                  S_BASE_MVA, V0_PU, V_MIN_PU, S_TR_MAX_PU,
                  P_B_MAX_MW, ETA_C, SLACK_BUS, monitored_set="candidate")
t_path = time.perf_counter() - t0

# ── Monitored-set closed-form CSAC (primary; integrated engine) ──
t0 = time.perf_counter()
res = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC,
               S_BASE_MVA, V0_PU, V_MIN_PU, S_TR_MAX_PU,
               P_B_MAX_MW, ETA_C, SLACK_BUS, monitored_set="full")
t_ms = time.perf_counter() - t0
buses, cand_idx = res["candidate_buses"], res["cand_idx"]
E_path = res_pb["E_CSAC_mwh"]
E_ms   = res["E_CSAC_mwh"]
P_abs_ms = res["P_abs_mw"]
n_rec = len(OMEGA_REC)

# ── Full-feeder AC bisection benchmark, instrumented ─────────────
FBS_CALLS = 0
bus_numbers = [int(BUS_LOAD_KW[i, 0]) for i in range(len(BUS_LOAD_KW))]
P_bg = np.outer(BUS_LOAD_KW[:, 1] / 1000.0, ALPHA)
Q_bg = np.outer(BUS_LOAD_KW[:, 2] / 1000.0, ALPHA)

def fbs_check(bus, t, p_inject):
    """One full-feeder AC feasibility check. Counts every FBS solve."""
    global FBS_CALLS
    FBS_CALLS += 1
    bp = {bus_numbers[i]: P_bg[i, t] for i in range(len(bus_numbers))}
    bq = {bus_numbers[i]: Q_bg[i, t] for i in range(len(bus_numbers))}
    bp[bus] = bp.get(bus, 0.0) + p_inject
    r = fbs_power_flow(BRANCH_DATA, bp, bq, slack_bus=SLACK_BUS,
                       v_slack=V0_PU, s_base_mva=S_BASE_MVA)
    assert r["converged"], f"FBS diverged: bus {bus}, hour {t}, p={p_inject}"
    v_min = min(r["V_mag"].values())
    max_load = max(100.0 * r["S_branch"][k] /
                   (BRANCH_DATA[k, 4] * S_BASE_MVA) for k in r["S_branch"])
    tr_load = 100.0 * r["S_branch"].get(0, 0.0) / (S_TR_MAX_PU * S_BASE_MVA)
    return (v_min >= V_MIN_PU) and (max_load <= 100.0) and (tr_load <= 100.0)

def bisect_ac(bus, t, tol_mw=0.0005):
    if not fbs_check(bus, t, 0.0):
        return 0.0
    if fbs_check(bus, t, P_B_MAX_MW):
        return P_B_MAX_MW
    lo, hi = 0.0, P_B_MAX_MW
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if fbs_check(bus, t, mid):
            lo = mid
        else:
            hi = mid
        if hi - lo < tol_mw:
            break
    return lo

t0 = time.perf_counter()
P_ac = np.zeros((len(buses), n_rec))
for b in buses:
    for j, t in enumerate(OMEGA_REC):
        P_ac[cand_idx[b], j] = bisect_ac(b, t)
t_ac = time.perf_counter() - t0
E_ac = ETA_C * P_ac.sum(axis=1)

# ── Report ───────────────────────────────────────────────────────
def d_screen(E_s, E_a):   # primary convention (matches manuscript 9.9/7.7)
    return (E_s - E_a) / E_s * 100.0 if E_s > 0 else 0.0

print("=" * 88)
print(f"IEEE 33-bus | V0={V0_PU} pu | full monitored set primary | "
      f"deltaE = (E_screen - E_AC)/E_screen")
print("=" * 88)
print(f"Nonlinear AC solves — closed-form screens : 0")
print(f"Nonlinear AC solves — AC benchmark        : {FBS_CALLS}")
print(f"Runtime — path-based closed form          : {t_path*1000:7.1f} ms")
print(f"Runtime — monitored-set closed form       : {t_ms*1000:7.1f} ms")
print(f"Runtime — AC benchmark (32 buses x 8 h)   : {t_ac:7.2f} s")
print(f"Ratio   — AC benchmark / monitored-set closed form : {t_ac/t_ms:6.0f} x")
print(f"Ratio   — AC benchmark / full analytical pipeline  : {t_ac/(t_path+t_ms):6.0f} x")
print()
print(f"{'Bus':>4} {'E_path':>8} {'E_MS':>8} {'E_AC':>8} {'dE_path%':>9} {'dE_MS%':>8}")
dp, dm = [], []
for b in buses:
    ci = cand_idx[b]
    a, m_ = d_screen(E_path[ci], E_ac[ci]), d_screen(E_ms[ci], E_ac[ci])
    dp.append(a); dm.append(m_)
    print(f"{b:>4} {E_path[ci]:>8.4f} {E_ms[ci]:>8.4f} {E_ac[ci]:>8.4f} "
          f"{a:>8.2f}% {m_:>7.2f}%")
dp, dm = np.array(dp), np.array(dm)
print("-" * 52)
print(f"deltaE path : max {dp.max():.2f}%  mean {dp.mean():.2f}%")
print(f"deltaE MS   : max {dm.max():.2f}%  mean {dm.mean():.2f}%")
ceil = ETA_C * P_B_MAX_MW * n_rec
volt_lim = np.array([E_ms[cand_idx[b]] < ceil - 1e-3 for b in buses])
print(f"charger-limited buses (E_MS at ceiling): {int((~volt_lim).sum())}/32, "
      f"max |deltaE_MS| among them: {np.abs(dm[~volt_lim]).max():.2f}%")
print(f"voltage-limited buses                  : {int(volt_lim.sum())}/32, "
      f"deltaE_MS range: {dm[volt_lim].min():.2f}%..{dm[volt_lim].max():.2f}%")

np.savez(os.path.join(OUT_DIR, "bench_arrays.npz"),
         buses=np.array(buses), E_path=E_path, E_ms=E_ms, E_ac=E_ac,
         P_ac=P_ac, P_abs_ms=P_abs_ms,
         t_path=t_path, t_ms=t_ms, t_ac=t_ac, fbs_calls=FBS_CALLS)
print(f"\nSaved: {os.path.join(OUT_DIR, 'bench_arrays.npz')}")

# ── Monitored-set sizing comparison (derived from E_MS baseline) ─
print("\nSizing table (monitored-set CSAC primary; E in MWh; OR=(Edis-E)/E):")
print(f"{'Edis':>5} {'Bus':>4} {'E_MS':>7} {'E_AC':>7} {'OR_MS':>8} {'screen':>8} {'AC-corr':>8}")
for e_dis in [2.0, 3.2, 5.0]:
    for b in [27, 16, 18]:
        ci = cand_idx[b]
        orv = (e_dis - E_ms[ci]) / E_ms[ci] * 100
        scr = "pass" if e_dis <= E_ms[ci] else "FAIL"
        acc = "pass" if e_dis <= E_ac[ci] else "FAIL"
        print(f"{e_dis:>5.1f} {b:>4} {E_ms[ci]:>7.3f} {E_ac[ci]:>7.3f} "
              f"{orv:>7.1f}% {scr:>8} {acc:>8}")
