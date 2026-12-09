"""
CSAC Engine — Cyclic Storage Absorption Capacity
=================================================
Foundation: radial LinDistFlow (squared-voltage form)
Consistent with Theorem 2 in the paper.

Calculation order (locked):
  Step 1  Data layer
  Step 2  Topology layer  → radial tree, P(i), D(ℓ)
  Step 3  Background state → branch flows, squared voltage
  Step 4  Headroom        → thermal, voltage, transformer, charger
  Step 5  Absorption power
  Step 6  CSAC
  Step 7  Output / checkpoint
"""

import numpy as np
from collections import defaultdict, deque


# ─────────────────────────────────────────────
# STEP 2 — TOPOLOGY LAYER
# ─────────────────────────────────────────────

def build_topology(branch_data, slack_bus=1):
    """
    Build radial tree from branch list.
    Returns:
        children   : dict  bus → list of child buses
        parent     : dict  bus → parent bus (None for slack)
        branch_idx : dict  (from,to) → row index in branch_data
        path       : dict  bus → ordered list of branch-row indices
                           from slack toward bus  (P(i))
        downstream : dict  branch_row_idx → set of downstream buses (D(ℓ))
    """
    n_branch = branch_data.shape[0]
    adj = defaultdict(list)          # adjacency: bus → [(neighbor, branch_idx)]
    for k, row in enumerate(branch_data):
        fb, tb = int(row[0]), int(row[1])
        adj[fb].append((tb, k))
        adj[tb].append((fb, k))

    # BFS from slack to build directed tree
    parent      = {slack_bus: None}
    parent_edge = {slack_bus: None}   # edge index from parent
    children    = defaultdict(list)
    visited     = {slack_bus}
    queue       = deque([slack_bus])

    while queue:
        node = queue.popleft()
        for neighbor, eidx in adj[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor]      = node
                parent_edge[neighbor] = eidx
                children[node].append(neighbor)
                queue.append(neighbor)

    all_buses = sorted(visited)

    # Path P(i): ordered branch indices from slack → bus i
    path = {}
    for bus in all_buses:
        p = []
        cur = bus
        while parent_edge[cur] is not None:
            p.append(parent_edge[cur])
            cur = parent[cur]
        p.reverse()
        path[bus] = p          # empty for slack bus

    # Downstream set D(ℓ): buses supplied through branch ℓ
    # Branch ℓ connects parent→child; downstream = subtree rooted at child
    downstream = {}
    for k, row in enumerate(branch_data):
        fb, tb = int(row[0]), int(row[1])
        # child end is tb if parent[tb]==fb, else fb
        if parent.get(tb) == fb:
            child = tb
        elif parent.get(fb) == tb:
            child = fb
        else:
            # shouldn't happen in radial tree
            child = tb

        # collect subtree via BFS from child
        sub = set()
        q2  = deque([child])
        while q2:
            n = q2.popleft()
            sub.add(n)
            for c in children[n]:
                q2.append(c)
        downstream[k] = sub

    return children, parent, path, downstream, all_buses


# ─────────────────────────────────────────────
# STEP 3 — BACKGROUND STATE
# ─────────────────────────────────────────────

def compute_background_state(branch_data, bus_load_pu, alpha, path,
                              downstream, all_buses, v0_sq, slack_bus=1):
    """
    For each hour t, compute:
      P_branch[ℓ, t], Q_branch[ℓ, t]  — background branch active/reactive flow
      v_sq[i, t]                        — squared background voltage at bus i

    Returns arrays indexed [branch/bus index, hour].
    bus_load_pu: array [n_bus, 2] columns = [P_pu, Q_pu] at peak (alpha=1)
    alpha: length-24 vector
    """
    n_branch = branch_data.shape[0]
    n_bus    = len(all_buses)
    n_hour   = len(alpha)

    bus_index = {b: i for i, b in enumerate(all_buses)}   # bus → array row

    # Hourly loads per bus [n_bus x 24]
    P_bus = np.outer(bus_load_pu[:, 0], alpha)   # shape [n_bus, 24]
    Q_bus = np.outer(bus_load_pu[:, 1], alpha)

    # Background branch flows [n_branch x 24]
    P_branch = np.zeros((n_branch, n_hour))
    Q_branch = np.zeros((n_branch, n_hour))
    for k in range(n_branch):
        ds = downstream[k]
        for b in ds:
            bi = bus_index[b]
            P_branch[k] += P_bus[bi]
            Q_branch[k] += Q_bus[bi]

    # Squared background voltage at each bus [n_bus x 24]
    v_sq = np.ones((n_bus, n_hour)) * v0_sq
    for bus in all_buses:
        if bus == slack_bus:
            continue
        bi = bus_index[bus]
        v_sq[bi] = v0_sq
        for eidx in path[bus]:
            r = branch_data[eidx, 2]
            x = branch_data[eidx, 3]
            v_sq[bi] -= 2.0 * (r * P_branch[eidx] + x * Q_branch[eidx])

    return P_branch, Q_branch, v_sq, bus_index, P_bus, Q_bus


