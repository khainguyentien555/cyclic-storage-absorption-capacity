"""
Fig. 1 -- Why CSAC exists: mechanism -> admissible absorption -> certificate.
Manuscript figure: Fig. 1 (full text width, three panels).
Data: fig01_headroom_data.csv, fig01_certificate_data.csv
Run:  python fig01.py
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, PathPatch
from matplotlib.path import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from figstyle import (save, panel_label, grid, SCREEN, CHARGER, VOLT, FAILED,
                      RELAX, INK, LW_MAIN, LW_AUX, LW_THIN)

D = os.path.dirname(os.path.abspath(__file__))
H = pd.read_csv(os.path.join(D, 'fig01_headroom_data.csv'))
C = pd.read_csv(os.path.join(D, 'fig01_certificate_data.csv')).set_index('quantity')
E18 = float(C.loc['E_csac_bus18', 'value_mwh'])
PB = float(H.p_charger_mw.iloc[0])
n = len(H)

fig = plt.figure(figsize=(7.16, 2.45))
gs = fig.add_gridspec(
    1, 3,
    width_ratios=[1.00, 1.00, 1.15],
    wspace=0.28,
    left=0.045, right=0.995,
    top=0.87, bottom=0.155
)

# ---------------- (a) cyclic operation through the same feeder -------------
ax = fig.add_subplot(gs[0]); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off')
# ---------------- one-line feeder + candidate bus ----------------

# feeder backbone
ax.plot(
    [0.7, 8.2],
    [8.5, 8.5],
    color=INK,
    lw=LW_MAIN
)

# substation symbol
ax.plot(
    [0.7, 0.7],
    [8.1, 8.9],
    color=INK,
    lw=LW_MAIN
)

ax.text(
    0.55,
    7.55,
    'substation',
    fontsize=6.8,
    ha='left'
)

# intermediate feeder taps
for xb in (2.4, 3.9, 5.4):
    ax.plot(
        [xb, xb],
        [8.5, 8.1],
        color=INK,
        lw=LW_THIN
    )

# optional feeder-flow arrow
ax.annotate(
    '',
    xy=(7.85, 8.5),
    xytext=(1.15, 8.5),
    arrowprops=dict(
        arrowstyle='-|>',
        color='#777777',
        lw=0.8
    )
)

# candidate bus i
ax.plot(
    8.2,
    8.5,
    marker='o',
    ms=4.2,
    mfc=INK,
    mec=INK,
    zorder=5
)

ax.text(
    8.45,
    9.05,
    'candidate bus $i$',
    fontsize=7.0,
    va='center',
    ha='right'
)

# vertical connection from candidate bus
ax.plot(
    [8.2, 8.2],
    [8.5, 6.55],
    color=INK,
    lw=LW_MAIN
)

# BESS box
ax.add_patch(
    Rectangle(
        (6.90, 5.55),
        1.30,
        0.95,
        fc='white',
        ec=INK,
        lw=LW_AUX
    )
)

ax.text(
    7.55,
    6.02,
    'BESS',
    fontsize=6.8,
    ha='center',
    va='center'
)

# EVCS box
ax.add_patch(
    Rectangle(
        (8.35, 5.55),
        1.30,
        0.95,
        fc='#EFEFEF',
        ec=INK,
        lw=LW_AUX
    )
)

ax.text(
    9.00,
    6.02,
    'EVCS',
    fontsize=6.8,
    ha='center',
    va='center'
)

# connection between common bus and EVCS
ax.plot(
    [8.2, 8.35],
    [6.02, 6.02],
    color=INK,
    lw=LW_THIN
)

# same-feeder recharge arrow
ax.annotate(
    '',
    xy=(8.2, 6.58),
    xytext=(8.2, 8.30),
    arrowprops=dict(
        arrowstyle='-|>',
        color=SCREEN,
        lw=1.15
    )
)

ax.text(
    8.0,
    7.43,
    'same-feeder\nrecharge',
    fontsize=6.5,
    color=SCREEN,
    va='center',
    ha='right'
)
# 24-h timeline
y0 = 2.5
ax.annotate('', xy=(9.6, y0), xytext=(0.5, y0),
            arrowprops=dict(arrowstyle='-|>', color=INK, lw=LW_AUX))
for hx, lb in [(0.9, '06'), (3.1, '12'), (5.0, '18'), (6.5, '22'), (9.0, '06')]:
    ax.plot([hx, hx], [y0, y0 - 0.16], color=INK, lw=LW_THIN)
    ax.text(hx, y0 - 0.62, lb, ha='center', fontsize=6.5)
ax.add_patch(Rectangle((6.5, y0 + 0.02), 2.5, 1.5, fc=SCREEN, alpha=0.10, ec='none'))
xd = np.linspace(1.3, 5.7, 60)
pk = y0 + 0.42 + 1.45*np.exp(-((xd - 4.3)**2)/0.45) + 0.55*np.exp(-((xd - 2.3)**2)/0.35)
ax.plot(xd, pk, color=FAILED, lw=LW_MAIN)
ax.fill_between(xd, y0 + 0.42, pk, color=FAILED, alpha=0.12)
ax.text(3.7, y0 + 2.85, 'EVCS peak:\ndischarge $E_{dis}$', ha='center',
        fontsize=6.8, color=FAILED)
xn = np.linspace(6.65, 8.9, 40)
ax.plot(xn, y0 + 0.32 + 0.42*np.sin((xn - 6.65)/2.25*np.pi), color=SCREEN, lw=LW_MAIN)
ax.text(7.75, y0 + 1.72, 'recovery window\n22:00–06:00', ha='center',
        fontsize=6.8, color=SCREEN)
# ---- refined dashed "next cycle" arc ----
from matplotlib.patches import PathPatch
from matplotlib.path import Path
cycle_shift = 0.40   # move up; use -0.20 to move down

curve_color = '#4A4A4A'

verts = [
    (5.70, y0 + 0.98 + cycle_shift),
    (3.85, y0 + 1.62 + cycle_shift),
    (1.95, y0 + 1.08 + cycle_shift)
]

codes = [Path.MOVETO, Path.CURVE3, Path.CURVE3]
path = Path(verts, codes)

ax.add_patch(
    PathPatch(
        path,
        facecolor='none',
        edgecolor=curve_color,
        lw=0.85,
        ls=(0, (3.2, 2.2)),
        capstyle='round',
        joinstyle='round'
    )
)

ax.annotate(
    '',
    xy=(1.28, y0 + 0.62 + cycle_shift),
    xytext=(1.95, y0 + 0.98 + cycle_shift),
    arrowprops=dict(
        arrowstyle='-|>',
        color=curve_color,
        lw=0.85,
        mutation_scale=8.4
    )
)

ax.text(
    3.55,
    y0 + 1.72 + cycle_shift,
    'next cycle',
    ha='center',
    fontsize=6.5,
    color=curve_color,
    style='italic'
)
ax.text(
    5.0,
    0.55,
    'peak-discharge adequacy\n'
    '$\\neq$\n'
    'cyclic-recovery feasibility',
    ha='center',
    va='center',
    fontsize=7.4,
    color=INK,
    linespacing=1.05
)

# ---------------- (b) four limits -> P_abs -> E_CSAC ----------------------
ax = fig.add_subplot(gs[1])

x = np.arange(n)
ax.hlines(
    PB, -0.5, n - 0.5,
    color=CHARGER,
    lw=LW_AUX,
    ls=(0, (5, 2))
)

ax.text(
    n - 0.55, PB - 0.012,
    'converter limit $P^B=0.50$ MW',
    color=CHARGER,
    fontsize=6.8,
    ha='right',
    va='top'
)


ax.plot(
    x,
    H.p_volt_mw,
    color=VOLT,
    lw=LW_AUX,
    ls=(0, (3, 1.5)),
    marker='v',
    ms=3.2,
    mfc='white',
    mec=VOLT,
    label='$P^{volt}_{18,t}$ (voltage limit)'
)
xe = np.append(x, x[-1] + 1) - 0.5
ye = np.append(H.p_abs_mw.values, H.p_abs_mw.values[-1])
ax.step(
    xe,
    ye,
    where='post',
    color=SCREEN,
    lw=2.0,
    label='$P^{abs}_{18,t}$ (admissible absorption)'
)
ax.fill_between(xe, 0, ye, step='post', color=SCREEN, alpha=0.15)
ax.text(
    n / 2 - 0.5,
    0.115,
    rf'$E^{{CSAC}}_{{18}} = {E18:.3f}$ MWh',
    ha='center',
    fontsize=7.2,
    color=SCREEN
)
ax.set_xticks(x); ax.set_xticklabels([f'{h:02d}' for h in H.hour], fontsize=7.0)
ax.set_xlabel('Recovery hour (bus 18)'); ax.set_ylabel('Absorption power (MW)')
ax.set_xlim(-0.5, n - 0.5); ax.set_ylim(0, 0.66)
ax.legend(loc='upper left', handlelength=1.9, borderpad=0.2, labelspacing=0.25)
grid(ax, 'y')

# ---------------- (c) recovery certificate -------------------------------
ax = fig.add_subplot(gs[2])
ax.set_xlim(0, 12)
ax.set_ylim(0, 10)
ax.axis('off')

panel_label(ax, 'c', dx=-0.02, dy=1.06)
ax.set_title('recovery certificate', fontsize=8.0, pad=2)


def cbox(x, y, w, h, text,
         edge=INK, face='white', txt=INK,
         fs=6.0, weight='normal'):

    ax.add_patch(
        Rectangle(
            (x - w/2, y - h/2),
            w, h,
            fc=face,
            ec=edge,
            lw=0.9
        )
    )

    ax.text(
        x, y,
        text,
        ha='center',
        va='center',
        fontsize=fs,
        color=txt,
        fontweight=weight,
        linespacing=1.00
    )


def carr(x0, y0, x1, y1,
         color=INK, rad=0.0, lw=0.85):

    ax.add_patch(
        FancyArrowPatch(
            (x0, y0),
            (x1, y1),
            arrowstyle='-|>',
            mutation_scale=7.5,
            color=color,
            lw=lw,
            connectionstyle=f'arc3,rad={rad}'
        )
    )


# ============================================================
# 1. BACKGROUND GATE
# ============================================================

cbox(
    6.0, 9.15,
    4.2, 0.85,
    'background gate',
    edge=INK,
    face='#F5F5F5',
    txt=INK,
    fs=6.5,
    weight='bold'
)

# FAIL branch goes left
carr(
    5.1, 8.73,
    2.25, 7.85,
    color=FAILED,
    rad=0.12
)

ax.text(
    4.05, 8.43,
    'fail',
    fontsize=5.8,
    color=FAILED,
    ha='center'
)

cbox(
    2.1, 7.25,
    3.7, 1.00,
    'network remediation\n'
    '$E_i^{CSAC}$ undefined',
    edge=FAILED,
    face='#FAEEEE',
    txt=FAILED,
    fs=5.7
)

# PASS branch stays on main vertical spine
carr(
    6.0, 8.73,
    6.0, 8.00,
    color=CHARGER
)

ax.text(
    6.28, 8.38,
    'pass',
    fontsize=5.8,
    color=CHARGER,
    ha='left'
)


# ============================================================
# 2. RECOVERY BOUND
# ============================================================

cbox(
    6.0, 7.35,
    4.0, 0.95,
    'recovery bound\n'
    '$E_i^{CSAC}$',
    edge=SCREEN,
    face='#EAF4FA',
    txt=SCREEN,
    fs=6.0,
    weight='bold'
)


# ============================================================
# 3. BINDING REGIME
# ============================================================

ax.text(
    6.0, 6.42,
    'binding regime',
    fontsize=5.8,
    color=INK,
    ha='center'
)

# charger-limited: direct to duty test
carr(
    5.25, 6.85,
    5.25, 4.75,
    color=CHARGER
)

ax.text(
    4.55, 5.85,
    'charger-limited',
    fontsize=5.55,
    color=CHARGER,
    ha='right',
    va='center'
)

# voltage-limited: side branch to AC correction
carr(
    6.75, 6.95,
    9.15, 6.05,
    color=VOLT,
    rad=-0.10
)

ax.text(
    8.10, 6.68,
    'voltage-limited',
    fontsize=5.55,
    color=VOLT,
    ha='center'
)

cbox(
    9.35, 5.45,
    3.6, 0.95,
    'AC correction\n'
    '$E_i^{AC}$',
    edge=VOLT,
    face='#FFF4E8',
    txt=VOLT,
    fs=5.8
)

# AC correction rejoins main flow
carr(
    8.55, 5.00,
    6.70, 4.55,
    color=VOLT,
    rad=0.10
)


# ============================================================
# 4. DUTY TEST
# ============================================================

cbox(
    6.0, 4.05,
    5.2, 1.15,
    'duty test\n'
    '$E_{dis}\\overset{?}{\\leq}E_i^{rec}$',
    edge=INK,
    face='#F7F7F7',
    txt=INK,
    fs=6.0,
    weight='bold'
)

ax.text(
    6.0, 3.27,
    '$E_i^{rec}=E_i^{CSAC}$ or $E_i^{AC}$',
    fontsize=5.35,
    color=INK,
    ha='center'
)


# ============================================================
# 5. FINAL VERDICTS
# ============================================================

carr(
    5.15, 3.48,
    3.0, 2.35,
    color=CHARGER,
    rad=0.08
)

carr(
    6.85, 3.48,
    9.0, 2.35,
    color=FAILED,
    rad=-0.08
)

cbox(
    2.85, 1.65,
    3.5, 1.00,
    'recoverable\n'
    '$E_{dis}\\leq E_i^{rec}$',
    edge=CHARGER,
    face='#EEF8F4',
    txt=CHARGER,
    fs=5.8
)

cbox(
    9.15, 1.65,
    3.9, 1.00,
    'recovery-infeasible\n'
    '$E_{dis}>E_i^{rec}$',
    edge=FAILED,
    face='#FAEEEE',
    txt=FAILED,
    fs=5.7
)
save(fig, 'fig01', 'fig01_final')
