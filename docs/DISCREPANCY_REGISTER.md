# Discrepancy register

Every inconsistency found during the v1.0.0 audit is recorded here with its evidence. None of them changes a number reported in the manuscript. Canonical files were **not** edited to remove a discrepancy; proposed corrections require the authors' authorisation and would be released as v1.0.1 (code/documentation) or handled in the manuscript revision.

## D1 — IEEE 69-bus script prints full-monitored-set values under the label "relaxed candidate-screen" (MINOR, code label)

* **Where:** `workflow/code/run_csac_69bus_v2.py`, branch for a failed full-monitored-set gate.
* **Evidence:** the script calls `run_csac(...)` without `monitored_set`, so the engine default `"full"` is used, and prints `relaxed candidate-screen values on pass set (diagnostic only): min 2.989 … (λ = 1.2)` and `min 1.858 … (λ = 1.4)`. The manuscript (Sec. IV-D) reports candidate-screen minima of **3.457** and **3.420 MWh**. Recomputing with `monitored_set="candidate"` on the buses admitted by the candidate-only gate gives 3.4575 and 3.4196 MWh, i.e. the manuscript values. The July 2026 closure package already listed 3.457/3.420, produced before the engine default became the full monitored set.
* **Consequence:** none for the manuscript, which is correct. A reader running the script alone sees different numbers under a misleading label.
* **Validation:** the manuscript values are verified by anchors `b69.lam1.2.candidate_screen_min_on_pass_set` and `b69.lam1.4.candidate_screen_min_on_pass_set` (computed with the candidate-only screen).
* **Proposed correction (needs authorisation):** pass `monitored_set="candidate"` to the `run_csac` call whose output is labelled as the relaxed screen.

## D2 — Table II, row "V0 = 1.00 p.u.": n≠ cell shows 31/32 although the note declares n≠ undefined (MINOR, manuscript)

* **Where:** manuscript Table II and its note.
* **Evidence:** the table note states that at V0 = 1.00 p.u. the full-monitored-set gate fails and "therefore n≠ and ΔE are undefined", while the same row prints `FAIL 31/32 –`. The canonical sensitivity script computes the candidate-vs-full difference count irrespective of the gate; it returns 31.
* **Consequence:** an internal inconsistency within one table row; the gate verdict (FAIL) and the 5.5 % violation share are correct.
* **Validation:** anchor `t2.v0100.n_diff` confirms that 31 is what the code computes; the anchor note points here.
* **Proposed correction (author decision):** replace 31/32 by "–" (consistent with the note) or label it as a diagnostic count of the relaxed screen.

## D3 — Docstrings refer to earlier numbering of results (INFO, documentation)

* `csac_engine.py` header: "Consistent with Theorem 2 in the paper" — the final manuscript numbers this result Theorem 1.
* `run_csac_69bus_v2.py`: "(Proposition 3)" for the gate-failure consequence — Proposition 1 in the final manuscript.
* `sensitivity_33bus_ms.py`: "manuscript Table III structure" — Table II in the final manuscript; it also describes the n≠ threshold as "> 1 mWh" while the code uses 1e-6 MWh. With either threshold the counts are identical for every gate-passing scenario of Table II (13, 13, 15, 1, 13, 21, 5, 13, 19; verified with keys `t2.*.n_diff` and `t2.*.n_diff_1mWh` of `python/csac_quantities.py`).
* **Consequence:** none on results. Mapping to the final numbering is given in `docs/PAPER_TO_CODE_MAP.md`.

## D4 — Stale internal checksum list in the canonical snapshot (MINOR, provenance)

* **Where:** `code/SHA256SUMS.txt` inside the canonical snapshot (not released).
* **Evidence:** it records `evcs_duty.py` with SHA-256 `d55ba510…` (the July version); the canonical `evcs_duty.py` is `f58e5727…` after its station-profile code moved to `evcs_scenario.py`, which the list does not contain.
* **Consequence:** none on results; the list would falsely flag the canonical file as modified.
* **Resolution:** the list was excluded; `checksums/REFERENCE_SHA256SUMS.txt` is the only integrity manifest of this package.

## D5 — Superseded Fig. 2 build outputs in the canonical snapshot (INFO, provenance)

* `fig02_final.{svg,pdf,png}` in the snapshot were produced by an earlier version of `fig02.py`; the current `fig02.py` and `fig02a.py` produce the panel-only outputs from which the final Fig. 2 was composed. The stale files were excluded; the panel outputs are released as reference figures.

## Items checked and found consistent

* Maximum candidate-only relaxation gap: the final manuscript correctly states 0.182 MWh at **bus 12** (an earlier draft attributed it to bus 16; corrected before submission).
* Bus-18 CSAC: exact value 2.6595321047 MWh; printed 2.660 is correct (an interim 4-decimal table had produced 2.659 by double rounding; fixed before the final build).
* Maximum branch loading of the AC-corrected trajectories: 37.42 % (< 38 % as stated).
