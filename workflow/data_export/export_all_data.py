"""
Export every figure-ready table as tidy CSV, straight from the CSAC engine.
===========================================================================
Single source of truth: the numerical pipeline (set CSAC_CODE to override the
default path). No numeric value is typed by hand anywhere in the figure
package; the plot scripts read only the CSVs written here, so the same tables
drive Python, R/ggplot2, Origin, or any other tool.

Run:  python export_all_data.py
"""
import os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PKG  = os.path.dirname(HERE)
CODE = os.environ.get('CSAC_CODE', os.path.join(PKG, 'code'))
sys.path.insert(0, CODE)

from ieee33_data import (BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC,
                         S_BASE_MVA, V0_PU, V_MIN_PU, S_TR_MAX_PU,
                         ETA_C, P_B_MAX_MW, SLACK_BUS)
import ieee69_data as d69
from csac_engine import run_csac, build_topology
from fbs_solver import fbs_power_flow

def out(fig, name, df):
    df.to_csv(os.path.join(PKG, fig, name), index=False)
    print(f'  {fig}/{name}  ({len(df)} rows)')

def ms33(lam=1.0, om=OMEGA_REC, pbm=P_B_MAX_MW, mode='full'):
    return run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA*lam, om, S_BASE_MVA,
                    V0_PU, V_MIN_PU, S_TR_MAX_PU, pbm, ETA_C, SLACK_BUS,
                    monitored_set=mode)

print('Exporting figure data from', os.path.realpath(CODE))
MS, PB = ms33(), ms33(mode='candidate')
buses = list(MS['candidate_buses']); ci = MS['cand_idx']
E, Ecand = MS['E_CSAC_mwh'], PB['E_CSAC_mwh']
bind, bmon = MS['binding'], MS['binding_monitor']
_, parent, path, _, allb = build_topology(BRANCH_DATA, SLACK_BUS)
REP = {27: 'charger-limited', 16: 'transition', 18: 'voltage-limited'}

# ---------------------------------------------------------------- FIG 1
i18 = ci[18]
out('fig01', 'fig01_headroom_data.csv', pd.DataFrame({
    'hour': OMEGA_REC,
    'p_volt_mw': np.round(MS['P_volt_mw'][i18], 6),
    'p_th_mw':   np.round(MS['P_th_mw'][i18], 6),
    'p_tr_mw':   np.round(MS['P_tr_mw'][i18], 6),
    'p_charger_mw': P_B_MAX_MW,
    'p_abs_mw':  np.round(MS['P_abs_mw'][i18], 6),
    'binding_type': ['voltage' if b == 1 else 'charger' if b == 3 else 'other'
                     for b in bind[i18]]}))
E18 = float(E[i18])
out('fig01', 'fig01_certificate_data.csv', pd.DataFrame([
    dict(quantity='E_csac_bus18', value_mwh=round(E18, 6),
         role='monitored-set recovery bound'),
    dict(quantity='E_dis_recoverable_example', value_mwh=2.0,
         role='duty <= bound -> recoverable'),
    dict(quantity='E_dis_infeasible_example', value_mwh=3.2,
         role='duty > bound -> recovery-infeasible'),
    dict(quantity='charger_ceiling', value_mwh=round(
        ETA_C*P_B_MAX_MW*len(OMEGA_REC), 6), role='eta_c*P^B*|Omega_rec|')]))

# ---------------------------------------------------------------- FIG 2
lane = {}
for b in allb:
    c, anc = b, set()
    while c is not None:
        anc.add(c); c = parent[c]
    lane[b] = (1 if anc & set(range(19, 23)) else
               -1 if anc & set(range(23, 26)) else
               2 if anc & set(range(26, 34)) else 0)
YOF = {0: 0.0, 1: 1.0, -1: -1.0, 2: 2.0}
depth = {b: len(path[b]) for b in allb}
rows = []
for b in buses:
    gap = float(Ecand[ci[b]] - E[ci[b]])
    rows.append(dict(bus=b, parent_bus=parent[b], x=depth[b], y=YOF[lane[b]],
                     electrical_depth=depth[b],
                     csac_mwh=round(float(E[ci[b]]), 6),
                     csac_candidate_only_mwh=round(float(Ecand[ci[b]]), 6),
                     relaxation_gap_mwh=round(gap, 6),
                     relaxation_diff_flag=int(gap > 1e-6),
                     is_rep_bus=int(b in REP), rep_label=REP.get(b, ''),
                     n_voltage_binding_hours=int((bind[ci[b]] == 1).sum())))
topo = pd.DataFrame(rows)
gmax = topo.loc[topo.relaxation_gap_mwh.idxmax()]
topo['is_max_relaxation_gap'] = (topo.bus == int(gmax.bus)).astype(int)
out('fig02', 'fig02_panel_a_data.csv', topo)
out('fig02', 'fig02_panel_b_data.csv', pd.DataFrame([
    dict(candidate_bus=b, hour=OMEGA_REC[j], hour_index=j,
         binding_type=('voltage' if bind[ci[b]][j] == 1 else
                       'charger' if bind[ci[b]][j] == 3 else 'other'),
         binding_monitor_bus=(int(bmon[ci[b]][j]) if bind[ci[b]][j] == 1 else 0))
    for b in buses for j in range(len(OMEGA_REC))]))
