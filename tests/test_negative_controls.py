"""
Negative (and matching positive) controls for every validator.

Each test copies the repository into a disposable temporary directory, applies
one deliberate corruption, runs the relevant validator against the copy with
``--root`` and requires a NON-ZERO exit status. The untouched copy must pass,
so a validator that always fails is detected as well as one that always passes.
The real repository is never modified.
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", ".git", "reproduced", "regenerated")


def run(script: str, root: Path, *extra) -> int:
    return subprocess.run([sys.executable, str(root / "python" / script), "--root", str(root), *extra],
                          capture_output=True, text=True).returncode


@pytest.fixture()
def repo(tmp_path) -> Path:
    dst = tmp_path / "repo"
    shutil.copytree(ROOT, dst, ignore=IGNORE)
    return dst


def _edit_csv_cell(path: Path, row: int, col: str, new: str):
    rows = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    rows[row][col] = new
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader(); w.writerows(rows)


# ── positive controls ───────────────────────────────────────────────────────
def test_positive_controls_pass(repo):
    assert run("verify_checksums.py", repo) == 0
    assert run("validate_repository.py", repo) == 0
    assert run("validate_manuscript_anchors.py", repo, "--report", "results/validation/tmp.json") == 0


# ── integrity ───────────────────────────────────────────────────────────────
def test_modified_reference_value_fails_checksum(repo):
    _edit_csv_cell(repo / "results/reference/figure_data/fig06/fig06_data.csv", 0, "e_ac_mwh", "3.9")
    assert run("verify_checksums.py", repo) != 0


def test_crlf_conversion_fails_checksum(repo):
    p = repo / "workflow/code/csac_engine.py"
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert run("verify_checksums.py", repo) != 0


def test_unlisted_file_in_protected_scope_fails_coverage(repo):
    (repo / "workflow/code/untracked_helper.py").write_text("x = 1\n", encoding="utf-8")
    assert run("verify_checksums.py", repo) != 0


def test_deleted_canonical_file_fails_checksum(repo):
    (repo / "results/reference/benchmark/bench_arrays.npz").unlink()
    assert run("verify_checksums.py", repo) != 0


# ── structure ───────────────────────────────────────────────────────────────
def test_missing_citation_fails_repository_validation(repo):
    (repo / "CITATION.cff").unlink()
    assert run("validate_repository.py", repo) != 0


def test_version_drift_fails_repository_validation(repo):
    (repo / "VERSION").write_text("1.0.1\n", encoding="utf-8")
    assert run("validate_repository.py", repo) != 0


# ── numerical anchors ───────────────────────────────────────────────────────
def test_altered_manuscript_anchor_fails(repo):
    p = repo / "data/published/manuscript_anchors.csv"
    rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    k = next(i for i, r in enumerate(rows) if r["quantity_key"] == "t2.w8.E_min")
    _edit_csv_cell(p, k, "expected", "2.700")
    assert run("validate_manuscript_anchors.py", repo, "--report", "results/validation/tmp.json") != 0


def test_perturbed_network_data_fails_anchors(repo):
    p = repo / "workflow/code/ieee33_data.py"
    txt = p.read_text(encoding="utf-8")
    assert "(17, 18, 0.7320, 0.5740, 10.0)" in txt
    p.write_text(txt.replace("(17, 18, 0.7320, 0.5740, 10.0)", "(17, 18, 0.7420, 0.5740, 10.0)"), encoding="utf-8")
    assert run("validate_manuscript_anchors.py", repo, "--report", "results/validation/tmp.json") != 0
    assert run("verify_checksums.py", repo) != 0


# ── reproduced-vs-reference comparison ──────────────────────────────────────
def _fake_reproduction(repo: Path):
    ref, new = repo / "results/reference", repo / "results/reproduced"
    shutil.copytree(ref / "figure_data", new / "figure_data")
    (new / "benchmark").mkdir(parents=True)
    shutil.copy2(ref / "benchmark/bench_arrays.npz", new / "benchmark/bench_arrays.npz")
    shutil.copy2(ref / "canonical_build/validation_report_2026-09-12.json", new / "canonical_validation_report.json")


def test_comparison_positive_and_negative(repo):
    _fake_reproduction(repo)
    assert run("compare_reproduced_results.py", repo) == 0
    _edit_csv_cell(repo / "results/reproduced/figure_data/fig02/fig02_panel_a_data.csv", 11, "csac_mwh", "3.618300")
    assert run("compare_reproduced_results.py", repo) != 0


def test_comparison_detects_missing_table(repo):
    _fake_reproduction(repo)
    (repo / "results/reproduced/figure_data/fig03/fig03_data.csv").unlink()
    assert run("compare_reproduced_results.py", repo) != 0


# ── canonical in-workflow validator ─────────────────────────────────────────
def test_canonical_validator_rejects_corrupted_table(repo, tmp_path):
    ws = tmp_path / "ws"
    shutil.copytree(repo / "workflow", ws)
    for p in (repo / "results/reference/figure_data").glob("fig0*/*.csv"):
        shutil.copy2(p, ws / p.parent.name / p.name)
    env_ok = subprocess.run([sys.executable, "validate_package.py"], cwd=ws, capture_output=True, text=True)
    assert env_ok.returncode == 0, env_ok.stdout[-500:]
    _edit_csv_cell(ws / "fig06/fig06_data.csv", 15, "delta_e_percent", "5.00")
    bad = subprocess.run([sys.executable, "validate_package.py"], cwd=ws, capture_output=True, text=True)
    assert bad.returncode != 0
