# Validation protocol

This protocol was fixed before the v1.0.0 release replay. Tolerances are never relaxed, and tests are never removed, to obtain a passing result.

## 1. Reproducibility levels (internal reporting framework)

| Level | Claim |
|---|---|
| 1 | Archived artifacts are preserved and their integrity can be verified |
| 2 | Published results can be verified against archived data, and figures regenerated |
| 3 | Part of the computational workflow can be re-executed |
| 4 | The complete computational workflow is re-executed end to end within a defined scope |
| 5 | Results have been reproduced by an independent party |

This is an internal framework, not an IEEE/ACM certification. v1.0.0 **enables** Level 4 for the entire numerical content of the article and **executed** Level 4 in clean environments (§5). Level 5 is **not assessed**.

## 2. Validation layers and acceptance criteria

| # | Layer | Tool | Acceptance criterion |
|---|---|---|---|
| V1 | Archival integrity | `python/verify_checksums.py` | every manifest entry well formed, present and matching; no unlisted file inside the archival scope; manifest LF-only and byte-sorted |
| V2 | Structure, metadata, data invariants, hygiene | `python/validate_repository.py` | checks S1–S11 pass (required files; single version string in all metadata; radial, connected feeders with non-negative loads (A7); readable tables; anchor-table schema; data mirrors identical to canonical modules; workflow references exist; Markdown links resolve; no file > 25 MiB; no private paths/credentials; replay outputs separated from references) |
| V3 | End-to-end replay | `python/reproduce.py` | every canonical stage exits 0; canonical validator reports 122/122 |
| V4 | Reproduced vs frozen references | `python/compare_reproduced_results.py` | identical file set, headers and row counts; non-numeric cells identical; numeric cells within $10^{-9} + 10^{-9}\lvert x_{\mathrm{ref}}\rvert$; timing fields excluded |
| V5 | Manuscript anchors | `python/validate_manuscript_anchors.py` | all 214 anchors pass: printed decimals d → $\lvert x - x_{\mathrm{printed}}\rvert \le 0.5\cdot10^{-d}$ (+1e-9); counts, verdicts and bus sets exact; stated bounds (`< 38 %`, `≥ 0.95 p.u.`) hold |
| V6 | Second implementation | `tests/test_independent_reimplementation.py` | max \|E_reimpl − E_engine\| ≤ 1e-9 MWh, both feeders, both monitored sets, 8 operating points |
| V7 | Analytical statements | `tests/test_theorem_and_propositions.py` | Theorem 1: LP optimum = closed form (≤ 1e-7 MWh, all 32 buses); Lemma 1 equality at the binding monitor (≤ 1e-12) and violation at +1e-6 p.u.; Corollary 1; Proposition 1; Proposition 3 (load, window, P^B, saturation) |
| V8 | AC certificates | `tests/test_ac_benchmark_certificates.py` | all 256 stored AC powers feasible; P_ac + 0.5 kW infeasible where P_ac < P^B; E_ac = η_c ΣP_ac; branch loading < 38 %; E_screen ≥ E_AC |
| V9 | Negative controls | `tests/test_negative_controls.py` | every corrupted copy makes its validator exit non-zero; every untouched copy passes |
| V10 | Citation metadata | `cffconvert --validate` (CI) | CITATION.cff valid against CFF 1.2.0 schema |
| V11 | Final artifact | extraction of the release ZIP into an empty directory, then V1–V9 | as above, on the extracted copy |

All validators return a non-zero process exit code on failure, so CI fails on any violated criterion.

## 3. Tolerance policy and rationale

| Quantity | Criterion | Rationale |
|---|---|---|
| Replay of stored numbers (V4) | 1e-9 absolute + 1e-9 relative | the workflow is deterministic double-precision arithmetic with no random component; replays on three Python/NumPy versions were bit-identical, so any non-zero difference signals a real change |
| Manuscript numbers (V5) | must round to the printed digits | the manuscript is the independent expected value; its precision is the printed precision |
| Integer quantities (bus counts, solve counts, gate verdicts, bus sets) | exact | no tolerance is meaningful |
| Closed form vs second implementation (V6) | 1e-9 MWh | identical mathematics, different code path; only floating-point summation order differs |
| Closed form vs LP (V7) | 1e-7 MWh | LP solver feasibility/optimality tolerances |
| AC maximality (V8) | 0.5 kW | the bisection tolerance stated in the manuscript |
| Figures | data tables only; images not byte-compared | font and renderer differences legitimately change image bytes |
| Runtimes | reported, never validated | hardware-dependent |

## 4. Independence of expected values

* Manuscript anchors are transcribed from the final manuscript text and tables (not from code output), and the observed values are produced by `python/csac_quantities.py`, which calls the canonical engine directly, forms every statistic itself and re-runs its own instrumented AC bisection. It does not read the frozen figure tables.
* The second implementation reads the language-neutral CSV/JSON mirrors and shares no code with the engine.
* The canonical in-workflow validator (`workflow/validate_package.py`, 122 checks) is retained as archived. Some of its expected values are engine values at 1e-5 or 1e-9 precision; it is therefore treated as a regression test of the canonical workflow, not as independent evidence.

## 5. Execution record of the v1.0.0 release validation

The release validation was executed on 9 December 2026 on Linux x86_64 with CPython 3.11.18, 3.12.3 and 3.13.18. Results, commands and environment details are recorded in `results/validation/release-v1.0.0/`. Remote GitHub Actions execution can only be confirmed after the repository is created; until then the CI workflow is verified statically (actionlint) and by executing the identical commands locally.

## 6. Status vocabulary

PASS · FAIL · NOT_RUN · NOT_APPLICABLE · BLOCKED. A NOT_RUN or BLOCKED item is never reported as PASS.