print(f'  [audit] max relaxation gap = {gmax.relaxation_gap_mwh} MWh at bus '
      f'{int(gmax.bus)} | bus-16 gap = '
      f'{float(topo.loc[topo.bus==16,"relaxation_gap_mwh"].iloc[0])} MWh')

# ---------------------------------------------------------------- FIG 3
WIN = {'6 h': [22,23,0,1,2,3], '8 h': list(OMEGA_REC),
       '10 h': [22,23,0,1,2,3,4,5,6,7]}
rows = []
for lbl, om in WIN.items():
    r = ms33(om=om)
    rows += [dict(scenario_family='recovery_window', scenario=lbl,
                  candidate_bus=b, csac_mwh=round(float(r['E_CSAC_mwh'][k]), 6))
             for k, b in enumerate(buses)]
for lam, lbl in [(0.70, '70%'), (1.00, '100%'), (1.15, '115%')]:
    r = ms33(lam=lam)
    rows += [dict(scenario_family='load_scaling', scenario=lbl,
                  candidate_bus=b, csac_mwh=round(float(r['E_CSAC_mwh'][k]), 6))
             for k, b in enumerate(buses)]
for pbm, lbl in [(0.25, '0.25 MW'), (0.50, '0.50 MW'), (1.00, '1.00 MW')]:
    r = ms33(pbm=pbm)
    rows += [dict(scenario_family='charger_rating', scenario=lbl,
                  candidate_bus=b, csac_mwh=round(float(r['E_CSAC_mwh'][k]), 6))
             for k, b in enumerate(buses)]
out('fig03', 'fig03_data.csv', pd.DataFrame(rows))

# ---------------------------------------------------------------- FIG 4
_, p69, path69, _, allb69 = build_topology(d69.BRANCH_DATA, d69.SLACK_BUS)
dep69 = {b: len(path69[b]) for b in allb69}
seq, c = [], 65
while c is not None:
    seq.append(c); c = p69[c]
seq = [b for b in reversed(seq) if b != d69.SLACK_BUS]
rows, verd = [], []
V_MIN_SQ = d69.V_MIN_PU ** 2
for lam in (1.0, 1.2, 1.4):
    r = run_csac(d69.BRANCH_DATA, d69.BUS_LOAD_KW, d69.ALPHA*lam, d69.OMEGA_REC,
                 d69.S_BASE_MVA, d69.V0_PU, d69.V_MIN_PU, d69.S_TR_MAX_PU,
                 d69.P_B_MAX_MW, d69.ETA_C, d69.SLACK_BUS, monitored_set='full')
    bi = r['bus_index']
    bs = sorted(b for b in bi if b != d69.SLACK_BUS)
    vld = {b: float(np.sqrt(max(r['v_sq'][bi[b], :][d69.OMEGA_REC].min(), 0)))
           for b in bs}
    acmin = {b: np.inf for b in bs}
    for t in d69.OMEGA_REC:
        a = d69.ALPHA[t]*lam
        bp = {int(r[0]): r[1]/1000.0*a for r in d69.BUS_LOAD_KW}
        bq = {int(r[0]): r[2]/1000.0*a for r in d69.BUS_LOAD_KW}
        sol = fbs_power_flow(d69.BRANCH_DATA, bp, bq, slack_bus=d69.SLACK_BUS,
                             v_slack=d69.V0_PU, s_base_mva=d69.S_BASE_MVA)
        assert sol['converged'], f'FBS diverged at lambda={lam}, hour={t}'
        for b in bs:
            acmin[b] = min(acmin[b], float(sol['V_mag'][b]))
    # Gate verdicts derived from the computed background state (Definition 3):
    # a candidate fails when its own background voltage drops below v_min in
    # any recovery hour; the full monitored-set gate passes only if EVERY
    # monitored bus is admissible in every hour.
    viol = sorted(b for b in bs
                  if any(r['v_sq'][bi[b], t] < V_MIN_SQ for t in d69.OMEGA_REC))
    full_ok = (len(viol) == 0)
    rows += [dict(lam=lam, bus=b, electrical_depth=dep69[b],
                  min_background_voltage_ld=round(vld[b], 5),
                  min_background_voltage_ac=round(acmin[b], 5),
                  on_main_path_to_65=int(b in seq),
                  in_heavy_lateral=int(57 <= b <= 65),
                  bus_gate_violation=int(b in viol)) for b in bs]
    verd.append(dict(lam=lam,
                     full_ms_gate=('PASS' if full_ok else 'FAIL'),
                     domain=('sizing' if full_ok else 'remediation'),
                     n_candidate_gate_pass=len(bs)-len(viol),
                     n_candidates=len(bs),
                     violating_buses=('' if full_ok else
                                      f'{viol[0]}-{viol[-1]}'),
                     min_background_voltage_ld=round(min(vld.values()), 5),
                     min_background_voltage_ac=round(min(acmin.values()), 5)))
    print(f'  [audit] lambda={lam}: full-MS gate '
          f'{"PASS" if full_ok else "FAIL"}, '
          f'{len(bs)-len(viol)}/{len(bs)} candidates admissible'
          + ('' if full_ok else f', violating buses {viol[0]}-{viol[-1]}'))
