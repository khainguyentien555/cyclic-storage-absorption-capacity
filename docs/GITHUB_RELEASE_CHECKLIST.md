# GitHub release checklist — v1.0.0

Tick an item only when the evidence named in the right-hand column exists.

## A. Before making the repository public (permitted during review: IEEE PES Transactions use single-anonymous review)

| ✓ | Item | Evidence |
|---|---|---|
| ☐ | Review model confirmed as single-anonymous for this submission (no double-anonymous option selected at submission) | submission record |
| ☐ | All co-authors approved public release of code, data and figures | written confirmation (e-mail) |
| ☑ | License chosen: MIT (code), CC BY 4.0 (data, results, documentation); figures reserved until publication — `LICENSE`, `LICENSE-CC-BY-4.0.md`, `LICENSE_NOTICE.md` | commit |
| ☐ | Figures: publisher copyright/reuse terms checked after copyright transfer for `figures/reference/manuscript_final/` | IEEE author-reuse terms |
| ☐ | (Before the v1.0.0 Release, not before going public) Publication metadata completed (`docs/PUBLICATION_METADATA.md` §"To update on acceptance") | CITATION.cff valid; DOI resolves |
| ☐ | Manuscript anchors updated if the revision changed any number; full validation re-run | `MANUSCRIPT ANCHORS: PASS` |
| ☐ | ORCID iDs added (optional but recommended) | CITATION.cff |

## B. Repository and CI

| ✓ | Item | Evidence |
|---|---|---|
| ☐ | Repository `cyclic-storage-absorption-capacity` created (private), no auto-generated README/.gitignore/license | GitHub settings |
| ☐ | All files uploaded with the directory structure intact, including `.github/workflows/` | repository root shows `.github`, `.gitattributes`, `.gitignore` |
| ☐ | Actions run "Computational reproduction and validation" green on `main` for all 4 matrix jobs + CFF job | Actions page |
| ☐ | Badge in README renders and points to the correct workflow | README |
| ☐ | "Cite this repository" appears in the sidebar | repository page |
| ☐ | About: description, website (article DOI), topics set | repository page |

## C. Release

| ✓ | Item | Evidence |
|---|---|---|
| ☐ | (Recommended) Settings → Releases → release immutability enabled before publishing | settings |
| ☐ | (Optional) Zenodo–GitHub integration enabled for this repository before publishing | Zenodo GitHub page |
| ☐ | Tag `v1.0.0` on the validated commit; Actions green on that exact commit | Actions run for the tag |
| ☐ | Release title "Initial Archival Release — v1.0.0"; notes from `docs/GITHUB_RELEASE_NOTES.md` with DOI completed | release page |
| ☐ | Assets attached: `cyclic-storage-absorption-capacity-v1.0.0.zip` and `.zip.sha256`; downloaded asset hash re-checked | `sha256sum -c` |
| ☐ | Zenodo record checked: files, authors, version, license, related publication DOI | Zenodo record |
| ☐ | Zenodo DOI badge and citation added to README/CITATION.cff in a follow-up commit (v1.0.1 if the archived content changes) | commit |

## D. Never

* Never delete or move a published tag or release to change its content.
* Never regenerate `checksums/REFERENCE_SHA256SUMS.txt` to silence a failure.
* Never weaken a validation test or tolerance to obtain a green badge.