# ─────────────────────────────────────────────
# STEP 4 — HEADROOM
# ─────────────────────────────────────────────

def compute_voltage_headroom_ms(branch_data, v_sq, bus_index, path,
                                omega_rec, all_buses, slack_bus, v_min_sq,
                                candidate_buses, cand_idx):
    """
    Full monitored-set voltage headroom (Lemma 1):
      P_volt_MS[i,t] = min over monitors m with R_com(m,i) > 0 of
                       (v_m,t^bg - v_min^2) / (2 * R_com(m,i)),
      R_com(m,i) = sum of r over P(m) ∩ P(i).
    Exact within the LinDistFlow screening model. Returns the headroom
    array [n_cand x n_rec] (pu) and binding_monitor [n_cand x n_rec]
    (bus id of the binding monitor).
    """
    n_cand, n_rec = len(candidate_buses), len(omega_rec)
    path_set = {b: set(path[b]) for b in all_buses}
    r_br = {k: branch_data[k, 2] for k in range(branch_data.shape[0])}
    P_volt = np.full((n_cand, n_rec), np.inf)
    binding_monitor = np.zeros((n_cand, n_rec), dtype=int)
    for i_bus in candidate_buses:
        ci = cand_idx[i_bus]
        for m_bus in all_buses:
            if m_bus == slack_bus:
                continue
            Rcom = sum(r_br[k] for k in (path_set[m_bus] & path_set[i_bus]))
            if Rcom <= 0:
                continue
            mi = bus_index[m_bus]
            for j, t in enumerate(omega_rec):
                h = (v_sq[mi, t] - v_min_sq) / (2.0 * Rcom)
                if h < P_volt[ci, j]:
                    P_volt[ci, j] = h
                    binding_monitor[ci, j] = m_bus
    return P_volt, binding_monitor


def compute_headroom(branch_data, P_branch, Q_branch, v_sq, bus_index,
                     path, omega_rec, all_buses, slack_bus,
                     v_min_sq, s_tr_max_pu, p_b_max_pu,
                     P_bus_total, Q_bus_total):
    """
    Compute per-bus, per-recovery-hour headroom.
    Returns dict of arrays shaped [n_candidate_bus x len(omega_rec)].

    Assumptions (locked):
      - BESS charging at unity power factor → ΔQ = 0 on path
      - Single-source radial → transformer headroom same for all buses at time t
    """
    candidate_buses = [b for b in all_buses if b != slack_bus]
    n_cand   = len(candidate_buses)
    n_rec    = len(omega_rec)
    cand_idx = {b: i for i, b in enumerate(candidate_buses)}

    P_th   = np.zeros((n_cand, n_rec))
    P_volt = np.zeros((n_cand, n_rec))
    P_tr   = np.zeros((n_cand, n_rec))
    P_B    = np.full((n_cand, n_rec), p_b_max_pu)

    # Source/transformer: total load on feeder at each recovery hour
    P_tr_bg = np.array([P_bus_total[t] for t in omega_rec])   # shape [n_rec]
    Q_tr_bg = np.array([Q_bus_total[t] for t in omega_rec])

    # Transformer headroom — same for all buses, per recovery hour
    s_tr_max_sq = s_tr_max_pu ** 2
    p_tr_vec = np.sqrt(np.maximum(s_tr_max_sq - Q_tr_bg**2, 0.0)) - P_tr_bg

    for bus in candidate_buses:
        ci = cand_idx[bus]
        bi = bus_index[bus]
        p_path = path[bus]

        # Sum of r along path (for voltage headroom denominator)
        sum_r = sum(branch_data[eidx, 2] for eidx in p_path)
        if sum_r == 0:
            sum_r = 1e-9   # guard for bus 1 (not candidate)

        for j, t in enumerate(omega_rec):
            # ── Thermal headroom ──────────────────────────────
            th_vals = []
            for eidx in p_path:
                s_max  = branch_data[eidx, 4]
                p_bg   = P_branch[eidx, t]
                q_bg   = Q_branch[eidx, t]
                margin = np.sqrt(max(s_max**2 - q_bg**2, 0.0)) - p_bg
                th_vals.append(margin)
            P_th[ci, j] = min(th_vals) if th_vals else s_tr_max_pu

            # ── Voltage headroom ─────────────────────────────
            v_bg = v_sq[bi, t]
            P_volt[ci, j] = (v_bg - v_min_sq) / (2.0 * sum_r)

            # ── Transformer headroom ─────────────────────────
            P_tr[ci, j] = p_tr_vec[j]

    return P_th, P_volt, P_tr, P_B, candidate_buses, cand_idx


