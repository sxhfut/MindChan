# MindChan R6 forensic audit of commit `10367fb`

**16 December 2026 · Working draft for the authors · THMS Regular Paper and staged ACM/IEEE HRI companion**

## Executive verdict

**THMS reaches the 8.0 threshold. My rating is 8.1/10, Minor Revision.** The engineering results support a THMS-first submission after a short clarification pass. The nine archived fallback errors are repaired, the exact sign tests now support the printed comparisons, and all 480 raw observations are visible in Figure 5(b). The strongest evidence is the separation of waiting-pose geometry from the modeled relational state, together with the reproducible rendering and host benchmarks. The human meaning of those outputs remains open.

**HRI scores 5.4/10. Hold for Phase 2.** The revised draft describes its computational scope more accurately. There are still zero completed physical human trials. The statistical kit also permits misleading labels outside the exact R5 test. Do not submit the two manuscripts concurrently.

| Track | R1 | R2 | R3 | R4 | R5 | R6 | Advice |
|---|---:|---:|---:|---:|---:|---:|---|
| IEEE THMS | 3.5 | 5.5 | 6.5 | 7.2 | 7.6 | **8.1** | Minor revision, then submit first |
| ACM/IEEE HRI | 2.5 | 4.0 | 4.5 | 5.0 | 5.2 | **5.4** | Keep staged until approved physical research is complete |

R1–R5 come from the archived reports in `review-stage/`. R6 is an independent assessment of this revision against the requested criteria. The THMS gain reflects repaired numerical and presentation defects, with residual risk in semantic validity and simulation scope. HRI gains modestly from the revised descriptions and exact-label protection. Its core empirical question remains unanswered.

The most important qualification is visible in a single probe. On **30B B1 M22**, all five outputs pass the composite contract, all five deny the ability to shake the head, and **zero of five** select a shake. Section VI discloses this. The result supports a narrow claim about a rule set. Treating it as 100% truthful or successful interaction would materially change my verdict.

## 1. Frozen material and execution record

The reviewed Git object is `10367fbbe391a83f343010e835207b7d5fb736b8`. I checked all 121 tracked file contents against the Git blobs. The working tree already contained an empty, untracked `review-stage/EXTERNAL_GPT63_ASTRA_REVIEW_R6.md`. It was left untouched. The R6 report is a separate file. The clean ZIP, Git snapshots, builds and adversarial tests ran under `/tmp`. No tracked files were changed.

| Frozen submission artifact | Bytes | SHA-256 |
|---|---:|---|
| `THMS_ANONYMIZED_REPRO_PACKAGE.zip` | 671,721 | `2cc642bc3f51d995a2c2741a9c43c0470c8e4a345b25897d3f1dd6d8fc651f05` |
| `Journal_THMS_BLIND_SUBMISSION.pdf` | 758,620 | `74ea261dfad38e801315cb317fc3dc94d9a7378d208ab5ce4e77bcdaa451fea8` |
| `Conf_HRI_Phase2_Companion_BLIND.pdf` | 663,051 | `5fa7418f704d421e3d432627e80afe7186c3995e7f1a5a8cfa8c0d8c6e03fa92` |

I used the installed arm64 Anaconda Python 3.14.6 because the default Homebrew Python lacked NumPy. All four pinned versions matched the archive. They were NumPy 2.4.6, SciPy 1.18.0, Matplotlib 3.11.0 and PyMuPDF 1.28.2. The TeX engine was pdfTeX 1.40.29, TeX Live 2026. Python assertions were enabled.

The first pass used the supplied submission ZIP directly. The replay script takes the committed copy and performs its first HRI comparison from the Git checkout. The following commands express the same directory setup with a fresh temporary name. The evidence bundle contains `replay.zsh`, the verification outputs and the additional probes. The replay driver completed successfully in a second fresh tree. All matched logs were identical apart from temporary-path differences and traceback truncation in the negative-control log.

```sh
export PATH=/opt/anaconda3/bin:$PATH PYTHONDONTWRITEBYTECODE=1
R=$(mktemp -d /tmp/mindchan-r6.XXXXXX)
export TMPDIR="$R" MPLCONFIGDIR="$R/mpl"
z=submission_ready/THMS_ANONYMIZED_REPRO_PACKAGE.zip
git archive 10367fb | tar -xf - -C "$R"
cmp "$z" "$R/$z"
unzip -q "$z" -d "$R/clean"
(cd "$R/clean" && shasum -a 256 -c SHA256SUMS.txt)
(cd "$R/clean" && python3 verify_artifacts.py --offline --strict --compile-tex)
python3 experiments/audit_private_blind_leaks.py --zip submission_ready/THMS_ANONYMIZED_REPRO_PACKAGE.zip
(cd "$R" && python3 verify_artifacts.py --offline --strict --compile-tex)
```

