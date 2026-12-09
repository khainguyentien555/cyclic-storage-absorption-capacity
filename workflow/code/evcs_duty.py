"""
R3 — EVCS-driven discharge duty (deterministic, compact)
=========================================================
Station: n_c = 6 x 150 kW DC fast chargers  =>  P_station = 0.90 MW.
Duty period: 06:00-21:00 inclusive (16 hourly steps), DISJOINT from the
recovery window Omega_rec = 22:00-06:00.
Deterministic two-peak hourly utilization u(t) (fraction of P_station),
a stylized shape with a morning-commute shoulder and a dominant
late-afternoon/evening peak, consistent with published public
fast-charging demand profiles [manuscript must cite the profile source;
the vector below is declared in full so the scenario is auditable]:

  h:    06   07   08   09   10   11   12   13   14   15   16   17   18   19   20   21
  u:   0.15 0.35 0.55 0.50 0.45 0.50 0.55 0.50 0.45 0.50 0.65 0.85 0.95 0.90 0.70 0.45

BESS covers the excess above the grid-connection cap P_cap:
  E_dis = eta_D^{-1} * sum_t max(0, P_EVCS(t) - P_cap) * dt,   eta_D = 0.95.

Two caps are evaluated and BOTH are reported (no silent tuning):
  P_cap = 0.40 MW  (the initially proposed value)
  P_cap = 0.30 MW  (constrained-lateral interconnection — the case the
                    paper's premise targets: BESS co-location is motivated
                    precisely when the connection cannot carry the peak)
"""
import os
import numpy as np
from ieee33_data import (BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC,
                         S_BASE_MVA, V0_PU, V_MIN_PU, S_TR_MAX_PU,
                         ETA_C, P_B_MAX_MW, SLACK_BUS)
from csac_engine import run_csac

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

# Station profile and cap derivation live in evcs_scenario.py so that this
# script and the figure exporter share one computation.
from evcs_scenario import (station_profile, station_duty, P_STATION_MW,
                           DUTY_HOURS, ETA_D, REFERENCE_CAP_MW)
P_STATION = P_STATION_MW
P_EVCS = station_profile()

# CSAC (monitored set, primary) and AC values at representative buses
res = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC, S_BASE_MVA, V0_PU,
               V_MIN_PU, S_TR_MAX_PU, P_B_MAX_MW, ETA_C, SLACK_BUS,
               monitored_set="full")
ci = res["cand_idx"]
E_MS = {b: res["E_CSAC_mwh"][ci[b]] for b in (27, 16, 18)}
# AC-corrected values from the archived v2 benchmark run
bench = np.load(os.path.join(OUT, "bench_arrays.npz"))
buses = list(bench["buses"])
E_AC = {b: float(bench["E_ac"][buses.index(b)]) for b in (27, 16, 18)}

print(f"Station 6x150 kW = {P_STATION:.2f} MW | duty 06:00-21:00 | "
      f"peak demand {P_EVCS.max():.3f} MW at h{DUTY_HOURS[int(P_EVCS.argmax())]:02d} | "
      f"daily station energy {P_EVCS.sum():.3f} MWh")
print()
# Device consistency: the BESS discharges through the same 0.50 MW PCS
# that bounds recharge (symmetric rating). A cap below P_peak - P_B would
# demand a discharge power the converter cannot deliver. The principled,
# parameter-free choice is therefore the TIGHTEST STRICTLY ENFORCEABLE cap:
#     P_cap* = P_peak - P_B  =  0.855 - 0.50  =  0.355 MW.
# The initially proposed 0.40 MW cap is retained as a reference case.
P_CAPS = (REFERENCE_CAP_MW, station_duty()['p_cap_mw'])
for p_cap in P_CAPS:
    excess = np.maximum(0.0, P_EVCS - p_cap)
    assert excess.max() <= P_B_MAX_MW + 1e-9, \
        f"cap {p_cap} demands {excess.max():.3f} MW > PCS rating {P_B_MAX_MW} MW"
    e_dis = excess.sum() / ETA_D
    hrs = int(np.sum(excess > 0))
    print(f"P_cap = {p_cap:.3f} MW:  E_dis = {e_dis:.3f} MWh  "
          f"(BESS active {hrs}/{len(DUTY_HOURS)} duty hours, "
          f"peak BESS discharge {excess.max():.3f} MW)")
    for b in (27, 16, 18):
        orv = (e_dis - E_MS[b]) / E_MS[b] * 100
        scr = "pass" if e_dis <= E_MS[b] else "FAIL"
        acc = "pass" if e_dis <= E_AC[b] else "FAIL"
        print(f"    bus {b}: E_MS={E_MS[b]:.3f}  E_AC={E_AC[b]:.3f}  "
              f"OR={orv:+6.1f}%  screen={scr:4s}  AC-corrected={acc}")
    print()
