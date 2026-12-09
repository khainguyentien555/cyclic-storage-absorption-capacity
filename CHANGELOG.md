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

### Changed (2026-12-09, before any tag or release)
- Licensing decided: MIT for code (`LICENSE`), CC BY 4.0 for data, results and documentation (`LICENSE-CC-BY-4.0.md`); figures reserved until publication (`LICENSE_NOTICE.md`). `CITATION.cff` states the licenses.
- Review-model statement corrected: IEEE PES Transactions use single-anonymous review (the earlier text stated double-blind review). README, `docs/PUBLICATION_METADATA.md` and the release checklist updated accordingly.
- `LICENSE` and `LICENSE-CC-BY-4.0.md` added to the archival checksum scope and to the required-file check.

### Checksum manifest history
- 2026-12-09 — initial generation for v1.0.0.
- 2026-12-09 — regenerated after the documented licensing and metadata change above (adds `LICENSE`, `LICENSE-CC-BY-4.0.md`; updates `CITATION.cff`, `python/checksum_scope.py`, `python/validate_repository.py`). No canonical source, input or reference file changed.

### Known issues
- See `docs/DISCREPANCY_REGISTER.md` (D1–D5); no reported number is affected.