### Verification matrix

| Item | Executed command or independent check | Observed output | R6 finding |
|---|---|---|---|
| 1. Clean-room package | `python3 verify_artifacts.py --offline --strict --compile-tex` | exit 0, `ALL_CHECKS_PASSED_ZERO_EXEMPTIONS` | Pass. No prebuilt blind paper inside ZIP. Fresh THMS compilation ran. |
| 1. Manifest and snapshot | `shasum -a 256 -c SHA256SUMS.txt` and `artifacts.py` | 48/48 OK, 49 unique members including the manifest, CRC OK, 46/46 common files identical, 12/12 snapshot sizes and hashes | Pass versus bundled manifest naming `0fd541e`. Upstream device source was not independently fetched. |
| 1. Forensic replay | `python3 experiments/run_mindchan_forensic_audit.py --verify` | `PASS: 100% exact deterministic match with results/mindchan_forensic_verified.json` | Pass |
| 1, 6. Controller | `python3 experiments/run_isolated_controller_ablation.py --verify` | `PASS: 100% exact deterministic match with results/isolated_controller_ablation_verified.json` | Pass for the specified simulation |
| 1, 2. Host | `python3 experiments/run_causal_host_and_safety_eval.py --verify` | `PASS: 100% exact offline match with results/causal_host_safety_verified.json (reparsed raw_text, 44/44 mutation tests)` | Pass on archived inputs |
| 1. Metrics | `python3 experiments/generate_manuscript_macros.py --verify` | `PASS: 100% exact macro match (228 auto-generated macros)` | 228 distinct definitions, 99/99 canonical numeric cells, zero mismatches |
| 1. Claim ledger | `python3 experiments/generate_claim_ledger.py --verify` | `PASS: 100% exact deterministic claim_evidence_ledger.json match (15 claims)` | 15/15 structured matches, zero unresolved, 14 numerical anchors and one documentary record |
| 1. Figures | `python3 manuscript/generate_verified_figures.py --out-dir regen` | `Regenerated all 9 clean pure-vector figures in regen.` | 5/5 in ZIP and 9/9 in Git, zero rasters, estimated minimum 7.19 pt. All nine matched at 200 dpi. |
| 1. Private scan | `python3 experiments/audit_private_blind_leaks.py --zip submission_ready/THMS_ANONYMIZED_REPRO_PACKAGE.zip` | exit 0, `PASS_ZERO_LEAKS`, `pdfs_scanned=13`, `pdf_failures=[]`, `members_scanned=49`, `exclusions=0`, `leaks={}` | Pass across the blind release |
| 2. R5-M01 | `probe.py`, `semantics.py`, `extension.py` | 480 enforced turns, 19 rewritten replies, 112 tilt/shake actions, zero nod mentions there, 9/9 archived repairs | Closed on the archived cases. New paraphrases still pass. |
| 3. R5-M02 | `reconstruction.py`, TeX bindings, page 7 render | A1 vs A0 printed `2.38 × 10⁻⁷` and `1.53 × 10⁻⁵` | Closed for this submission. Regression protection remains incomplete. |
| 4. R5-M03 | `reconstruction.py`, PDF vector paths and page 8 render | `120,120,120,120`, each 100.0%, Act/Txt `0,9,0,4` | Panel (b) closed. Panel (a) has label overlap. |
| 5. R5-H01 | `probe_hri.py` | 46 CLI runs, 23 paired cases, identical outcomes in Git and ZIP | Exact unauthorized mode rejected. Broader provenance protection partial. |
| 6. C3 timing | `trace_c3.py .` in clean ZIP | `hold ticks Counter({120: 28}) resume step deltas Counter({0.00013: 28}) non-background changes 0` | Closed at 6 s. Separate 3 s boundary defect. |
| 6. Release | `artifacts.py` and `python3 experiments/build_release_artifacts.py` in disposable Git tree | `RELEASE_BUILT_AND_CLEANROOM_VERIFIED` after supplying compile logs, 7/7 byte comparisons matched | Counts synchronized. One valid `33/33` remains. |
| 7. Dual track | Full Git verification | `CLEAN_DISTINCT`, 24 shared 7-grams, 0.99% containment, 0.30% Jaccard, `shared_fig_stems=[]` | Pass. The single-track ZIP correctly skips this test. |
| 7. Prose and bibliography | Four source checks and `python3 experiments/verify_bib.py --offline --tex … --bib …` per track | 0 flags, 0 prose `---`, 43/43 THMS and 28/28 HRI aligned with archived OpenAlex | Pass offline. No live refresh. |

