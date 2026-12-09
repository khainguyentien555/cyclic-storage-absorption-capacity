# Evidence of the v1.0.0 release validation (9 December 2026)

For each interpreter the complete repository was copied into an empty temporary directory and the following commands were executed in order; every one returned exit status 0.

```
python python/verify_checksums.py
python python/validate_repository.py
python python/reproduce.py
python python/validate_manuscript_anchors.py
python -m pytest -q -p no:cacheprovider tests
python python/verify_checksums.py        # again, after the replay: protected files untouched
```

| Environment (Linux x86_64) | Console log | Result |
|---|---|---|
| CPython 3.11.18, NumPy 2.4.6, pandas 3.1.2, Matplotlib 3.11.2, SciPy 1.17.1 | `cpython-3.11.log` | PASS |
| CPython 3.12.3, exact lock file | `cpython-3.12.log` | PASS |
| CPython 3.13.18, NumPy 2.5.5, pandas 3.1.2, Matplotlib 3.11.2, SciPy 1.18.1 | `cpython-3.13.log` | PASS |

Per environment, `*_run_manifest.json` records versions and stage timings, `*_reproduction_comparison.json` the table-by-table comparison with the frozen references (all bit-identical), and `*_manuscript_anchor_report.json` the 214 manuscript anchors with observed values.

The final release ZIP was additionally extracted into an empty directory and re-validated with the same commands; that record is delivered alongside the ZIP (`VALIDATION_REPORT.md`) because it necessarily post-dates the archive.

GitHub Actions results (including Windows) become available after the repository is created and are not claimed here.
