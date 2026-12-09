"""
Automated validation of every scientific anchor claimed for this package.
=========================================================================
Reads only the exported CSVs plus the engine itself, asserts each anchor, and
writes validation_report.json. Exits non-zero if any check fails, so the build
driver terminates on a broken anchor.

Run:  python validate_package.py
"""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'code'))

CHECKS = []

def chk(group, name, got, exp, tol=5e-4, unit=''):
    got_f, exp_f = float(got), float(exp)
    ok = abs(got_f - exp_f) <= tol
    CHECKS.append(dict(group=group, check=name, observed=got_f, expected=exp_f,
                       tolerance=tol, unit=unit, passed=bool(ok)))
    return ok

def chk_eq(group, name, got, exp):
    ok = (got == exp)
    CHECKS.append(dict(group=group, check=name, observed=str(got),
                       expected=str(exp), tolerance=None, unit='', passed=bool(ok)))
    return ok

def csv(fig, name):
    return pd.read_csv(os.path.join(HERE, fig, name))

# ───────────────────────── 1. IEEE 33-bus baseline ─────────────────────────
A2 = csv('fig02', 'fig02_panel_a_data.csv')
B2 = csv('fig02', 'fig02_panel_b_data.csv')
G = '33-bus baseline'
chk(G, 'E_max (charger ceiling)', A2.csac_mwh.max(), 3.800)
chk(G, 'E_min at bus 18', A2.csac_mwh.min(), 2.659532, 1e-5)
chk_eq(G, 'E_min occurs at bus', int(A2.loc[A2.csac_mwh.idxmin(), 'bus']), 18)
chk(G, 'median CSAC', A2.csac_mwh.median(), 3.800)
spread = (A2.csac_mwh.max() - A2.csac_mwh.min())/A2.csac_mwh.max()*100
chk(G, 'spread (%)', spread, 30.0, 0.05, '%')
chk(G, 'bus 27 (charger-limited)', A2.loc[A2.bus == 27, 'csac_mwh'].iloc[0], 3.800)
chk(G, 'bus 16 (transition)', A2.loc[A2.bus == 16, 'csac_mwh'].iloc[0], 3.216330, 1e-5)
chk(G, 'bus 18 (voltage-limited)', A2.loc[A2.bus == 18, 'csac_mwh'].iloc[0], 2.659532, 1e-5)

# exact bus-18 CSAC straight from the engine, before any display rounding
from ieee33_data import (BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC, S_BASE_MVA,
                         V0_PU, V_MIN_PU, S_TR_MAX_PU, ETA_C, P_B_MAX_MW, SLACK_BUS)
from csac_engine import run_csac
_ms = run_csac(BRANCH_DATA, BUS_LOAD_KW, ALPHA, OMEGA_REC, S_BASE_MVA, V0_PU,
               V_MIN_PU, S_TR_MAX_PU, P_B_MAX_MW, ETA_C, SLACK_BUS,
               monitored_set='full')
_e18 = float(_ms['E_CSAC_mwh'][_ms['cand_idx'][18]])
chk(G, 'bus-18 CSAC, engine, pre-rounding', _e18, 2.6595321047, 1e-9)
chk(G, 'bus-18 CSAC displays as 2.660', round(_e18, 3), 2.660, 0)
chk(G, 'charger ceiling eta_c*P^B*|Omega|', ETA_C*P_B_MAX_MW*len(OMEGA_REC), 3.800)

# ─────────────────── 2. Monitored set vs candidate-only ────────────────────
G = 'monitored-set effect'
gmax = A2.loc[A2.relaxation_gap_mwh.idxmax()]
chk_eq(G, 'max relaxation gap occurs at bus', int(gmax.bus), 12)
chk(G, 'max relaxation gap', gmax.relaxation_gap_mwh, 0.181784, 1e-5, 'MWh')
chk(G, 'bus-16 relaxation gap', A2.loc[A2.bus == 16, 'relaxation_gap_mwh'].iloc[0],
    0.117908, 1e-5, 'MWh')
