# Release notes — Initial Archival Release — v1.0.0

> Paste everything below the line into the GitHub release form (tag `v1.0.0`, target `main`). Complete the "Associated publication" section with the verified DOI before publishing.

---

## Initial Archival Release

This release accompanies the research article on cyclic storage absorption capacity (CSAC): a feeder-side certificate of whether a radial distribution feeder can restore the energy that a battery at an EV fast-charging station discharged, before the next duty cycle.

### Associated publication

T.-K. Nguyen, T.-M.-C. Le, T.-N. Le and H.-M.-V. Nguyen, “Cyclic Storage Absorption Capacity Bounds for Feeder-Constrained BESS Sizing in EV Fast-Charging Stations,” *IEEE Transactions on Smart Grid*. **[Add year, volume, pages and DOI from the publisher record before publishing.]**

### Included artifacts

- Canonical computational workflow (Python), byte-identical to the frozen research snapshot: CSAC engine, forward–backward-sweep AC solver, IEEE 33-bus and IEEE 69-bus feeder data, station-duty model, Table II, IEEE 69-bus and AC-benchmark scripts, figure scripts and a 122-check anchor validator
- Machine-readable mirrors of all inputs (`data/`, `config/`) and an experiment manifest
- Frozen reference results: 13 figure tables and the AC-benchmark arrays (1,002 nonlinear solves)
- Reference figures (script outputs) and the final submitted figures, plus the editable figure-composition source
- 214 numerical anchors transcribed from the manuscript
- Replay, comparison, integrity and validation tooling; independent test suite
- SHA-256 archival manifest with coverage check; file inventory
- GitHub Actions workflow: full replay on CPython 3.11/3.12/3.13 (Linux) and 3.12 (Windows); CFF schema validation

### Reproducibility scope

- Every number in Table I, Table II and Sections IV-A–IV-F, and the data of all six figures, is regenerated from source by `python python/reproduce.py` (≈ 15 s) and verified.
- Not regenerable by code: the manual PowerPoint layout of the final composite figures. Runtimes are hardware-dependent and not validated.
- Internal level: **Level 4 — end-to-end computational reproduction within the declared scope** (internal framework, not an external certification). Independent third-party reproduction: not assessed.

### Validation status (release validation, 9 December 2026)

| Check | Result |
|---|---|
| Archival SHA-256 manifest, incl. coverage | PASS |
| Repository structure, metadata, data invariants, hygiene (11 checks) | PASS |
| End-to-end replay, all canonical stages | PASS (CPython 3.11.18, 3.12.3, 3.13.18; Linux x86_64) |
| Reproduced vs frozen references (13 tables, benchmark arrays) | PASS — bit-identical |
| Canonical anchor validator | PASS (122/122) |
| Manuscript anchors (expected values from the manuscript) | PASS (214/214) |
| Independent re-implementation, Theorem 1 LP, Lemma 1, Corollary 1, Propositions 1 and 3, AC certificates | PASS |
| Negative controls (corrupted copies must fail) | PASS |
| CITATION.cff schema (CFF 1.2.0) | PASS |
| Final ZIP extracted into an empty directory and re-validated | PASS |
| GitHub Actions remote run | **[confirm the run on the tagged commit before publishing]** |

### Computational environment

Pure Python (NumPy, pandas, Matplotlib; SciPy and pytest for tests). No commercial solver, MATLAB or PowerWorld is required. Exact environment: `environment/requirements-lock.txt`.

### Known limitations

LinDistFlow screening under assumptions A1–A7 with AC as an ex-post benchmark; balanced benchmark feeders with adopted (not conductor-derived) branch ratings; declared deterministic load and station profiles. Minor code-label/docstring inconsistencies that do not affect any reported number are listed in `docs/DISCREPANCY_REGISTER.md`. Full list: `docs/KNOWN_LIMITATIONS.md`.

### Citation and license

Cite the article and this package version (see `CITATION.cff`). Code: MIT (`LICENSE`); data, results and documentation: CC BY 4.0 (`LICENSE-CC-BY-4.0.md`); figures: see `LICENSE_NOTICE.md`.

### Release assets

- `cyclic-storage-absorption-capacity-v1.0.0.zip` — the validated package (repository contents at the ZIP root)
- `cyclic-storage-absorption-capacity-v1.0.0.zip.sha256` — SHA-256 of the ZIP

Verify: `sha256sum -c cyclic-storage-absorption-capacity-v1.0.0.zip.sha256` (Linux), `shasum -a 256 -c …` (macOS) or `Get-FileHash .\cyclic-storage-absorption-capacity-v1.0.0.zip -Algorithm SHA256` (Windows PowerShell).

### Version

v1.0.0