# ─────────────────────────────────────────────
# STEP 5-6 — ABSORPTION POWER & CSAC
# ─────────────────────────────────────────────

def compute_csac(P_th, P_volt, P_tr, P_B, eta_c, delta_t=1.0):
    """
    P_abs[i,t] = max(0, min(P_th, P_volt, P_tr, P_B))
    E_CSAC[i]  = sum_t  eta_c * P_abs[i,t] * delta_t
    Returns P_abs [n_cand x n_rec], E_CSAC [n_cand], limiting_constraint [n_cand x n_rec]
    """
    stack = np.stack([P_th, P_volt, P_tr, P_B], axis=-1)   # [n_cand, n_rec, 4]
    P_abs = np.maximum(0.0, np.min(stack, axis=-1))         # [n_cand, n_rec]

    # Identify binding constraint (0=thermal,1=voltage,2=transformer,3=charger)
    binding = np.argmin(stack, axis=-1)
    # Where P_abs is 0 due to negative headroom, mark as 'infeasible' = 4
    binding[P_abs == 0] = 4

    E_CSAC = np.sum(eta_c * P_abs * delta_t, axis=1)        # [n_cand]

    return P_abs, E_CSAC, binding


# ─────────────────────────────────────────────
# MAIN RUNNER
# ─────────────────────────────────────────────

def run_csac(branch_data, bus_load_kw, alpha, omega_rec,
             s_base_mva, v0_pu, v_min_pu, s_tr_max_pu,
             p_b_max_mw, eta_c, slack_bus=1, monitored_set="full"):
    """
    Full CSAC calculation pipeline.
    monitored_set:
      "full"      — voltage constraints monitored at every non-slack bus
                    (primary definition; exact within LinDistFlow, Lemma 1);
      "candidate" — voltage monitored at the candidate bus only
                    (upper-bound relaxation, Corollary 1; diagnostic use).
    Returns results dict with all intermediate quantities, including
    P_volt_mw for the selected mode, P_volt_path_mw (relaxation) and,
    in "full" mode, binding_monitor [n_cand x n_rec].
    """
    # ── unit conversion ──────────────────────────────────────────
    P0_pu = bus_load_kw[:, 1] / 1000.0 / s_base_mva   # kW → pu
    Q0_pu = bus_load_kw[:, 2] / 1000.0 / s_base_mva
    bus_load_pu = np.column_stack([P0_pu, Q0_pu])

    p_b_max_pu = p_b_max_mw / s_base_mva
    v0_sq      = v0_pu ** 2
    v_min_sq   = v_min_pu ** 2

    # Step 2: topology
    children, parent, path, downstream, all_buses = build_topology(
        branch_data, slack_bus)

    # Step 3: background state
    P_branch, Q_branch, v_sq, bus_index, P_bus, Q_bus = compute_background_state(
        branch_data, bus_load_pu, alpha, path,
        downstream, all_buses, v0_sq, slack_bus)

    # Total feeder load per hour (for transformer headroom)
    P_bus_total = np.sum(P_bus, axis=0)   # [24]
    Q_bus_total = np.sum(Q_bus, axis=0)

    # Step 4: headroom
    P_th, P_volt, P_tr, P_B, candidate_buses, cand_idx = compute_headroom(
        branch_data, P_branch, Q_branch, v_sq, bus_index,
        path, omega_rec, all_buses, slack_bus,
        v_min_sq, s_tr_max_pu, p_b_max_pu,
        P_bus_total, Q_bus_total)

    # Path-based voltage term is retained as the relaxation diagnostic
    P_volt_path = P_volt.copy()
    binding_monitor = None
    if monitored_set == "full":
        P_volt, binding_monitor = compute_voltage_headroom_ms(
            branch_data, v_sq, bus_index, path, omega_rec,
            all_buses, slack_bus, v_min_sq, candidate_buses, cand_idx)
    elif monitored_set != "candidate":
        raise ValueError(f"monitored_set must be 'full' or 'candidate', "
                         f"got {monitored_set!r}")

    # Steps 5-6: CSAC
    P_abs, E_CSAC_pu, binding = compute_csac(P_th, P_volt, P_tr, P_B, eta_c)

    # Convert to MW / MWh
    E_CSAC_mwh = E_CSAC_pu * s_base_mva
    P_abs_mw   = P_abs * s_base_mva
    P_th_mw    = P_th  * s_base_mva
    P_volt_mw  = P_volt * s_base_mva
    P_tr_mw    = P_tr   * s_base_mva
    P_B_mw     = P_B    * s_base_mva

    return {
        "candidate_buses": candidate_buses,
        "E_CSAC_mwh":      E_CSAC_mwh,
        "P_abs_mw":        P_abs_mw,
        "P_th_mw":         P_th_mw,
        "P_volt_mw":       P_volt_mw,
        "P_tr_mw":         P_tr_mw,
        "P_B_mw":          P_B_mw,
        "binding":         binding,
        "v_sq":            v_sq,
        "bus_index":       bus_index,
        "all_buses":       all_buses,
        "omega_rec":       omega_rec,
        "P_branch":        P_branch * s_base_mva,   # MW
        "Q_branch":        Q_branch * s_base_mva,   # MVAr
        "cand_idx":        cand_idx,
        "path":            path,
        "P_volt_path_mw":  P_volt_path * s_base_mva,
        "binding_monitor": binding_monitor,
        "monitored_set":   monitored_set,
    }


