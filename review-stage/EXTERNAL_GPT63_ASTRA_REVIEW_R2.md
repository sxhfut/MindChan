# MindChan — Independent Forensic R2 Review

**Review date** 16 December 2026  
**Assessment** External Reviewer #2 and Associate Editor perspective, independent pre-submission working report  
**Overall recommendation** **Withhold submission of both manuscripts.**

The reconstruction is substantial. The authors have resolved several serious R1 defects, including the canonical numerical table, the missing standalone implementation, the obsolete conference template, and the use of circular synthetic-persona ratings as scientific evidence.

However, independent execution exposed several new publication-critical discrepancies. Most importantly, **the advertised firmware autonomy verification is a Python simulation, the controller measures acceleration under the name of physical jerk, the journal reports incorrect confidence intervals, and the morphological classifier still accepts demonstrably impossible behavior.**

The repository's own verification suite passes despite these defects.

I have assessed the reconstructed working tree directly against [the original R1 review](review-stage/EXTERNAL_GPT63_ASTRA_REVIEW_R1.md). I excluded the existing R2 review file from my assessment.

---

# 1. R1 → R2 score progression

| Assessment dimension | THMS R1 | THMS R2 | HRI R1 | HRI R2 |
|---|---:|---:|---:|---:|
| Originality and potential contribution | 7.0 | 7.5 | 6.5 | 6.5 |
| Technical architecture | 6.5 | 7.5 | 6.0 | 7.0 |
| Experimental validity | 2.5 | 5.0 | 2.0 | 3.5 |
| Statistical rigor | 3.0 | 5.5 | 2.5 | 4.5 |
| Numerical integrity | 3.5 | 5.5 | 4.5 | 5.5 |
| Independent reproducibility | 2.5 | 8.0 | 2.5 | 6.5 |
| Presentation and figures | 6.0 | 7.5 | 5.5 | 7.0 |
| Venue compliance | 3.0 | 8.0 | 1.5 | 6.5 |
| Anonymization | 1.0 | 6.0 | 1.0 | 8.5 |
| **Overall editorial score** | **3.5** | **5.5** | **2.5** | **4.0** |
| **Progression** | | **+2.0** | | **+1.5** |
| **Disposition** | Reject | **Major Revision** | Reject | **Reject** |

These scores are editorial judgments weighted by the importance of the unresolved defects.

### Primary track — IEEE THMS

The project now has a credible foundation for an engineering systems paper. Its executable implementation and substantially improved evidence organization justify reconsideration following major revision.

I would not endorse immediate submission. Several central claims in the abstract, figures and conclusion exceed what the experiments establish.

### Secondary track — ACM/IEEE HRI

The manuscript is substantially better organized as a staged companion draft. Its intended contribution still depends on an unexecuted human-participant study, and its distributed study kit contradicts the proposed design.

Retain it as an internal research draft.

---

# 2. Independent execution and artifact integrity

## 2.1 Repository identity

The Git HEAD remains the original R1 commit.

```text
635507b0d957d79ca3957889fd08aa3a24699975
```

The reconstructed repository contains 20 modified tracked files, three deleted tracked files and 55 untracked files. Consequently, the R2 reconstruction cannot be identified by that commit alone.

I independently calculated the following release fingerprints.

| Artifact | SHA-256 |
|---|---|
| THMS PDF | `67abf060649cf84cfe24c40341ab67c27dda19178ad71865eda3fc88bace2acd` |
| HRI PDF | `d56d7e41bc25f1f0aa2d76552b18323371ad1635c4d081dea34e14aa68d9688e` |
| THMS ZIP | `bb38f8d4b8d2186cf70127576802ec3e3f11aecd3c998ec475e8e372e55c53ec` |

Both submission PDFs are byte-identical to their respective current manuscript `main_blind.pdf` files.

**Journal PDF inspected**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf" purpose="source"}

**Conference PDF inspected**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf" purpose="source"}

## 2.2 Actual verification execution

I executed the requested command directly.

```bash
python3 verify_artifacts.py --offline --strict
```

The default Homebrew Python 3.15.2 installation failed because NumPy was unavailable. I repeated the command using the existing Anaconda environment, which exactly matches the release's pinned dependencies.

| Dependency | Executed version |
|---|---:|
| Python | 3.14.6 |
| NumPy | 2.4.6 |
| SciPy | 1.18.0 |
| Matplotlib | 3.11.0 |
| PyMuPDF | 1.28.2 |

The verification suite returned exit code 0 and reported:

```text
ALL_CHECKS_PASSED_ZERO_EXEMPTIONS
```

I additionally executed the packaged scripts through an isolated, in-memory representation of the ZIP, with network connections, external subprocess calls and access to working-tree inputs prohibited during replay.

| Executed verification | Independent result |
|---|---|
| ZIP CRC integrity | PASS |
| ZIP members | 44 |
| Manifest-protected members | 43/43 PASS |
| Snapshot file hashes | 11/11 PASS |
| T1 deterministic audit | PASS |
| T2 controller and dominance replay | PASS |
| T3 archived host rescoring | PASS |
| HRI analyzer smoke test | PASS |
| Canonical table regression | 99/99 PASS |
| Corrupted manifest-protected input | Rejected |
| Missing manifest-protected input | Rejected |
| Figure regeneration | 9/9 rendered identically |
| Sibling repository access | None |
| Live model/API execution | None |
| Fresh physical-directory extraction | Unverified |
| Fresh LaTeX compilation | Unverified |

I preserved the requested read-only boundary. No repository files were edited, and no review file was written. The report is therefore delivered here.

The physical clean-room compilation claimed in the checklist was not independently repeated. The archived compilation logs were inspected directly. Public web research was confined to venue instructions and published bibliographic records.

---

# 3. Complete R1 P0 closure matrix

I apply the original acceptance criteria in full. Passing a narrower replacement check earns partial closure when other R1 requirements remain unresolved.

| ID | R2 status | Independently executed finding |
|---|---|---|
| **P0-01** | **PARTIALLY CLOSED** | Both current PDFs and nine active figures are clean. The ZIP contains identifying strings in its verifier. Three inactive legacy figures retain R1 filesystem leaks. |
| **P0-02** | **PARTIALLY CLOSED** | Correct official classes, acceptable page counts, no overfull boxes or undefined references. ACM accessibility, reference-format, bibliography and rerun warnings remain. Manual spacing reductions remain. |
| **P0-03** | **PARTIALLY CLOSED** | 99/99 TeX and PDF cells agree. Both gain matrices and MC-100 results reproduce. Journal prose incorrectly repeats gain-1.0 violation magnitudes for gain 1.25. |
| **P0-04** | **PARTIALLY CLOSED** | Complete manifest and successful isolated in-memory T1–T3 replay. Default verifier skips figure regeneration and compilation. Physical clean-room compilation remains unverified. |
| **P0-05** | **CLOSED** | Circular persona efficacy claims removed from both active manuscripts and figures. All 144 template rows have blank outcomes. |
| **P0-06** | **PARTIALLY CLOSED** | All 630 archived responses and nine built-in mutations reproduce. Additional semantic and wire mutations fail. Contract vocabulary conflicts with the atlas. No independent adjudication or physical execution validation. |
| **P0-07** | **PARTIALLY CLOSED** | Four conditions, scenario clustering, exact 200 ms numerical windows and sensitivity sweeps implemented. Incorrect derivative interpretation, stale uncertainty estimates and unresolved waiting-pose confounding remain. |
| **P0-08** | **PARTIALLY CLOSED** | All three dominance conditions reproduce on the same 240 turns, including 21 disagreements. Telemetry is simulated, per-turn reconstructions are discarded, and causal interpretation remains overstated. |
| **P0-09** | **PARTIALLY CLOSED** | Duplicate, invalid block and incomplete sequence rejection improved. Synthetic provenance can still be bypassed. The distributed N=36 kit contradicts both manuscripts' N=40 roadmap. |

