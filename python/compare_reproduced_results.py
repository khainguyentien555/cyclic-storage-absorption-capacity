"""
Compare freshly reproduced numerical artifacts with the frozen references.

Reference : results/reference/figure_data/fig0N/*.csv, results/reference/benchmark/bench_arrays.npz
Reproduced: results/reproduced/figure_data/fig0N/*.csv, results/reproduced/benchmark/bench_arrays.npz

Acceptance policy (fixed before replay, see docs/VALIDATION_PROTOCOL.md):
  * identical file set, column names and row counts;
  * non-numeric cells identical;
  * numeric cells |x_new - x_ref| <= ATOL + RTOL*|x_ref| with ATOL = RTOL = 1e-9
    (the workflow is deterministic double-precision arithmetic; no stochastic
    component, no solver tolerance below 1e-9 that would change a stored value);
  * timing fields of bench_arrays.npz (t_path, t_ms, t_ac) are hardware-dependent
    and are reported but never compared;
  * the canonical in-workflow validator must report all_passed = true.
Byte-identity is reported for information; it is not required.

Exit status 0 only if every comparison passes.
"""
from __future__ import annotations

import csv
import json
import math
import sys

from _common import make_parser, parse_root, sha256_file

ATOL = 1e-9
RTOL = 1e-9
NPZ_COMPARED = ("buses", "E_path", "E_ms", "E_ac", "P_ac", "P_abs_ms", "fbs_calls")
NPZ_INFORMATIONAL = ("t_path", "t_ms", "t_ac")


def _is_num(s: str) -> bool:
    try:
        float(s)
        return s.strip() != ""
    except ValueError:
        return False


def compare_csv(ref, new) -> dict:
    r_rows = list(csv.reader(open(ref, encoding="utf-8", newline="")))
    n_rows = list(csv.reader(open(new, encoding="utf-8", newline="")))
    res = {"byte_identical": sha256_file(ref) == sha256_file(new), "max_abs_diff": 0.0, "problems": []}
    if r_rows[:1] != n_rows[:1]:
        res["problems"].append(f"header differs: {r_rows[:1]} vs {n_rows[:1]}")
        return res
    if len(r_rows) != len(n_rows):
        res["problems"].append(f"row count {len(n_rows)-1} != reference {len(r_rows)-1}")
        return res
    for i, (a, b) in enumerate(zip(r_rows[1:], n_rows[1:]), start=2):
        if len(a) != len(b):
            res["problems"].append(f"line {i}: column count differs")
            continue
        for j, (x, y) in enumerate(zip(a, b)):
            if _is_num(x) and _is_num(y):
                fx, fy = float(x), float(y)
                if math.isnan(fx) and math.isnan(fy):
                    continue
                d = abs(fy - fx)
                res["max_abs_diff"] = max(res["max_abs_diff"], d)
                if d > ATOL + RTOL * abs(fx):
                    res["problems"].append(f"line {i}, column '{r_rows[0][j]}': {y} vs reference {x}")
            elif x != y:
                res["problems"].append(f"line {i}, column '{r_rows[0][j]}': '{y}' vs reference '{x}'")
    return res


def main() -> int:
    parser = make_parser("Compare reproduced artifacts with frozen references.")
    root, _ = parse_root(parser)
    import numpy as np

    ref_dir = root / "results" / "reference"
    new_dir = root / "results" / "reproduced"
    report = {"policy": {"atol": ATOL, "rtol": RTOL}, "csv": {}, "npz": {}, "canonical_validator": None}
    ok = True

    ref_csvs = sorted((ref_dir / "figure_data").glob("fig0*/*.csv"))
    new_csvs = sorted((new_dir / "figure_data").glob("fig0*/*.csv"))
    ref_set = {p.relative_to(ref_dir / "figure_data").as_posix() for p in ref_csvs}
    new_set = {p.relative_to(new_dir / "figure_data").as_posix() for p in new_csvs}
    if ref_set != new_set:
        ok = False
        report["file_set_problems"] = {"missing": sorted(ref_set - new_set), "unexpected": sorted(new_set - ref_set)}
        print(f"FAIL file set: missing={sorted(ref_set - new_set)} unexpected={sorted(new_set - ref_set)}")
    for relp in sorted(ref_set & new_set):
        r = compare_csv(ref_dir / "figure_data" / relp, new_dir / "figure_data" / relp)
        report["csv"][relp] = r
        status = "PASS" if not r["problems"] else "FAIL"
        ok &= status == "PASS"
        print(f"[{status}] {relp:<40} max|diff|={r['max_abs_diff']:.3g}  byte-identical={r['byte_identical']}")
        for p in r["problems"][:5]:
            print(f"        {p}")

    rn, nn = ref_dir / "benchmark" / "bench_arrays.npz", new_dir / "benchmark" / "bench_arrays.npz"
    if not nn.is_file():
        ok = False
        print("[FAIL] reproduced bench_arrays.npz missing")
    else:
        a, b = np.load(rn), np.load(nn)
        for k in NPZ_COMPARED:
            x, y = np.asarray(a[k], float), np.asarray(b[k], float)
            same_shape = x.shape == y.shape
            d = float(np.max(np.abs(x - y))) if same_shape and x.size else (0.0 if same_shape else float("inf"))
            good = same_shape and bool(np.all(np.abs(y - x) <= ATOL + RTOL * np.abs(x)))
            report["npz"][k] = {"max_abs_diff": d, "passed": good}
            ok &= good
            print(f"[{'PASS' if good else 'FAIL'}] bench_arrays.npz:{k:<9} max|diff|={d:.3g}")
        for k in NPZ_INFORMATIONAL:
            report["npz"][k] = {"reference_s": float(a[k]), "reproduced_s": float(b[k]), "compared": False}
        print(f"[INFO] timings (s, not compared): reference t_ac={float(a['t_ac']):.3f}, reproduced t_ac={float(b['t_ac']):.3f}")

    vr = new_dir / "canonical_validation_report.json"
    if vr.is_file():
        v = json.loads(vr.read_text(encoding="utf-8"))
        good = bool(v.get("all_passed")) and v.get("passed") == v.get("total_checks")
        report["canonical_validator"] = {"passed": v.get("passed"), "total": v.get("total_checks"), "all_passed": good}
        ok &= good
        print(f"[{'PASS' if good else 'FAIL'}] canonical validate_package.py: {v.get('passed')}/{v.get('total_checks')}")
    else:
        ok = False
        print("[FAIL] canonical validation report missing")

    report["status"] = "PASS" if ok else "FAIL"
    out = root / "results" / "validation" / "reproduction_comparison.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"REPRODUCTION COMPARISON: {report['status']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