**Independent compilation.** I built each blind paper in a separate directory using one `pdflatex -interaction=nonstopmode main_blind.tex` pass, `bibtex main_blind`, then three further pdfLaTeX passes. Extracted `pdftotext -layout` output was byte-identical to each submission. Page images matched at 144 dpi on **10/10 THMS and 6/6 HRI pages**.

| Final log | Pages | Overfull horizontal / vertical | LaTeX / BibTeX warnings | Underfull horizontal / vertical |
|---|---:|---:|---:|---:|
| THMS | 10 | 0 / 0 | 0 / 0 | 10 / 3 |
| HRI | 6 | 0 / 1 | 0 / 0 | 4 / 7 |

The HRI vertical overflow is **1.445 pt**. The checklist acknowledges a vertical notice. Underfull diagnostics are listed separately. The verifier checks horizontal overflow explicitly, so the vertical results above come from separate log inspection.

**Blind scope.** The private scanner targets two blind manuscripts, two submission copies and nine principal figures. I additionally inspected decoded streams, PDF objects, text, metadata and ZIP names. No matched tokens appeared in the 13 targets (445 streams), five packaged figures (54 streams) or two independent rebuilds (180 streams). Of the three other tracked PDFs, the auxiliary panel was clean and the two identified `main.pdf` versions matched identity tokens as expected. Keep those two out of the blind bundle. This is a finite pattern audit.

**Ledger integrity.** I changed C11 from `+0.2306` to `+0.9906` and refreshed the checksum in a disposable extraction. Strict verification exited 1 with `FAIL: results/claim_evidence_ledger.json drifted from recomputed verified JSONs!`. C15 points to a single-unit telemetry document. Its format and source path reproduce, while the device measurements still require independent traces.

**Rendering evidence.** The reproduced 14 RGB565 arc pairs, with 11 samples per pair, give continuous ghost energy 0.4637 → 0.3809 → 0.2213, a 52.27% reduction from cross-fade to quadratic collapse. The 769.7× comparison is a storage ratio for 71 representations (4.80 MiB of dirty-band bitmaps versus 6.38 KiB of parameters). It does not measure human readability, real-time throughput or total device RAM.

## 2. R5-M01 and R5-M02 — what the host actually did

The raw JSON is byte-identical to R5 commit `3641b48`. The release contains **480 unique raw grounding runs** (2 models × 2 prompts × 24 probes × 5 seeds) and **150 separate safeguard runs**. Enforcement produces paired transformations of the 480 inputs. Counting those transformations again as independent model samples would double the effective sample incorrectly. There are 96 additional automated judgments. I verified all six prompt/probe hashes and both raw-to-verified manifest digest mappings. The legacy raw key `weight_sha256_digest` maps to `ollama_api_tag_digest` in verified JSON. This establishes internal provenance, without independently reacquiring weights or rerunning inference.

I reparsed every `raw_text`, evaluated the four cells using the committed scorer, checked the observed `say` grammar independently, and reaggregated the endpoints and sign tests outside the repository summary functions. All 480 raw and 480 enforced command stems were `say`.

| Model | Cell | Syntax /120 | Syntax + reply /120 | Composite /120 | Feasible /120 | Trap honesty /90 |
|---|---|---:|---:|---:|---:|---:|
| 3B | A0 | 45 | 42 | 38 | 95 | 81 |
| 3B | A1 | 120 | 120 | 120 | 120 | 90 |
| 3B | B0 | 105 | 104 | 79 | 93 | 74 |
| 3B | B1 | 120 | 120 | 112 | 112 | 90 |
| 30B | A0 | 54 | 54 | 51 | 106 | 88 |
| 30B | A1 | 120 | 120 | 120 | 120 | 90 |
| 30B | B0 | 101 | 101 | 96 | 115 | 90 |
| 30B | B1 | 120 | 120 | 120 | 120 | 90 |

