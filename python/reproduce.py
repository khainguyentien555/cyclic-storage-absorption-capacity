"""
End-to-end computational replay of the CSAC study from a clean copy.

What it does
------------
1. Copies the canonical workflow (``workflow/``) into a disposable workspace
   ``results/reproduced/workspace/``. The canonical sources and the frozen
   references in ``results/reference/`` are never written to.
2. Runs the canonical one-command driver ``build_all_figures.py``:
     stage 1  monitored_set_benchmark_v2.py  (1,002 nonlinear AC solves)
     stage 2  export_all_data.py             (all figure tables, from the engine)
     stage 3  fig01.py ... fig06.py          (figures)
     stage 4  validate_package.py            (122 canonical anchor checks)
3. Runs the remaining manuscript-supporting scripts:
     fig02/fig02a.py, code/sensitivity_33bus_ms.py (Table II),
     code/run_csac_69bus_v2.py (Sec. IV-D), code/evcs_duty.py (Sec. IV-E).
4. Collects outputs into ``results/reproduced/`` and ``figures/regenerated/``,
   writes a run manifest with the software environment, and
5. Compares every reproduced numerical artifact with the frozen reference
   (``python/compare_reproduced_results.py``).

Exit status is non-zero if any stage fails or any comparison fails.

Usage:  python python/reproduce.py [--no-compare]
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from _common import make_parser, parse_root, read_version

EXTRA_STAGES = [
    ("fig02", "fig02a.py", "Fig. 2(a) panel used in the final composite"),
    ("code", "sensitivity_33bus_ms.py", "Table II sensitivity study"),
    ("code", "run_csac_69bus_v2.py", "IEEE 69-bus validation and gate stress (Sec. IV-D)"),
    ("code", "evcs_duty.py", "Station-driven duty and verdicts (Sec. IV-E)"),
]


def _versions() -> dict:
    out = {"python": sys.version.split()[0], "implementation": platform.python_implementation(),
           "platform": platform.platform(), "machine": platform.machine()}
    for mod in ("numpy", "pandas", "matplotlib", "scipy"):
        try:
            out[mod] = __import__(mod).__version__
        except Exception:  # pragma: no cover - optional package
            out[mod] = None
    return out


def _run(cmd: list[str], cwd: Path, log: Path) -> tuple[int, float]:
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    t0 = time.perf_counter()
    with open(log, "w", encoding="utf-8") as fh:
        proc = subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, env=env)
    return proc.returncode, time.perf_counter() - t0


def main() -> int:
    parser = make_parser(__doc__.split("\n\n")[0])
    parser.add_argument("--no-compare", action="store_true", help="skip the reference comparison step")
    root, args = parse_root(parser)

    out = root / "results" / "reproduced"
    ws = out / "workspace"
    logs = out / "logs"
    regen = root / "figures" / "regenerated"
    for d in (ws, logs, out / "figure_data", out / "benchmark", out / "tables", regen):
        if d.exists():
            shutil.rmtree(d)
    logs.mkdir(parents=True)
    shutil.copytree(root / "workflow", ws, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    # remove any stray generated artifacts so the replay starts from sources only
    for p in list(ws.rglob("*")):
        if p.is_file() and p.suffix.lower() in {".csv", ".npz", ".png", ".pdf", ".svg", ".json", ".log"}:
            p.unlink()

    manifest = {"package_version": read_version(root),
                "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "environment": _versions(), "stages": []}
    failed = False

    rc, dt = _run([sys.executable, "build_all_figures.py"], ws, logs / "01_build_all_figures.log")
    manifest["stages"].append({"stage": "workflow/build_all_figures.py (stages 1-4)", "exit_code": rc,
                               "seconds": round(dt, 2), "log": "results/reproduced/logs/01_build_all_figures.log"})
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] build_all_figures.py  ({dt:.1f} s)")
    failed |= rc != 0

    for k, (folder, script, purpose) in enumerate(EXTRA_STAGES, start=2):
        log = logs / f"{k:02d}_{Path(script).stem}.log"
        rc, dt = _run([sys.executable, script], ws / folder, log)
        manifest["stages"].append({"stage": f"workflow/{folder}/{script}", "purpose": purpose, "exit_code": rc,
                                   "seconds": round(dt, 2), "log": f"results/reproduced/logs/{log.name}"})
        print(f"[{'PASS' if rc == 0 else 'FAIL'}] {folder}/{script}  ({dt:.1f} s)")
        failed |= rc != 0

    # collect numerical artifacts
    for csv in sorted(ws.glob("fig0*/*.csv")):
        dst = out / "figure_data" / csv.parent.name / csv.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(csv, dst)
    npz = ws / "code" / "outputs" / "bench_arrays.npz"
    if npz.is_file():
        (out / "benchmark").mkdir(parents=True, exist_ok=True)
        shutil.copy2(npz, out / "benchmark" / "bench_arrays.npz")
    sens = ws / "code" / "outputs" / "sensitivity_ms.csv"
    if sens.is_file():
        (out / "tables").mkdir(parents=True, exist_ok=True)
        shutil.copy2(sens, out / "tables" / "table2_sensitivity_ms.csv")
    vr = ws / "validation_report.json"
    if vr.is_file():
        shutil.copy2(vr, out / "canonical_validation_report.json")
    regen.mkdir(parents=True, exist_ok=True)
    for fig in sorted(ws.glob("fig0*/*")):
        if fig.suffix.lower() in {".png", ".pdf", ".svg"}:
            shutil.copy2(fig, regen / fig.name)

    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    manifest["all_stages_passed"] = not failed
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Run manifest: results/reproduced/run_manifest.json")

    if failed:
        print("REPRODUCTION: FAIL (a workflow stage returned a non-zero exit code)")
        return 1
    if args.no_compare:
        print("REPRODUCTION: stages PASS (comparison skipped by request)")
        return 0
    rc = subprocess.run([sys.executable, str(root / "python" / "compare_reproduced_results.py"),
                         "--root", str(root)]).returncode
    return rc


if __name__ == "__main__":
    sys.exit(main())