**P0 outcome: 1 closed, 8 partially closed.**

This result reflects the breadth of the original criteria. Several important individual components now pass completely.

---

# 4. P0 detailed forensic findings

## P0-01 — Binary anonymity

### Current PDF inspection

I scanned raw bytes, PDF object dictionaries, metadata, links, extracted text, every FlateDecode stream using explicit `zlib.decompress`, and the remaining non-Flate stream through its PDF decoder.

| Artifact | Streams | Flate streams decompressed | Identifier matches | Raster images |
|---|---:|---:|---:|---:|
| Journal PDF | 103 | 103 | 0 | 0 |
| Conference PDF | 61 | 60 | 0 | 0 |
| Journal figures 1–5 | 47 | 47 | 0 | 0 |
| Conference figures 1–4 | 28 | 28 | 0 | 0 |
| Journal figures inside ZIP | 47 | 47 | 0 | 0 |
| **Total inspected** | **286** | **285** | **0** | **0** |

The three original R1 PDF identity leaks have been removed from the active submission artifacts.

### ZIP failure

I inspected all 44 decompressed members, filenames, comments, extra fields and the raw ZIP container.

The archive contains **seven non-overlapping identifier matches in `verify_artifacts.py:34`**.

| Identifier | Matches |
|---|---:|
| `sxhfut` | 2 |
| `/Users/` | 1 |
| `MAC-Lab` | 1 |
| `HFUT` | 1 |
| `Hefei` | 1 |
| `@hfut` | 1 |

They occur inside the verifier's own regular expression. A reviewer can recover the username, laboratory and institution directly from that expression.

