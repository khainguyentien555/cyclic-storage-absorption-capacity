"""
EVCS station duty — single shared definition.
=============================================
This module is the ONE place where the fast-charging station profile and the
derived import cap live. Both the manuscript-supporting script (evcs_duty.py)
and the figure data exporter import from here, so no duty quantity is ever
typed as a constant in two places.

Derivation (parameter-free, not tuned to a feasibility verdict):
    P_peak  = max_t P_EVCS(t)
    P_cap   = P_peak - P^B        tightest import limit the BESS converter can
                                  strictly enforce at its own rating
    E_dis   = (1/eta_D) * sum_t max(0, P_EVCS(t) - P_cap) * dt
"""
import numpy as np
from ieee33_data import OMEGA_REC, P_B_MAX_MW

P_STATION_MW = 6 * 0.150            # 6 x 150 kW dispensers
ETA_D = 0.95
DUTY_HOURS = list(range(6, 22))     # 06:00-21:00, disjoint from Omega_rec
UTILISATION = np.array([0.15, 0.35, 0.55, 0.50, 0.45, 0.50, 0.55, 0.50,
                        0.45, 0.50, 0.65, 0.85, 0.95, 0.90, 0.70, 0.45])
assert len(UTILISATION) == len(DUTY_HOURS)
assert not set(DUTY_HOURS) & set(OMEGA_REC), "duty overlaps the recovery window"

REFERENCE_CAP_MW = 0.40             # looser cap retained as a reference case


def station_profile():
    """Hourly station demand P_EVCS(t) over DUTY_HOURS, in MW."""
    return P_STATION_MW * UTILISATION


def station_duty(p_cap_mw=None, p_b_mw=P_B_MAX_MW, delta_t=1.0):
    """
    Station-driven discharged duty.

    p_cap_mw : import cap. None (default) derives the tightest strictly
               enforceable cap, P_peak - p_b_mw.

    Returns a dict of derived quantities; nothing here is hard-coded.
    """
    p_evcs = station_profile()
    p_peak = float(p_evcs.max())
    derived = p_cap_mw is None
    p_cap = round(p_peak - p_b_mw, 6) if derived else float(p_cap_mw)
    excess = np.maximum(0.0, p_evcs - p_cap)
    peak_discharge = float(excess.max())
    if peak_discharge > p_b_mw + 1e-9:
        raise ValueError(f"cap {p_cap} MW demands {peak_discharge:.3f} MW "
                         f"> PCS rating {p_b_mw} MW")
    return dict(
        p_station_mw=P_STATION_MW,
        duty_hours=list(DUTY_HOURS),
        p_evcs_mw=p_evcs,
        p_peak_mw=p_peak,
        peak_hour=int(DUTY_HOURS[int(p_evcs.argmax())]),
        daily_station_energy_mwh=float(p_evcs.sum()*delta_t),
        p_b_mw=float(p_b_mw),
        p_cap_mw=p_cap,
        cap_is_derived=derived,
        peak_bess_discharge_mw=peak_discharge,
        eta_d=ETA_D,
        e_dis_mwh=float(excess.sum()*delta_t/ETA_D),
        n_active_duty_hours=int((excess > 1e-12).sum()),
    )


if __name__ == '__main__':
    d = station_duty()
    print(f"P_station = {d['p_station_mw']:.2f} MW | peak {d['p_peak_mw']:.3f} MW "
          f"at h{d['peak_hour']:02d} | daily {d['daily_station_energy_mwh']:.3f} MWh")
    print(f"P_cap = P_peak - P^B = {d['p_cap_mw']:.3f} MW (derived) | "
          f"peak BESS discharge {d['peak_bess_discharge_mw']:.3f} MW")
    print(f"E_dis = {d['e_dis_mwh']:.4f} MWh")
