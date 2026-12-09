# Changelog

All notable changes to this reproducibility package are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the package uses [Semantic Versioning](https://semver.org/) as follows: PATCH = metadata/documentation/minor fixes without numerical change; MINOR = added reproducibility capability or experiments; MAJOR = changes of architecture or methodology.

## [1.0.0] — 2026-12-09 — Initial archival release (prepared; publication pending)

### Added
- Canonical computational workflow (`workflow/`), byte-identical to the final research snapshot of 12–15 Sep 2026.
- Frozen reference results (`results/reference/`): 13 figure tables, AC-benchmark arrays, canonical build record.
- Reference figures (script outputs) and the final submitted figures; editable composition source.
- Machine-readable data mirrors (`data/`, `config/study_settings.json`) and experiment manifest (`config/experiments.json`).
- 214 manuscript-transcribed numerical anchors (`data/published/manuscript_anchors.csv`).
- Tooling: clean-copy replay (`python/reproduce.py`), reference comparison, manuscript-anchor validation, repository validation, cross-platform checksum verification, maintenance checksum generator.
- Tests: second implementation of the closed form, Theorem 1 LP check, Lemma 1, Corollary 1, Propositions 1 and 3, AC feasibility/maximality certificates, negative controls.
- Documentation (`docs/`), citation metadata, CI workflows.

### Checksum manifest history
- 2026-12-09 — initial generation for v1.0.0.

### Known issues
- See `docs/DISCREPANCY_REGISTER.md` (D1–D5); no reported number is affected.
