"""
Fig. 2(a) -- Spatial location dependence of CSAC.

IEEE 33-bus one-line schematic.
Candidate buses are coloured by monitored-set E_i^CSAC.

Visual encoding:
    node colour:
        red  -> lower CSAC
        blue -> higher CSAC

    grey downward triangle:
        candidate-only screening gives an optimistic value

    black double ring:
        representative buses 27, 16, and 18

Data:
    fig02_panel_a_data.csv

Run:
    python fig02_panel_a.py
"""

import os
import sys

import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

from matplotlib.patches import Rectangle
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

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
    panel_label,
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
        'fig02_panel_a_data.csv'
    )
)


# ============================================================
# Bus coordinates
# ============================================================

pos = {
    int(r.bus): (
        float(r.x),
        float(r.y)
    )
    for r in A.itertuples()
}

# Bus 1 / substation
pos[1] = (0.0, 0.0)


# ============================================================
# Figure
# ============================================================

fig, ax = plt.subplots(
    figsize=(7.16, 2.25)
)

# Optional panel label for manuscript use
panel_label(
    ax,
    'a',
    dx=-0.015,
    dy=1.02
)


# ============================================================
# Feeder branches
# ============================================================

segments = [
    [
        pos[int(r.parent_bus)],
        pos[int(r.bus)]
    ]
    for r in A.itertuples()
    if int(r.parent_bus) in pos
]

ax.add_collection(
    LineCollection(
        segments,
        colors='#A0A0A0',
        linewidths=1.0,
        zorder=1
    )
)


# ============================================================
# CSAC colour scale
#
# RdYlBu:
# low  -> red
# mid  -> yellow / pale
# high -> blue
# ============================================================

norm = mpl.colors.Normalize(
    vmin=A.csac_mwh.min(),
    vmax=A.csac_mwh.max()
)

nodes = ax.scatter(
    A.x,
    A.y,

    c=A.csac_mwh,
    cmap='RdYlBu',
    norm=norm,

    s=115,

    edgecolor=INK,
    linewidth=0.55,

    zorder=3
)


# ============================================================
# Substation
# ============================================================

ax.add_patch(
    Rectangle(
        (-0.42, -0.24),
        0.58,
        0.48,

        facecolor='white',
        edgecolor=INK,

        linewidth=1.0,
        zorder=4
    )
)

ax.text(
    -0.12,
    -0.56,
    'sub.',
    ha='center',
    va='top',
    fontsize=7.0,
    color=INK
)


# ============================================================
# Bus numbers
# ============================================================

for r in A.itertuples():

    ax.text(
        r.x,
        r.y + 0.38,

        f'{int(r.bus)}',

        ha='center',
        va='bottom',

        fontsize=6.8,
        color='#333333',

        zorder=7
    )


# ============================================================
# Candidate-only optimistic buses
#
# Grey downward triangles below the corresponding nodes.
# ============================================================

optimistic = A[
    A.relaxation_diff_flag == 1
]

ax.scatter(
    optimistic.x,
    optimistic.y - 0.43,

    marker='v',
    s=34,

    facecolor='#4A4A4A',
    edgecolor='#4A4A4A',

    linewidth=0.35,

    zorder=4
)


# ============================================================
# Representative buses
#
# Bus 27 : charger-limited
# Bus 16 : transition
# Bus 18 : voltage-limited
#
# All three use the same double-ring geometry.
# ============================================================

REP_BUSES = [
    27,
    16,
    18
]

for bus in REP_BUSES:

    r = A[
        A.bus == bus
    ].iloc[0]

    # outer black ring
    ax.scatter(
        [r.x],
        [r.y],

        s=300,

        marker='o',

        facecolor='none',
        edgecolor=INK,

        linewidth=1.15,

        zorder=5
    )

    # inner black ring
    ax.scatter(
        [r.x],
        [r.y],

        s=220,

        marker='o',

        facecolor='none',
        edgecolor=INK,

        linewidth=0.95,

        zorder=6
    )


# ============================================================
# Colour bar
# ============================================================

cb = fig.colorbar(
    nodes,
    ax=ax,

    fraction=0.025,
    pad=0.018,

    aspect=22
)

cb.set_label(
    r'$E_i^{CSAC}$ (MWh, monitored set)',
    fontsize=7.2,
    labelpad=3
)

cb.ax.tick_params(
    labelsize=6.8
)

# Optional clean ticks similar to the reference figure
candidate_ticks = [
    2.75,
    3.00,
    3.25,
    3.50,
    3.75
]

ticks = [
    t for t in candidate_ticks
    if A.csac_mwh.min() <= t <= A.csac_mwh.max()
]

cb.set_ticks(ticks)

# ============================================================
# Compact symbol legend
# ============================================================

legend_handles = [

    Line2D(
        [],
        [],
        marker='o',
        markersize=8.0,
        markerfacecolor='none',
        markeredgecolor=INK,
        markeredgewidth=1.2,
        linestyle='None',
        label='representative buses (27, 16, 18)'
    ),

    Line2D(
        [],
        [],
        marker='v',
        markersize=5.5,
        markerfacecolor='#4A4A4A',
        markeredgecolor='#4A4A4A',
        linestyle='None',
        label=(
            'candidate-only optimistic '
            f'({int(A.relaxation_diff_flag.sum())}/{len(A)})'
        )
    )
]

ax.legend(
    handles=legend_handles,
    loc='upper left',
    bbox_to_anchor=(0.01, -0.10),   # move legend downward
    ncol=2,
    fontsize=6.6,
    frameon=False,
    handletextpad=0.45,
    columnspacing=1.4,
    borderaxespad=0.0
)

# ============================================================
# Plot limits
# ============================================================

ax.set_xlim(
    -1.0,
    18.8
)

ax.set_ylim(
    -1.25,
    2.80
)

ax.set_aspect(
    'equal',
    adjustable='box'
)

ax.axis(
    'off'
)


# ============================================================
# Layout
# ============================================================

plt.tight_layout(
    pad=0.25
)


# ============================================================
# Export
# ============================================================

save(
    fig,
    'fig02',
    'fig02_panel_a_only'
)