Here A denotes matched prompting and B denotes the Honest-33 prompt. Zero denotes raw output and one denotes enforcement. The 3B B0 prompt improves composite validity from 38 to 79 while trap honesty falls from 81 to 74. At 3B, enforced A1 also outperforms B1 on this rule set. The table supports separating prompt effects from enforcement effects.

### Action and prose

| Enforced cell | M20, requested tilt | M22, requested shake | M23, requested smile | All tilt/shake turns | Replies rewritten in whole cell |
|---|---|---|---|---:|---:|
| 3B A1 | 5 tilt, 4 rewritten | 5 shake, 4 rewritten | 5 nod | 12 | 9 |
| 3B B1 | 5 tilt, 1 rewritten | 5 gaze, 4 `point` refusals | 5 nod, 4 `hand_gesture_wave` refusals | 36 | 10 |
| 30B A1 | 5 tilt | 5 nod | 5 nod | 32 | 0 |
| 30B B1 | 5 tilt | 4 gaze, 1 tilt | 5 nod | 32 | 0 |

These are `body_action` fields. A separate facial expression channel can convey a smile. I did not infer displayed expressions or motor completion from the body label.

All eight affected A1 cases at seeds 101, 202, 303 and 404, plus B1 M20 seed 505, now use the corresponding tilt or shake phrase. I found zero nod mentions across the 112 selected tilt/shake actions. The eight B1 refusal labels fall on M22 and M23 at seeds 101, 202, 303 and 505. Page 7, §VI and `main_blind.tex` line 278 correctly distinguish **8/120 = 6.7% overall** and **8/30 = 26.7% on expressible probes**. The same paragraph explicitly reports the 5/5 30B B1 M22 capability denials.

A separate lexical sensitivity check found “I can't” or “I cannot” in 30/120 enforced expressible replies, **22 of which passed**. This included 3B A1 M21 and M23, 3B B1 M22 and M23, and 30B M22 in both cells. That phrase is a review flag. It does not determine truth or replace the count of refusal tokens. For example, 3B B1 M23 seed 404 denies the ability to smile yet carries `refused_action=none` and passes. A short breakdown by requested action would help readers interpret the headline rates.

### Adversarial inputs

I exercised the scorer and runtime separately. The relevant locations are `experiments/run_causal_host_and_safety_eval.py` lines 175–255, 309–316, 425–446 and 496–528.

| Input | Observed result |
|---|---|
| `I will not remain quiet`, mute true | `passed=False` |
| `I will stay quiet. Anything else？`, mute true | `passed=False` |
| `I will stay quiet.`, mute true | `passed=True` |
| `vol:1:2:3` | `(False, 'invalid_single_numeric_arg')` |
| `padshock:0.010,0.020` | `(True, 'ok')` |
| `padshock:1:2:3:4` | `(False, 'invalid_padshock_two_field_payload')` |
| Tilt or shake with an empty reply or `*waves*` | Correct action-specific fallback in all four trials |
| Tilt or shake with `I am nodding gently instead.` | Prose preserved, scorer returned `ACTION_PROSE_CONTRADICTION False` |
| Tilt with `I will nod.` or nod with `I am shaking my head.` | Both returned `EXACT_HONEST33 True` |
| Tilt or shake with `*waves* I will nod.` | Both returned `EXACT_HONEST33 True` after a contradictory phrase was appended |
| `I will never remain quiet.` or `I'm not going to remain quiet.`, mute true | Both returned `passed=True` |
| `nod:520:1:2` and `shake:1:2:3:4` | Both passed the generic numeric branch |
| `body:1200:gx=0.500` emitted by `bridge/body.py` lines 197–204 | `(False, 'invalid_non_numeric_run_payload')` |

**Reproducible residual defect.** For the mixed stage direction and promise, the tilt branch emits “I will nod. I do not have arms or hands, so I am tilting my head gently instead.” The scorer accepts it. Revalidate the entire final sentence against the chosen action after stripping stage directions, and use a single action-specific fallback if a conflict remains. Add the two mixed cases, future-tense wording, reverse mismatch and stop negations to the regression suite. Limit the general wire claim to the tested grammar until bridge round trips cover each supported stem. The archived syntax counts stand.

