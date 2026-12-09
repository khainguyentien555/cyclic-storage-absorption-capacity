"""
Fig. 2(b) only -- Binding mechanism per bus-hour.

Standalone version of panel (b):
candidate bus x recovery hour, with grouped binding-monitor brackets.

Data:
    fig02_panel_b_data.csv

Run:
    python fig02_panel_b_only.py
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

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
    CHARGER,
    VOLT,
    FAILED,
    INK,
    LW_AUX
)

# ============================================================
# Load data
# ============================================================

D = os.path.dirname(os.path.abspath(__file__))

B = pd.read_csv(
    os.path.join(D, 'fig02_panel_b_data.csv')
)

# ============================================================
# Prepare matrix
# ============================================================

buses = sorted(B.candidate_bus.unique())
hours = list(dict.fromkeys(B.hour))

bi = {b: k for k, b in enumerate(buses)}
hi = {h: k for k, h in enumerate(hours)}

M = np.zeros((len(buses), len(hours)), dtype=int)      # 1 = voltage, 0 = charger
MON = np.zeros((len(buses), len(hours)), dtype=int)    # binding monitor bus

for r in B.itertuples():
    i = bi[int(r.candidate_bus)]
    j = int(r.hour_index) if hasattr(r, 'hour_index') else hi[r.hour]

    M[i, j] = 1 if r.binding_type == 'voltage' else 0
    MON[i, j] = int(r.binding_monitor_bus)

# ============================================================
# Figure
# ============================================================

fig, ax = plt.subplots(figsize=(4.1, 3.15))



gap = 0.08

# ============================================================
# Cell blocks
# ============================================================

for i in range(len(buses)):
    for j in range(len(hours)):
        ax.add_patch(
            Rectangle(
                (j - 0.5 + gap / 2, i - 0.5 + gap / 2),
                1 - gap,
                1 - gap,
                facecolor=(VOLT if M[i, j] else CHARGER),
                alpha=(0.85 if M[i, j] else 0.28),
                edgecolor='white',
                lw=0.35,
                zorder=2
            )
        )

# ============================================================
# Voltage-bound frontier
# shallowest voltage-bound trunk bus per hour
# ============================================================

main = [i for i, b in enumerate(buses) if b <= 18]

xs = []
ys = []

for j in range(len(hours)):
    col = [i for i in main if M[i, j] == 1]
    if col:
        frontier = min(col)
        xs += [j - 0.5, j + 0.5]
        ys += [frontier - 0.5, frontier - 0.5]

ax.plot(
    xs,
    ys,
    color=FAILED,
    lw=1.5,
    zorder=5,
    solid_capstyle='butt'
)

for k in range(len(xs) // 2 - 1):
    y_right = ys[2 * k + 1]
    y_left_next = ys[2 * k + 2]

    if y_right != y_left_next:
        ax.plot(
            [xs[2 * k + 1], xs[2 * k + 1]],
            [y_right, y_left_next],
            color=FAILED,
            lw=1.5,
            zorder=5
        )

# ============================================================
# Group rows by binding monitor, label once per contiguous run
# ============================================================

positive_mons = sorted(set(MON[MON > 0].flatten()))

for mon in positive_mons:

    rows = sorted({
        i for i in range(len(buses))
        if (MON[i] == mon).any()
    })

    if not rows:
        continue

    groups = []
    run = [rows[0]]

    for r in rows[1:]:
        if r == run[-1] + 1:
            run.append(r)
        else:
            groups.append(run)
            run = [r]

    groups.append(run)

    for run in groups:
        y0 = run[0] - 0.5
        y1 = run[-1] + 0.5

        # bracket line
        ax.plot(
            [len(hours) - 0.34, len(hours) - 0.34],
            [y0, y1],
            color=INK,
            lw=LW_AUX,
            clip_on=False,
            zorder=6
        )

        # bracket caps
        ax.plot(
            [len(hours) - 0.42, len(hours) - 0.34],
            [y0, y0],
            color=INK,
            lw=LW_AUX,
            clip_on=False,
            zorder=6
        )

        ax.plot(
            [len(hours) - 0.42, len(hours) - 0.34],
            [y1, y1],
            color=INK,
            lw=LW_AUX,
            clip_on=False,
            zorder=6
        )

        ax.text(
    len(hours) - 0.22,
    (y0 + y1)/2,
    f'Binding monitor:\nBus {int(mon)}',
    fontsize=6.8,
    va='center',
    ha='left',
    clip_on=False
)

# ============================================================
# Axes
# ============================================================

ax.set_xlim(-0.5, len(hours) - 0.5)
ax.set_ylim(len(buses) - 0.5, -0.5)

ax.set_xticks(range(len(hours)))
ax.set_xticklabels([f'{h:02d}' for h in hours], fontsize=7.2)

ax.set_yticks(range(0, len(buses), 3))
ax.set_yticklabels([buses[k] for k in range(0, len(buses), 3)], fontsize=7.0)

ax.set_xlabel('Recovery hour')
ax.set_ylabel('Candidate bus')

for sp in ax.spines.values():
    sp.set_visible(False)

ax.tick_params(length=0)

# ============================================================
# Legend
# ============================================================

ax.legend(
    handles=[
        Rectangle((0, 0), 1, 1, fc=CHARGER, alpha=0.28, ec='white'),
        Rectangle((0, 0), 1, 1, fc=VOLT, alpha=0.85, ec='white'),
        Line2D([], [], color=FAILED, lw=1.5)
    ],
    labels=[
        'Charger-bound',
        'Voltage-bound',
        'Voltage-bound frontier'
    ],
    loc='upper left',
    bbox_to_anchor=(0.0, -0.12),
    ncol=3,
    fontsize=6.8,
    handlelength=1.2,
    columnspacing=1.0,
    handletextpad=0.45
)

plt.tight_layout()

# ============================================================
# Export
# ============================================================

save(
    fig,
    'fig02',
    'fig02_panel_b_only'
)