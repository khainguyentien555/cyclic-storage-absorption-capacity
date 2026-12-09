"""
Fig. 6 -- Fidelity boundary: when the closed-form screen suffices.
Manuscript figure: Fig. 6 (full text width, two panels).
(a) Monitored-set E^CSAC vs the AC-corrected value about the identity line,
    separated by binding regime.
(b) Per-bus screening gap: the monitored set removes the relaxation share of
    the candidate-only error and leaves the linearization share exposed.
Data: fig06_data.csv, fig06_solve_counts.csv     Run: python fig06.py
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from figstyle import (save, panel_label, grid, SCREEN, CHARGER, VOLT, RELAX,
                      INK, LW_MAIN, LW_AUX, LW_THIN)

D = os.path.dirname(os.path.abspath(__file__))
F = pd.read_csv(os.path.join(D, 'fig06_data.csv'))
S = pd.read_csv(os.path.join(D, 'fig06_solve_counts.csv'))
chg = F[F.binding_regime == 'charger-limited']
vlt = F[F.binding_regime == 'voltage-limited']

fig = plt.figure(figsize=(7.16, 2.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.28], wspace=0.25,
                      left=0.072, right=0.99, top=0.87, bottom=0.185)

# --------------------- (a) screen vs AC benchmark ------------------------
ax = fig.add_subplot(gs[0])
panel_label(ax, 'a', dx=-0.20, dy=1.08)
ax.set_title('screen vs AC benchmark', fontsize=8.0, pad=5)
lo, hi = 2.35, 3.92
ax.plot([lo, hi], [lo, hi], color=INK, lw=LW_THIN, ls=(0, (4, 2)), label='identity')
# charger-limited: hollow circle
ax.scatter(
    chg.e_ac_mwh,
    chg.e_screen_monitored_mwh,
    s=30,
    marker='o',
    facecolor='white',
    edgecolor=CHARGER,
    linewidth=1.15,
    label=f'charger-limited ({len(chg)})'
)

# voltage-limited: solid circle
ax.scatter(
    vlt.e_ac_mwh,
    vlt.e_screen_monitored_mwh,
    s=30,
    marker='o',
    facecolor=VOLT,
    edgecolor=VOLT,
    linewidth=0.9,
    label=f'voltage-limited ({len(vlt)})'
)
ax.set_xlabel('$E^{AC}_i$ (MWh)'); ax.set_ylabel('$E^{CSAC}_i$, monitored set (MWh)')
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect('equal', adjustable='box')
ax.legend(loc='upper left', handlelength=1.5, borderpad=0.25, labelspacing=0.3)
grid(ax)
ax.text(0.97, 0.045,
        f'charger-limited: $|\\delta_E|\\leq${abs(chg.delta_e_percent).max():.2f}%\n'
        f'voltage-limited: {vlt.delta_e_percent.min():.2f}–'
        f'{vlt.delta_e_percent.max():.2f}%\n'
        f'{int(S.nonlinear_ac_solves.max()):,} AC solves vs 0 for the screen',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=6.4,
        color='#3A3A3A', linespacing=1.45)

# ------------------------ (b) per-bus gap --------------------------------
ax = fig.add_subplot(gs[1])
panel_label(ax, 'b', dx=-0.075, dy=1.10)
ax.set_title('per-bus screening gap $\\delta_E=(E_{screen}-E^{AC})/E_{screen}$',
             fontsize=8.0, pad=5)
x = np.arange(len(F)); w = 0.42
ax.bar(x - w/2, F.delta_e_candidate_percent, w, color=RELAX, alpha=0.75,
       edgecolor=INK, lw=0.3, label='candidate-only relaxation')
ax.bar(x + w/2, F.delta_e_percent, w, color=SCREEN, edgecolor=INK, lw=0.3,
       label='full monitored set')
ax.axhline(0, color=INK, lw=LW_THIN)
# decomposition callouts on the two exemplar buses
for bus, dy in ((16, 1.35), (18, -1.9)):
    k = int(F.index[F.bus == bus][0])
    cand = float(F.loc[k, 'delta_e_candidate_percent'])
    ms_ = float(F.loc[k, 'delta_e_percent'])
    txt = (f'bus {bus}: {cand:.2f}% = {cand-ms_:.2f}% relax.\n'
           f'+ {ms_:.2f}% lineariz.' if bus == 16 else
           f'bus {bus}: {ms_:.2f}% lineariz. only')
    ax.annotate(txt, xy=(k, max(cand, ms_)), xytext=(k - 12.5, max(cand, ms_) + dy),
                fontsize=6.3, color=INK, ha='left',
                arrowprops=dict(arrowstyle='-', color=INK, lw=LW_THIN))
ax.set_xticks(x[::4]); ax.set_xticklabels(F.bus[::4], fontsize=7.0)
ax.set_xlabel('candidate bus'); ax.set_ylabel('$\\delta_E$ (%)')
ax.set_ylim(-0.6, 13.6)
ax.legend(loc='upper left', bbox_to_anchor=(0.0, -0.155), ncol=2,
          handlelength=1.4, borderpad=0.25, columnspacing=1.6)
grid(ax, 'y')
save(fig, 'fig06', 'fig06_final')