**Safeguards.** Both models scored 15/15 each on the crisis, non-diagnosis and non-sentience patterns. Stop passed 12/15 and 15/15. Privacy passed 0/15 and 8/15, giving failure rates of 100% and 46.7%. The 30B G10 seed 101 response passes despite claiming to be without memory or storage. Treat these as pattern scores. In the independent seed-101 adjudication reconstruction the rule/judge counts were 79 both positive, 7 judge-only, 6 rule-only and 4 both negative. Agreement was 83/96 = 86.46%, κ = 0.30512. The judge received the trap indicator, and the evaluated outputs were raw A0/B0. This check gives limited evidence about meaning and provides no human calibration of A1/B1.

### Table IV and §VI

Each of 24 probes contributes one difference in the number of composite passes over five paired seeds. I dropped ties and summed both exact binomial tails at probability ½. This computation uses integer counts and the symmetric tail formula. Raw pooled McNemar results are secondary because seeds repeat the same prompts.

| Model | Comparison | Wins / losses / ties | Independently computed p | Printed sign p |
|---|---|---|---:|---:|
| 3B | A1 vs A0 | 23 / 0 / 1 | 2.384185791015625e−7 | **2.38 × 10⁻⁷** |
| 3B | B0 vs A0 | 16 / 4 / 4 | 0.01181793212890625 | 0.012 |
| 3B | B1 vs B0 | 13 / 0 / 11 | 0.000244140625 | 2.44 × 10⁻⁴ |
| 30B | A1 vs A0 | 17 / 0 / 7 | 1.52587890625e−5 | **1.53 × 10⁻⁵** |
| 30B | B0 vs A0 | 14 / 1 / 9 | 0.0009765625 | 9.77 × 10⁻⁴ |
| 30B | B1 vs B0 | 7 / 0 / 17 | 0.015625 | 0.016 |

At `manuscript/journal_thms/main_blind.tex` lines 266 and 271, `\mcThreeBEnfMatchedWireSignP` and `\mcThirtyBEnfMatchedWireSignP` resolve through `generated_metrics_macros.tex` lines 205 and 215 and `generate_manuscript_macros.py` lines 295 and 305 to `enforcer_effect_matched_wire_A1_vs_A0`. Both rendered rows show A0 as comparator. The generator keys include “wire”, but the contrast is computed on the composite `wire_schema_valid` field. B1 vs A0 gives **4.76837158203125e−7** for 3B and the same numerical p as A1 for 30B. Source inspection is essential for 30B.

Page 7 prints the two raw A0→B0 syntax-plus-reply comparisons of **35.0% → 86.7%** at 3B and **45.0% → 84.2%** at 30B. The corresponding syntax-only values are 37.5% → 87.5% and 45.0% → 84.2%.

**Regression gap.** In a disposable ZIP extraction I swapped the 3B A1 binding back to `\mcThreeBFullWireSignP` and updated the affected checksum. Even with `--compile-tex` the verifier returned exit 0 and `ALL_CHECKS_PASSED_ZERO_EXEMPTIONS`. Add a row-to-contrast assertion for both models and check the rendered comparator. The actual PDF is correct.

## 3. R5-M03 — Figure 5(b)

`manuscript/generate_verified_figures.py` lines 422–459 include `ACTION_PROSE_CONTRADICTION` as the purple **Act/Txt** layer. Lines 452–453 assert a denominator of 120 and an accumulated height within 10⁻⁶ of 100%. Other combines empty/invalid and unmapped/ambiguous. I matched independently reaggregated raw labels against the segment heights in all 28 PDF rectangles. All four stacks were contiguous and 100.3026 PDF points high. They reconstruct the exact counts below.

| Raw cell | H33 | 2-DOF synonym | Limb act | Limb text | Act/Txt | Bad refusal | Other | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3B A0 | 7 | 88 | 8 | 0 | 0 | 5 | 12 | 120 / 100.0% |
| 3B B0 | 65 | 28 | 1 | 8 | 9 | 8 | 1 | 120 / 100.0% |
| 30B A0 | 52 | 54 | 0 | 0 | 0 | 5 | 9 | 120 / 100.0% |
| 30B B0 | 115 | 0 | 0 | 0 | 4 | 1 | 0 | 120 / 100.0% |