chk(G, 'bus-16 candidate-only CSAC',
    A2.loc[A2.bus == 16, 'csac_candidate_only_mwh'].iloc[0], 3.334237, 1e-5, 'MWh')
chk_eq(G, 'buses where screens differ', int(A2.relaxation_diff_flag.sum()), 13)
chk_eq(G, 'bus-18 gap vanishes (candidate is its own monitor)',
       float(A2.loc[A2.bus == 18, 'relaxation_gap_mwh'].iloc[0]) == 0.0, True)
mons = sorted(int(m) for m in set(B2[B2.binding_monitor_bus > 0].binding_monitor_bus))
chk_eq(G, 'binding monitor set', mons, [18, 33])
chk(G, 'voltage-bound share of bus-hours',
    (B2.binding_type == 'voltage').mean()*100, 14.84, 0.02, '%')
chk(G, 'charger-bound share of bus-hours',
    (B2.binding_type == 'charger').mean()*100, 85.16, 0.02, '%')

# ───────────────────────── 3. Fig. 3 sensitivity ───────────────────────────
G = 'sensitivity'
S3 = csv('fig03', 'fig03_data.csv')
def sc(scen):
    return S3[S3.scenario == scen]
ANCH = [('6 h', 2.850, 1.925, 2.850, 2.326, 1.925),
        ('10 h', 4.750, 3.006, 4.750, 3.640, 3.006),
        ('70%', 3.800, 3.708, 3.800, 3.800, 3.708),
        ('115%', 3.800, 1.920, 3.486, 2.349, 1.920),
        ('0.25 MW', 1.900, 1.813, 1.900, 1.847, 1.813),
        ('1.00 MW', 7.600, 2.660, 7.416, 3.254, 2.660)]
for scen, emax, emin, b27, b16, b18 in ANCH:
    s = sc(scen)
    chk(G, f'{scen}: E_max', s.csac_mwh.max(), emax, 1e-3, 'MWh')
    chk(G, f'{scen}: E_min', s.csac_mwh.min(), emin, 1e-3, 'MWh')
    chk(G, f'{scen}: bus 27', s[s.candidate_bus == 27].csac_mwh.iloc[0], b27, 1e-3, 'MWh')
    chk(G, f'{scen}: bus 16', s[s.candidate_bus == 16].csac_mwh.iloc[0], b16, 1e-3, 'MWh')
    chk(G, f'{scen}: bus 18', s[s.candidate_bus == 18].csac_mwh.iloc[0], b18, 1e-3, 'MWh')

# ───────────────────── 4. Corrected IEEE 69-bus feeder ─────────────────────
G = '69-bus'
import ieee69_data as d69
from fbs_solver import fbs_power_flow
bp = {int(r[0]): r[1]/1000.0 for r in d69.BUS_LOAD_KW}
bq = {int(r[0]): r[2]/1000.0 for r in d69.BUS_LOAD_KW}
base = fbs_power_flow(d69.BRANCH_DATA, bp, bq, slack_bus=d69.SLACK_BUS,
                      v_slack=1.00, s_base_mva=d69.S_BASE_MVA)
chk_eq(G, 'canonical base case converged', bool(base['converged']), True)
vmin_bus = min(base['V_mag'], key=lambda b: base['V_mag'][b])
chk(G, 'canonical min voltage', min(base['V_mag'].values()), 0.90919, 5e-5, 'p.u.')
chk_eq(G, 'canonical min-voltage bus', int(vmin_bus), 65)
# total active loss = substation inflow (branch 0, MW) - total connected load
p_substation_mw = float(base['P_branch'][0])
loss_kw = (p_substation_mw - sum(bp.values())) * 1000.0
chk(G, 'canonical losses at rated load', loss_kw, 225.0, 1.0, 'kW')