out('fig04', 'fig04_panel_a_data.csv', pd.DataFrame(rows))
out('fig04', 'fig04_panel_b_data.csv', pd.DataFrame(verd))

# ---------------------------------------------------------------- FIG 5 / 6
npz = np.load(os.path.join(CODE, 'outputs', 'bench_arrays.npz'))
bl = list(npz['buses'])
E_ac = {b: float(npz['E_ac'][bl.index(b)]) for b in buses}
from evcs_scenario import station_duty
DUTY = station_duty()                       # derived, never typed
E_DIS = DUTY['e_dis_mwh']
DUTIES = [('2.0 (controlled)', 2.0),
          (f'{E_DIS:.3f} (EVCS-driven)', E_DIS),
          ('3.2 (controlled)', 3.2), ('5.0 (controlled)', 5.0)]
out('fig05', 'fig05_station_duty.csv', pd.DataFrame([
    dict(quantity='P_station_mw', value=DUTY['p_station_mw']),
    dict(quantity='P_peak_mw', value=DUTY['p_peak_mw']),
    dict(quantity='P_B_mw', value=DUTY['p_b_mw']),
    dict(quantity='P_cap_mw', value=DUTY['p_cap_mw']),
    dict(quantity='peak_bess_discharge_mw', value=DUTY['peak_bess_discharge_mw']),
    dict(quantity='eta_D', value=DUTY['eta_d']),
    dict(quantity='daily_station_energy_mwh', value=DUTY['daily_station_energy_mwh']),
    dict(quantity='E_dis_mwh', value=round(DUTY['e_dis_mwh'], 6))]))
print(f"  [audit] EVCS duty derived: P_peak={DUTY['p_peak_mw']:.3f} MW, "
      f"P_cap={DUTY['p_cap_mw']:.3f} MW, E_dis={DUTY['e_dis_mwh']:.4f} MWh")
out('fig05', 'fig05_panel_a_data.csv', pd.DataFrame([
    dict(bus=b, bus_type=REP[b], e_csac_mwh=round(float(E[ci[b]]), 6),
         e_ac_mwh=round(E_ac[b], 6)) for b in (27, 16, 18)]))
out('fig05', 'fig05_duties.csv', pd.DataFrame([
    dict(duty_name=n, duty_value_mwh=v,
         duty_class=('EVCS-driven' if 'EVCS' in n else 'controlled'))
    for n, v in DUTIES]))
rows = []
for b in (27, 16, 18):
    for n, v in DUTIES:
        scr, ac = v <= E[ci[b]] + 1e-9, v <= E_ac[b] + 1e-9
        rows.append(dict(bus=b, bus_type=REP[b], duty_name=n, duty_value_mwh=v,
                         or_percent=round((v-float(E[ci[b]]))/float(E[ci[b]])*100, 1),
                         screen_verdict='pass' if scr else 'fail',
                         ac_verdict='pass' if ac else 'fail',
                         outcome=('pass' if scr and ac else
                                  'screen-pass / AC-fail' if scr else 'fail')))
out('fig05', 'fig05_panel_b_data.csv', pd.DataFrame(rows))

E_ms_a, E_pb_a, E_ac_a = npz['E_ms'], npz['E_path'], npz['E_ac']
ceil_mwh = ETA_C*P_B_MAX_MW*len(OMEGA_REC)
out('fig06', 'fig06_data.csv', pd.DataFrame([
    dict(bus=int(bl[k]),
         e_screen_monitored_mwh=round(float(E_ms_a[k]), 6),
         e_screen_candidate_mwh=round(float(E_pb_a[k]), 6),
         e_ac_mwh=round(float(E_ac_a[k]), 6),
         delta_e_percent=round(float((E_ms_a[k]-E_ac_a[k])/E_ms_a[k]*100), 3),
         delta_e_candidate_percent=round(float((E_pb_a[k]-E_ac_a[k])/E_pb_a[k]*100), 3),
         binding_regime=('charger-limited' if E_ms_a[k] >= ceil_mwh-1e-3
                         else 'voltage-limited'))
    for k in range(len(bl))]))
out('fig06', 'fig06_solve_counts.csv', pd.DataFrame([
    dict(method='closed-form screen', nonlinear_ac_solves=0),
    dict(method='full-feeder AC benchmark',
         nonlinear_ac_solves=int(npz['fbs_calls']))]))
print('Data export complete.')