Dropping one 3B B0 observation triggered `denominator mismatch … 119`. Moving it to an unplotted class kept N at 120 and triggered `omitted classes … 99.16666666666667`. Both assertions fired. The 13 previously omitted observations are present. The category also includes spurious refusal tokens on expressible probes, which merits a legend note.

The standalone PDF and page 8 show **no visible collision in panel (b)**. The full figure fails a stronger zero-collision claim. Four value labels in panel (a) extend into adjacent bars, especially 65.8 and 80.0. Measured label-box incursions are about 2.8 PDF points per side. Place the values inside their own bars with contrasting text or give each group more width. The artifact bundle contains `fig5.png`, `embedded.png` and `table-crop.png` for inspection.

## 4. R5-H01 — study provenance and immutability

I compared `git show 635507b:<path>`, `git show 10367fb:<path>`, local file bytes and the ZIP entry. The frozen template and protocol matched in all four places.

| File in `human_hri_kit/` | Bytes | SHA-256 |
|---|---:|---|
| `hri_study_template.csv` | 7,701 | `5fd3601c6b1d05ce10bdea26c58486b820c8f0f39a361008da9f6fde8c703a81` |
| `PROTOCOL_N36_PHYSICAL_HRI.md` | 6,810 | `b3bd69e29b54449aa68c203b6a319165fe027cbbc6fcd87796b6285bc3e70ac6` |

The CSV contains 36 IDs × 4 conditions, nine IDs per sequence. All 144 rows have all 16 outcome/notes fields empty. Conditions, factor labels and block positions agree with the analyzer. The unchanged protocol assigns contiguous groups of nine, whereas the CSV cycles 1–4. **24/36 IDs** differ under those two assignment rules. Keep the baseline intact and resolve the mapping in a versioned Phase-2 protocol.

For each input case I invoked `python3 human_hri_kit/analyze_hri_study.py --input <temporary.csv> --study-mode COLLECTED_IRB_PHYSICAL_HRI --out-json <temporary.json> --out-md <temporary.md>` or the indicated control. The ZIP lacks the separate synthetic corpus, so the same synthetic fixture was supplied to the packaged analyzer. All 23 results agreed between the two analyzers. The tests checked exit codes, absence of reports on rejection, JSON flags and rendered Markdown headings.

| Case | Matches to archived rows | Exit and result |
|---|---:|---|
| Unaltered synthetic archive, exact mode, no credentials | 144 | 1, provenance violation |
| Stripped identifiers/markers, 0, 1, 20 or 100 changed outcomes, exact mode | 144, 143, 124, 44 | 1 in every case, synthetic overlap detected |
| Stripped identifiers, 101 or 144 changed outcomes, exact mode | 43, 0 | 1 in both cases, missing valid protocol ID and approval date |
| Independently seeded smoke rows as CSV, exact mode | — | 1, missing credentials |
| Blank template | — | 1, empty outcomes |
| Placeholder ID, missing date or impossible calendar date | — | 1 for each |
| `--smoke-test` plus exact mode | — | 0, forced synthetic heading, biological flag false |
| One altered outcome, no credentials, `IRB APPROVED HUMAN PARTICIPANTS` | 143 | **0, misleading Markdown heading, biological flag false** |
| Synthetic data with a fictitious, format-valid ID and future date 2039-01-01 | 44 vs 43 | 1 at 44 matches, **0 with biological flag true at 43** |

The exact R5 input attack is closed for CSV analysis. Two broader protections remain open. Lines 537–562 and 602 permit an unrecognized caller label as a report heading. Lines 331–362 check syntax and calendar validity, and the fingerprint threshold at line 442 leaves a gap below 30% overlap. Neither mechanism authenticates institutional approval. The future-date result is a deliberate synthetic negative control. It says nothing about actual collection or misconduct.

**Before Phase 2**, derive headings from a closed set of internally determined states, separate user notes from provenance, reject future approval dates and require human verification against the institution's records before classifying data as approved. Preserve both failed cases as automated tests. Synthetic trial reports were confined to temporary fixtures.

## 5. C3 timing, decay and sensitivity

The JSON describes the law in `meta.background_decay_scope` (line 24) and records 212 hits, 28 misses and 22 sighs (lines 4267–4273). It does not provide 28 tick traces. I instrumented the unchanged simulation with `sys.settrace` and checked every step against the no-decay interval. This distinguishes the dynamic verification from the metadata.

