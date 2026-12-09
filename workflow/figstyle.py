"""
Shared visual grammar for the CSAC figure package (Fig. 1-6).
=============================================================
Journal-first technical style for IEEE Transactions:
  * clean sans-serif (Arial/Helvetica first, DejaVu Sans fallback),
  * consistent line-width hierarchy and panel-letter placement,
  * restrained, colourblind-safe palette; colour never the sole cue
    (marker shape / hatch / line style always carry the distinction too),
  * white background, vector-first export (SVG + PDF + 600-dpi PNG).

Palette semantics are FIXED across all six figures:
  SCREEN  monitored-set analytical CSAC (primary result)
  ACCORR  AC-corrected value
  CHARGER charger-limited regime / recoverable / gate pass
  VOLT    voltage-limited regime / AC-correction trigger
  FAILED  recovery-infeasible / gate fail / remediation
  RELAX   candidate-only relaxation (diagnostic only)
Notation used identically everywhere: E_dis, E^CSAC_i, E^AC_i,
P^abs_{i,t}, P^volt_{i,t}, P^th_{i,t}, P^tr_t, P^B, Omega_rec.
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ---- colourblind-safe categorical palette (Okabe-Ito derived) ----
SCREEN  = '#0072B2'   # blue    - monitored-set screen
ACCORR  = '#8FC3E8'   # light blue - AC-corrected
CHARGER = '#009E73'   # green   - charger-limited / pass
VOLT    = '#D55E00'   # vermillion - voltage-limited / trigger
FAILED  = '#A02020'   # dark red - infeasible / gate fail
RELAX   = '#9A9A9A'   # grey    - candidate-only relaxation
INK     = '#1A1A1A'
GRIDC   = '#C8C8C8'

# sequential scale for scalar CSAC fields (perceptually ordered, not rainbow)
SEQ_CMAP = 'Blues'

# line-width hierarchy
LW_MAIN, LW_AUX, LW_THIN, LW_AXIS = 1.4, 1.0, 0.7, 0.7

plt.rcParams.update({

    # ==========================================================
    # Typography — Times New Roman throughout
    # ==========================================================
    'font.family': 'serif',
    'font.serif': [
        'Times New Roman',
        'Times',
        'DejaVu Serif'
    ],

    # Mathematical text
    'mathtext.fontset': 'custom',
    'mathtext.rm': 'Times New Roman',
    'mathtext.it': 'Times New Roman:italic',
    'mathtext.bf': 'Times New Roman:bold',
    'mathtext.sf': 'Times New Roman',
    'mathtext.tt': 'DejaVu Sans Mono',
    'mathtext.cal': 'STIXGeneral',
    'mathtext.default': 'it',

    # ==========================================================
    # Font sizes
    # ==========================================================
    'font.size': 8.0,
    'axes.titlesize': 8.5,
    'axes.labelsize': 8.0,
    'xtick.labelsize': 7.5,
    'ytick.labelsize': 7.5,
    'legend.fontsize': 7.0,

    # ==========================================================
    # Lines / axes
    # ==========================================================
    'axes.linewidth': LW_AXIS,
    'lines.linewidth': LW_MAIN,

    'xtick.major.width': 0.7,
    'ytick.major.width': 0.7,
    'xtick.major.size': 2.6,
    'ytick.major.size': 2.6,

    'legend.frameon': False,
    'axes.axisbelow': True,

    # ==========================================================
    # Export
    # ==========================================================
    'figure.dpi': 600,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.02,

    # Keep vector text editable
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'svg.fonttype': 'none',
})

def panel_label(ax, letter, dx=-0.085, dy=1.045, size=9.0):
    """Consistent panel letters (a), (b), ... at a fixed axes-relative spot."""
    ax.text(dx, dy, f'({letter})', transform=ax.transAxes, fontsize=size,
            fontweight='bold', va='top', ha='left', color=INK)

def grid(ax, axis='both'):
    ax.grid(axis=axis, color=GRIDC, lw=0.45, alpha=0.85)

def save(fig, folder, stem):
    """Export SVG + PDF + 600-dpi PNG next to the figure script."""
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, folder)
    os.makedirs(out, exist_ok=True)
    for ext, kw in (('svg', {}), ('pdf', {}), ('png', {'dpi': 600})):
        fig.savefig(os.path.join(out, f'{stem}.{ext}'), **kw)
    print(f'  wrote {folder}/{stem}.svg/.pdf/.png')
