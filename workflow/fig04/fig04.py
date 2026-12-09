"""
Fig. 4 -- Corrected IEEE 69-bus background-feasibility gate.

Full-feeder minimum background voltage over the recovery window
for lambda = 1.0, 1.2, and 1.4.

All candidate buses are shown in bus-number order.
The shaded region highlights the heavy lateral (buses 57–65).
Open circles at bus 65 show nonlinear AC window minima.

Data:
    fig04_panel_a_data.csv
    fig04_panel_b_data.csv

Run:
    python fig04.py
"""

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# Shared figure style
# ============================================================

sys.path.insert(
    0,
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from figstyle import (
    save,
    grid,
    CHARGER,
    VOLT,
    FAILED,
    INK,
    LW_AUX
)


# ============================================================
# Load data
# ============================================================

D = os.path.dirname(
    os.path.abspath(__file__)
)

A = pd.read_csv(
    os.path.join(
        D,
        'fig04_panel_a_data.csv'
    )
)

V = pd.read_csv(
    os.path.join(
        D,
        'fig04_panel_b_data.csv'
    )
)


# ============================================================
# Constants
# ============================================================

VMIN = 0.95

COL = {
    1.0: CHARGER,   # green
    1.2: VOLT,      # orange
    1.4: FAILED     # dark red
}


# ============================================================
# Figure
# ============================================================

fig, ax = plt.subplots(
    figsize=(4.4, 3.05)
)


# ============================================================
# Heavy lateral: buses 57–65
# ============================================================

ax.axvspan(
    56.5,
    65.5,
    color='#EFEFEF',
    zorder=0
)

ax.text(
    61.0,
    1.0185,
    'heavy lateral\n(57–65)',
    ha='center',
    va='top',
    fontsize=6.8,
    color='#3A3A3A'
)


# ============================================================
# Full-feeder background-voltage profiles
# ============================================================

for lam in (1.0, 1.2, 1.4):

    # --------------------------------------------------------
    # IMPORTANT:
    # Use ALL candidate buses.
    # Do NOT filter by on_main_path_to_65.
    # --------------------------------------------------------

    s = A[
        A.lam == lam
    ].sort_values(
        'bus'
    )


    # --------------------------------------------------------
    # Gate verdict
    # --------------------------------------------------------

    row = V[
        V.lam == lam
    ].iloc[0]

    if row.full_ms_gate == 'PASS':

        lbl = (
            rf'$\lambda$={lam:.1f}: '
            r'full gate PASS (68/68)'
        )

    else:

        lbl = (
            rf'$\lambda$={lam:.1f}: '
            rf'full gate FAIL (buses {row.violating_buses})'
        )


    # --------------------------------------------------------
    # Full-feeder LinDistFlow profile
    # --------------------------------------------------------

    ax.plot(
        s.bus,
        s.min_background_voltage_ld,

        color=COL[lam],
        linewidth=1.20,
        linestyle='-',

        label=lbl,
        zorder=3
    )


    # --------------------------------------------------------
    # Nonlinear AC window minimum at bus 65
    # --------------------------------------------------------

    b65 = A[
        (A.lam == lam)
        &
        (A.bus == 65)
    ].iloc[0]

    ax.plot(
        65,
        b65.min_background_voltage_ac,

        marker='o',
        markersize=5.8,

        markerfacecolor='none',
        markeredgecolor=COL[lam],
        markeredgewidth=1.25,

        linestyle='None',
        zorder=5
    )


# ============================================================
# Voltage threshold
# ============================================================

ax.axhline(
    VMIN,
    color=INK,
    linewidth=0.90,
    linestyle=(0, (4, 2)),
    zorder=2
)

ax.text(
    64.3,
    VMIN + 0.0015,
    r'$V_{\min}=0.95$ p.u.',
    fontsize=6.8,
    ha='right',
    va='bottom',
    color=INK
)


# ============================================================
# AC-marker legend entry
# ============================================================

ax.plot(
    [],
    [],
    marker='o',
    markersize=5.8,
    markerfacecolor='none',
    markeredgecolor='#555555',
    markeredgewidth=1.2,
    linestyle='None',
    label='AC window minimum (bus 65)'
)


# ============================================================
# Axes
# ============================================================

ax.set_xlabel(
    'bus number'
)

ax.set_ylabel(
    r'minimum background $V$ over $\Omega_{\mathrm{rec}}$ (p.u.)'
)

ax.set_xlim(
    1,
    69
)

ax.set_ylim(
    0.925,
    1.025
)

ax.set_xticks(
    [10, 20, 30, 40, 50, 60]
)


# ============================================================
# Legend
# ============================================================

ax.legend(
    loc='lower left',
    handlelength=2.1,
    borderpad=0.25,
    labelspacing=0.30,
    handletextpad=0.55,
    fontsize=6.8
)


# ============================================================
# Grid
# ============================================================

grid(
    ax
)


# ============================================================
# Layout
# ============================================================

plt.tight_layout()


# ============================================================
# Export
# ============================================================

save(
    fig,
    'fig04',
    'fig04_final'
)