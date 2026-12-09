"""
Export machine-readable mirrors of the canonical network, profile and
study-setting data.

The authoritative definitions are the canonical Python modules
``workflow/code/ieee33_data.py``, ``workflow/code/ieee69_data.py`` and
``workflow/code/evcs_scenario.py``. This script writes language-neutral CSV and
JSON mirrors of them so that the data can be inspected, cited and reused
without executing Python. It is a documented packaging transformation, not a
new data source.

Modes
-----
  python python/export_network_data.py            # (re)write the mirrors
  python python/export_network_data.py --check    # verify mirrors match the
                                                  # canonical modules; exit 1
                                                  # on any difference
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

from _common import make_parser, parse_root, use_canonical_code

HOUR_LABELS = [f"{h:02d}:00" for h in range(24)]


def _csv_text(header, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def _fmt(x: float) -> str:
    # repr() round-trips binary64 exactly; strip a trailing ".0" for integers
    s = repr(float(x))
    return s[:-2] if s.endswith(".0") else s


def build_outputs(root: Path) -> dict[str, str]:
    use_canonical_code(root)
    import ieee33_data as d33
    import ieee69_data as d69
    import evcs_scenario as ev

    out: dict[str, str] = {}

    for tag, mod, src in (("ieee33", d33, "Baran and Wu (1989), IEEE Trans. Power Del. 4(2):1401-1407"),
                          ("ieee69", d69, "MATPOWER case69.m (v2), after Baran and Wu (1989), IEEE Trans. Power Del. 4(1):725-734")):
        zb = mod.Z_BASE
        rows = []
        for k, r in enumerate(mod.BRANCH_DATA):
            fb, tb, r_pu, x_pu, s_pu = r
            rows.append([k + 1, int(fb), int(tb), _fmt(r_pu * zb), _fmt(x_pu * zb), _fmt(r_pu), _fmt(x_pu),
                         _fmt(s_pu * mod.S_BASE_MVA)])
        out[f"data/network/{tag}_branches.csv"] = _csv_text(
            ["branch_id", "from_bus", "to_bus", "r_ohm", "x_ohm", "r_pu", "x_pu", "s_max_mva"], rows)
        lrows = [[int(b), _fmt(p), _fmt(q)] for b, p, q in mod.BUS_LOAD_KW]
        out[f"data/network/{tag}_bus_loads.csv"] = _csv_text(["bus", "p_peak_kw", "q_peak_kvar"], lrows)

    # 24-h normalized background load profile (identical for both feeders; checked below)
    import numpy as np
    if not np.array_equal(d33.ALPHA, d69.ALPHA):
        sys.exit("ERROR: the 33-bus and 69-bus load profiles differ; the mirror assumes one shared profile.")
    out["data/profiles/background_load_profile_24h.csv"] = _csv_text(
        ["hour", "clock_time", "load_multiplier_alpha", "in_recovery_window_8h"],
        [[h, HOUR_LABELS[h], _fmt(d33.ALPHA[h]), int(h in d33.OMEGA_REC)] for h in range(24)])

    out["data/profiles/evcs_station_utilisation.csv"] = _csv_text(
        ["hour", "clock_time", "utilisation_fraction", "station_power_mw"],
        [[h, HOUR_LABELS[h], _fmt(u), _fmt(ev.P_STATION_MW * u)] for h, u in zip(ev.DUTY_HOURS, ev.UTILISATION)])

    settings = {
        "_comment": ("Machine-readable mirror of the canonical study settings. Authoritative source: "
                     "workflow/code/ieee33_data.py, ieee69_data.py, evcs_scenario.py. "
                     "Regenerate with python/export_network_data.py; verify with --check."),
        "ieee33": {
            "n_buses": int(d33.BUS_LOAD_KW.shape[0]), "n_branches": int(d33.BRANCH_DATA.shape[0]),
            "s_base_mva": d33.S_BASE_MVA, "v_base_kv": d33.V_BASE_KV, "v0_pu": d33.V0_PU,
            "v_min_pu": d33.V_MIN_PU, "transformer_rating_mva": d33.S_TR_MAX_PU * d33.S_BASE_MVA,
            "branch_rating_mva_uniform": float(d33.BRANCH_DATA[0, 4] * d33.S_BASE_MVA),
            "slack_bus": d33.SLACK_BUS, "recovery_window_hours": list(map(int, d33.OMEGA_REC)),
            "eta_c": d33.ETA_C, "p_b_mw": d33.P_B_MAX_MW,
        },
        "ieee69": {
            "n_buses": int(d69.BUS_LOAD_KW.shape[0]), "n_branches": int(d69.BRANCH_DATA.shape[0]),
            "s_base_mva": d69.S_BASE_MVA, "v_base_kv": d69.V_BASE_KV, "v0_pu": d69.V0_PU,
            "v_min_pu": d69.V_MIN_PU, "transformer_rating_mva": d69.S_TR_MAX_PU * d69.S_BASE_MVA,
            "branch_rating_mva_uniform": float(d69.BRANCH_DATA[0, 4] * d69.S_BASE_MVA),
            "slack_bus": d69.SLACK_BUS, "recovery_window_hours": list(map(int, d69.OMEGA_REC)),
            "eta_c": d69.ETA_C, "p_b_mw": d69.P_B_MAX_MW,
        },
        "evcs_station": {
            "n_dispensers": 6, "dispenser_rating_mw": 0.150, "p_station_mw": ev.P_STATION_MW,
            "duty_hours": list(map(int, ev.DUTY_HOURS)), "eta_d": ev.ETA_D,
            "reference_cap_mw": ev.REFERENCE_CAP_MW,
            "cap_rule": "P_cap = P_peak - P_B (derived, not tuned)",
        },
    }
    out["config/study_settings.json"] = json.dumps(settings, indent=2, sort_keys=False) + "\n"
    return out


def main() -> int:
    parser = make_parser(__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="verify instead of writing")
    root, args = parse_root(parser)
    outputs = build_outputs(root)
    bad = 0
    for relpath, text in outputs.items():
        p = root / relpath
        if args.check:
            if not p.is_file() or p.read_text(encoding="utf-8") != text:
                print(f"MISMATCH  {relpath}")
                bad += 1
            else:
                print(f"match     {relpath}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote     {relpath}")
    if args.check:
        print(f"DATA MIRROR CHECK: {'PASS' if bad == 0 else 'FAIL'} ({len(outputs) - bad}/{len(outputs)} match)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