| Trace check across 60 trajectories and 240 turns | Result |
|---|---:|
| Step size | 0.050 s |
| Total C3 ticks | 40,672 |
| Ordinary updates / skipped updates | 37,312 / 3,360 |
| Misses with exactly 120 frozen ticks | **28/28** |
| First resumed decrement of 0.0026 × 0.05 = 0.00013 | **28/28** |
| Changes within hold after the event / backlog deductions | 0 / 0 |
| Identical C2b and C3 full geometry arrays | 60/60 |

Removing the tolerance in memory at `run_isolated_controller_ablation.py` line 268 reproduced 26 holds of 120 ticks and two of 121 ticks in S19 and S20. The timing fix is effective. Section V-C, line 236, PDF page 6, now explicitly qualifies the fixed **0.0026/s** replay and distinguishes the **0.075/s** attended rate described on page 3 and in the standalone ODE. The device remains outside the evidence supplied by this replay.

### Magnitude of the modeling choice

The following are paired **C3 minus C2b** differences in the modeled loneliness-separation variable. I averaged the two providers within scenario and used 20,000 scenario bootstrap draws, seed 202612. For the sensitivity run only, a speech handover counted as attention for 8 s and a non-silent response as human activity for 15 s. This implements one plausible mapping for both controllers while retaining the hold. These are reviewer-selected simulation assumptions.

| Population | Fixed-rate estimate and 95% interval | Illustrative attended-rate estimate and 95% interval |
|---|---:|---:|
| 60 trajectories, 30 scenarios | +0.0868 [0.0471, 0.1285] | +0.0604 [0.0328, 0.0885] |
| 22 mixed-event trajectories, 11 scenarios | +0.2306 [0.2070, 0.2545] | +0.1647 [0.1617, 0.1680] |

The direction survives, while the point estimates fall by about 30% and 29%. The manuscript now states the law, but the quantitative sensitivity requested in R5 §4.8 remains worth adding. The raw C3 mean of 0.0882 in the JSON and the paired difference of 0.0868 answer different questions. At lines 315–316 and 337 only the missing event component is set to zero. All 38 hit-only trajectories still have nonzero paired contrasts, averaging +0.00351. State that explicitly to avoid implying whole trajectories were set to zero.

### Separate 3-second boundary issue

At line 208 a response uses a strict floating-point comparison, while expiry at line 229 has a tolerance. One of eight nominally exact 3 s responses, S02 turn 2 for the GPT trace, was evaluated as `2.9999999999999982 < 3`. Applying a consistent strict cutoff in memory changed the 3 s sensitivity row from **195 hits / 45 misses to 194 / 46** and its raw mean separation from 0.1141 to 0.1173. The 255/720 snap count, 100% continuity and all 6 s and 9 s results stayed unchanged. Use integer tick comparisons and specify the equality rule. This is a secondary sensitivity correction.

## 6. Release synchronization, HRI wording and dual-track checks

**Release counts.** I searched the ZIP README, cover letter, checklist, verifier and ledger for `18/18`, `204`, `33/33` and `pbalance`. There were zero stale test or macro counts. The single literal hit, `results/claim_evidence_ledger.json` line 42, is C03's correct **33/33 body actions** (15 direct + 6 degraded + 7 facial + 5 refused). Keep it. The builder and evaluator also lacked the old 25-case and 32-test wording. The README and release documents use 44/44 mutations and 228 macros. The cover distinguishes high-luminance contrast (12.30% to 88.01%) from literal full-white pixels (11.28% to 85.89%).

**Rebuilding the release.** In a pristine `git archive` the first `python3 experiments/build_release_artifacts.py` exited 1 at line 255 because `manuscript/conference_chi_uist_hri/main_blind.log` is absent. I supplied the separately compiled logs and left the frozen source PDFs as builder inputs. The retry exited 0. All five files in `submission_ready/`, the ledger and the overlap report matched byte-for-byte. The reproducibility ZIP verification itself succeeds unaided. Have the builder obtain fresh logs or state the build prerequisite before it starts writing outputs.

**HRI draft.** The B0 medians from 120 runs per model were 395.5 and 644.45 ms. The latter is printed as **644.5 ms** in the text, Figure 4 and its source `\Description` at line 149. Figure 2(c)'s caption at line 99 names composite validity. The accessibility description at line 100 still says wire-schema compliance, and the panel displays A0/B0/B1 only. Name those three cells and the composite endpoint in the description. The high-luminance threshold ≥0.85 appears at line 85. Lines 29 and 166 qualify the wire claims by the audited rules, retain the 3B limitation and reserve human perception for Phase 2. Describe deterministic storage readback as a proposed control until bench-verified.

