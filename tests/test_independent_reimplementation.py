"""
N-version check of the closed-form CSAC (Definitions 1-4, Lemmas 1-2, Eqs. 6-10).

A second, matrix-based implementation is written here from the manuscript
equations alone. It reads the language-neutral data mirrors in ``data/`` and
``config/`` (not the canonical Python data modules) and shares no code with
``workflow/code/csac_engine.py``. Agreement to 1e-9 MWh on every candidate bus,
for both feeders, both monitored sets and several operating points, is
evidence that the canonical engine implements the published equations.
"""
from __future__ import annotations

import csv
import json
from collections import deque

import numpy as np
import pytest

from conftest import ROOT


def _load_feeder(tag: str):
    br = list(csv.DictReader(open(ROOT / f"data/network/{tag}_branches.csv", encoding="utf-8")))
    ld = list(csv.DictReader(open(ROOT / f"data/network/{tag}_bus_loads.csv", encoding="utf-8")))
    prof = list(csv.DictReader(open(ROOT / "data/profiles/background_load_profile_24h.csv", encoding="utf-8")))
    cfg = json.load(open(ROOT / "config/study_settings.json", encoding="utf-8"))[tag]
    return br, ld, np.array([float(r["load_multiplier_alpha"]) for r in prof]), cfg


def closed_form_csac(tag: str, lam=1.0, window=None, v0=None, p_b=None, monitored="full"):
    br, ld, alpha, cfg = _load_feeder(tag)
    sb = cfg["s_base_mva"]
    v0 = cfg["v0_pu"] if v0 is None else v0
    p_b = cfg["p_b_mw"] if p_b is None else p_b
    window = cfg["recovery_window_hours"] if window is None else window
    buses = [int(r["bus"]) for r in ld]
    idx = {b: k for k, b in enumerate(buses)}
    nb, nl = len(buses), len(br)
    adj = {b: [] for b in buses}
    for k, r in enumerate(br):
        f, t = int(r["from_bus"]), int(r["to_bus"])
        adj[f].append((t, k)); adj[t].append((f, k))
    slack = cfg["slack_bus"]
    parent_edge = {slack: None}
    parent = {slack: None}
    q = deque([slack])
    while q:
        u = q.popleft()
        for w, k in adj[u]:
            if w not in parent:
                parent[w], parent_edge[w] = u, k
                q.append(w)
    assert len(parent) == nb, "feeder is not connected"
    A = np.zeros((nb, nl))                      # A[m, k] = 1 if branch k lies on the root path of bus m
    for b in buses:
        cur = b
        while parent_edge[cur] is not None:
            A[idx[b], parent_edge[cur]] = 1.0
            cur = parent[cur]
    r = np.array([float(x["r_pu"]) for x in br]); x = np.array([float(x_["x_pu"]) for x_ in br])
    smax = np.array([float(x_["s_max_mva"]) for x_ in br]) / sb
    p0 = np.array([float(x_["p_peak_kw"]) for x_ in ld]) / 1000.0 / sb
    q0 = np.array([float(x_["q_peak_kvar"]) for x_ in ld]) / 1000.0 / sb
    rcom = A @ np.diag(r) @ A.T                  # Definition 1: R_com(m, i)
    s_tr = cfg["transformer_rating_mva"] / sb
    vmin2 = cfg["v_min_pu"] ** 2
    cands = [b for b in buses if b != slack]
    E = np.zeros(len(cands))
    for t in window:
        p, qq = p0 * alpha[t] * lam, q0 * alpha[t] * lam
        P, Q = A.T @ p, A.T @ qq                  # Eq. (1): lossless downstream sums
        v = v0 ** 2 - 2.0 * A @ (r * P + x * Q)   # Eq. (2)
        p_tr = np.sqrt(max(s_tr ** 2 - qq.sum() ** 2, 0.0)) - p.sum()
        for ci, b in enumerate(cands):
            i = idx[b]
            if monitored == "full":
                mon = [m for m in range(nb) if buses[m] != slack and rcom[m, i] > 0]
            else:
                mon = [i]
            p_volt = min((v[m] - vmin2) / (2.0 * rcom[m, i]) for m in mon)       # Eq. (6)
            on_path = np.nonzero(A[i])[0]
            p_th = min(np.sqrt(max(smax[k] ** 2 - Q[k] ** 2, 0.0)) - P[k] for k in on_path)  # Eq. (7)
            p_abs = max(0.0, min(p_volt, p_th, p_tr, p_b / sb))                  # Eq. (9)
            E[ci] += cfg["eta_c"] * p_abs * sb                                     # Eq. (10), dt = 1 h
    return dict(zip(cands, E))


def engine_csac(tag, lam=1.0, window=None, v0=None, p_b=None, monitored="full"):
    import importlib
    d = importlib.import_module("ieee33_data" if tag == "ieee33" else "ieee69_data")
    from csac_engine import run_csac
    res = run_csac(d.BRANCH_DATA, d.BUS_LOAD_KW, d.ALPHA * lam, window or d.OMEGA_REC, d.S_BASE_MVA,
                   d.V0_PU if v0 is None else v0, d.V_MIN_PU, d.S_TR_MAX_PU,
                   d.P_B_MAX_MW if p_b is None else p_b, d.ETA_C, d.SLACK_BUS, monitored_set=monitored)
    return {b: float(res["E_CSAC_mwh"][res["cand_idx"][b]]) for b in res["candidate_buses"]}


CASES = [
    ("ieee33", dict()),
    ("ieee33", dict(lam=1.15)),
    ("ieee33", dict(lam=0.70)),
    ("ieee33", dict(p_b=1.00)),
    ("ieee33", dict(p_b=0.25)),
    ("ieee33", dict(window=[22, 23, 0, 1, 2, 3, 4, 5, 6, 7])),
    ("ieee69", dict()),
    ("ieee69", dict(lam=1.2)),
]


@pytest.mark.parametrize("monitored", ["full", "candidate"])
@pytest.mark.parametrize("tag,kw", CASES)
def test_reimplementation_matches_engine(tag, kw, monitored):
    a = closed_form_csac(tag, monitored=monitored, **kw)
    b = engine_csac(tag, monitored=monitored, **kw)
    assert a.keys() == b.keys()
    worst = max(abs(a[k] - b[k]) for k in a)
    assert worst <= 1e-9, f"max |E_reimpl - E_engine| = {worst:.3e} MWh"


def test_radial_tree_structure():
    for tag, nb in (("ieee33", 33), ("ieee69", 69)):
        br, ld, _, _ = _load_feeder(tag)
        assert len(ld) == nb and len(br) == nb - 1
