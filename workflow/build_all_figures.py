"""
Rebuild the entire CSAC figure package from first principles.
=============================================================
Stage 1  regenerate the numerical artifacts the figures depend on, including
         outputs/bench_arrays.npz (1,002 nonlinear AC solves). Nothing in the
         package relies on a pre-existing archived benchmark binary.
Stage 2  export every figure table as tidy CSV from the engine.
Stage 3  build Fig. 1-6 (SVG + PDF + 600-dpi PNG).
Stage 4  validate every scientific anchor. A failed assertion terminates the
         build with a non-zero status.

Run:  python build_all_figures.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

STAGES = [
    ('1/4  numerical artifacts',
     [('code', 'monitored_set_benchmark_v2.py')]),
    ('2/4  figure data export',
     [('data_export', 'export_all_data.py')]),
    ('3/4  figure builds',
     [(f'fig0{k}', f'fig0{k}.py') for k in range(1, 7)]),
    ('4/4  anchor validation',
     [('.', 'validate_package.py')]),
]

def run(folder, script):
    print(f'  $ {folder}/{script}', flush=True)
    r = subprocess.run([PY, script], cwd=os.path.join(HERE, folder))
    if r.returncode != 0:
        sys.exit(f'\nBUILD FAILED at {folder}/{script} '
                 f'(exit {r.returncode})')

for title, steps in STAGES:
    print(f'\n=== Stage {title} ' + '=' * (46 - len(title)), flush=True)
    for folder, script in steps:
        run(folder, script)

print('\nBuild complete: numerical artifacts, CSVs, six figures, '
      'all anchors validated.')