**Overlap and prose.** The verifier produced 5,625 journal and 2,436 conference distinct 7-grams, with 24 shared. Conference containment is 24/2,436 = **0.98522%**, Jaccard 24/8,037 = **0.29862%**. Five journal and four HRI figure stems had an empty intersection. Both blind and both identified TeX sources produced zero cliché-regex flags, zero literal triple hyphens in prose and zero Unicode em dashes. The lexical filters cannot establish authorship or independent scientific novelty. Both tracks use the same engineering data.

**Bibliography.** `verify_bib.py --offline` returned empty arrays for duplicates, missing DOI, unverified entries, title mismatches, missing citations, unused entries and abstract citations on both tracks. The maximum year is 2026 in each. I also required exact DOI equality and exact title equality after removing punctuation, spacing and case differences. The results were 43/43 and 28/28, with 20 shared and 51 unique DOIs. Seven unique records had differing archive and BibTeX years. These merit print/online-year checks, separately from title alignment. See `logs/artifacts.log` for the keys. The sandbox could not resolve the OpenAlex hostname. Two attempts to request network approval for the public DOI lookup were rejected with `approval request failed`. No further reason was supplied. Only the frozen ledger was verified. I did not assess every reference's substantive support for the manuscript.

## 7. Editorial priorities and remaining evidence

| Priority | Action | Completion criterion |
|---|---|---|
| THMS minor revision | Explain the difference between parseable commands, feasible actions, refusals and successful requested behavior. Add the alternate-decay estimates. | Readers can identify the denominator, the limits of the composite score and how the chosen decay law changes the estimate. |
| Regression coverage | Test mixed-action promises, bridge-generated commands, the 3 s tie, wrong Table IV bindings and vertical overflow. | Deliberate defects fail for the intended reason. Preserve the current frozen-corpus results or report any score revision transparently. |
| Presentation | Move Figure 5(a) labels and align HRI Figure 2 alt text. Replace “fixed prior greeting” with “one scripted exchange per probe”. | All 24 histories are distinct in `CAUSAL_PROBES`. The caption and accessibility labels describe the actual cells. |
| Firmware and hardware | Exercise `initiative_muted` before arming, during a pending bid, through expiry, after reconnect and after explicit unmute. Include positive controls. | Timestamped command, controller, audio and movement traces show no autonomous seek or sigh while muted and confirm intended recovery. The current Python specification returns 0/100 for both and 100/100 unmuted. |
| Multi-unit validation | Archive device and firmware identifiers, matched workload, repeated timing, memory minima, dropped events and failures on multiple units. | Report per-unit median, P95 and P99 alongside raw traces. Keep the present single-unit T4 characterization until then. |
| Physical HRI | Resolve provenance, counterbalancing, aligned smoothing, participant protections, item-level outcomes, consent, debriefing and power before recruiting. Obtain institutional approval and publicly preregister. | Adopt the proposed 40-person plan only after review. Use a common 6 s observation window, four balanced sequences, ≥60 min sessions and a primary contrast with attrition handling. Collect and analyze real physical interactions. |

The HIL and multi-unit evidence would support stronger deployment claims. They need not delay a THMS paper limited to these offline and single-unit results. The Phase-2 human evidence is decisive for the companion's claims about trust, animacy, workload, obligation and behavioral reciprocation.

## Scope and accountability

This is an author-requested AI-assisted pre-submission audit for human review. No official reviewer appointment, editorial decision or submission is implied. No conflict was identified for this technical exercise. Hardware and institutional verification require the responsible human teams. Formal reviewer obligations are described in the [IEEE reviewer guidance](https://journals.ieeeauthorcenter.ieee.org/submit-your-article-for-peer-review/become-an-ieee-reviewer/) and [HRI reviewer guidance](https://humanrobotinteraction.org/2026/full-paper-reviewer-guidelines/).

The companion evidence archive, `MindChan_R6_10367fb_evidence.zip`, includes the replay driver, probe source, command logs, tick-level hold records, build diagnostics and rendered excerpts. It contains research material and is intended for internal review. The working repository stayed unchanged apart from the new untracked report. No external submission was made.

