# R6 forensic audit — commit `10367fb`

**IEEE THMS reaches the 8.0 submission threshold.** My independent pre-submission assessment is **8.1/10 — Minor Revision**.

| Track | R1 | R2 | R3 | R4 | R5 | **R6** |
|---|---:|---:|---:|---:|---:|---:|
| IEEE THMS | 3.5 | 5.5 | 6.5 | 7.2 | 7.6 | **8.1** |
| ACM/IEEE HRI | 2.5 | 4.0 | 4.5 | 5.0 | 5.2 | **5.4** |

## Verification results

| Audit item | Independently executed result | Verdict |
|---|---|---|
| Physical ZIP extraction | 48/48 checksums, 12/12 snapshot files | PASS |
| Deterministic reproduction | 15/15 claims, 99/99 cells, 228/228 macros, 44/44 mutations | PASS |
| Fresh THMS compilation | 10 pages, zero Overfull, zero warnings | PASS |
| Private blind-leak scan | 13 blind PDFs, 49 ZIP members, zero exclusions | PASS |
| R5-M01 | All nine archived contradictions repaired | Closed for archived cases |
| R5-M02 | Correct A1 p-values of 2.38×10⁻⁷ and 1.53×10⁻⁵ | CLOSED |
| R5-M03 | All four stacks contain 120/120 observations | CLOSED |
| R5-H01 | 46 adversarial CLI tests, exact unauthorized mode rejected | Partial |
| C3 timing | 28/28 misses held exactly 120 ticks | PASS |
| Dual-track separation | 0.985% containment, zero shared figure stems | PASS |
| Bibliography | 43/43 THMS and 28/28 HRI matched archived OpenAlex records | PASS offline |

## Remaining findings

The additional adversarial tests uncovered four issues worth addressing.

- **Semantic enforcement.** New contradictory wording can still pass the scorer, despite all nine original cases being repaired.
- **HRI provenance.** Alternative caller-supplied headings can still misrepresent synthetic results.
- **Controller sensitivity.** The documented alternate decay assumption reduces the overall modeled effect from 0.0868 to 0.0604. A separate three-second boundary rounding defect remains.
- **Presentation and regression coverage.** Figure 5(a) retains minor label overlap. Deliberately restoring the incorrect Table IV macro still passes automated strict verification.

These findings are documented with executable reproductions. The live OpenAlex refresh was unavailable because network approval failed. The offline DOI and normalized-title comparisons were completed.

**Recommendation:** Submit THMS first after targeted minor corrections. Keep HRI staged pending institutional approval, preregistration and physical human-participant evaluation. Firmware/HIL mute verification and multi-unit bench traces remain outstanding.

## Deliverables

- [Complete R6 forensic audit report](</Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/review-stage/R6_FORENSIC_AUDIT_10367fb.md>)
- [Executable verification evidence package — 53 files](</tmp/MindChan-R6-10367fb.ndEjG7/MindChan_R6_10367fb_evidence.zip>)

The full replay completed twice in separate fresh directories. All **121 tracked repository files remain byte-identical** to the frozen commit.

This is an advisory pre-submission assessment. No official editorial decision or submission was made.