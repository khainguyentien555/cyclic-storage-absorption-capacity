# Publication metadata

Source of every field: the final submitted manuscript (version of 30 September 2026). Fields that do not exist yet are marked **not yet assigned** and are deliberately absent from `CITATION.cff` and `citation.bib`.

| Field | Value | Verified from |
|---|---|---|
| Title | Cyclic Storage Absorption Capacity Bounds for Feeder-Constrained BESS Sizing in EV Fast-Charging Stations | manuscript title page |
| Authors (in order) | Tien-Khai Nguyen; Thi-Minh-Chau Le; Trong-Nghia Le (Member, IEEE); Hoang-Minh-Vu Nguyen | manuscript title page |
| Corresponding author | Hoang-Minh-Vu Nguyen | manuscript footnote |
| Affiliations | T.-K. Nguyen and T.-N. Le: Dept. of Electrical and Electronics Engineering, Ho Chi Minh City University of Technology and Engineering (HCMUTE), Vietnam · T.-M.-C. Le: School of Electrical and Electronic Engineering, Hanoi University of Science and Technology (HUST), Vietnam · H.-M.-V. Nguyen: Dept. of Urban Infrastructure Engineering, University of Architecture Ho Chi Minh City (UAH), Vietnam | manuscript footnote |
| Funding acknowledgement | HCMUTE, HUST and UAH, Vietnam | manuscript footnote |
| Venue | IEEE Transactions on Smart Grid | submission record (manuscript template and cover letter) |
| Status | submitted 30 September 2026; under double-blind review | manuscript footnote; author records |
| Manuscript ID | not recorded in the archive (the template placeholder is still present in the author copy) | — |
| Year, volume, issue, pages / article number | not yet assigned | — |
| Article DOI | not yet assigned | — |
| ORCID iDs | not available in the archive — please add | — |
| Package DOI (Zenodo) | not yet assigned | — |
| Package version | 1.0.0 | `VERSION` |
| Repository URL (planned) | https://github.com/khainguyentien555/cyclic-storage-absorption-capacity | to be confirmed after the repository is created |

## Package authorship

`CITATION.cff` lists **Tien-Khai Nguyen** as the creator of the software package (computational lead and maintainer) and the four manuscript authors, in manuscript order, in `preferred-citation`. The two lists are allowed to differ by design (CFF 1.2.0). **Author confirmation required:** whether co-authors who contributed code or data should be added as package authors, and ORCID iDs for all.

## Double-blind review

The manuscript states that the exact branch limits and the full utilisation vector are provided in the reproducibility package. While the article is under double-blind review:

* keep this repository **private**;
* if reviewers need access, share an **anonymised copy** (author names, affiliations, URLs and document properties removed, e.g. through an anonymising mirror service or a ZIP uploaded as review supplementary material) and only if the journal's double-blind policy allows it;
* do not cite the GitHub URL in the review version of the manuscript.

## To update on acceptance (before tagging the public release)

1. `CITATION.cff`: change `preferred-citation.status`, add `year`, `volume`, `issue`, `start`/`end` or `article-number`, `doi`.
2. `citation.bib`: replace the `@misc` entry with the final `@article` entry (verify against the IEEE Xplore/Crossref record, not a search-engine export).
3. `README.md` "Associated publication", this file, and `docs/GITHUB_RELEASE_NOTES.md`.
4. If any number changed during revision: update `data/published/manuscript_anchors.csv`, re-run the full validation, and record the change in `CHANGELOG.md`.