# ─────────────────────────────────────────────
# BACKGROUND FEASIBILITY GATE
# ─────────────────────────────────────────────

def background_feasibility_check(res, branch_data, omega_rec, v_min_pu,
                                 s_base_mva):
    """
    Check three background-feasibility conditions BEFORE any BESS charging:
      (1) v^bg_{n,t} >= v_min  for all candidate buses, all recovery hours
      (2) |S^bg_{ℓ,t}| <= S^max_ℓ  for all branches
      (3) Source/transformer not pre-overloaded (checked via P_tr headroom > 0)

    Returns:
        gate_pass   : bool  — True if ALL conditions satisfied everywhere
        report      : dict  — per-condition violation percentages
    """
    v_min_sq    = v_min_pu ** 2
    v_sq        = res["v_sq"]
    bus_index   = res["bus_index"]
    cand_buses  = res["candidate_buses"]
    P_branch_mw = res["P_branch"]   # MW
    Q_branch_mw = res["Q_branch"]   # MVAr
    P_tr_mw     = res["P_tr_mw"]    # [n_cand x n_rec], MW

    n_rec = len(omega_rec)

    # (1) Voltage
    viol_v = []
    for b in cand_buses:
        bi = bus_index[b]
        for t in omega_rec:
            viol_v.append(v_sq[bi, t] < v_min_sq)
    viol_v = np.array(viol_v)
    bg_viol_v_pct = 100.0 * np.mean(viol_v)

    # (2) Thermal — branch level
    viol_th = []
    for k in range(branch_data.shape[0]):
        s_max = branch_data[k, 4] * s_base_mva   # MVA
        for j, t in enumerate(omega_rec):
            p = P_branch_mw[k, t]
            q = Q_branch_mw[k, t]
            s = np.sqrt(p**2 + q**2)
            viol_th.append(s > s_max)
    viol_th = np.array(viol_th)
    bg_viol_th_pct = 100.0 * np.mean(viol_th)

    # (3) Transformer — P_tr headroom < 0 means pre-overloaded
    viol_tr = (P_tr_mw < 0)
    bg_viol_tr_pct = 100.0 * np.mean(viol_tr)

    gate_pass = (bg_viol_v_pct == 0.0 and
                 bg_viol_th_pct == 0.0 and
                 bg_viol_tr_pct == 0.0)

    return gate_pass, {
        "bg_viol_v_pct":  bg_viol_v_pct,
        "bg_viol_th_pct": bg_viol_th_pct,
        "bg_viol_tr_pct": bg_viol_tr_pct,
    }
