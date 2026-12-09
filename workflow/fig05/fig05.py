"""
Fig. 5 -- Recovery-aware sizing: CSAC changes the verdict by location.
Manuscript figure: Fig. 5 (full text width, two panels).

(a) Monitored-set and AC-corrected bounds at buses 27/16/18
    against controlled duties and the EVCS-driven duty.

(b) Signed overestimation ratio with per-cell screen / AC-corrected
    verdict. The bus-16, 3.2-MWh case passes the analytical screen
    but fails the AC-corrected check.

Data:
    fig05_panel_a_data.csv
    fig05_duties.csv
    fig05_panel_b_data.csv

Run:
    python fig05.py
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from matplotlib.colors import TwoSlopeNorm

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
    grid,
    SCREEN,
    ACCORR,
    FAILED,
    INK,
    LW_MAIN,
    LW_AUX,
    LW_THIN
)


# ============================================================
# Load data
# ============================================================

D = os.path.dirname(os.path.abspath(__file__))

A = pd.read_csv(
    os.path.join(D, 'fig05_panel_a_data.csv')
)

U = pd.read_csv(
    os.path.join(D, 'fig05_duties.csv')
)

B = pd.read_csv(
    os.path.join(D, 'fig05_panel_b_data.csv')
)

buses = list(A.bus)


# ============================================================
# Figure layout
# ============================================================

fig = plt.figure(
    figsize=(7.16, 2.75)
)

gs = fig.add_gridspec(
    1,
    2,
    width_ratios=[1.00, 1.30],
    wspace=0.30,
    left=0.072,
    right=0.955,
    top=0.87,
    bottom=0.185
)


# ============================================================
# (a) RECOVERY BOUNDS VS DUTIES
# ============================================================

ax = fig.add_subplot(gs[0])



x = np.arange(len(buses))
w = 0.34


# ------------------------------------------------------------
# Bars
# ------------------------------------------------------------

ax.bar(
    x - w/2,
    A.e_csac_mwh,
    width=w,
    color=SCREEN,
    edgecolor=INK,
    linewidth=0.45,
    label=r'$E_i^{CSAC}$ (monitored set)'
)

ax.bar(
    x + w/2,
    A.e_ac_mwh,
    width=w,
    color=ACCORR,
    edgecolor=INK,
    linewidth=0.45,
    label=r'$E_i^{AC}$ (AC-corrected)'
)


# ------------------------------------------------------------
# EVCS-driven duty only
# ------------------------------------------------------------

evcs_row = U[U.duty_class == 'EVCS-driven'].iloc[0]

ax.axhline(
    evcs_row.duty_value_mwh,
    color=FAILED,
    linewidth=1.0,
    linestyle='-',
    zorder=0
)

ax.text(
    2.43,
    evcs_row.duty_value_mwh + 0.035,
    f'{evcs_row.duty_value_mwh:.3f} EVCS',
    fontsize=6.4,
    ha='right',
    va='bottom',
    color=FAILED
)


# ------------------------------------------------------------
# Axes
# ------------------------------------------------------------

ax.set_xticks(x)

ax.set_xticklabels(
    [
        'Bus 27\n(Charger-limited)',
        'Bus 16\n(Transition)',
        'Bus 18\n(Voltage-limited)'
    ],
    fontsize=6.9
)

ax.set_ylabel(
    'Energy (MWh)'
)

ax.set_ylim(
    0,
    5.5
)

ax.set_xlim(
    -0.48,
    2.48
)

ax.legend(
    loc='upper right',
    bbox_to_anchor=(0.50, 0.99),
    handlelength=1.5,
    borderpad=0.25,
    labelspacing=0.25,
    fontsize=6.8
)

grid(
    ax,
    'y'
)


# ============================================================
# (b) OR AND SCREEN / AC-CORRECTED VERDICTS
# ============================================================

ax = fig.add_subplot(gs[1])




# ------------------------------------------------------------
# Construct OR matrix
# ------------------------------------------------------------

duties = list(U.duty_name)

OR = np.array([
    [
        float(
            B[
                (B.bus == b)
                &
                (B.duty_name == d)
            ].or_percent.iloc[0]
        )
        for d in duties
    ]
    for b in buses
])


# ------------------------------------------------------------
# Green -> yellow -> red diverging scale
# ------------------------------------------------------------

norm = TwoSlopeNorm(
    vmin=OR.min() - 4,
    vcenter=0.0,
    vmax=OR.max() + 4
)

im = ax.imshow(
    OR,
    cmap='RdYlGn_r',
    norm=norm,
    aspect='auto',
    interpolation='nearest'
)


# ------------------------------------------------------------
# Colorbar
# ------------------------------------------------------------

cb = fig.colorbar(
    im,
    ax=ax,
    fraction=0.045,
    pad=0.020
)

cb.set_label(
    r'$OR_i$',
    fontsize=7.2,
    labelpad=4
)

cb.ax.tick_params(
    labelsize=6.8
)


# ------------------------------------------------------------
# Cell text only
# No marker glyphs
# ------------------------------------------------------------

for i, b in enumerate(buses):

    for j, d in enumerate(duties):

        r = B[
            (B.bus == b)
            &
            (B.duty_name == d)
        ].iloc[0]

        # Determine cell colour for text contrast
        rgba = im.cmap(
            norm(
                OR[i, j]
            )
        )

        lum = (
            0.299 * rgba[0]
            + 0.587 * rgba[1]
            + 0.114 * rgba[2]
        )

        tcol = (
            'white'
            if lum < 0.38
            else INK
        )

        # ----------------------------------------------------
        # Special correction-trigger cell:
        # bus 16, 3.2 MWh
        # ----------------------------------------------------

        if r.outcome == 'screen-pass / AC-fail':

            verdict_text = (
                'screen-pass\n'
                'AC-FAIL'
            )

            weight = 'bold'

        elif (
            r.screen_verdict == 'pass'
            and
            r.ac_verdict == 'pass'
        ):

            verdict_text = 'pass'
            weight = 'normal'

        else:

            verdict_text = 'fail'
            weight = 'normal'


        # OR value
        ax.text(
            j,
            i - 0.10,
            f'{r.or_percent:+.1f}%',
            ha='center',
            va='center',
            fontsize=7.0,
            color=tcol,
            fontweight=weight
        )

        # Verdict
        ax.text(
            j,
            i + 0.18,
            verdict_text,
            ha='center',
            va='center',
            fontsize=6.5,
            color=tcol,
            fontweight=weight,
            linespacing=1.05
        )


# ------------------------------------------------------------
# Axes labels
# ------------------------------------------------------------

ax.set_xticks(
    range(len(duties))
)

ax.set_xticklabels(
    [
        d.replace('controlled', 'Controlled').replace(' (', '\n(')
        for d in duties
    ],
    fontsize=6.8
)

ax.set_yticks(
    range(len(buses))
)

ax.set_yticklabels(
    [
        f'Bus {b}'
        for b in buses
    ],
    fontsize=7.2
)

ax.set_xlabel(
    'Discharged duty $E_{dis}$ (MWh)'
)

ax.tick_params(
    length=3,
    width=0.7
)


# ------------------------------------------------------------
# Keep a clean rectangular frame
# ------------------------------------------------------------

for sp in ax.spines.values():
    sp.set_visible(True)
    sp.set_linewidth(0.7)
    sp.set_color(INK)


# ============================================================
# Export
# ============================================================

save(
    fig,
    'fig05',
    'fig05_final'
)