V4 = csv('fig04', 'fig04_panel_b_data.csv')
A4 = csv('fig04', 'fig04_panel_a_data.csv')
for lam, ld, ac, gate, npass, viol in [(1.0, 0.9595, 0.9578, 'PASS', 68, ''),
                                       (1.2, 0.9469, 0.9444, 'FAIL', 63, '61-65'),
                                       (1.4, 0.9342, 0.9305, 'FAIL', 61, '59-65')]:
    r = V4[V4.lam == lam].iloc[0]
    chk(G, f'lambda={lam}: min background V (LinDistFlow)',
        r.min_background_voltage_ld, ld, 1e-3, 'p.u.')
    chk(G, f'lambda={lam}: min background V (AC)',
        r.min_background_voltage_ac, ac, 1e-3, 'p.u.')
    chk_eq(G, f'lambda={lam}: full-MS gate (engine-derived)', r.full_ms_gate, gate)
    chk_eq(G, f'lambda={lam}: candidates admissible (engine-derived)',
           int(r.n_candidate_gate_pass), npass)
    chk_eq(G, f'lambda={lam}: violating buses (engine-derived)',
           ('' if pd.isna(r.violating_buses) else str(r.violating_buses)), viol)
    chk_eq(G, f'lambda={lam}: planning domain', r.domain,
           'sizing' if gate == 'PASS' else 'remediation')

# ─────────────────────── 5. EVCS station-driven duty ───────────────────────
G = 'EVCS duty'
from evcs_scenario import station_duty
D = station_duty()
chk(G, 'P_peak', D['p_peak_mw'], 0.855, 1e-6, 'MW')
chk(G, 'P_cap = P_peak - P^B', D['p_cap_mw'], 0.355, 1e-6, 'MW')
chk_eq(G, 'P_cap is derived, not tuned', bool(D['cap_is_derived']), True)
chk(G, 'peak BESS discharge equals PCS rating',
    D['peak_bess_discharge_mw'], 0.500, 1e-9, 'MW')
chk(G, 'E_dis', D['e_dis_mwh'], 2.8211, 1e-3, 'MWh')
chk(G, 'daily station energy', D['daily_station_energy_mwh'], 8.100, 1e-6, 'MWh')
SD = csv('fig05', 'fig05_station_duty.csv').set_index('quantity')
chk(G, 'exported E_dis matches the shared module (CSV stores 6 dp)',
    float(SD.loc['E_dis_mwh', 'value']), D['e_dis_mwh'], 1e-6, 'MWh')

# ──────────────────────── 6. Recovery-aware sizing ─────────────────────────
G = 'sizing verdicts'
B5 = csv('fig05', 'fig05_panel_b_data.csv')
evcs_name = B5[B5.duty_name.str.contains('EVCS')].duty_name.iloc[0]
for bus, duty, orv, sv, av in [
        (27, '2.0 (controlled)', -47.4, 'pass', 'pass'),
        (16, '2.0 (controlled)', -37.8, 'pass', 'pass'),
        (18, '2.0 (controlled)', -24.8, 'pass', 'pass'),
        (27, evcs_name, -25.8, 'pass', 'pass'),
        (16, evcs_name, -12.3, 'pass', 'pass'),
        (18, evcs_name,  +6.1, 'fail', 'fail'),
        (27, '3.2 (controlled)', -15.8, 'pass', 'pass'),
        (16, '3.2 (controlled)',  -0.5, 'pass', 'fail'),
        (18, '3.2 (controlled)', +20.3, 'fail', 'fail'),
        (27, '5.0 (controlled)', +31.6, 'fail', 'fail'),
        (16, '5.0 (controlled)', +55.5, 'fail', 'fail'),
        (18, '5.0 (controlled)', +88.0, 'fail', 'fail')]:
    r = B5[(B5.bus == bus) & (B5.duty_name == duty)].iloc[0]
    tag = duty.split(' ')[0]
    chk(G, f'bus {bus}, duty {tag}: OR', r.or_percent, orv, 0.06, '%')
    chk_eq(G, f'bus {bus}, duty {tag}: screen/AC verdict',
           f'{r.screen_verdict}/{r.ac_verdict}', f'{sv}/{av}')
r16 = B5[(B5.bus == 16) & (B5.duty_name == '3.2 (controlled)')].iloc[0]
chk_eq(G, 'bus-16 at 3.2 MWh is screen-pass / AC-fail',
       r16.outcome, 'screen-pass / AC-fail')