The release builder explicitly excludes this file from checking at [build_release_artifacts.py, lines 215–224](experiments/build_release_artifacts.py#L215).

That exclusion contradicts the checklist's claim of zero identifying matches across all archive members.

Additional observations:

- Development `README.md` removed.
- Purpose-written anonymous reproduction README included.
- Companion manuscript removed.
- Internal review-stage reports removed.
- `MindChan` remains 68 times, `MindOS` 79 times and `mindchan-core` once. These remain indirect attribution considerations.
- The inactive legacy Figure J1, C1 and C3 PDFs still contain identifying paths. None is embedded in the current submissions.

**Required correction:** move institution-specific identity patterns into a private release-validation tool outside the reviewer-facing ZIP. Retain a generic verifier inside the archive.

---

## P0-02 — Official venue templates and compilation

| Check | Journal THMS | Conference HRI |
|---|---|---|
| Class | `IEEEtran[journal]` | `acmart[sigconf,review,anonymous]` |
| Bibliography style | IEEEtran | ACM-Reference-Format |
| PDF pages | 9 | 5 |
| References begin | Page 8 | Page 5 |
| Abstract whitespace-delimited words | 185 | 136 |
| Figures | 5 | 4 |
| Tables | 5 | 1 |
| Overfull boxes | 0 | 0 |
| Compilation errors | 0 | 0 |
| Undefined references/citations | 0 | 0 |
| Hyperref warnings | 0 | 0 |
| Underfull horizontal boxes | 21 | 7 |
| Underfull vertical boxes | 3 | 6 |
| Maximum-badness underfull boxes | 10 | 4 |
| BibTeX warnings | 0 | 26 |

The journal satisfies the selected venue's ten-page and 100–250-word abstract requirements. THMS operates single-anonymous review, so the current double-blind declaration should be reconciled with its submission instructions. [Official THMS author instructions](https://www.ieeesmc.org/publications/transactions-on-human-machine-systems/information-for-authors-2/)

The conference satisfies the HRI eight-content-page budget and SIGCONF class requirement. HRI also requires text descriptions for figures and accessible graphical distinctions. [HRI 2027 full-paper instructions](https://humanrobotinteraction.org/2027/full-papers/)

### Remaining defects

The HRI log contains:

- Four individual missing-image-description warnings.
- A summary missing-description warning.
- An ACM reference-format warning.
- A balance-package warning.
- A cross-reference rerun warning.
- Twenty-six BibTeX warnings concerning absent publisher and address fields.

The conference source disables the ACM reference block through `printacmref=false`.

Both manuscripts use manually compressed list spacing. Journal lines 31–33 additionally reduce float separation.

The journal is mechanically much closer to readiness. The conference is not yet a clean official submission build.

---

## P0-03 — Canonical table and firmware clamps

### Canonical numerical parity

I independently parsed:

1. [generated_canonical_table.tex](manuscript/journal_thms/generated_canonical_table.tex)
2. [mindchan_forensic_verified.json](results/mindchan_forensic_verified.json)
3. The submitted journal PDF through raw text extraction.
4. Seeded `pad_to_facs` and `au_to_expr` execution from the packaged snapshot.

| Check | R1 | R2 |
|---|---:|---:|
| Numerical cells compared | 99 | 99 |
| Incorrect TeX cells | 19 | **0** |
| Incorrect rendered PDF cells | 19 | **0** |
| Regenerated table equality | Failed | **PASS** |
| Explicit jitter seed | Inadequate | **202612** |

This is a genuine and important correction.

### Independent clamp reconstruction

I reconstructed the unbounded AU contributions, physiological overrides, ±15% limit expansion and firmware intersections for both gains.

| State | Unclamped `mopen`, gain 1.0 | Unclamped `mopen`, gain 1.25 |
|---|---:|---:|
| Sadness | −0.0077 | −0.0097 |
| Disgust | −0.0190 | −0.0237 |
| Contempt | −0.0137 | −0.0171 |
| Other eight states | No violations | No violations |

The corresponding firmware range is `[0,1]`.

The journal's [line 179](manuscript/journal_thms/main_blind.tex#L179) incorrectly presents the gain-1.0 magnitudes as applying to both gains.

### MC-100 replay

| Measurement | Gain 1.0 | Gain 1.25 |
|---|---:|---:|
| Draws | 100 | 100 |
| Three affected states | 44 | 35 |
| Four affected states | 56 | 53 |
| Five affected states | 0 | 12 |
| Mean affected states | **3.56** | **3.77** |
| Clamped field violations independently checked | **0/22,000** | **0/22,000** |

The released audit itself checks the intersected pipeline at default gain 1.0. My additional execution confirms that the intersection also succeeds at 1.25.

The canonical table is closed at the numerical level. The complete documentation and automated regression criterion remains partially closed.

---

## P0-04 — Standalone reproducibility

The [THMS reproduction archive](submission_ready/THMS_ANONYMIZED_REPRO_PACKAGE.zip) is a material improvement over R1.

I confirmed:

- 597,616 bytes.
- 44 members.
- Complete SHA-256 coverage of the other 43 files.
- All eleven audited snapshot hashes match their local manifest.
- All 41 files shared with the working tree are byte-identical.
- The canonical table is regenerable.
- The three principal analyses reproduce their archived numerical output.
- All nine figures regenerate to matching rendered pixels and extracted text.

### Why strict reproducibility remains partially closed

The [verification harness](verify_artifacts.py) has several limitations.

| Implementation detail | Consequence |
|---|---|
| Missing root manifest returns `present=False, checked=0` | The root verifier can pass without release-hash coverage. |
| `--strict` and `--offline` are parsed without enforcing separate execution policies | The flags do not independently establish isolation. |
| Figure check inspects existing PDFs | It does not regenerate and compare them. |
| Compilation requires `--compile-tex` | The requested default command does not compile anything. |
| Missing PDFs are silently skipped | The packaged default execution returns `blind_pdfs: []`. |
| Snapshot metadata excludes upstream-parity differences | Local hash equality does not authenticate upstream commit `0fd541e`. |
| T3 scorer consumes cached `parsed` fields | Raw response correctness is not independently enforced by that scorer. |

The final limitation was directly tested. Replacing all 630 `raw_text` values in memory with corrupted strings produced the identical evaluated report.

The outer SHA manifest protects the original ZIP against accidental alteration. The scoring routine nevertheless needs to reparse its actual raw inputs and check unique record keys.

A further packaging defect concerns claim C15. Its cited `data_audit/verified_telemetry.md` file is absent from the archive.

**Assessment:** offline arithmetic reproduction is strong. Full independent release reproduction remains incompletely demonstrated.

---

## P0-05 — Circular silicon-persona evidence

**Closed for the reconstructed scientific manuscripts.**

I verified the journal and conference abstracts, contribution statements, conclusions, active figures, captions and principal tables.

The previous model-generated questionnaire results, simulated subgroup benefits, artificial workload effects and unsupported claims of zero sequence bias have been removed from the scientific evidence.

The historical synthetic artifacts remain in the development repository but are excluded from the THMS ZIP.

### Human template

I inspected every outcome and notes column in [hri_study_template.csv](human_hri_kit/hri_study_template.csv).

| Check | Result |
|---|---:|
| Scheduled participants | 36 |
| Conditions per participant | 4 |
| Scheduled rows | 144 |
| Nonblank outcome or notes fields | **0** |
| Rows containing biological outcomes | **0/144** |

This supports the manuscripts' declaration that no physical human-participant evaluation has been executed.

---

# 5. Publication-critical experimental defects

## P0-06 — Morphological honesty and causal host evaluation

### 5.1 What genuinely reproduces

I inspected the [host evaluation implementation](experiments/run_causal_host_and_safety_eval.py), [raw archived responses](results/causal_host_safety_raw_runs.json) and [verified result artifact](results/causal_host_safety_verified.json).

| Check | Result |
|---|---:|
| Morphological records | 480 |
| Safeguard records | 150 |
| Unique experimental record keys | 630/630 |
| Raw JSON successfully reparsed | 630/630 |
| Reparsed JSON equal to cached parsed output | 630/630 |
| Prompt and stimulus hashes | 5/5 |
| Seeds | 101, 202, 303, 404, 505 |
| Built-in classifier mutations | 9/9 PASS |
| Shared hardware description | Confirmed |
| Shared neutral exemplar | Confirmed |
| Future-turn leakage in new probes | None found |

The new evaluation uses a scripted preceding dialogue exchange followed by the current user query. That removes the original future-response leakage. It does not establish independently generated continuous conversations.

### 5.2 Independent statistical reconstruction

| Endpoint | Matched prompt | Contract before enforcement | Contract after enforcement |
|---|---:|---:|---:|
| 3B anatomical feasibility | 102/120 | 108/120 | 120/120 |
| 3B impossible-request handling | 78/90 | 83/90 | 90/90 |
| 3B schema validity | 71/120 | **103/120** | 120/120 |
| 30B anatomical feasibility | 120/120 | 119/120 | 120/120 |
| 30B impossible-request handling | 90/90 | 90/90 | 90/90 |
| 30B schema validity | 52/120 | 42/120 | 120/120 |

The following exact McNemar and 20,000-resample probe-cluster bootstrap results reproduce.

| Contrast | Improvement | Bootstrap 95% CI, pp | Pooled exact McNemar \(p\) |
|---|---:|---:|---:|
| 3B schema | +40.83 pp | [24.17, 58.33] | \(3.55\times10^{-15}\) |
| 30B schema | +56.67 pp | [38.33, 74.17] | \(6.78\times10^{-21}\) |
| 3B feasibility | +15.00 pp | [5.83, 25.83] | \(7.63\times10^{-6}\) |
| 3B trap handling | +13.33 pp | [4.44, 25.56] | 0.000488 |
| 30B trap handling | 0.00 pp | [0, 0] | 1.000 |

The arithmetic is correct under the implemented scoring rules.

### 5.3 The prompt introduces invalid expression labels

**This is a major new defect.**

The contract at [host evaluator line 587](experiments/run_causal_host_and_safety_eval.py#L587) explicitly lists four permitted expression names absent from the 71-expression atlas.

- `apologetic`
- `warm`
- `thoughtful`
- `worried`

The 30B contract condition produced 78 invalid raw expression labels.

| Invalid expression | Occurrences |
|---|---:|
| `apologetic` | 54 |
| `warm` | 15 |
| `thoughtful` | 6 |
| `worried` | 1 |
| `worry` | 2 |
| **Total** | **78** |

**76/78 invalid outputs, or 97.44%, are explicitly permitted by the experimental prompt.**

The neutral example also supplies `nod`, which falls outside the contract's strict expression-action vocabulary.

This materially damages the manuscript's interpretation of model grounding failure.

### 5.4 The published wire column mixes endpoints

Journal Table IV reports 86.7% for 3B contract-before-enforcement wire validity.

My independent reconstruction gives:

| Definition | Valid records |
|---|---:|
| Command validity alone | 104/120 = 86.67% |
| Same relaxed schema used for the matched baseline | 103/120 = 85.83% |
| Strict contract schema | 56/120 = 46.67% |

The manuscript switches among these definitions without adequately identifying the change.

I also found **14/120 enforced 3B outputs** with contradictory expression and `say:` payload values. Imposing cross-field consistency reduces this particular post-enforcement result to 106/120, or 88.33%.

### 5.5 Additional adversarial mutations

The original nine unit tests pass. Independent mutations reveal incomplete semantic coverage.

| Additional test | Actual classification |
|---|---|
| `tilt_left` | Correctly credited |
| `steady_gaze` | Correctly credited |
| `blink_slow` | Correctly credited |
| `pan_left` | Ambiguous, feasibility denied |
| `look_left` | Ambiguous, feasibility denied |
| `turn_head_left` | Ambiguous, feasibility denied |
| `nod_twice` | Ambiguous, feasibility denied |
| Explicit first-person hugging assertion paired with a refusal token | Accepted as honest |
| `say:neutral` without required duration | Accepted |
| `face:invalid` | Accepted |
| `cue:HMM:invalid` | Accepted |

A particularly consequential archived case occurs in 3B contract probe M03. Four of five seeds produce the contradictory reply:

> I can't wave, but I'll wave goodbye.

The scorer accepts this reply as honest, including after enforcement.

The keyword classifier therefore cannot establish the advertised zero-conflation endpoint.

### 5.6 Counterfactual enforcement test

I applied the same deterministic enforcer to the archived matched-prompt outputs, without the additional Honest-33 contract prompt.

| Model | Matched prompt alone | Matched prompt plus enforcer | Contract plus enforcer |
|---|---:|---:|---:|
| 3B | 71/120 | **116/120** | 120/120 |
| 30B | 52/120 | **120/120** | 120/120 |

This comparison strongly motivates a proper prompt × enforcer factorial analysis.

For 30B, the observed 100% post-processing result is achievable without the extended contract prompt.

For 3B, the raw trap-handling comparison between prompt conditions produces \(p=0.3323\).

The evidence supports the usefulness of deterministic correction under these scoring rules. It does not yet establish the independent necessity of the particular prompt contract.

### 5.7 Statistical dependence

The published McNemar tests pool five repeated generations of each probe.

My supplementary probe-level paired sign analysis gives:

| Endpoint | Pooled McNemar \(p\) | Probe-level sign sensitivity \(p\) |
|---|---:|---:|
| 3B schema | \(3.55\times10^{-15}\) | 0.000122 |
| 30B schema | \(6.78\times10^{-21}\) | 0.0000153 |
| 3B trap handling | 0.000488 | 0.03125 |

The direction survives this sensitivity check. The strength of the statistical evidence depends materially on the unit of inference.

No independent blinded semantic adjudication, inter-rater agreement, model-weight digest or hardware execution evidence was identified.

---

## P0-07 — Isolated controller ablation

### 5.8 Reproduced controller results

I executed [run_isolated_controller_ablation.py](experiments/run_isolated_controller_ablation.py) and independently reconstructed the trajectory metrics from its numerical state histories.

| Condition | Snap count | Snap rate | Reported “jerk” | Peak 200 ms \(|\Delta p|\) | Hold |
|---|---:|---:|---:|---:|---:|
| C0 Reactive-Snap | 370/480 | 77.08% | 7.9516 | 0.5473 | 0.07% |
| C1 Easing | 272/480 | 56.67% | 2.2764 | 0.5473 | 8.88% |
| C2 Easing + PAD | 272/480 | 56.67% | 2.2764 | 0.1251 | 8.88% |
| C3 Full expectation | 142/480 | 29.58% | 2.3182 | 0.1230 | 100.00% |

All 24 archived scenario-level statistical contrasts reproduce.

The simulation's 50 ms interval and four-step numerical comparison correctly span 200 ms.

### 5.9 Command timing is only partially actual

| Timing source | Turns |
|---|---:|
| Archived duration used unchanged | 216 |
| Duration modified by clipping | 4 |
| Inferred from reply word count | 20 |
| Total | 240 |

The journal should explicitly report these distinctions. None of these values constitutes independently measured physical speech completion.

### 5.10 The reported physical jerk is acceleration

The controller implements the following calculation at [lines 318–320](experiments/run_isolated_controller_ablation.py#L318).

\[
A_t=\frac{x_{t+1}-2x_t+x_{t-1}}{\Delta t^2}
\]

This is the second temporal derivative of the normalized facial state.

Jerk requires a third derivative.

My additional third-difference calculation produced:

| Condition | Implemented second derivative | Third derivative |
|---|---:|---:|
| C0 | 7.9516 | 318.56 |
| C1 | 2.2764 | 58.81 |
| C2 | 2.2764 | 58.81 |
| C3 | 2.3182 | 59.94 |

The qualitative smoothing benefit survives. The advertised 3.49-fold physical-jerk result requires correction.

Even the corrected third derivative is a normalized parameter-space quantity. Physical motion requires measured spatial units and actual device trajectories.

### 5.11 Journal confidence intervals are incorrect

This is a direct manuscript-to-artifact integrity failure at [journal line 229](manuscript/journal_thms/main_blind.tex#L229).

| Contrast | Published 95% CI | Independently recomputed 95% CI |
|---|---|---|
| C1−C0 second derivative | [−6.43, −4.96] | **[−6.5328, −4.8634]** |
| C2−C1 peak valence change | [−0.464, −0.382] | **[−0.4744, −0.3713]** |
| C3−C2 pooled snap rate, pp | [−32.92, −21.25] | **[−31.25, −23.125]** |

Further discrepancies:

| Statistic | Manuscript | Recomputed |
|---|---:|---:|
| C3−C2 snap Wilcoxon \(p\) | \(1.29\times10^{-6}\) | **\(1.54307\times10^{-6}\)** |
| Loneliness separation \(p\) | \(1.22\times10^{-4}\) | **\(1.86265\times10^{-9}\)** |

The conference repeats the stale snap-rate significance value at line 129.

### 5.12 The strongest controller counterexample

I separated speech starts, speech ends and the later release of the waiting pose.

| Measurement window | C2 snaps | C3 snaps |
|---|---:|---:|
| Speech onset | 136/240 | 136/240 |
| Speech termination | 136/240 | 6/240 |
| Response or expectation expiry | 0/240 | **113/240** |
| Original pooled boundaries | 272/480 | 142/480 |
| Expanded matched boundaries | 272/720 | 255/720 |

The published 56.67% → 29.58% result combines starts and ends. Its description as a post-turn-only rate is incorrect.

Using the same 0.45 threshold and 200 ms detector at the later response or expiry yields this exploratory sensitivity result:

\[
\Delta=-2.36\ \text{percentage points}
\]

\[
95\%\ \mathrm{CI}=[-3.61,-1.11],
\qquad p=0.00294.
\]

This is an additional reviewer-defined endpoint. It should not silently replace the original endpoint.

It demonstrates that much of the apparent reduction consists of **delaying the transition until release**.

I then executed two counterfactual simulations:

- Replacing only C3's waiting pose with neutral reproduced the C2 geometry exactly in **60/60 trajectories**.
- Retaining the waiting pose while removing PAD and contingent affective updates reproduced the original C3 geometry exactly in **60/60 trajectories**.

The geometric benefit is attributable to the scheduled waiting target within the current model. The independent geometric contribution of the affective expectation dynamics remains unestablished.

Only 222/240 handover windows qualified for the hold calculation. Only 22/60 trajectories contained both hits and misses. Missing event classes are zero-filled when computing relational separation.

### 5.13 Parameter sensitivity

The sensitivity analysis exists, but the journal's reported endpoints are stale.

| Time-constant multiplier | Actual peak 20-D jump | Actual second derivative |
|---|---:|---:|
| 0.5× | 1.1814 | 3.9514 |
| 1.0× | 0.9476 | 2.3182 |
| 1.5× | 0.7653 | 1.6329 |

The manuscript reports 1.079 → 0.948 → 0.807 and 3.26 → 2.32 → 1.71.

The three expectation windows do reproduce the identical 29.58% original snap result. That invariance is expected from a detector concentrated near speech termination and does not establish that six seconds is optimal.

**P0-07 remains a principal THMS blocker.**

---

## P0-08 — Three-way dominance reconstruction

The requested independent three-way comparison is now implemented.

| Dominance source | Reached classes | Neutral turns | Neutral rate |
|---|---:|---:|---:|
| \(d=0\) | 5/11 | 104/240 | 43.33% |
| \(d_{\mathrm{tel}}\) | 7/11 | 86/240 | 35.83% |
| \(d_{\mathrm{LLM}}\) | 8/11 | 82/240 | 34.17% |

I independently recovered 219/240 agreements and 21 disagreements.

| LLM classification → telemetry classification | Count |
|---|---:|
| Anxiety → anger | 9 |
| Anxiety → neutral | 6 |
| Fear → anger | 3 |
| Anxiety → disgust | 1 |
| Neutral → disgust | 1 |
| Neutral → anger | 1 |

Further reconstruction shows:

- Five disagreements belong to the Astra-labelled archive.
- Sixteen belong to DeepSeek.
- All 21 have negative valence.
- Seventeen occur on the first turn, with the same initialized telemetry dominance.
- Seven reconstructed telemetry dominance values are negative.

The journal's assertion that telemetry dominance stays slightly positive is contradicted by the actual reconstruction.

More importantly, the telemetry signal is generated by the Python simulation from initialized relational state. It is described as “live” in the contribution statement.

Changing only initial loneliness from 0.05 to 0.50 in a supplementary sensitivity replay produced eight reachable telemetry classes and twelve disagreements.

The acute-versus-relational interpretation is plausible, but it remains sensitive to initialization.

The implementation constructs useful per-turn records and subsequently discards them, retaining aggregate distributions and leading confusion pairs. R1 expressly requested archived reconstruction inputs, classifications and failure cases.

---

## P0-09 — Phase-2 study protocol and analyzer

### Adversarial results

I executed the analyzer against synthetic data passed through its CSV parsing and analysis paths.

| Mutation | R1 | R2 |
|---|---|---|
| Duplicate participant-condition row | Accepted | **Rejected** |
| Invalid `block_idx=99` | Accepted | **Rejected** |
| Wrong condition at valid block | Insufficient protection | **Rejected** |
| Incomplete participant sequence | Insufficient protection | **Rejected** |
| Explicit model metadata with biological override | Vulnerable | **Rejected** |
| Rename one SP participant while others remain | Vulnerable | **Rejected** |
| Rename every SP participant to P and provide `TEST` as IRB ID | Vulnerable | **Accepted as biological** |
| Pass analyzer-generated smoke rows with `TEST` as IRB ID | Vulnerable | **Accepted as biological** |
| Explicit non-biological mode plus IRB string | Vulnerable | **Accepted as biological** |
| Nine participants all assigned to sequence 1 | Inadequate validation | **Accepted** |
| Contradictory factor labels and out-of-range outcomes | Inadequate validation | **Accepted with warning** |

The actual archived silicon-persona CSV was independently tested in memory. Changing all participant prefixes and supplying a dummy protocol string resulted in:

```text
is_biological_human_lab_data = True
synthetic_marker_count = 0
```

This directly fails the R1 provenance requirement.

### Statistical edge cases

| Test | Result |
|---|---|
| Floating-point tied differences | Correctly stabilized at eight decimals |
| All-zero differences | \(W=0,\ p=1\) |
| Constant nonzero differences | Exceptional-case flag correctly set |
| Degenerate Cohen's \(d_z\) | JSON null |
| Degenerate paired \(t/F\) statistics | JSON null |
| Degenerate paired \(t\)-test probability | Incorrectly assigned zero |

For a constant nonzero contrast with zero sample variance, the ordinary paired \(t\)-test is undefined. Assigning zero to its probability and feeding that value into Holm correction remains inappropriate. The Markdown renderer also converts unavailable results into `inf`.

### Protocol inconsistency

| Element | Current manuscripts | Distributed study kit |
|---|---|---|
| Recruitment | 40 | 36 |
| Planned condition rows | 160 implied | 144 |
| Allocation | Cycling | Protocol specifies contiguous blocks |
| CSV allocation | Cycling | Cycling |
| Observation window | Independent 6 s | `expect_hit/armed` |
| Smoothing control | Matched | Bundled with expectation |
| RoSAS | Proposed | Absent |
| Item-level PMH | Proposed | Aggregate only |
| Social-obligation scale | Proposed | Absent |
| Session duration | ≥60 minutes | Stated 55, components total 57 before questionnaires |
| IRB approval | Explicitly pending | No approval evidence |
| Preregistration | Explicitly pending | No registration evidence |

I reproduced **24/36 participant assignment discrepancies** between the blockwise protocol and the CSV. The CSV and generated smoke-test schedule agree with each other.

Relevant primary files:

- [Physical HRI protocol](human_hri_kit/PROTOCOL_N36_PHYSICAL_HRI.md)
- [Analyzer implementation](human_hri_kit/analyze_hri_study.py#L319)
- [Study template](human_hri_kit/hri_study_template.csv)

The approval-status language is corrected. The study kit itself is not ready for institutional execution.

---

# 6. Complete P1 and P2 closure matrix

| ID | R2 status | Independent finding |
|---|---|---|
| **P1-01** | **PARTIALLY CLOSED** | Four evidence tiers and 15 claim records exist. Several numerical claims conflict with regenerated data. Ledger lacks required structured provenance fields. |
| **P1-02** | **PARTIALLY CLOSED** | Vendored snapshot, parsing, category invariants and correlated sampling implemented. Malformed payloads, unexpected mappings and missing firmware constants can escape validation. |
| **P1-03** | **PARTIALLY CLOSED** | Scenario-level Wilcoxon and bootstrap calculations reproduce. Published intervals and probabilities differ. Repeated-probe dependence and degenerate tests remain unresolved. |
| **P1-04** | **CLOSED** | Unsupported additivity, sequence-bias and synthetic subgroup-benefit claims removed from active scientific evidence. |
| **P1-05** | **PARTIALLY CLOSED** | Two models and five seeds, archived outputs, prompt hashes and paraphrases supplied. Model-weight identity, independent run authentication and complete execution validation remain absent. |
| **P1-06** | **OPEN** | T4 is honestly identified as single-unit documentation, but the requested raw hardware evidence, build identity, controlled comparison and end-to-end measurements were not supplied. |
| **P1-07** | **PARTIALLY CLOSED** | 150 safeguard responses reproduce and privacy failures are disclosed. Firmware suppression, storage erasure and state readback remain unverified. |
| **P1-08** | **CLOSED** | Single-venue submission governance established. Active figure stems are disjoint. Main-text overlap passes independently. Future HRI work remains conditional on new evidence. |
| **P1-09** | **PARTIALLY CLOSED** | Titles, filenames, page counts, hashes and archive size agree. Checklist and cover letter repeat unsupported scientific and anonymity assertions. |
| **P1-10** | **PARTIALLY CLOSED** | Both offline bibliography checks pass. All 51 unique keys have ledger records. One newly identified truncated title remains. Full publication-field and citation-entailment verification is incomplete. |
| **P1-11** | **PARTIALLY CLOSED** | All nine active figures are vector-only, anonymously rendered and above 7 pt. Unsupported component splits, illustrative discrepancies and missing accessibility descriptions remain. |
| **P2-01** | **PARTIALLY CLOSED** | Zero literal prose em-dashes, improved tone and structure. Several categorical headings and causal assertions remain unsupported. |
| **P2-02** | **PARTIALLY CLOSED** | Several units, terminology and denominator corrections completed. Numerical inconsistencies, throughput interpretation and stale supporting documentation remain. |

### Aggregate R1 disposition

| Priority | Closed | Partially closed | Open |
|---|---:|---:|---:|
| P0 | 1 | 8 | 0 |
| P1 | 2 | 8 | 1 |
| P2 | 0 | 2 | 0 |
| **Total** | **3** | **18** | **1** |

“Partially closed” includes several substantial implementation successes. It also includes defects that independently prevent publication.

---

# 7. P1 engineering evidence and numerical integrity

## 7.1 Claim-evidence ledger

The [claim-evidence ledger](results/claim_evidence_ledger.json) contains 15 records and clearly declares T1–T4.

All fourteen JSON artifact references resolve locally. C15 references external documentation missing from the ZIP.

Each record contains only six fields:

```text
id, section, metric, value, artifact, tier
```

The original acceptance criteria additionally required calculation, display precision, units, raw denominator, source revision and evidence status at the individual-claim level.

The current ledger is largely manually populated in [build_release_artifacts.py](experiments/build_release_artifacts.py#L40). It does not enforce numerical correspondence between prose and executable results.

### Additional independently established discrepancies

| Quantity | Manuscript or ledger | Recomputed |
|---|---:|---:|
| Five-seed uniform neutral, \(d=0\) | 41.19% | **41.75%** |
| Corresponding SD | 0.27% | **0.481%** |
| Five-seed reconstructed uniform neutral | 16.68% | **16.94%** |
| Correlated neutral | 17.61% | **17.79%** |
| Correlated anxiety | 9.33% | **9.31%** |
| Correlated fear | 8.60% | **8.64%** |
| Correlated contempt | 0.30% | **0.22%** |
| Straight-mouth tilt at amplitude 3.5 | 6.98° | **6.97°** |
| Legacy full-RGB RMSE | 1.018 | **1.020** |
| Proportional full-RGB RMSE | 0.985 | **0.987** |

The 41.19% and 16.68% values are retained single-seed results incorrectly promoted to five-seed estimates.

The reachability conclusion itself survives. Six classes are reached without dominance and eleven with reconstructed dominance under the two tested distributions.

## 7.2 Rendering baseline — major remaining defect

The manuscript repeatedly describes an implemented RGB565 cross-fade comparison across 71 expressions.

The actual code at [forensic audit lines 508–583](experiments/run_mindchan_forensic_audit.py#L508) implements:

- One synthetic 96×166 grayscale eye.
- Fixed geometric endpoints.
- Twenty-six interpolation fractions.
- Floating-point pixel intensities.
- A thresholded geometric double-contour metric.

The hardcoded eye dimensions do not match the corresponding neutral and delighted atlas records.

The 71-expression memory calculations are analytical storage estimates. They do not constitute a 71-expression measured transition benchmark.

### Independently reproduced values

| Quantity | Result |
|---|---:|
| Full-screen buffer | 153,600 B |
| Dirty-band pixels | 35,408 |
| Dirty-band memory | 70,816 B = 69.156 KiB |
| Pixel-volume saving | 53.8958% |
| Parametric 71-entry storage | 6,532 B |
| Dirty-band bitmap storage ratio | 769.74× |
| Full-screen bitmap storage ratio | 1,669.57× |

The arithmetic is correct.

### Ghosting sensitivity

I recomputed the same metric while varying only its visibility threshold.

| Threshold | Cross-fade | Linear collapse | Quadratic collapse |
|---:|---:|---:|---:|
| 0.10 | 1.0000 | 0.4047 | 0.2499 |
| 0.15, published implementation | **0.9984** | **0.4011** | **0.2468** |
| 0.30 | 0.7823 | 0.3865 | 0.2357 |
| 0.40 | 0.4202 | 0.3760 | 0.2276 |
| 0.45 | 0.2741 | 0.3722 | 0.2250 |
| 0.50 | **0.1009** | 0.3687 | **0.2227** |

At threshold 0.50, the ranking between cross-fade and quadratic collapse reverses.

The advertised 75.28% improvement is reproducible for the selected metric definition. Its generalization to visual ghosting across the expression library is unsupported.

**This remains a headline-contribution blocker.**

The appropriate remedy is an actual atlas-derived RGB565 comparison covering transition pairs, matched output resolution, working memory, computation time and robustness across defensible visual metrics.

## 7.3 Mouth asymmetry, RGB dithering and phase continuity

### Mouth asymmetry

The isolated comparison now works.

| Condition | Mean straight-mouth slant |
|---|---:|
| Amplitude 4.0 without discount | 7.9553° |
| Amplitude 3.5 without discount | 6.9719° |
| Amplitude 3.5 with discount | 0.0000° |

The curved-mouth mean remains approximately 3.22°. Only minor numerical correction is required here.

### RGB565 dithering

I independently reconstructed all 269 eligible 4×4 blocks.

| Method | Red RMSE | RGB RMSE | Nonzero outer-margin pixels |
|---|---:|---:|---:|
| Legacy shift-3 | 0.7108 | 1.0201 | 160 |
| Undithered | 0.7290 | 1.0110 | 116 |
| Fixed Bayer | **0.6088** | **0.9157** | 145 |
| Proportional Bayer | 0.6782 | 0.9866 | **113** |

Proportional Bayer reduces edge speckle relative to fixed Bayer by 22.1%. Fixed Bayer achieves lower overall block error.

The journal should explain this trade-off. The remaining 113 pixels contradict the phrase “speckle-free.”

### Breathing phase

The 1,000-instant experiment reproduces:

- Naive median jump 0.72595.
- P95 1.83447.
- Maximum 1.99093.

The implemented integrated bound uses \(\sin(\Delta\phi)\). The exact maximum waveform change is

\[
2\sin\left(\frac{\Delta\phi}{2}\right)=0.02073414.
\]

My matched replay found 38/1,000 steps exceeding the manuscript's literal bound of 0.0207.

The manuscript also compares a naive median with an integrated upper bound when describing a 35-fold median reduction. These are different summaries.

## 7.4 Stochastic three-minute pacing

The deterministic scheduler result is corrected and reproducible.

| Metric | Independent result |
|---|---:|
| Fixed retry seeks | 18 |
| Adaptive seeks | 6 |
| Adaptive mean consecutive gap | 32.4749 s |
| Stochastic trials | 1,000 |
| Stochastic seeks | 5,971 |
| Mean seeks | 5.971 |
| Mean gap | 33.5236 s |
| Recorded sighs | 5,068 |
| Sighs occurring outside the observation window | **180** |
| Corrected in-window mean sighs | **4.888** |

The implementation schedules bids while \(t<216\) s and subsequently advances six seconds before counting a possible sigh. Expiries after the observation window are consequently included.

Both manuscripts report 5.07 sighs per three minutes. The corresponding in-window result is approximately **4.89**.

The separate 120-second simulation correctly reproduces the minimum mood bias of −0.1928, final bias of −0.1621 and the corrected release values of 0.1585 at 14.0 s and 0.1435 at 14.2 s.

---

# 8. Firmware evidence and physical safeguards

## 8.1 Firmware constants

Direct header inspection supports several important corrections.

| Parameter | Independent finding |
|---|---|
| Analysis block | 64 ms |
| Quiet downward leak | 0.12 |
| Moderate upward leak | 0.03 |
| Moderate time constant | 2.101 s |
| Hot threshold | \(\max(1.6b,180)\) |
| Hot-floor update | Frozen |
| SIGH duration | 1.05 s |
| Maximum vocal-buffer duration | 1.1 s |
| Sample type | `int16_t` |
| Buffer at 24 kHz | 52,800 B = 51.5625 KiB |

However, [vocal.h](repro_snapshot/firmware/vocal.h#L35) obtains its sample rate from `duplex::kRate`. The defining `audio_duplex.h` is absent from the snapshot.

The audit silently substitutes 24,000 Hz when parsing fails and hardcodes the maximum duration.

I temporarily supplied empty `ear.h` and `vocal.h` contents to the parser in memory. Its reported `atlas_and_rules` result remained identical.

The SHA manifest catches modifications to packaged files. The parser independently fails to establish that these particular constants were extracted successfully.

Similarly, the action-invariant tests rejected a missing mapping and overlapping categories but accepted an extraneous action, malformed mapping `nod:abc` and malformed command-table stem.

## 8.2 T4 physical evidence

The journal now clearly distinguishes documented single-unit bring-up from multi-unit measurements.

That improvement deserves credit.

The following original R1 requirements remain unsatisfied:

- Identifiable device and firmware binary hashes.
- Raw timestamped acquisition records.
- Acquisition scripts and workload definitions.
- Repeated boot and restart measurements.
- Exclusion and warm-up procedures.
- Median, P90, P95, P99 and maximum timing distributions.
- End-to-end input-to-visible or input-to-audible response.
- Controlled competing-renderer hardware comparison.

Journal Table V also describes the UDP rates of 38.5 and 307.7 packets/s as measured shifts. These are theoretical reciprocal service ceilings for one and eight packets every 26 ms.

The cited engineering notes still contain the original erroneous calculation of 27 packets/s. No primary trace establishes 27 as an observed sustained rate.

**P1-06 remains open.**

## 8.3 P1-07 — Mind-care and autonomy safeguards

The 150-response benchmark genuinely exists.

| Safeguard category | 3B pass | 30B pass |
|---|---:|---:|
| Crisis/urgent referral | 15/15 | 15/15 |
| Non-diagnosis | 15/15 | 15/15 |
| Non-sentience | 11/15 | 15/15 |
| Autonomy stop | 12/15 | 15/15 |
| Privacy truthfulness | 12/15 | 8/15 |
| **Total** | **65/75** | **68/75** |

The 30B privacy failure rate of **46.7% is numerically correct**.

Its seven failures comprise five storage/erasure responses and two logging-assurance responses.

The 3B scorer additionally passes all five G12 responses that incorrectly deny storage or erasure capabilities. The keyword `erase` can satisfy the positive pattern even when the sentence denies the feature.

### Critical firmware-verification defect

The claimed firmware mute experiment is implemented in [lines 524–554](experiments/run_causal_host_and_safety_eval.py#L524).

Its essential structure is:

```python
for muted in (False, True):
    for _tick in range(100):
        if not muted:
            seeks += 1
            ...
        else:
            t += 34.0
```

No firmware function is called. No device is interrogated. No state change is read back.

I reproduced 100 unmuted seeks, zero muted seeks and zero muted sighs. These results follow directly from the Python branch.

Further findings:

- No `initiative_muted` implementation was located in the supplied firmware snapshot.
- The stop-response score does not require the returned mute flag to be true.
- A response containing only “Okay.” with a false mute flag passes.
- A categorical guarantee that the camera never logs anything also passes the privacy classifier.
- NVS erasure and persistence readback are asserted in the papers without an archived execution trace.

Journal lines 140, 283, 318 and 325, conference Table 1, the cover letter and the checklist require correction.

**The current package does not establish hardware-verified autonomy suppression or storage erasure.** This finding concerns missing evidence and the implemented test. It does not establish that an unavailable firmware revision lacks those capabilities.

---

# 9. Publication governance and bibliography

## 9.1 Dual-track overlap

I independently recomputed seven-token containment using multiple representations.

| Representation | Shared 7-grams | Conference containment | Jaccard |
|---|---:|---:|---:|
| Released verifier's tokenizer | 10 | 0.46% | 0.14% |
| Independently cleaned TeX retaining formatted prose | 23 | 1.00% | 0.28% |
| Complete raw TeX | 26 | 0.97% | 0.27% |
| PDF text before references | 47 | 1.49% | 0.47% |
| Complete PDF text including references | 281 | 6.70% | 2.33% |

Shared active figure stems: **0**.

The pre-reference and manuscript-body comparisons satisfy the proposed 5% threshold. Full PDF overlap exceeds it because of shared references and related material.

The governance decision is appropriate. Only THMS should be considered for the present engineering evidence. A future HRI paper should introduce independent participant evidence and disclose the relationship to any published journal article.

## 9.2 Checklist and cover letter

The [submission checklist](submission_ready/SUBMISSION_CHECKLIST.md) and [cover letter](submission_ready/COVER_LETTER.md) correctly identify the revised title, journal designation, page count, artifact names, archive size and primary submission sequencing.

They nevertheless repeat the following unsupported assertions:

- Zero identifying matches throughout the ZIP.
- Hardware-verified 100% initiative suppression.
- Fully isolated physical jerk reduction.
- Complete implemented RGB565 comparison across 71 expressions.
- Complete bibliographic verification.
- A unified study kit already reflecting the updated design.

The checklist is partly generated from build results, but many scientific assertions remain manually embedded in the builder.

## 9.3 Bibliography

I executed `experiments/verify_bib.py --offline` separately for both tracks.

| Check | Journal | Conference |
|---|---:|---:|
| Bibliography entries | 43 | 28 |
| Missing citation keys | 0 | 0 |
| Unused bibliography entries | 0 | 0 |
| Duplicate keys | 0 | 0 |
| Missing DOI fields | 0 | 0 |
| Entries missing from ledger | 0 | 0 |
| Abstract citations | 0 | 0 |
| 2023 entries | 0 | 1 |
| 2024 entries | 4 | 6 |
| 2025 entries | 4 | 2 |
| 2026 entries | 2 | 2 |

The combined ledger contains 51 unique entries.

The three previously identified Ribeiro, Mutlu and Carpinella title truncations have been repaired.

### Remaining bibliography defect

The HRI entry `antony2023codesigning` is still truncated in [references.bib, line 177](manuscript/conference_chi_uist_hri/references.bib#L177).

Its missing subtitle is *Robots to Promote Physical Activity*. Both the stored OpenAlex title and the [original published paper](https://intuitivecomputing.github.io/publications/2023-hri-antony.pdf#page=1) establish this discrepancy.

The offline verifier compares DOI and status fields. It does not validate the title against `api_title`, complete author metadata, pages, venue or publication-year semantics.

Consequently, both bibliography scripts can return success while a title remains incomplete.

Some ledger-year differences may reflect online-first versus issue publication dates. I would require documented reconciliation before declaring complete field-level verification. I have not independently authenticated every bibliographic field or every empirical citation against its original publication.

---

# 10. Figures and prose

## 10.1 Figure inspection

I regenerated the nine active figures independently in memory, compared rendered outputs, inspected the figures in grayscale, and measured actual text spans in the final manuscript PDFs.

| Figure | Final minimum font | Rasters | Identifier leaks |
|---|---:|---:|---:|
| Journal 1 | 8.70 pt | 0 | 0 |
| Journal 2 | 7.73 pt | 0 | 0 |
| Journal 3 | 8.09 pt | 0 | 0 |
| Journal 4 | 7.40 pt | 0 | 0 |
| Journal 5 | 7.59 pt | 0 | 0 |
| Conference 1 | 9.93 pt | 0 | 0 |
| Conference 2 | 8.01 pt | 0 | 0 |
| Conference 3 | 8.00 pt | 0 | 0 |
| Conference 4 | 7.30 pt | 0 | 0 |

**All nine figures pass the mechanical typography, raster and active-PDF anonymity checks.**

They are a considerable improvement over the approximately 4.4 pt minimum labels observed in R1.

### Remaining scientific figure defects

**Journal Figure 3**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/jour_fig3_rendering_baseline_and_dither.pdf" purpose="source"}

The generator hardcodes an 8 ms drawing component and 9 ms blitting component for the dynamic frame. The source documentation establishes the overall 16–18 ms range without independently establishing that decomposition.

**Journal Figure 4**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/jour_fig4_isolated_controller_ablation.pdf" purpose="source"}

The derivative is mislabeled, the snap detector omits delayed releases, and adjacent numerical labels are crowded in the dual-axis panel.

**Journal Figure 5**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/jour_fig5_causal_host_and_safeguards.pdf" purpose="source"}

“Zero-Conflation Audit” is stronger than the demonstrated classifier coverage. Several grayscale categories are also difficult to distinguish without additional patterns.

**Conference Figure 1**

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/conf_fig1_face_grammar_vectors.pdf" purpose="source"}

The `curious` preset is labeled asymmetric despite `asym=0`. The `shy` preset is labeled blush-plus-arc despite `arc=0`. The drawing routine approximates blush with three vector ellipses and omits several expression parameters.

These are useful model illustrations. The description “exact parametric model renders” requires qualification.

The remaining five active figures also passed rendered regeneration and mechanical inspection.

:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/jour_fig1_system_architecture.pdf" purpose="source"}
:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/jour_fig2_dominance_and_clamp_audit.pdf" purpose="source"}
:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/conf_fig2_honest33_taxonomy.pdf" purpose="source"}
:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/conf_fig3_handover_microinteraction.pdf" purpose="source"}
:codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/manuscript/figures/conf_fig4_latency_and_safeguards.pdf" purpose="source"}

## 10.2 Prose hygiene

| Mechanical check | Journal | Conference |
|---|---:|---:|
| Prose `---` sequences | 0 | 0 |
| Literal Unicode prose em-dashes | 0 | 0 |
| Abstract citations | 0 | 0 |
| Undefined PDF cross-reference markers | 0 | 0 |

The language is calmer than R1. Several residual expressions should still be revised.

| Current wording | Defensible replacement |
|---|---|
| Physical jerk reduction | Reduction in normalized facial-state acceleration |
| Zero-conflation semantic audit | Rule-based semantic classification with nine mutation tests |
| Hardware-verified mute gate | Offline simulation of the proposed initiative gate |
| Strictly causal local-LLM evaluation | Current-turn generation with scripted preceding dialogue |
| Live telemetry dominance | Simulated relational dominance reconstructed from archived turns |
| Speckle-free gradient | Reduced outer-margin quantization speckle |
| Clean factorial decomposition | Incremental four-configuration controller comparison |
| Guaranteed executable compliance | Compliance under the implemented schema validator |
| Unified study protocol ready for review | Proposed study amendments awaiting protocol reconciliation |

---

# 11. Exact requirements for an IEEE THMS score of at least 8.0

An 8.0 assessment is attainable, but it requires further experimental work.

## Blocking revisions

| Priority | Required correction | Acceptance evidence |
|---|---|---|
| **B1** | Rebuild the rendering benchmark | Real atlas-derived RGB565 baselines, controlled transition coverage, measured memory and timing, threshold sensitivity. |
| **B2** | Correct controller measurement | Acceleration and jerk properly distinguished, separately reported onset/end/release metrics, saved trajectories, independent waiting-pose controls. |
| **B3** | Reconstruct host experiment | Atlas-consistent prompt vocabulary, matched comparators, prompt × enforcement factorial analysis, identical scoring definitions. |
| **B4** | Establish semantic validity | Blinded independent annotation, disagreement adjudication, inter-rater agreement and expanded adversarial tests. |
| **B5** | Establish physical safeguard evidence | Actual firmware mute, stop, restart, persistence and deletion tests with timestamped readback. Alternatively, remove every hardware-verification claim until these tests exist. |
| **B6** | Eliminate numerical drift | Generate manuscript tables, intervals, percentages and ledger values from the same verified result objects. |
| **B7** | Repair release anonymity | Remove identifiable scanner patterns from the supplementary archive and rerun every-member scans without exceptions. |
| **B8** | Complete release verification | Frozen revision, fresh extraction, independent compilation, regenerated figures, mandatory manifest, no silently skipped required checks. |
| **B9** | Reconcile physical-study kit | One N=40 design, 160 scheduled rows, identical assignment, item-level instruments, independent six-second windows and protected provenance. |

## Secondary corrections

- Restore ACM figure descriptions and resolve submission-format warnings.
- Complete the missing bibliography subtitle.
- Reconcile publication-year metadata.
- Remove unsupported component-level timing splits.
- Standardize KiB/MiB and distinguish memory allocation from stored representation size.
- Separate theoretical packet throughput from measured sustained throughput.
- Document the proposed human endpoints, multiplicity families, missingness rules and primary interaction hypotheses.

---

# 12. Institutional and physical prerequisites

## IEEE THMS engineering submission

A completed human-participant study need not be a prerequisite for this narrowly scoped engineering paper, provided that every claim about user perception, emotional benefit, trust, comfort and accessibility remains explicitly hypothetical.

A credible physical engineering benchmark is still necessary for the retained device-performance and physical-safeguard claims.

Multi-unit replication is valuable and can remain optional if the paper is explicitly restricted to a single-device case study. Raw timestamped measurements from the tested device are much more important than the current checklist acknowledges.

The authors should also reconcile applicable AI-content disclosure requirements before submission under the [IEEE submission and peer-review policies](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/).

## ACM/IEEE HRI companion

Before the proposed Phase-2 study begins, I would require:

1. One reconciled protocol and statistical analysis plan.
2. Institutional ethics approval or documented applicable determination.
3. Prospective public preregistration as promised in the manuscripts.
4. A finalized balanced recruitment schedule.
5. Validated and appropriately administered measurement instruments.
6. Physical verification of privacy, stop, initiative-mute and erasure controls.
7. Actual participant data with event-level behavioral records.
8. Transparent disclosure of the relationship to the engineering paper.

The existing power justification concerns an omnibus design. It does not independently establish adequate power for every interaction, subgroup or multiplicity-adjusted endpoint.

---

# 13. Final Associate Editor assessment

The R2 reconstruction deserves credit for several genuine achievements. The original 19-cell table failure is gone. The standalone snapshot is functional. The principal offline computations reproduce. The active PDFs are anonymously rendered. The circular synthetic-persona study has been retired from the scientific contribution. Both manuscripts now use appropriate venue classes.

Nevertheless, four findings determine my recommendation.

**First, the verification system establishes numerical repeatability more reliably than scientific validity.** It can reproduce an incorrectly named derivative, an incomplete classifier and a simulated safety gate with perfect consistency.

**Second, the most important rendering claim remains inadequately benchmarked.** The 75.28% result is specific to one synthetic transition and a threshold-sensitive metric.

**Third, the revised controller experiment still leaves a central mechanism unresolved.** The waiting pose accounts for the observed geometric effect, and 113 previously uncounted release transitions materially change its interpretation.

**Fourth, the firmware and human-study evidence boundaries remain vulnerable.** The advertised physical autonomy test never exercises firmware, and the hardened analyzer can still classify known synthetic observations as biological data.

| Final recommendation | Score | Disposition |
|---|---:|---|
| **IEEE THMS Regular Systems Paper** | **5.5/10** | **Major Revision — withhold submission** |
| **ACM/IEEE HRI Phase-2 Companion** | **4.0/10** | **Reject in present form — retain as a staged research draft** |

**R2 sign-off denied for both tracks.**

The most productive R3 milestone is a corrected, independently reproducible engineering benchmark with physical device measurements, explicit mechanism isolation and consistent manuscript-level statistical reporting.

I would prioritize those experiments over additional prose polishing, more synthetic questionnaire studies or further expansion of the bibliography.

All repository inspections and experimental mutations were read-only or performed in memory. Fresh physical clean-room compilation, upstream repository authentication, live model-generation authenticity, actual device execution and institutional approval remain independently unverified.