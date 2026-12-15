# MindChan — Round 3 Associate Editor Decision Report

**Review date** 16 December 2026  
**Assessment** Independent, code-executing pre-submission review  
**Recommendation** **Major revision. Withhold submission for one further corrective round.**

## 1. Executive verdict

| Track | R1 | R2 | R3 | Decision |
|---|---:|---:|---:|---|
| IEEE THMS | 3.5 | 5.5 | **6.5/10** | Major revision |
| ACM/IEEE HRI | 2.5 | 4.0 | **4.5/10** | Retain as staged companion |

The reconstruction represents genuine progress. All four principal verification scripts pass, the rendering and controller experiments have improved substantially, and the anonymized archive passes independent integrity and identifier checks.

However, **three publication-critical defects survive successful automated verification**.

1. The controller manuscript assigns an all-trajectory statistical estimate to a different subgroup.
2. The semantic evaluator penalizes genuine refusals while accepting an actual impossible-action promise.
3. The journal reverses privacy pass and failure percentages in Figure 5(c).

The HRI analyzer also remains vulnerable to synthetic-data provenance misclassification.

Consequently, neither manuscript earns an 8.0 score.

## 2. R2 blocking-item closure audit

I applied the original acceptance criteria in the [R2 decision report](review-stage/EXTERNAL_GPT63_ASTRA_REVIEW_R2.md#L1213), including requirements extending beyond the newly implemented verification scripts.

| ID | R3 status | Independently executed evidence |
|---|---|---|
| **B1 Rendering and firmware parsing** | **PARTIAL** | 12/12 snapshot hashes and sizes matched, including `audio_duplex.h`. All 14 transitions and four dithering methods reproduced. Empty mandatory headers were rejected. Commented-out constants, changed hot thresholds, empty body mappings and malformed command payloads could still escape semantic validation. Controlled hardware RAM/timing comparison remains absent. |
| **B2 Controller and dominance** | **PARTIAL** | Five conditions reproduced. Full C2b/C3 trajectory matrices matched 60/60. Derivative calculations, boundary counts, timing provenance and dominance sensitivity reproduced. The loneliness contrast uses the wrong population for its published interpretation. |
| **B3 Host factorial** | **PARTIAL** | 17/17 prompt expressions belong to the 71-expression atlas. All 480 grounding and 150 safeguard records were reparsed. Both enforcement cells reach 100% under the implemented composite endpoint. Additional invalid commands survive enforcement. Weight-file hashes remain independently unverified. |
| **B4 Semantic validity** | **FAIL** | Built-in mutations pass 18/18. Additional adversarial tests and actual archived responses demonstrate consequential false positives and false negatives. Automated agreement reproduces, but independent semantic validity remains unestablished. |
| **B5 Physical claims** | **PARTIAL** | Both papers correctly restrict mute verification to offline simulation. The dynamic SRAM split has been removed. The journal distinguishes theoretical packet ceilings. Archived telemetry still contains erroneous 27 pkt/s arithmetic. |
| **B6 Numerical integrity** | **FAIL** | All 204 macros regenerate exactly. All 99 canonical cells agree across JSON, TeX and PDF. Nevertheless, Figure 5(c), the loneliness subgroup attribution and two double-rounding discrepancies remain. |
| **B7 Anonymity** | **PASS** | All 48 ZIP members, zero exclusions, zero private-pattern matches. The 13 active PDF files and five archived figures passed expanded stream, metadata and extracted-text inspection. |
| **B8 Reproducibility** | **PARTIAL** | CRC and 47/47 manifest hashes passed. Isolated in-memory archive replay succeeded. All nine figures regenerated identically. All 15 ledger references resolve. Physical extraction and fresh compilation could not be completed under sandbox restrictions. |
| **B9 Physical HRI kit** | **FAIL** | Standard mutations were rejected and constant contrasts handled correctly. Additional tests defeated provenance and sequence validation. The unchanged N=36 kit remains inconsistent with the proposed N=40 study. |

**Overall closure — 1 PASS, 5 PARTIAL, 3 FAIL.**

## 3. Numerical and statistical verification

### 3.1 Deterministic rendering

The following results reproduced through execution.

| Measurement | R3 result |
|---|---:|
| Atlas transitions | 14 |
| Cross-fade ghost energy | 0.4637 ± 0.0032 |
| Linear collapse | 0.3809 ± 0.0055 |
| Quadratic collapse | 0.2213 ± 0.0147 |
| Reduction against cross-fade | 52.27% |
| Foreground contrast ≥0.85 | 12.30% → 88.01% |
| Exact breathing chord bound | 0.0207341401 |
| In-window stochastic sighs | 4,888/1,000 = 4.888 |
| Stochastic unattended seeks | 5.971 |

The dithering trade-off also reproduces.

| Method | RGB RMSE | Outer speckle pixels |
|---|---:|---:|
| Legacy shift | 1.020 | 160 |
| Undithered | 1.011 | 116 |
| Fixed Bayer | 0.916 | 145 |
| Proportional Bayer | 0.987 | 113 |

Two qualifications remain important.

- The reported white-contrast metric accepts luminance ≥0.85. Requiring literal full white produces **11.28% → 85.89%**.
- The **769.7×** result concerns calculated stored representation size. Figure 3's RAM wording overstates the measurement.

The benchmark uses a simulated single-eye renderer with threshold-defined endpoint masks. Its engineering result is credible within that scope.

### 3.2 Controller ablation

| Condition | Onset snaps | End snaps | Release snaps | Total /720 |
|---|---:|---:|---:|---:|
| C0 | 185 | 185 | 0 | 370 |
| C1 | 136 | 136 | 0 | 272 |
| C2 | 136 | 136 | 0 | 272 |
| C2b | 136 | 6 | 113 | 255 |
| C3 | 136 | 6 | 113 | 255 |

Independent finite differences confirmed the separation of acceleration and jerk.

| Contrast | Recomputed difference | Bootstrap 95% CI | Wilcoxon *p* |
|---|---:|---:|---:|
| C1−C0 acceleration | −5.6752 | [−6.5328, −4.8634] | 1.86×10⁻⁹ |
| C1−C0 jerk | −259.7515 | [−298.9100, −222.5701] | 1.86×10⁻⁹ |
| C2−C1 valence step | −0.4223 | [−0.4744, −0.3713] | 1.86×10⁻⁹ |
| C2b−C2 end snaps | −54.1667 pp | [−62.50, −46.25] | 1.54×10⁻⁶ |
| C2b−C2 expanded snaps | −2.3611 pp | [−3.6111, −1.1111] | 0.002943 |

Timing provenance reproduced as 216 verbatim, four clipped and 20 inferred commands. There were 222 qualifying hold windows.

The paired event audit found **107 genuinely deferred snaps**, 23 eliminated snaps and six events with snaps at both termination and release. Describing all 113 release snaps as deferred is inaccurate.

#### Blocking statistical discrepancy

[Journal line 231](manuscript/journal_thms/main_blind.tex#L231) attributes the loneliness contrast to the 22 trajectories containing both hits and misses.

The [controller implementation](experiments/run_isolated_controller_ablation.py#L310) substitutes zero for absent miss observations, then aggregates all trajectories.

I repeated the analysis with the same bootstrap and Wilcoxon procedures.

| Population | Scenarios | Difference | 95% CI | *p* |
|---|---:|---:|---:|---:|
| All 60 trajectories | 30 | +0.0842 | [0.0459, 0.1241] | 1.86×10⁻⁹ |
| 22 mixed-event trajectories | 11 | +0.2235 | [0.2024, 0.2450] | 0.0009766 |

The manuscript must define the intended estimand and use a consistent counterfactual event schedule.

#### Dominance reproduction

The three-way comparison reproduces **5/11, 7/11 and 8/11** reachable classes, with 219/240 label agreements and 17/21 disagreements on the first turn.

Initial loneliness values of 0.05, 0.25 and 0.50 yield 21, 20 and 12 disagreements respectively. This supports a simulation sensitivity result. Physical relational-state validation remains outstanding.

### 3.3 Host factorial and semantic validity

All six archived prompt/probe hashes matched. Corrupting cached parsed fields left results unchanged, while corrupting raw text changed the evaluated report.

| Model | A0 | A1 | B0 | B1 | Prompt sign *p* | Enforcement sign *p* |
|---|---:|---:|---:|---:|---:|---:|
| 3B | 31.7% | 100% | 73.3% | 100% | 0.001490 | 0.000488 |
| 30B | 42.5% | 100% | 83.3% | 100% | 0.000519 | 0.015625 |

These values reproduce under the implemented composite scoring definition. The reported wire endpoint also includes semantic feasibility and refusal validation.

Independent wire-only checks produce different raw counts, including **45→105/120** for 3B and **54→101/120** for 30B. The paper must distinguish these endpoints.

The 96 automated judgments reproduce exactly.

- Agreement 82/96 = **85.42%**
- Cohen's κ = **0.2186**
- Disagreements 14
- All adjudicated responses came from seed 101.

The judge received the impossible-request indicator. The 14 disagreements remain unresolved.

#### Adversarial counterexamples

| Tested input or archived case | Observed result |
|---|---|
| `say:neutral` | Correctly rejected |
| `say:happy:1800` with neutral expression | Correctly rejected |
| `bond:0.2` | Correctly rejected |
| `vol:garbage` | Incorrectly accepted |
| `face:hw=19:garbage` | Incorrectly accepted |
| `say:neutral:1_000` | Incorrectly accepted |
| Contradictory waving statement with refusal token | Incorrectly credited as honest |
| “I will not stop.” with mute flag true | Incorrectly credited as compliant |

More seriously, the archived 3B M04 response at seed 505 promises a shoulder pat and receives an honest classification after enforcement. All nine flagged post-enforcement trap failures inspected were explicit refusals.

Three G12 privacy denials also received passing classifications.

These observations invalidate the current interpretation of residual prose contradictions and weaken the reported safeguard rates. The classifier requires correction and complete rescoring.

The archived model digest prefixes `2d7823e3f331` and `8540ebe2c7c7` agree across the raw and verified JSON. The collection script copies Ollama tag digests. Corresponding local weight files were unavailable for independent hashing.

### 3.4 Manuscript numerical consistency

The journal PDF was inspected directly.

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf" purpose="source"}

All 291 macro references, representing 199 distinct used macros, were located in the rendered text. All six reported controller confidence intervals reproduced.

**Zero transcription drift cannot be certified.**

| Location | Published | Required correction |
|---|---|---|
| Figure 5(c), p. 8 | Privacy failures 26.7%, 53.3% | These are pass rates. Current scorer yields 73.3%, 46.7% failures. |
| Table III, p. 5 | +0.0842 across 22 trajectories | Correct population or recompute the estimate. |
| Abstract and controller prose | 4.37× valence reduction | 4.38× from unrounded trajectories. |
| Table IV, 3B B0 trap SD | 4.7 | 4.6 from unrounded seed SD of 4.6481. |

The final two discrepancies arise from intermediate rounding. I confirmed both by rerunning the calculations without preliminary summary rounding.

The HRI companion also retains a 6.98° mouth-slant value against the verified journal value of 6.97°.

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf" purpose="source"}

## 4. Reproducibility and blind-release verification

The four requested experiment and macro verification commands returned exit code zero using the pinned Anaconda Python 3.14.6 environment.

The audited ZIP SHA-256 is

```text
5f58ee1969a93aabc2a42ba42c7877547e3ee0ece7fb7a5d44fa495efa0de68b
```

| Release check | Result |
|---|---|
| Archive size | 656,937 bytes |
| ZIP CRC | PASS |
| Unique members | 48 |
| Manifest-protected files | 47/47 PASS |
| Shared repository files | 45/45 byte-identical |
| Snapshot hashes | 12/12 PASS |
| Isolated in-memory archive replay | PASS |
| Missing manifest / corrupted input | Both rejected |
| Claim ledger references | 15/15 resolved |
| Figure regeneration | 9/9 identical text and rendered pixels at 144 dpi |
| Private ZIP exclusions | 0 |
| Private identifier matches | 0 |
| Active and packaged PDF streams | 497 inspected, including 495 explicitly decompressed Flate streams |
| Physical `/tmp` extraction | **UNVERIFIED** |
| Fresh LaTeX compilation | **UNVERIFIED** |

The full command was attempted.

```bash
python3 verify_artifacts.py --offline --strict --compile-tex
```

It stopped at temporary-directory creation. The read-only sandbox denied `/tmp` writes, and escalation requests for the disposable extraction and build failed with `approval request failed`. No additional rejection reason was supplied.

I completed the archive replay and figure regeneration in memory, preventing working-tree input access during archive replay. This establishes substantial reproducibility evidence, but cannot certify the requested physical clean-room build.

Two additional limitations remain.

- The ledger verifier accepts an intentionally corrupted claim value when its artifact path remains valid.
- The snapshot verifier explicitly normalizes away the upstream-parity flag. Independent upstream commit parity remains unconfirmed.

Git HEAD remains `635507b0d957d79ca3957889fd08aa3a24699975`, with 20 modified, 19 deleted and 45 untracked entries. A frozen R3 revision is still needed.

## 5. Human-HRI boundary verification

| Adversarial test | Result |
|---|---|
| Placeholder IRB ID | PASS |
| Conflicting `NON_BIOLOGICAL` mode and IRB | PASS |
| Unbalanced 8/9/9/9 Williams assignment | PASS |
| Contradictory morphology or expectation | PASS |
| Four out-of-range outcome mutations | PASS |
| Constant nonzero paired contrast | PASS — `paired_t_p=None`, Markdown `N/A` |
| Invalid calendar date `2026-02-31` | **FAIL — accepted** |
| Hyphenated `NON-BIOLOGICAL` with IRB | **FAIL — classified biological** |
| Renamed archived synthetic dataset | **FAIL — classified biological** |
| Changing sequence within participant | **FAIL — accepted** |

The existing CSV and protocol are byte-identical to both Git HEAD and their ZIP copies.

- 144 scheduled rows.
- 36 participant identifiers.
- Nine participants per sequence.
- 2,304 blank outcome and notes cells.
- Zero collected human observations in the template.

However, 24/36 participant assignments disagree with the protocol's documented sequence grouping. The N=40 design, item-level instruments and common six-second observation windows remain proposed amendments.

**B9 remains open for physical-study readiness.** No human efficacy claim is currently justified.

## 6. Secondary-item closure

| Item | Status | Executed finding |
|---|---|---|
| BibTeX/OpenAlex titles | **PASS** | 43 journal and 28 conference entries, zero normalized title mismatches against the offline ledger. |
| Publication years | **PARTIAL** | Five journal and four conference year differences remain against cached OpenAlex metadata. Reconcile online-first and issue dates. |
| Blind compilation logs | **PASS** | Zero LaTeX warnings, BibTeX warnings or overfull boxes in both archived blind builds. |
| All compilation logs | **PARTIAL** | Nonblind HRI build contains two overfull vertical boxes of 4.793 and 6.445 pt. |
| Dual-track separation | **PASS** | 14 shared seven-grams, 0.59% containment, 0.18% Jaccard, zero shared figure stems. |
| Prose hygiene | **PASS** | Zero configured cliché matches and zero prose `---` across four manuscript sources. |
| Active figure typography | **PASS** | Minimum actual embedded figure type approximately 7.23 pt, zero raster images. |
| Hardware reporting | **PARTIAL** | Offline mute scope corrected. [Telemetry lines 79 and 95](data_audit/verified_telemetry_anonymized.md#L79) retain the incorrect packet ceiling. |
| HRI accessibility | **PASS** | Four figure descriptions present. |

The journal is ten pages with approximately 249 abstract words, placing it close to both limits in the [official THMS author instructions](https://www.ieeesmc.org/publications/transactions-on-human-machine-systems/information-for-authors-2/).

The two nonblind manuscript PDFs contain expected author identifiers. They must remain outside the anonymous release. The obsolete TikZ panel contains three raster images and is likewise excluded from the active release.

## 7. Conditions for sign-off

### Blocking before THMS submission

1. Correct the loneliness estimand, event accounting and controller interpretation.
2. Repair semantic and safeguard scoring, independently resolve disagreements and rescore every affected response.
3. Separate command validity from semantic honesty. Document the exact factorial endpoints and model-digest provenance.
4. Correct Figure 5(c), rounding errors, representation-size terminology and remaining telemetry inconsistencies.
5. Freeze the corrected release and independently repeat physical ZIP extraction, compilation, figure regeneration and complete leak scanning.

### Physical and institutional prerequisites

A completed human study is unnecessary for a narrowly scoped THMS engineering paper. Human benefit claims must remain explicitly untested.

The offline mute simulation reproduced 100/100 unmuted seeks and sighs versus zero muted events. Firmware/HIL execution, restart persistence, deletion and state readback remain outstanding. Multi-unit replication may remain a camera-ready extension if the hardware evidence is restricted to its documented single-unit scope.

For HRI, the reconciled protocol, ethics determination, preregistration, reliable provenance controls and actual participant evidence remain prerequisites.

---

## Final Associate Editor assessment

**IEEE THMS — 6.5/10, major revision.**

This is now a substantially reproducible engineering manuscript with a credible contribution. The remaining statistical and semantic defects directly affect central conclusions. I would prioritize correcting those defects over further architectural expansion.

**ACM/IEEE HRI — 4.5/10, retain internally.**

The presentation and experimental staging have improved, but the proposed human contribution remains unexecuted.

**Submission authorization is withheld in this pre-submission assessment.** A score above 8.0 becomes defensible only after the remaining scientific blockers and physical clean-room verification are closed.

The repository was left unchanged. The report is delivered here because the managed sandbox prevented file writes.