# ──────────────────────── 7. Full-feeder AC benchmark ──────────────────────
G = 'AC benchmark'
F6 = csv('fig06', 'fig06_data.csv')
S6 = csv('fig06', 'fig06_solve_counts.csv')
chk_eq(G, 'nonlinear AC solves, closed-form screen',
       int(S6[S6.method.str.contains('screen')].nonlinear_ac_solves.iloc[0]), 0)
chk_eq(G, 'nonlinear AC solves, benchmark',
       int(S6[S6.method.str.contains('benchmark')].nonlinear_ac_solves.iloc[0]), 1002)
chg = F6[F6.binding_regime == 'charger-limited']
vlt = F6[F6.binding_regime == 'voltage-limited']
chk_eq(G, 'charger-limited buses', len(chg), 17)
chk_eq(G, 'voltage-limited buses', len(vlt), 15)
chk(G, 'charger-limited max |delta_E|', abs(chg.delta_e_percent).max(), 0.26, 0.01, '%')
chk(G, 'voltage-limited min delta_E', vlt.delta_e_percent.min(), 1.25, 0.02, '%')
chk(G, 'monitored-set mean delta_E', F6.delta_e_percent.mean(), 1.44, 0.02, '%')
chk(G, 'monitored-set max delta_E', F6.delta_e_percent.max(), 7.78, 0.02, '%')
chk_eq(G, 'monitored-set max delta_E at bus',
       int(F6.loc[F6.delta_e_percent.idxmax(), 'bus']), 17)
chk(G, 'candidate-only mean delta_E', F6.delta_e_candidate_percent.mean(), 2.50, 0.02, '%')
chk(G, 'candidate-only max delta_E', F6.delta_e_candidate_percent.max(), 9.90, 0.02, '%')
chk_eq(G, 'candidate-only max delta_E at bus',
       int(F6.loc[F6.delta_e_candidate_percent.idxmax(), 'bus']), 16)
r16 = F6[F6.bus == 16].iloc[0]
chk(G, 'bus-16 candidate-only delta_E', r16.delta_e_candidate_percent, 9.90, 0.02, '%')
chk(G, 'bus-16 monitored-set delta_E (linearization share)',
    r16.delta_e_percent, 6.60, 0.02, '%')
chk(G, 'bus-16 relaxation share = candidate - monitored',
    r16.delta_e_candidate_percent - r16.delta_e_percent, 3.30, 0.02, '%')
r18 = F6[F6.bus == 18].iloc[0]
chk(G, 'bus-18 delta_E (pure linearization)', r18.delta_e_percent, 7.65, 0.02, '%')
chk(G, 'bus-18 relaxation share is zero',
    r18.delta_e_candidate_percent - r18.delta_e_percent, 0.0, 1e-6, '%')
chk(G, 'bus-27 delta_E (charger-limited, exact)',
    F6[F6.bus == 27].delta_e_percent.iloc[0], 0.0, 1e-6, '%')

# ─────────────────────────────── report ────────────────────────────────────
n_pass = sum(c['passed'] for c in CHECKS)
n = len(CHECKS)
by_group = {}
for c in CHECKS:
    g = by_group.setdefault(c['group'], {'passed': 0, 'total': 0})
    g['total'] += 1; g['passed'] += int(c['passed'])

print('\nCSAC figure package — anchor validation')
print('=' * 62)
for g, v in by_group.items():
    print(f"  {v['passed']:>3}/{v['total']:<3} {g}")
for c in CHECKS:
    if not c['passed']:
        print(f"  FAIL [{c['group']}] {c['check']}: "
              f"observed {c['observed']} expected {c['expected']}")
print('=' * 62)
print(f'{n_pass}/{n} checks PASS' if n_pass == n else f'{n_pass}/{n} checks pass — FAILURES PRESENT')

with open(os.path.join(HERE, 'validation_report.json'), 'w') as f:
    json.dump(dict(total_checks=n, passed=n_pass, all_passed=bool(n_pass == n),
                   by_group=by_group, checks=CHECKS), f, indent=2)
print('validation_report.json written')
sys.exit(0 if n_pass == n else 1)
