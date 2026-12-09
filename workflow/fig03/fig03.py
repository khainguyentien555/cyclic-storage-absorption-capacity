"""
Fig. 3 -- CSAC sensitivity: two distinct mechanisms carry the monotonicity.
Manuscript figure: Fig. 3 (full text width, three panels).
(a) recovery window and (c) charger rating move the energy ceiling, which every
charger-limited bus tracks exactly; (b) background loading erodes the voltage
floor, felt only by buses with a binding monitor. Supports Proposition 3.
Data: fig03_data.csv       Run: python fig03.py
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from figstyle import (
    save,
    panel_label,
    grid,
    SCREEN,
    VOLT,
    RELAX,
    INK,
    LW_MAIN,
    LW_THIN
)

D = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(D, 'fig03_data.csv'))

FAM = [
    (
        'recovery_window',
        'recovery window $\\Omega_{rec}$',
        ['6 h', '8 h', '10 h'],
        'energy ceiling scales with $|\\Omega_{rec}|$'
    ),
    (
        'load_scaling',
        'background load scaling',
        ['70%', '100%', '115%'],
        'voltage floor erodes\nat remote buses'
    ),
    (
        'charger_rating',
        'charger rating $P^{B}$',
        ['0.25 MW', '0.50 MW', '1.00 MW'],
        'energy ceiling scales with $P^{B}$'
    )
]

# Three scenarios in each panel:
# use colour + line style, no markers
COL = [RELAX, SCREEN, VOLT]
LS  = ['-', '--', '-.']

fig, axs = plt.subplots(1, 3, figsize=(7.16, 2.35), sharey=True)
fig.subplots_adjust(left=0.068, right=0.995, top=0.86, bottom=0.19, wspace=0.09)

for k, (fam, title, order, note) in enumerate(FAM):
    ax = axs[k]
    sub = df[df.scenario_family == fam]

    for c, ls, sc in zip(COL, LS, order):
        s = sub[sub.scenario == sc].sort_values('candidate_bus')

        ax.plot(
            s.candidate_bus,
            s.csac_mwh,
            color=c,
            linestyle=ls,
            linewidth=LW_MAIN,
            label=sc
        )

    panel_label(ax, 'abc'[k], dx=(-0.14 if k == 0 else -0.045), dy=1.10)
    ax.set_title(title, fontsize=8.0, pad=5)
    ax.set_xlabel('candidate bus')

    grid(ax)

    ax.legend(
        loc=('lower right' if k == 2 else 'lower left'),
        handlelength=2.3,
        borderpad=0.25,
        labelspacing=0.25
    )

    for b in (27, 16, 18):
        ax.axvline(
            b,
            color='#BBBBBB',
            ls=(0, (1.5, 1.8)),
            lw=0.55,
            zorder=0
        )

    ax.set_xlim(1, 34)
    ax.set_xticks([2, 8, 14, 20, 26, 32])

    ax.annotate(
        note,
        xy=(0.5, 0.965),
        xycoords='axes fraction',
        ha='center',
        va='top',
        fontsize=6.8,
        color=INK
    )

axs[0].set_ylabel('$E^{CSAC}_i$ (MWh)')
axs[0].set_ylim(0, 8.6)

save(fig, 'fig03', 'fig03_final')