"""
Forward-Backward Sweep (FBS) AC Power Flow
===========================================
For radial distribution feeders.
Used as AC validation layer for CSAC framework.

Algorithm:
  1. Initialize all bus voltages to V0
  2. Backward sweep: compute branch currents from load end to source
  3. Forward sweep: update bus voltages from source to load end
  4. Repeat until convergence (|dV| < tolerance)

Injection convention:
  Load   : P > 0, Q > 0  (consuming)
  BESS charging : P > 0, Q = 0  (unity PF, consuming from feeder)

Returns per-bus voltage magnitude and angle, per-branch power flows.
"""

import numpy as np
from collections import defaultdict, deque


class FBSConvergenceError(RuntimeError):
    """Raised when the forward-backward sweep fails to converge (strict mode)."""


def fbs_power_flow(branch_data, bus_load_mw, bus_load_mvar,
                   slack_bus=1, v_slack=1.02, s_base_mva=10.0,
                   v_base_kv=12.66, tol=1e-6, max_iter=50, strict=True):
    """
    Forward-Backward Sweep AC power flow.

    Parameters
    ----------
    branch_data : np.ndarray  [from, to, R_pu, X_pu, S_max_pu]
    bus_load_mw  : dict  {bus: P_MW}   total injection at bus (load + BESS)
    bus_load_mvar: dict  {bus: Q_MVAr}
    slack_bus    : int   slack bus number (voltage reference)
    v_slack      : float slack bus voltage magnitude (pu)
    s_base_mva   : float system MVA base
    v_base_kv    : float line voltage base (kV)
    tol          : float convergence tolerance on voltage magnitude (pu)
    max_iter     : int   maximum iterations

    Returns
    -------
    dict with:
        V_mag   : {bus: voltage magnitude pu}
        V_ang   : {bus: voltage angle rad}
        P_branch: {branch_idx: MW from→to}
        Q_branch: {branch_idx: MVAr from→to}
        S_branch: {branch_idx: MVA apparent}
        converged: bool
        n_iter   : int
    """
    # ── Build topology ────────────────────────────────────────────
    n_branch = branch_data.shape[0]
    adj = defaultdict(list)
    for k, row in enumerate(branch_data):
        fb, tb = int(row[0]), int(row[1])
        adj[fb].append((tb, k))
        adj[tb].append((fb, k))

    # BFS tree
    parent      = {slack_bus: None}
    parent_edge = {slack_bus: None}
    children    = defaultdict(list)
    visited     = {slack_bus}
    order       = [slack_bus]          # BFS order (root first)
    queue       = deque([slack_bus])
    while queue:
        node = queue.popleft()
        for nb, eidx in adj[node]:
            if nb not in visited:
                visited.add(nb)
                parent[nb]      = node
                parent_edge[nb] = eidx
                children[node].append(nb)
                queue.append(nb)
                order.append(nb)

    all_buses = sorted(visited)

    # ── Complex impedance per branch ─────────────────────────────
    Z = {}
    for k, row in enumerate(branch_data):
        Z[k] = complex(row[2], row[3])   # R + jX  (pu)

    # ── Convert loads to pu complex power ────────────────────────
    S_load = {}
    for bus in all_buses:
        P = bus_load_mw.get(bus, 0.0)   / s_base_mva
        Q = bus_load_mvar.get(bus, 0.0) / s_base_mva
        S_load[bus] = complex(P, Q)

    # ── Initialise voltages ───────────────────────────────────────
    V = {bus: complex(v_slack, 0.0) for bus in all_buses}

    converged = False
    n_iter    = 0

    for iteration in range(max_iter):
        V_prev = dict(V)

        # ── Backward sweep: branch currents leaf → root ───────────
        I_branch = {}   # branch_idx → complex current (from parent to child)
        S_branch = {}   # branch_idx → complex power at sending end

        # Process in reverse BFS order (leaves first)
        for bus in reversed(order):
            if bus == slack_bus:
                continue
            eidx = parent_edge[bus]
            par  = parent[bus]

            # Sum of apparent power needed at this bus:
            # own load + power sent to children (including branch losses)
            S_needed = S_load[bus]
            for child in children[bus]:
                ce = parent_edge[child]
                if ce in S_branch:
                    S_needed += S_branch[ce]   # power injected into child branch

            # Current injected from parent branch
            I_branch[eidx] = np.conj(S_needed / V[bus])
            # Power flow at sending end (parent side) = S_needed + losses
            S_branch[eidx] = S_needed + Z[eidx] * abs(I_branch[eidx])**2

        # ── Forward sweep: update voltages root → leaves ──────────
        for bus in order:
            if bus == slack_bus:
                V[bus] = complex(v_slack, 0.0)
                continue
            eidx = parent_edge[bus]
            par  = parent[bus]
            V[bus] = V[par] - Z[eidx] * I_branch[eidx]

        # ── Check convergence (NaN-aware) ─────────────────────────
        # NaN comparisons return False, which would silently zero max_dV
        # and report spurious convergence on a diverged solution.
        diffs = [abs(abs(V[b]) - abs(V_prev[b])) for b in all_buses]
        finite = all(np.isfinite(d) for d in diffs) and \
                 all(np.isfinite(V[b]) for b in all_buses)
        n_iter = iteration + 1
        if not finite:
            converged = False
            break                      # numerical divergence — stop iterating
        max_dV = max(diffs)
        if max_dV < tol:
            converged = True
            break

    if strict and not converged:
        raise FBSConvergenceError(
            f"FBS did not converge in {max_iter} iterations "
            f"(slack={slack_bus}, v_slack={v_slack}); "
            f"pass strict=False to obtain the unconverged state.")

    # ── Extract results ───────────────────────────────────────────
    V_mag = {b: abs(V[b]) for b in all_buses}
    V_ang = {b: np.angle(V[b]) for b in all_buses}

    P_br, Q_br, S_br = {}, {}, {}
    for k, row in enumerate(branch_data):
        fb, tb = int(row[0]), int(row[1])
        if k in S_branch:
            P_br[k] = S_branch[k].real * s_base_mva
            Q_br[k] = S_branch[k].imag * s_base_mva
            S_br[k] = abs(S_branch[k])  * s_base_mva
        else:
            P_br[k] = Q_br[k] = S_br[k] = 0.0

    return {
        "V_mag":    V_mag,
        "V_ang":    V_ang,
        "P_branch": P_br,
        "Q_branch": Q_br,
        "S_branch": S_br,
        "converged": converged,
        "n_iter":    n_iter,
        "all_buses": all_buses,
    }
