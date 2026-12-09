"""
Structural, metadata and public-release-hygiene validation of the repository.

Checks (each reported PASS/FAIL; any FAIL -> exit status 1)
  S1  required files exist and are non-empty
  S2  version string is identical in VERSION, CITATION.cff, citation.bib,
      README.md, CHANGELOG.md and docs/GITHUB_RELEASE_NOTES.md
  S3  network data mirrors describe connected radial trees with the expected
      bus/branch counts; load and profile tables are complete and non-negative
  S4  frozen reference tables are readable, non-empty and have unique headers
  S5  manuscript-anchor table: required columns, unique ids, known comparisons
  S6  data mirrors are byte-identical to what the canonical modules generate
  S7  every script referenced by .github/workflows/*.yml exists
  S8  relative links in Markdown files resolve to existing files
  S9  no file exceeds the GitHub web-upload limit (25 MiB) or 100 MiB
  S10 no private absolute paths, credentials or key material in text files
  S11 frozen references are not inside any directory a replay writes to
"""
from __future__ import annotations

import csv
import re
import subprocess
import sys
from collections import deque
from pathlib import Path

from _common import make_parser, parse_root, read_version

REQUIRED = [
    "README.md", "CITATION.cff", "citation.bib", "CHANGELOG.md", "VERSION", "LICENSE", "LICENSE-CC-BY-4.0.md", "LICENSE_NOTICE.md",
    ".gitignore", ".gitattributes", "requirements.txt",
    "environment/ENVIRONMENT.md", "environment/requirements-lock.txt",
    "config/study_settings.json", "config/experiments.json",
    "data/README.md", "data/published/manuscript_anchors.csv",
    "data/network/ieee33_branches.csv", "data/network/ieee33_bus_loads.csv",
    "data/network/ieee69_branches.csv", "data/network/ieee69_bus_loads.csv",
    "data/profiles/background_load_profile_24h.csv", "data/profiles/evcs_station_utilisation.csv",
    "workflow/README.md", "workflow/build_all_figures.py", "workflow/validate_package.py",
    "workflow/code/csac_engine.py", "workflow/code/fbs_solver.py",
    "workflow/code/ieee33_data.py", "workflow/code/ieee69_data.py",
    "results/reference/README.md", "results/reference/benchmark/bench_arrays.npz",
    "figures/README.md",
    "python/reproduce.py", "python/compare_reproduced_results.py", "python/verify_checksums.py",
    "python/validate_manuscript_anchors.py", "python/generate_checksums.py",
    "checksums/REFERENCE_SHA256SUMS.txt", "checksums/FILE_INVENTORY.csv",
    "docs/REPRODUCIBILITY.md", "docs/PAPER_TO_CODE_MAP.md", "docs/NUMERICAL_LINEAGE.md",
    "docs/DATA_DICTIONARY.md", "docs/PROVENANCE_AND_EXCLUSIONS.md", "docs/VALIDATION_PROTOCOL.md",
    "docs/KNOWN_LIMITATIONS.md", "docs/DISCREPANCY_REGISTER.md", "docs/PUBLICATION_METADATA.md",
    "docs/GITHUB_RELEASE_NOTES.md", "docs/GITHUB_RELEASE_CHECKLIST.md",
    ".github/workflows/validate.yml",
]
TEXT_SUFFIXES = {".py", ".md", ".csv", ".json", ".txt", ".yml", ".yaml", ".cff", ".bib", ".toml", ".cfg", ""}
PRIVATE_PATTERNS = [
    (re.compile(r"[A-Za-z]:\\Users\\", re.I), "Windows user path"),
    (re.compile(r"/Users/[A-Za-z]"), "macOS user path"),
    (re.compile(r"/home/[a-z]"), "Linux home path"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"(?i)(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"]{6,}"), "credential-like assignment"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub token"),
]
# The canonical 2026-09-12 build log records the build sandbox path (/home/claude/...);
# it is preserved verbatim as an execution record and contains no personal data.
PATH_ALLOWLIST = {"results/reference/canonical_build/clean_build_log_2026-09-12.txt"}


