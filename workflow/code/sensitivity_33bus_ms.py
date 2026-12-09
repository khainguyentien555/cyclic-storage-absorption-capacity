"""
R2b — IEEE 33-bus CSAC sensitivity under the FULL MONITORED SET (primary)
==========================================================================
Nine one-dimensional scenarios (manuscript Table III structure):
  A: recovery window {6, 8, 10 h}   at lambda=1.00, P_B=0.50 MW
  B: load severity   {0.70, 1.00, 1.15} at 8 h, P_B=0.50 MW
  C: charger rating  {0.25, 0.50, 1.00 MW} at 8 h, lambda=1.00
Per scenario: E_max/E_min/median/spread, binding shares, background gate
(candidate-only and full monitored set), and the path-vs-MS divergence
(count of buses where the candidate-only relaxation exceeds the
monitored-set value by > 1 mWh, plus the maximum reduction).
Outputs: ./outputs/sensitivity_ms.csv and printed table.
"""
import os
import numpy as np
from ieee33_data import (BRANCH_DATA, BUS_LOAD_KW, ALPHA, S_BASE_MVA,
                         V0_PU, V_MIN_PU, S_TR_MAX_PU, ETA_C, SLACK_BUS)
from csac_engine import run_csac, background_feasibility_check

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

WINDOWS = {"6h": [22, 23, 0, 1, 2, 3],
           "8h": [22, 23, 0, 1, 2, 3, 4, 5],
           "10h": [22, 23, 0, 1, 2, 3, 4, 5, 6, 7]}
REP = {"27": 27, "16": 16, "18": 18}

def scen(om, lam, pb, v0=V0_PU):
    r_ms = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA * lam, om, S_BASE_MVA, v0,
                    V_MIN_PU, S_TR_MAX_PU, pb, ETA_C, SLACK_BUS,
                    monitored_set="full")
    r_pb = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA * lam, om, S_BASE_MVA, v0,
                    V_MIN_PU, S_TR_MAX_PU, pb, ETA_C, SLACK_BUS,
                    monitored_set="candidate")
    gate, rep = background_feasibility_check(r_ms, BRANCH_DATA, om,
                                             V_MIN_PU, S_BASE_MVA)
    E, Ep = r_ms["E_CSAC_mwh"], r_pb["E_CSAC_mwh"]
    diff = Ep - E
    b = r_ms["binding"].flatten(); bv = b[b < 4]
    n = max(len(bv), 1)
    ci = r_ms["cand_idx"]
    return {
        "Emax": E.max(), "Emin": E.min(), "Emed": np.median(E),
        "spread": (E.max() - E.min()) / max(np.median(E), 1e-9) * 100,
        "volt%": 100 * np.sum(bv == 1) / n,
        "chg%": 100 * np.sum(bv == 3) / n,
        "gate": "OK" if gate else "FAIL",
        "bgV%": rep["bg_viol_v_pct"],
        "ndiff": int(np.sum(diff > 1e-6)),
        "maxred": diff.max(),
        "E27": E[ci[27]], "E16": E[ci[16]], "E18": E[ci[18]],
        "E27p": Ep[ci[27]], "E16p": Ep[ci[16]], "E18p": Ep[ci[18]],
    }

rows = []
for wl, om in WINDOWS.items():
    rows.append((f"Window {wl}", scen(om, 1.00, 0.50)))
for lam in [0.70, 1.00, 1.15]:
    rows.append((f"Load {round(lam*100)}%", scen(WINDOWS["8h"], lam, 0.50)))
for pb in [0.25, 0.50, 1.00]:
    rows.append((f"P_B {pb:.2f}MW", scen(WINDOWS["8h"], 1.00, pb)))
rows.append(("V0=1.00 stress", scen(WINDOWS["8h"], 1.00, 0.50, v0=1.00)))

hdr = (f"{'Scenario':<15} {'Emax':>6} {'Emin':>6} {'Emed':>6} {'Sprd%':>6} "
       f"{'V%':>5} {'C%':>5} {'Gate':>5} {'nMS≠pb':>7} {'maxΔ':>6} "
       f"{'B27':>6} {'B16':>6} {'B18':>6}")
print(hdr); print("-" * len(hdr))
lines = ["scenario,Emax,Emin,Emed,spread,volt_pct,chg_pct,gate,bgV_pct,"
         "n_diff,max_reduction,E27,E16,E18,E27_path,E16_path,E18_path"]
for lbl, s in rows:
    print(f"{lbl:<15} {s['Emax']:>6.3f} {s['Emin']:>6.3f} {s['Emed']:>6.3f} "
          f"{s['spread']:>5.1f}% {s['volt%']:>4.1f}% {s['chg%']:>4.1f}% "
          f"{s['gate']:>5} {s['ndiff']:>4d}/32 {s['maxred']:>6.3f} "
          f"{s['E27']:>6.3f} {s['E16']:>6.3f} {s['E18']:>6.3f}")
    lines.append(f"{lbl},{s['Emax']:.4f},{s['Emin']:.4f},{s['Emed']:.4f},"
                 f"{s['spread']:.1f},{s['volt%']:.1f},{s['chg%']:.1f},"
                 f"{s['gate']},{s['bgV%']:.1f},{s['ndiff']},{s['maxred']:.4f},"
                 f"{s['E27']:.4f},{s['E16']:.4f},{s['E18']:.4f},"
                 f"{s['E27p']:.4f},{s['E16p']:.4f},{s['E18p']:.4f}")
open(os.path.join(OUT, "sensitivity_ms.csv"), "w").write("\n".join(lines))
print(f"\nSaved: {os.path.join(OUT, 'sensitivity_ms.csv')}")
