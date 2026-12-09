"""
Independent manuscript-anchor validation.

Expected values: transcribed from the final submitted manuscript into
``data/published/manuscript_anchors.csv`` (one row per printed number, with
its manuscript location and printed precision).

Observed values: recomputed directly from the canonical engine by
``python/csac_quantities.py`` (own statistics, own AC bisection loop). Neither
the frozen reference CSVs nor the canonical figure-export layer are used, so
the expected and observed values do not share an intermediate artifact.

Acceptance rule for printed decimals d:  |observed - expected| <= 0.5*10^-d
(+1e-9 floating-point guard), i.e. the observed value must round to the
printed one. Integers, verdicts and bus sets must match exactly.

Exit status 0 only if every anchor passes.
"""
from __future__ import annotations

import csv
import json
import sys
import time

from _common import make_parser, parse_root, use_canonical_code


def judge(row: dict, observed) -> tuple[bool, str]:
    cmp = row["comparison"]
    exp = row["expected"]
    if observed is None:
        return False, "quantity not computed (key missing)"
    if cmp == "exact":
        obs_s = str(observed)
        return obs_s == exp, f"{obs_s} == {exp}"
    x = float(observed)
    e = float(exp)
    if cmp == "num":
        d = int(row["printed_decimals"])
        tol = 0.5 * 10 ** (-d) + 1e-9
        return abs(x - e) <= tol, f"|{x:.6g} - {e}| <= {tol:.2g}"
    if cmp == "lt":
        return x < e, f"{x:.6g} < {e}"
    if cmp == "ge":
        return x >= e, f"{x:.6g} >= {e}"
    raise ValueError(f"unknown comparison {cmp!r} in {row['anchor_id']}")


def main() -> int:
    parser = make_parser("Validate manuscript anchors against a fresh engine run.")
    parser.add_argument("--anchors", default=None, help="anchor table (default: data/published/manuscript_anchors.csv)")
    parser.add_argument("--report", default=None, help="JSON report path (default: results/validation/manuscript_anchor_report.json)")
    root, args = parse_root(parser)
    use_canonical_code(root)
    sys.path.insert(0, str(root / "python"))
    import csac_quantities

    anchors_path = root / (args.anchors or "data/published/manuscript_anchors.csv")
    rows = list(csv.DictReader(open(anchors_path, encoding="utf-8", newline="")))
    t0 = time.perf_counter()
    Q = csac_quantities.compute_all()
    elapsed = time.perf_counter() - t0

    results, n_pass = [], 0
    by_item: dict[str, list[int]] = {}
    for r in rows:
        obs = Q.get(r["quantity_key"])
        ok, how = judge(r, obs)
        n_pass += ok
        by_item.setdefault(r["paper_item"], [0, 0])
        by_item[r["paper_item"]][0] += ok
        by_item[r["paper_item"]][1] += 1
        results.append({**r, "observed": obs if not isinstance(obs, float) else round(obs, 12),
                        "passed": bool(ok), "rule": how})

    print("Manuscript-anchor validation (expected = final manuscript; observed = fresh engine run)")
    print("=" * 84)
    for item, (p, n) in by_item.items():
        print(f"  {p:>3}/{n:<3}  {item}")
    for r in results:
        if not r["passed"]:
            print(f"  FAIL {r['anchor_id']} [{r['manuscript_location']}] {r['quantity']}: "
                  f"observed={r['observed']} expected={r['expected']} ({r['rule']})")
    print("=" * 84)
    status = "PASS" if n_pass == len(rows) else "FAIL"
    print(f"MANUSCRIPT ANCHORS: {status} ({n_pass}/{len(rows)}) — engine recomputation {elapsed:.2f} s")

    report = root / (args.report or "results/validation/manuscript_anchor_report.json")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps({"status": status, "passed": n_pass, "total": len(rows),
                                  "by_paper_item": {k: {"passed": v[0], "total": v[1]} for k, v in by_item.items()},
                                  "anchors": results}, indent=2, default=str) + "\n", encoding="utf-8")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