class Report:
    def __init__(self):
        self.rows: list[tuple[str, bool, str]] = []

    def add(self, cid, ok, detail=""):
        self.rows.append((cid, bool(ok), detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {cid} {detail}")


def tracked_files(root: Path):
    for p in root.rglob("*"):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if rel.startswith((".git/", "results/reproduced/", "figures/regenerated/")) or "__pycache__" in rel:
                continue
            yield rel, p


def check_radial(root: Path, tag: str, nb: int):
    br = list(csv.DictReader(open(root / f"data/network/{tag}_branches.csv", encoding="utf-8")))
    ld = list(csv.DictReader(open(root / f"data/network/{tag}_bus_loads.csv", encoding="utf-8")))
    buses = {int(r["bus"]) for r in ld}
    adj = {b: [] for b in buses}
    for r in br:
        f, t = int(r["from_bus"]), int(r["to_bus"])
        if f not in buses or t not in buses:
            return False, f"{tag}: branch endpoint not a bus"
        adj[f].append(t); adj[t].append(f)
    seen, q = {1}, deque([1])
    while q:
        u = q.popleft()
        for w in adj[u]:
            if w not in seen:
                seen.add(w); q.append(w)
    neg = [r for r in ld if float(r["p_peak_kw"]) < 0 or float(r["q_peak_kvar"]) < 0]
    pos = [r for r in br if float(r["r_ohm"]) <= 0 or float(r["s_max_mva"]) <= 0]
    ok = len(ld) == nb and len(br) == nb - 1 and len(seen) == nb and not neg and not pos
    return ok, f"{tag}: {len(ld)} buses, {len(br)} branches, connected={len(seen) == nb}, A7 nonneg loads={not neg}"


def main() -> int:
    parser = make_parser("Structural and metadata validation of the repository.")
    root, _ = parse_root(parser)
    R = Report()
    ver = read_version(root)

    missing = [f for f in REQUIRED if not (root / f).is_file() or (root / f).stat().st_size == 0]
    R.add("S1 required files", not missing, f"({len(REQUIRED) - len(missing)}/{len(REQUIRED)})" +
          (f" missing/empty: {missing}" if missing else ""))

    probs = []
    if not re.fullmatch(r"\d+\.\d+\.\d+", ver):
        probs.append("VERSION is not MAJOR.MINOR.PATCH")
    checks = {"CITATION.cff": rf'^version:\s*"?{re.escape(ver)}"?\s*$', "citation.bib": rf"version\s*=\s*\{{{re.escape(ver)}\}}",
              "README.md": rf"v{re.escape(ver)}", "CHANGELOG.md": rf"\[{re.escape(ver)}\]",
              "docs/GITHUB_RELEASE_NOTES.md": rf"v{re.escape(ver)}"}
    for f, pat in checks.items():
        p = root / f
        if not p.is_file() or not re.search(pat, p.read_text(encoding="utf-8"), re.M):
            probs.append(f"{f} does not state version {ver}")
    R.add("S2 version consistency", not probs, f"(v{ver})" + (f" {probs}" if probs else ""))

    try:
        res = [check_radial(root, "ieee33", 33), check_radial(root, "ieee69", 69)]
        prof = list(csv.DictReader(open(root / "data/profiles/background_load_profile_24h.csv", encoding="utf-8")))
        okp = len(prof) == 24 and all(0 < float(r["load_multiplier_alpha"]) <= 1.0 for r in prof)
        R.add("S3 input-data invariants", all(o for o, _ in res) and okp,
              "; ".join(m for _, m in res) + f"; 24-h profile complete={okp}")
    except Exception as e:  # noqa: BLE001
        R.add("S3 input-data invariants", False, repr(e))

    bad = []
    refs = sorted((root / "results/reference/figure_data").glob("fig0*/*.csv"))
    for p in refs:
        rows = list(csv.reader(open(p, encoding="utf-8", newline="")))
        if len(rows) < 2 or len(set(rows[0])) != len(rows[0]) or any(len(r) != len(rows[0]) for r in rows):
            bad.append(p.name)
    R.add("S4 reference tables readable", refs and not bad, f"({len(refs)} tables)" + (f" bad: {bad}" if bad else ""))

    try:
        rows = list(csv.DictReader(open(root / "data/published/manuscript_anchors.csv", encoding="utf-8")))
        need = {"anchor_id", "paper_item", "manuscript_location", "quantity", "quantity_key", "expected",
                "unit", "printed_decimals", "comparison", "notes"}
        ids = [r["anchor_id"] for r in rows]
        okc = need <= set(rows[0].keys()) and len(set(ids)) == len(ids) and \
            all(r["comparison"] in {"num", "exact", "lt", "ge"} for r in rows) and \
            all(r["printed_decimals"].isdigit() for r in rows if r["comparison"] == "num")
        R.add("S5 manuscript-anchor table", okc, f"({len(rows)} anchors)")
    except Exception as e:  # noqa: BLE001
        R.add("S5 manuscript-anchor table", False, repr(e))

    rc = subprocess.run([sys.executable, str(root / "python/export_network_data.py"), "--root", str(root), "--check"],
                        capture_output=True, text=True)
    R.add("S6 data mirrors == canonical modules", rc.returncode == 0, rc.stdout.strip().splitlines()[-1] if rc.stdout else rc.stderr[-200:])

    wf_missing = []
    for wf in sorted((root / ".github/workflows").glob("*.yml")):
        txt = wf.read_text(encoding="utf-8")
        for m in re.finditer(r"\b((?:python|tests|workflow)/[\w./-]+\.py|requirements\.txt|environment/[\w.-]+\.txt)", txt):
            if not (root / m.group(1)).exists():
                wf_missing.append(f"{wf.name}: {m.group(1)}")
    R.add("S7 workflow references exist", not wf_missing, ", ".join(wf_missing))

    broken = []
    for rel, p in tracked_files(root):
        if p.suffix == ".md":
            for m in re.finditer(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", p.read_text(encoding="utf-8")):
                tgt = m.group(1)
                if re.match(r"^[a-z]+://|^mailto:", tgt):
                    continue
                if not (p.parent / tgt).resolve().exists():
                    broken.append(f"{rel} -> {tgt}")
    R.add("S8 internal Markdown links", not broken, (f"broken: {broken[:8]}" if broken else ""))

    big = [(rel, p.stat().st_size) for rel, p in tracked_files(root) if p.stat().st_size > 25 * 1024 * 1024]
    largest = max(((p.stat().st_size, rel) for rel, p in tracked_files(root)), default=(0, ""))
    R.add("S9 file-size limits", not big, f"largest: {largest[1]} ({largest[0] / 1024:.0f} KiB)")

    leaks = []
    for rel, p in tracked_files(root):
        if p.suffix.lower() not in TEXT_SUFFIXES or rel in PATH_ALLOWLIST or rel == "python/validate_repository.py":
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat, what in PRIVATE_PATTERNS:
            if pat.search(txt):
                leaks.append(f"{rel}: {what}")
    R.add("S10 no private paths / credentials", not leaks, "; ".join(leaks[:8]))

    gi_lines = [ln.strip() for ln in (root / ".gitignore").read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.lstrip().startswith("#")] if (root / ".gitignore").is_file() else []
    sep = ("results/reproduced/" in gi_lines and "figures/regenerated/" in gi_lines
           and not any(ln.startswith(("results/reference", "figures/reference", "workflow/code/*.py")) for ln in gi_lines))
    R.add("S11 reference/replay separation", sep, "replay writes only to results/reproduced/ and figures/regenerated/")

    n_fail = sum(1 for _, ok, _ in R.rows if not ok)
    print(f"REPOSITORY VALIDATION: {'PASS' if n_fail == 0 else 'FAIL'} ({len(R.rows) - n_fail}/{len(R.rows)})")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
