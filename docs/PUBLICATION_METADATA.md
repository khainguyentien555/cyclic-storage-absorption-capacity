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
| Status | submitted 30 September 2026; under peer review | manuscript footnote; author records |
| Peer-review model | single-anonymous: reviewers know the authors' identities (IEEE PES Transactions policy; PES requires author names and affiliations on the first page of submitted manuscripts) | IEEE PES Transactions Reviewer and Associate Editor Guidelines; PES FAQs for Transactions Authors |
| Manuscript ID | not recorded in the archive (the template placeholder is still present in the author copy) | — |
| Year, volume, issue, pages / article number | not yet assigned | — |
| Article DOI | not yet assigned | — |
| ORCID iDs | not available in the archive — please add | — |
| Package DOI (Zenodo) | not yet assigned | — |
| Package version | 1.0.0 | `VERSION` |
| Repository URL (planned) | https://github.com/khainguyentien555/cyclic-storage-absorption-capacity | to be confirmed after the repository is created |

## Package authorship

`CITATION.cff` lists **Tien-Khai Nguyen** as the creator of the software package (computational lead and maintainer) and the four manuscript authors, in manuscript order, in `preferred-citation`. The two lists are allowed to differ by design (CFF 1.2.0). **Author confirmation required:** whether co-authors who contributed code or data should be added as package authors, and ORCID iDs for all.

## Public release during review

The journal uses single-anonymous review, so a public, identifiable repository does not compromise the review process. IEEE's article-sharing policy also permits authors to post the submitted version of an article on personal or institutional websites and on preprint servers. The repository can therefore be public before the editorial decision once **all co-authors have approved** its release. Until the article is accepted:

* do not create the `v1.0.0` GitHub Release, tag or Zenodo record (bibliographic metadata are incomplete and the revision may change numbers);
* if the revision changes any reported number, update `data/published/manuscript_anchors.csv`, re-run the full validation and record the change in `CHANGELOG.md`.

## To update on acceptance (before tagging the public release)

1. `CITATION.cff`: change `preferred-citation.status`, add `year`, `volume`, `issue`, `start`/`end` or `article-number`, `doi`.
2. `citation.bib`: replace the `@misc` entry with the final `@article` entry (verify against the IEEE Xplore/Crossref record, not a search-engine export).
3. `README.md` "Associated publication", this file, and `docs/GITHUB_RELEASE_NOTES.md`.
4. If any number changed during revision: update `data/published/manuscript_anchors.csv`, re-run the full validation, and record the change in `CHANGELOG.md`.
