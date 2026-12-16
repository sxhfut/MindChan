# MindChan — Independent THMS Editorial Audit

**Score: 8.6/10** · **Verdict: Minor Revision, approaching acceptance**  
**Integrity assessment: No numerical drift detected. Conditional reproducibility sign-off.**

The editorial restructuring substantially improves readability and conceptual depth while preserving the underlying experimental evidence. Two verification limitations prevent unconditional sign-off.

## 1. R6 versus post-polish comparison

Baseline independently confirmed as HEAD `42fef6b`. Paired values show raw TeX / macro-expanded prose.

| Metric | Frozen R6 | Post-polish |
|---|---:|---:|
| Editorial score | 8.1/10 | **8.6/10** |
| Abstract words | 226 | **170** |
| Abstract inline mathematics | 1 | **0** |
| Abstract numbers | 12 / 31 | **0 / 0** |
| Body numbers per 100 words | 12.36 / 16.56 | **0.67 / 1.06** |
| Sentences containing ≥4 numbers | 56 / 65 | **1 / 1** |
| Sentences containing ≥7 numbers | 35 / 44 | **0 / 0** |
| Discussion words | 354 | **805** |
| Discussion share | 8.40% | **19.91%** |
| Discussion numbers per 100 words | 10.73 / 11.30 | **0.12 / 0.12** |
| Flagged clichés / prose em-dashes | 0 / 0 | **0 / 0** |
| Generated macro definitions | 228 | **228** |
| Distinct macros actually referenced | 220 | **222** |
| Main PDF pages | 10 | **10** |
| Standalone supplement | None | **3 pages** |
| Final reference columns, words | 578 / 0 | **280 / 269** |

Prose measurements exclude floats, headings, displayed equations, citations and cross-references. Numeric counting excludes alphanumeric identifiers.

## 2. Forensic integrity

| Verification | Independent result |
|---|---|
| Generated macro values | **228/228 PASS** |
| Canonical numerical cells | **99/99 PASS** |
| Claim-evidence ledger | **15/15 PASS** |
| Adversarial mutations | **44/44 PASS** |
| Biological participant outcomes | **0 populated across 144 rows** |
| Fabricated human-study findings | **None identified** |
| Private blind-leak scan | **PASS** — 15 PDFs, 50 ZIP members, zero exclusions |
| ZIP SHA-256 manifest | **49/49 PASS** via in-memory extraction and `shasum` |

The three principal verified result JSONs, generated macros, canonical table and claim ledger are byte-identical to R6.

Both protected HRI files are also byte-identical to HEAD and their ZIP counterparts.

| File | SHA-256 |
|---|---|
| `hri_study_template.csv` | `5fd3601c6b1d05ce10bdea26c58486b820c8f0f39a361008da9f6fde8c703a81` |
| `PROTOCOL_N36_PHYSICAL_HRI.md` | `b3bd69e29b54449aa68c203b6a319165fe027cbbc6fcd87796b6285bc3e70ac6` |

**Important distinction:** The manuscript and supplement contain 344 macro invocations covering 222 distinct definitions. Six `FullWire` contrast macros remain unused. Consequently, 228 generated macros are verified, but a claim that all 228 are rendered would be inaccurate.

## 3. Formatting and R6 closure

The main manuscript satisfies the [IEEE THMS regular-paper ten-page specification](https://www.ieeesmc.org/publications/transactions-on-human-machine-systems/information-for-authors-2/).

| Check | Result |
|---|---|
| Main PDF, embedded appendix | **10 pages, zero appendix** |
| Final References balance | **PASS**, approximately two lines difference |
| Supplemental PDF | **3 pages**, S1 / S2–S3 / S4 |
| Overfull horizontal/vertical boxes | **0** |
| Underfull boxes, badness 10000 | **0** |
| Existing blind-build log warnings | **0** |
| Journal figures | **5/5 vector**, minimum effective font 7.19 pt |

Four lesser underfull notices remain in the main log, maximum badness 7379.

| R6 issue | Closure assessment |
|---|---|
| Fig. 5(a) label spacing | **Closed.** Four labels clear error caps by at least 5 pt. |
| `tab:llm` binding assertion | **Substantially closed.** All six current bindings are correct. A cross-model macro swap still escapes detection. |
| S2 attended decay and zero imputation | **Closed editorially.** Component-only imputation and approximately 29–30% attenuation are disclosed. |
| Study-mode and future-date hardening | **Substantially closed.** Future dates and false biological classifications are rejected. Nonbiological input matching remains permissive, with constrained output labels. |

## 4. Editorial judgment

**Results:** The strongest improvement is the mechanistic explanation of threshold-dependent ghosting, deferred versus eliminated handover snaps, and the separation of geometric continuity from relational state. The supplement preserves the detailed statistical evidence without overwhelming the main argument.

**Discussion:** The expanded treatment of architectural coupling, timescale separation, autonomy and privacy truthfulness constitutes a meaningful conceptual contribution. The human-evidence boundary remains explicit.

Three minor corrections remain advisable.

- Replace claims of eliminating ghosting with **reducing ghosting**. S1 reports residual energy of 0.2213 and a 52.27% reduction.
- Replace “human reciprocation” with “simulated reciprocation” in the offline ablation interpretation.
- Correct the submission checklist to explicitly include the standalone supplemental PDF.

## 5. Reproducibility qualification

The repository strict verifier completed its preceding statistical checks but stopped at temporary figure regeneration. The read-only sandbox denied `/tmp` creation, and automatic approval requests failed. Consequently, fresh ZIP-directory extraction, complete strict verification and clean-room LaTeX recompilation could not be independently certified.

All 49 archived checksums passed independently, and all 47 archive payloads with working-tree counterparts matched byte-for-byte.

**Final recommendation — 8.6/10, Minor Revision.** The two-layer editorial strategy is successful. No experimental regression was identified. Complete the remaining wording corrections and obtain a successful fresh clean-room build before declaring unconditional submission readiness.

*Author-side independent pre-submission assessment. No repository files were modified.*