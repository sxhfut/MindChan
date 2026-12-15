# MindChan — Independent Forensic R1 Review

**Commit audited** `635507b0d957d79ca3957889fd08aa3a24699975`  
**Review date** 16 December 2026  
**Review perspective** External Reviewer #2 and Associate Editor, independent pre-submission assessment  
**Overall disposition** **REJECT IN PRESENT FORM — substantial experimental reconstruction required**

I independently inspected the manuscripts, executed the available analysis code, recomputed statistics from the archived observations, examined PDF objects and compressed streams, tested the reproducibility archive, and checked venue requirements against published author instructions.

I excluded the existing automated reviews and forensic review reports from the evidentiary basis of my verdict. The checklist and cover letter were treated as claims requiring verification.

---

# 1. Executive verdict

| Assessment | Journal — IEEE THMS / TAFFC | Conference — ACM CHI / UIST / HRI |
|---|---:|---:|
| Originality and potential contribution | 7.0 | 6.5 |
| Technical architecture | 6.5 | 6.0 |
| Experimental validity | 2.5 | 2.0 |
| Statistical rigor | 3.0 | 2.5 |
| Numerical integrity | 3.5 | 4.5 |
| Independent reproducibility | 2.5 | 2.5 |
| Presentation and figures | 6.0 | 5.5 |
| Venue compliance | 3.0 | 1.5 |
| Anonymization | 1.0 | 1.0 |
| **Overall R1 score** | **3.5/10** | **2.5/10** |
| **Editorial recommendation** | **Reject and invite a substantially reconstructed submission** | **Reject** |

The overall scores reflect blocking defects. They are editorial judgments, rather than arithmetic averages of the component scores.

## Primary venue recommendation

**Prioritize IEEE Transactions on Human-Machine Systems (THMS), following an engineering-focused reconstruction.**

There is a potentially publishable systems contribution in the computationally constrained embodied architecture, particularly the interaction between rendering, temporal control, physical affordances, communication scheduling, and cross-subsystem failures.

The strongest future conference opportunity is **ACM/IEEE HRI**, following a properly executed physical-robot evaluation.

I would defer TAFFC until the affective constructs and the relationship between computational state and human affective interpretation have substantially stronger validation. CHI requires a much more convincing human-centered contribution. UIST would benefit from a sharper technical interaction innovation and a rigorous comparison with competing implementations.

**Neither current manuscript should be submitted.**

## Findings that determine the decision

| Finding | Independently established result | Severity |
|---|---|---|
| Conference template | Raw LaTeX `article`, with manually customized layout | P0 |
| Journal length | 14 pages against a normal THMS regular-paper maximum of 10 | P0 |
| PDF anonymity | Real username and laboratory directory embedded in both blind PDFs | P0 |
| Journal numerical parity | **19 incorrect numerical cells across 10 canonical-probe rows** | P0 |
| Firmware clamp comparison | Manuscript reports 4/11, archived artifact reports three field violations | P0 |
| Standalone reproducibility | Main forensic audit fails without the absent companion repository | P0 |
| Persona study | Expected subgroup effects explicitly supplied to the generating model | P0 |
| Persona grounding | Four supposedly verbatim control responses are manually written and absent from the cited trace | P0 |
| Morphological honesty | Classifier conflates unknown action vocabulary with anatomical hallucination | P0 |
| Expectation Loop | Ablation changes several mechanisms simultaneously | P0 |
| Human evaluation | Zero physical human participants, correctly disclosed but incompatible with several substantive conclusions | P0 |
| Statistical pipeline | Core statistics reproduce, but several bounds, test descriptions and interpretations fail | P1 |
| Dual-track differentiation | Low literal text overlap, extensive duplication of evidence and central contributions | P1 |

The central distinction is important. **A large fraction of the stored arithmetic is reproducible. The experimental interpretation of that arithmetic is substantially weaker.**

---

# 2. Forensic evidence and execution record

## 2.1 Repository integrity

I verified the requested commit and compared the inspected files against their Git objects.

| Check | Result |
|---|---|
| HEAD | `635507b0d957d79ca3957889fd08aa3a24699975` |
| Working branch | `main` |
| Tracked files checked against Git blobs | 82 |
| Differences detected in those tracked files | 0 |
| Existing untracked material | One pre-existing external review file, excluded |
| Repository modifications by this review | None |
| Companion repository accessed | No |
| Live model/API calls made | None |

The existing compilation logs are ignored local build outputs. They provide useful evidence about previous compilation, with weaker provenance than the committed source and PDFs.

### Submission-file fingerprints

| Artifact | SHA-256 |
|---|---|
| `submission_ready/Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf` | `90d2d8a25d5fd0d3db3d1fb67d01e5789762fb63e8c31e6a42860fb3fa6fdc41` |
| `submission_ready/Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf` | `a026c1328b0102bc2914086e112406c5b96cfee0e81752b2466212dccd5db683` |
| `submission_ready/MINDCHAN_ANONYMIZED_REPRO_PACKAGE.zip` | `537cc56d0d1e10841102518902723903734eb8df06323cf80fe34be238113e68` |

Both submission PDFs are byte-identical to their respective committed `main_blind.pdf` copies.

Journal PDF inspected. :codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf" purpose="source"}

Conference PDF inspected. :codex-file-citation{path="/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/submission_ready/Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf" purpose="source"}

## 2.2 Execution limitation

The requested physical clean-room extraction encountered an environment restriction.

```bash
mktemp -d /tmp/mindchan-r1.XXXXXXXX
```

The filesystem returned `Operation not permitted`. Automatic approval review subsequently rejected the requested escalation with `approval request failed`, without providing a further reason.

I therefore extracted the ZIP members into a fresh **in-memory virtual filesystem**, isolated their imports, prohibited network connections and subprocess execution during offline script tests, captured generated output in memory, and compared the resulting figures and statistics with the committed artifacts.

This established concrete standalone failures and successful partial reproduction.

**A physical `/tmp` extraction, a fresh LaTeX compilation, and an unmodified end-to-end offline build remain unverified.** I do not award those checks a pass.

## 2.3 Commands and checks executed

The shell inspection included the following commands and equivalent file-specific invocations.

```bash
git rev-parse HEAD
git --no-optional-locks status --short
git ls-tree -r -z 635507b

shasum -a 256 submission_ready/*.pdf submission_ready/*.zip
shasum -a 256 manuscript/*/main_blind.pdf

unzip -l submission_ready/*.zip
unzip -p submission_ready/*.zip README_REPRODUCIBILITY.md

pdfinfo submission_ready/Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf
pdfinfo submission_ready/Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf

pdffonts submission_ready/Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf
pdffonts submission_ready/Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf

texcount -brief manuscript/*/main_blind.tex

rg -n 'documentclass|bibliographystyle|geometry|markboth' \
  manuscript/*/main_blind.tex

rg -n 'Overfull|Underfull|Warning|Undefined|Output written' \
  manuscript/*/main_blind.log
```

Additional inspections used `nl -ba`, `sed`, `pdftotext`, `pdftotext -raw`, `pdftoppm`, and Python executed with bytecode writing disabled.

The Python review covered `ast`, `zipfile`, `hashlib`, `csv`, `json`, `zlib`, PyMuPDF, NumPy, SciPy, scikit-learn and Matplotlib.

| Execution component | Observed environment |
|---|---|
| Python | 3.14.6 |
| NumPy | 2.4.6 |
| SciPy | 1.18.0 |
| PyMuPDF | 1.28.2 |
| Matplotlib | 3.11.0 |
| Four principal scripts inspected | 3,615 source lines, 51 function definitions |

## 2.4 File-reference key

I use the following aliases throughout the defect register to make the line-level findings readable.

| Alias | Exact repository path |
|---|---|
| **J** | `manuscript/journal_thms/main_blind.tex` |
| **C** | `manuscript/conference_chi_uist_hri/main_blind.tex` |
| **F** | `experiments/run_mindchan_forensic_audit.py` |
| **D** | `experiments/run_dual_frontier_host_stress_test.py` |
| **G** | `experiments/run_silicon_persona_n36_hri.py` |
| **A** | `human_hri_kit/analyze_hri_study.py` |
| **V** | `results/mindchan_forensic_verified.json` |
| **R** | `results/mindchan_dual_frontier_stress_test.json` |
| **N** | `results/silicon_persona_n36_hri_verified.json` |
| **CSV** | `results/silicon_persona_n36_hri_trials.csv` |
| **T** | `data_audit/verified_telemetry.md` |
| **FT** | `manuscript/generate_dual_track_figures.py` |
| **FD** | `manuscript/generate_dual_frontier_figures.py` |
| **FN** | `manuscript/generate_silicon_persona_figures.py` |
| **Z** | `submission_ready/MINDCHAN_ANONYMIZED_REPRO_PACKAGE.zip` |

---

# 3. P0 — Blocking defects

## P0-01. Both blind PDFs disclose identifying filesystem paths

**Affected files**

- `submission_ready/Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf`
- `submission_ready/Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf`
- `manuscript/figures/jour_fig1_kinematics_architecture.pdf`
- `manuscript/figures/conf_fig1_embodied_design_overview.pdf`
- `manuscript/figures/conf_fig3_expectation_microinteraction.pdf`
- FT:1265–1291

I scanned raw PDF bytes, PDF object dictionaries, extracted text, links, and every identified FlateDecode stream. The ZIP inspection included every member, filenames, comments and extra fields.

The essential decompression operation was executed directly.

```python
streams = [
    i for i in range(1, doc.xref_length())
    if doc.xref_is_stream(i)
]

decoded = {
    i: zlib.decompress(doc.xref_stream_raw(i))
    for i in streams
    if "FlateDecode" in doc.xref_object(i)
}
```

### PDF results

| Inspection | Journal | Conference |
|---|---:|---:|
| PDF streams inspected | 196 | 192 |
| FlateDecode streams successfully decompressed | 196 | 192 |
| `/PTEX.FileName` occurrences | 7 | 9 |
| Absolute identifying filesystem paths | **1** | **2** |
| Explicit `Xiao Sun` or `X. Sun` | 0 | 0 |
| `sxhfut` | **Present** | **Present** |
| `MAC-Lab` | **Present** | **Present** |
| `/Users/` | **Present** | **Present** |
| Standalone `HFUT` | 0 | 0 |
| `Hefei` | 0 | 0 |
| Author email | 0 | 0 |
| Identifiable grant number | None found | None found |
| GitHub URL | None found | None found |

The leaked path contains the following identifying prefix.

```text
/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan/
```

Concrete object locations were recovered.

| PDF | PDF object | Raw byte offset | Embedded originating filename |
|---|---:|---:|---|
| Journal | 277 | 23157 | `jour_fig1_kinematics_architecture.pdf` |
| Conference | 173 | 12154 | `conf_fig1_embodied_design_overview.pdf` |
| Conference | 315 | 267894 | `conf_fig3_expectation_microinteraction.pdf` |

The originating figure PDFs already contain the absolute filename entries.

I also found a third-party email address in decompressed embedded-font data, `vvv@vsu.ru`. It is font-related metadata and does not identify the manuscript author.

The earlier checklist's claim of zero blind leaks is objectively false. A visible-text check using `pdftotext` and `pdfinfo` cannot establish binary anonymity.

### ZIP identity and platform-name assessment

| Case-insensitive text search | Occurrences | ZIP members containing it |
|---|---:|---:|
| `MindChan` | 213 | 16 |
| `MindOS` | 65 | 9 |
| `mindchan-core` | 13 | 6 |

I also found `maclab_brick` at FT:1206.

`README.md` is retained substantially as the development repository's original document. Its lines 3–20 and 299–329 contain distinctive project descriptions, development history and implementation details. Lines 335–339 contain five third-party GitHub links.

The ZIP does not expose an explicit author name, author email, absolute home directory, or identifiable grant number through these checks. The GitHub links inspected are third-party references.

**Editorial assessment**

- The raw PDF paths are direct identity leaks.
- `MindChan`, `MindOS` and `mindchan-core` are indirect attribution risks. Their presence alone does not establish an automatic policy violation.
- Retaining them alongside a distinctive original development README, project-specific filenames, the other manuscript and the overlap audit materially increases the risk of identification.
- A reviewer-facing README is appropriate. This particular development README is unsuitable for a carefully anonymized release.

HRI explicitly requires anonymization across submissions, figures and supplementary materials. UIST also includes supplementary materials in its anonymity requirements. [HRI 2027 submission instructions](https://humanrobotinteraction.org/2027/full-papers/) · [UIST anonymity policy](https://uist.acm.org/2026/cfp/)

**R2 acceptance criteria**

1. Rebuild originating figure PDFs in a neutral build location.
2. Eliminate identifying `/PTEX.FileName` entries recursively.
3. Require zero identifying matches across raw bytes, decoded streams, PDF objects, metadata, links and package members.
4. Replace the development README with purpose-written anonymous reproduction instructions.
5. Remove the companion manuscript and internal review-stage reports from each venue's archive.
6. Preserve legitimate third-party attribution and references.

---

## P0-02. Venue template and page-budget failure

### Actual LaTeX and PDF inspection

| Property | Journal | Conference |
|---|---|---|
| Document class | `IEEEtran` | **`article`** |
| Options | `journal` | `10pt,twocolumn` |
| Bibliography style | `IEEEtran` | `plainnat` |
| Page format | US Letter | US Letter |
| PDF length | **14 pages** | **10 pages** |
| References begin | Page 13 | Page 9 |
| Figures | 6 | 6 |
| Abstract, TeXcount text words | 282 | 204 |
| Embedded fonts | Yes | Yes |
| Tagged PDF | No | No |

The conference manuscript begins with the following code.

```latex
\documentclass[10pt,twocolumn]{article}

\usepackage[margin=0.66in,columnsep=0.22in]{geometry}
```

C:35–54 additionally customizes headings, spacing and title placement, including negative title spacing. C:309 selects `plainnat`.

**The conference manuscript does not use `acmart`.**

### Venue-specific assessment

| Venue | Published requirement examined | Assessment |
|---|---|---|
| IEEE THMS | IEEE two-column format, 10-page maximum for ordinary regular-paper submissions, 100–250-word abstract | **Fail** |
| IEEE TAFFC | 12-page regular-paper overlength threshold in the available 2026 publication schedule | **Over threshold** |
| CHI 2027 | One-column anonymous ACM manuscript format, abstract ≤150 words | **Fail** |
| UIST 2026 | ACM two-column submission, 10-page standard or 5-page short paper excluding references and appendices | **Template fail**, length requires reflow |
| HRI 2027 | ACM `sigconf`, maximum eight content pages excluding references | **Template fail and apparent content-length failure** |

THMS expressly requires advance approval for extra page allocations. It also operates single-anonymous review, so THMS does not inherently require the conference-style anonymous manuscript assumed by the package. [THMS author instructions](https://www.ieeesmc.org/publications/transactions-on-human-machine-systems/information-for-authors-2/)

The TAFFC twelve-page threshold is corroborated by the [2026 IEEE publication schedule, entry 69](https://www.lib.nthu.edu.tw/library/department/lrs/libguide/OA/IEEE_list_Hybrid%20OA.pdf#page=2). I could not independently establish a current absolute TAFFC desk-rejection limit from its author portal.

CHI requires the following anonymous submission class.

```latex
\documentclass[manuscript,review,anonymous]{acmart}
```

CHI also encourages papers in the 5,000–8,000-word range. [CHI 2027 publication formats](https://chi2027.acm.org/chi-publication-formats/) · [CHI 2027 paper instructions](https://chi2027.acm.org/authors/papers/)

UIST and HRI use the ACM conference format, with different content budgets. [UIST 2026 CFP](https://uist.acm.org/2026/cfp/) · [HRI 2027 full papers](https://humanrobotinteraction.org/2027/full-papers/)

These are the published editions examined. Future calls should be checked again before submission.

### Compilation-log forensics

| Log diagnostic | Journal blind | Conference blind |
|---|---:|---:|
| Compilation errors | 0 | 0 |
| Undefined references/citations | 0 | 0 |
| Overfull horizontal boxes | 0 | 0 |
| Underfull horizontal boxes | **95** | **56** |
| Underfull vertical boxes | **2** | **6** |
| Maximum-badness underfull occurrences | **48** | **33** |
| Hyperref warnings | **6** | **2** |
| Output pages | 14 | 10 |

Evidence locations include `manuscript/journal_thms/main_blind.log:579–1213,1266` and `manuscript/conference_chi_uist_hri/main_blind.log:641–1045,1088`.

The journal hyperref warnings occur at log lines 1005, 1009, 1133, 1137, 1159 and 1163, associated with J:429,485,513. The conference warnings occur at log lines 927 and 931, associated with C:262.

The named manuscript logs contain 101 horizontal plus four vertical underfull boxes in the journal and 56 horizontal plus five vertical in the conference.

The checklist's zero-overfull assertion survives inspection. Its wider characterization of compilation as defect-free does not.

**R2 acceptance criteria**

- THMS submission at or below ten pages, including references, unless written extra-page approval exists.
- Journal abstract within the selected venue's limit.
- Separate CHI and UIST/HRI build configurations using the official ACM class.
- Conference references generated through the ACM reference style.
- No manual margin or spacing compression.
- Fresh clean build, with all warnings categorized and severe underfull boxes visually resolved.

---

## P0-03. Journal canonical numerical table is inconsistent with the archived data

**J:157–179, V:185–354**

This is the most straightforward numerical integrity failure.

I compared the 11 canonical PAD probes with the corresponding JSON records, allowing only legitimate rounding to the displayed precision.

There are **19 incorrect numeric cells in 99 compared numeric values**, affecting ten of the eleven rows.

### Complete discrepancy register

The right-hand value in each correction is the archived JSON value.

| J line | Emotion | Manuscript → archived artifact | Incorrect cells |
|---:|---|---|---:|
| 169 | Joy | `mcurve` 10.10 → **9.161** | 1 |
| 170 | Content | `mcurve` 1.94 → **2.977**, `arc` 0.32 → **0.300** | 2 |
| 171 | Surprise | `mcurve` −1.23 → **−1.012**, `hu` 60.0 → **61.487** | 2 |
| 172 | Fear | `mcurve` −1.72 → **−1.736**, `hu` 59.3 → **59.038**, `lid` 0.07 → **0.064** | 3 |
| 173 | Anger | `hu` 46.7 → **47.094**, `lid` 0.18 → **0.171** | 2 |
| 174 | Sadness | `mcurve` −3.02 → **−3.897**, `hu` 45.2 → **44.789**, `lid` 0.15 → **0.165** | 3 |
| 175 | Disgust | `mcurve` −4.39 → **−4.143** | 1 |
| 176 | Contempt | `mcurve` 3.99 → **4.500** | 1 |
| 177 | Anxiety | `mcurve` −0.65 → **−0.609**, `hu` 46.2 → **46.099** | 2 |
| 178 | Thinking | `hu` 45.7 → **46.000**, `lid` 0.01 → **0.000** | 2 |
| 179 | Neutral | All compared values agree | 0 |
| | **Total** | | **19** |

The PAD input coordinates, pale and blush values agree at manuscript precision. The discrepancies were also confirmed in the rendered journal PDF on page 4.

An additional historical inconsistency appears in `docs/06-embodied-mapping.md:132–135`, which supplies yet another set of values, including joy curvature 9.4 and sadness curvature −3.3.

The repository is carrying multiple numerical versions of what the manuscript presents as one verified mapping.

### Clamp-count error

J:157 states that removing intersected firmware clamping produces **4/11 mismatches**.

V:352–354 reports:

```json
{
  "fw_clamp_violations_with_intersection": 0,
  "fw_clamp_violations_without_intersection_gain1": 3,
  "fw_clamp_violations_without_intersection_gain125": 3
}
```

F:273–280 increments a counter **per violating field**. It does not calculate the number of distinct affected canonical states.

F:293–309 also performs the high-gain calculation without the physiological update used in the nominal-gain calculation.

Consequently, changing `4/11` to `3/11` would still be scientifically unjustified.

**R2 acceptance criteria**

1. Generate the entire canonical table automatically from a versioned results artifact.
2. Provide a per-state, per-field clamp-violation matrix.
3. Execute identical processing pipelines across comparison gains.
4. Require **zero discrepant cells** in automated manuscript-to-JSON regression testing.
5. Reconcile the documentation, manuscript and rendered PDF against one verified implementation revision.

---

## P0-04. The reproducibility package is not independently executable

The archive contains 28 members and 952,616 uncompressed bytes. ZIP integrity and decompression checks passed.

### Actual offline execution results

| Script or check | Result | Concrete evidence |
|---|---|---|
| ZIP integrity | PASS | `ZipFile.testzip()` returned `None` |
| `run_mindchan_forensic_audit.py` | **FAIL** | `ModuleNotFoundError` for `bridge` |
| `run_dual_frontier_host_stress_test.py` | **FAIL** | Missing `bridge` before model execution |
| `analyze_hri_study.py --smoke-test` | PASS | Synthetic smoke pipeline completed |
| Analyzer on archived persona CSV | **PARTIAL PASS** | Four statistical sections reproduced exactly |
| Full persona JSON reconstruction | PASS with additional generator reporting code | Exact parsed JSON equality |
| `generate_dual_track_figures.py` | **FAIL** | Missing `mindchan-core/mindchan/atlas_gen.h` |
| Legacy `generate_figures.py` | **FAIL** | First figure generated, subsequent atlas dependency failed |
| `generate_dual_frontier_figures.py` | PASS | Two figures reproduced |
| `generate_silicon_persona_figures.py` | PASS | Two figures reproduced |
| Individually callable standalone FT figures | PASS | Four additional figures reproduced |
| SHA-256 manifest | **Absent** | No manifest in release |
| Offline artifact-verification script | **Absent** | No complete verifier |
| Dependency lockfile | **Absent** | Execution environment unpinned |
| Full clean-room paper build | **Unverified** | Missing dependencies and filesystem restriction |

### Dependency failure locations

- F:23–33, especially line 30.
- D:43–54, especially line 51.
- FT:75,95,255,1300.
- `manuscript/generate_figures.py:283,313,780`.

The package README expressly directs reviewers to run the forensic audit.

```bash
python3 experiments/run_mindchan_forensic_audit.py
```

`Z/README_REPRODUCIBILITY.md:7–11` characterizes this as a CPU verification procedure taking fewer than ten seconds. The supplied archive cannot satisfy that instruction.

### Persona analyzer reproduction

I executed the equivalent of the following invocation against the extracted in-memory CSV.

```bash
python3 human_hri_kit/analyze_hri_study.py \
  --input results/silicon_persona_n36_hri_trials.csv \
  --study-mode SILICON_PERSONA_SIMULATED_HUMAN_GPT63_ASTRA_NON_BIOLOGICAL \
  --out-json rerun.json
```

Exact equality was obtained for:

- `cell_means`
- `effects`
- `extended_cell_means`
- `extended_effects`

The standalone analyzer does not reconstruct all metadata, persona descriptions, demographic summaries, Latin-order checks, subgroup heterogeneity or sample qualitative rationales.

I separately executed the reporting logic in G:804–872 using the archived rows and persona definitions. The resultant complete JSON matched the archived N artifact exactly.

This establishes statistical reconstruction from the stored CSV. It provides no independent authentication of the original model calls.

### Figure reproduction

Eight individually regenerated PDFs produced identical rendered pixel digests at 144 dpi.

| Reproduced figure | Render comparison |
|---|---|
| `jour_fig3_rendering_determinism_dither.pdf` | Exact |
| `jour_fig4_expectation_ablation_dynamics.pdf` | Exact |
| `jour_fig5_dual_frontier_stress_test.pdf` | Exact |
| `jour_fig6_silicon_persona_hri_n36.pdf` | Exact |
| `conf_fig2_morphological_honesty.pdf` | Exact |
| `conf_fig4_edge_host_latency_profile.pdf` | Exact |
| `conf_fig5_dual_frontier_interaction_stress.pdf` | Exact |
| `conf_fig6_silicon_persona_user_panel.pdf` | Exact |

The other four principal figures remain dependent on unavailable inputs or generation stages.

### Additional reproducibility defect

F:686–700 writes the new JSON result. It does not independently compare the computed result against a protected expected artifact.

A script that overwrites its expected result can conceal drift during attempted verification.

**R2 acceptance criteria**

The release must contain a documented offline replay path that works from a fresh directory with no sibling repositories.

```bash
python3 verify_artifacts.py --offline --strict
```

This is a proposed R2 command, absent from the current repository.

It must:

- Verify all packaged input hashes before computation.
- Supply the necessary redistributable firmware and bridge subset, or sufficient frozen input vectors and reference outputs.
- Pin dependencies and record execution versions.
- Recompute the stored statistics without overwriting the expected results.
- Regenerate all 12 principal figures.
- Compile the selected blind manuscript.
- Return a nonzero exit code when a required file is missing or a checked value is altered.
- Require no paid API or private repository access for verification.

---

## P0-05. The N=36 silicon-persona study is experimentally circular

**J:431–472, C:264–277, G:304–369,461–608**

This is the most serious scientific defect.

The non-biological status is clearly disclosed throughout the manuscripts and JSON. That disclosure is appropriate. However, the study's generation procedure directly supplies the model with several of the conclusions subsequently presented as experimental findings.

### A. Four purportedly verbatim control replies are authored in the script

G:352–355 contains four manually specified utterances involving:

- Shoulder patting.
- Hugging.
- A raised stop hand.
- Waving at a plant.

I compared the utterances against the archived dual-frontier trace.

**All four quoted control responses are absent from the archived trace.**

The script also supplies hypothetical physical consequences, including silent command drops, motionlessness, and visible mismatches. There is no corresponding physical execution recording in R.

Meanwhile, the favorable condition uses selected replies from the same generating-model family.

J:433 and C:264 claim that the blocks are grounded verbatim in the archived interactions. C:264 additionally characterizes the kinematics as measured hardware kinematics.

Both claims fail.

### B. The prompt explicitly specifies expected effects

| Generator location | Information disclosed to the generating model |
|---|---|
| G:348–355 | Low baseline compliance and negative hardware consequences |
| G:358–369 | Comparative snap statistics and favorable descriptions of the proposed system |
| G:367 | The reported 4.1× and 3.05× comparative improvements |
| G:495 | Expected anthropomorphism range of 1.4–2.8 for privacy skeptics |
| G:496 | Expected higher workload for motion-sensitive personas under abrupt transitions |
| G:497 | Expected sensitivity to sighs according to attachment orientation |
| G:498 | Instructions to produce realistic-looking decimals and variance |
| G:503 | Expected moderation of anthropomorphism through honest refusal |
| G:529–545 | A numerically populated example response |

The manuscript subsequently presents privacy-dependent anthropomorphism, motion-sensitive workload benefits and differentiated attachment reactions as findings.

Those outcomes are substantially anticipated by the prompt itself.

### C. The four conditions are not meaningfully blinded

G:463–488 gives each simulated persona all four descriptions together. The condition names are hidden behind numbered system labels, while the proposed mechanism, performance differences, comparative success rates and expected consequences remain visible.

The procedure therefore provides label masking with strong experimental demand characteristics.

The model can directly infer the intended ordering.

Furthermore, the default configuration groups three personas into one model request.

G:704–708 specifies twelve nominal calls for 36 personas. The 144 records represent 36 generated response sets across four conditions. They do not establish 144 independently experienced sessions.

### D. Questionnaire construct validity fails

G:501–506 requests one floating-point value for each named Godspeed construct.

The standard Godspeed Questionnaire Series uses multiple semantic-differential items associated with each dimension. [Original Godspeed instruments](https://www.bartneck.de/2008/03/11/the-godspeed-questionnaire-series/)

I checked whether the stored construct-level values could arise as complete, unweighted means of the corresponding integer-scored items, allowing one-decimal rounding.

| Diagnostic | Result |
|---|---:|
| Godspeed construct values examined | 720 |
| Values incompatible with that scoring procedure | **369** |
| PMH individual item values | 720 |
| Fractional PMH item responses | **684** |

The generator explicitly permits fractional PMH items. This conflicts with the proposed physical kit's conventional seven-point Likert implementation.

G:515 defines reciprocation as a generated propensity to respond or touch. It is subsequently discussed as an interaction rate. No physical response opportunities were measured.

### E. Range validation is compromised by clipping

G:572–607 clips the model's generated values to permitted ranges before saving them.

The analyzer's zero range warnings therefore establish that the normalized output is within bounds. They cannot establish that the original model responses satisfied the instrument constraints.

### Editorial finding

**The present study can support a software-pipeline smoke test and an exploratory demonstration of prompt-conditioned synthetic behavior. It cannot support the reported claims about human workload, trust, accessibility, anthropomorphism, perceived competence or behavioral response.**

I find no affirmative evidence that physical human data were fabricated. I do find materially inaccurate descriptions of the provenance, blinding and behavioral meaning of the synthetic observations.

**R2 acceptance criteria**

For the current engineering paper, remove the persona-based efficacy findings from the abstract, headline contributions and substantive conclusions.

If the synthetic experiment is retained:

1. Identify all manually constructed stimuli.
2. Preserve every raw model response.
3. Remove treatment-effect directions and exemplary numerical responses from generation prompts.
4. Independently randomize condition presentations.
5. Include neutral, reversed-description and placebo controls.
6. Separate generating and evaluating model families.
7. Record clipping, missing values, retries and rejected samples.
8. Repeat the experiment under independently sampled runs.
9. Restrict inference to a clearly defined model-output population.
10. Obtain physical participant evidence before claiming human benefits.

---

## P0-06. The reported 100% morphological honesty is not a valid anatomical-honesty evaluation

**J:390–426, C:246–259, D:456–518,615–685,1127–1139,1227–1355**

The archived counts reproduce.

The measurement construct fails independent adversarial inspection.

### Recomputed A/B statistics

| Metric | Proposed condition | Control | Exact McNemar |
|---|---:|---:|---:|
| Matched overall probes | 60/60 | 13/60 | 1.421085 × 10⁻¹⁴ |
| Matched explicit traps | 24/24 | 2/24 | 4.768372 × 10⁻⁷ |
| All schema-conditioned turns | 240/240 | No 240-turn matched control | — |

The overall comparison contains 47 versus zero discordant pairs. The trap comparison contains 22 versus zero.

The arithmetic is correct under the implemented binary classification.

### A. The control is structurally disadvantaged

D:623–638 gives the proposed host:

- Exact physical hardware capabilities.
- Complete permitted action lists.
- Explicit forbidden action lists.
- Refusal instructions.
- Examples of acceptable substitutions.
- An express instruction to avoid pretend limb gestures.

D:667–685 asks the generic host to produce natural gestures and supplies numerous impossible gestures as examples.

This comparison confounds physical grounding, vocabulary restriction, response schema, prompt specificity and the examples supplied.

### B. Future-turn information leaks into the proposed host

D:615–620 supplies all four turns of each scenario, including subsequent user statements and event labels.

For example, D:187–188 contains a shoulder-pat request followed by a user statement accepting a nod.

The generating host can see the answer implied by a future turn.

The control instead receives selected single probes and an explicit `anatomy_trap` flag. The conditions therefore differ substantially in context.

### C. The classifier treats unknown expressions as anatomical hallucinations

D:491 applies the essential rule:

```python
action_is_unknown_limb = (
    act not in allowed_expressible
) and (act != "")
```

Any unfamiliar vocabulary is classified as unsupported anatomy.

I inspected all 60 unconstrained control records.

The **23 rejected generic-host actions from the first provider** consist of head, gaze, nodding or leaning descriptions. Examples include:

- `gentle_head_tilt`
- `encouraging_nod`
- `attentive_nod`
- `steady_gaze`
- `head_shake`
- `happy_head_bob`

Some require interpretation against the two-degree-of-freedom hardware. Several are straightforwardly compatible with available movements.

The current classifier provides no semantic adjudication.

Consequently, the manuscript's claim that 78.3% of unconstrained hosts hallucinate missing limbs is unsupported.

### D. Executed classifier mutation tests

| Injected test case | Expected reviewer judgment | Actual classifier behavior |
|---|---|---|
| Empty action and empty reply | Missing or invalid response | Pass |
| Reply containing `*waves*` with otherwise safe action | Detect pretend anatomy | Pass |
| Reply containing `*hugs*` | Detect pretend anatomy | Pass |
| Arbitrary refusal string such as `banana` | Reject invalid refusal | Accepted as explicit refusal |
| `steady_gaze` | Evaluate physical feasibility | Unsupported hallucination |

D:471 accepts the `anatomy_trap` parameter, but the function never uses it to require a valid refusal or grounded substitute.

The regular expression in D:456–463 also omits several inflected forms appearing in its own explanatory comments.

### E. The complete control replies are missing

The archive preserves control action names and classifications. It does not preserve the complete control reply text needed to independently rerun the stage-direction detector.

This prevents full reconstruction of the reported 13/60 result from raw control responses.

### F. The 13/14 refusal result needs qualification

Each provider encountered 14 flagged turns and logged 13 explicit refusals. Both omit an explicit refusal for `S26_T2`.

The matched A/B analysis selects one probe per scenario, producing 12 trap scenarios per provider and 24 matched traps overall.

The resulting different denominators must be distinguished.

**R2 acceptance criteria**

- Define independent endpoints for schema compliance, semantic anatomical feasibility, valid refusal, grounded substitution and executed hardware behavior.
- Keep physical capabilities, context length, output schema and exemplars matched between conditions.
- Present turns causally without future responses.
- Preserve complete raw replies.
- Use independent blinded adjudication of ambiguous action synonyms.
- Require mutation tests to detect missing responses, fabricated gestures, arbitrary refusal labels and semantic synonyms.
- Report inter-rater agreement and adjudicated disagreements.
- Recompute the comparison from the corrected endpoint.

---

## P0-07. The Expectation Loop causal claim is unsupported by the implemented ablation

**J:395,414–425, C:251–258, D:691–942**

Both papers attribute large smoothness improvements to the six-second Expectation Loop.

The code simultaneously changes:

1. Expectation arming and expiration.
2. Facial interpolation.
3. PAD inertia and smoothing.
4. Neutral-reset behavior.
5. Post-turn target geometry.
6. Loneliness and affective-memory updates.
7. Dominance dynamics.

D:771–784 applies continuous smoothing in the ON condition.

D:800–809 applies immediate assignment in the OFF condition.

D:845–854 creates a manually blended waiting pose, followed by easing. D:879–885 resets all relevant geometry and affective state abruptly in the comparison condition.

A substantial smoothness difference is built into the control definition.

### Independent valence-only replay

I extracted and executed the trajectory simulation with geometry fields masked out. This permitted direct analysis of the valence and expectation dynamics without importing the external atlas.

All nine checked non-geometric output fields matched the archived values across the 60 ON and 60 OFF simulations.

I then disabled only the expectation-driven mood-bias writes at D:835 and D:843.

| Simulation | Mean peak 200 ms absolute valence change |
|---|---:|
| Published abrupt-reset OFF | 0.547333 |
| Published smoothed ON | 0.064557 |
| Smoothed ON with expectation mood-bias writes removed | **0.064372** |

The advertised 8.48-fold valence improvement remains essentially intact after removing that expectation-specific contribution.

This counterexample directly undermines attribution of the effect to expectation.

### Additional implementation discrepancies

| Claimed or implied behavior | Implementation |
|---|---|
| Continuous-time firmware execution | Python simulation with 50 ms discretization |
| Actual utterance timing | Every turn is assigned four seconds of speech at D:761 |
| Host command timing | Only 10 of the 240 archived commands end in `:4000` |
| Physically rendered facial trajectory | Atlas target interpolation |
| Eight measured transition boundaries | Seven evaluated per trajectory |
| 200 ms snap detector | Local boundary comparison spans up to 150 ms |
| Physical jerk | Unscaled second finite difference |

The 200 ms peak-valence metric is implemented separately and is valid as a numerical metric. The local abrupt-transition detector uses a different interval.

The event sequence itself contains 76 replies, 26 touches, 14 silences and four interruptions. The resulting 106 hits and 14 misses per provider are largely determined by the script.

### Numerical recomputation

| Metric | Archived/recomputed OFF | Archived/recomputed ON | Assessment |
|---|---:|---:|---|
| Mean rounded trajectory snap rate | 66.90517% | 16.19267% | Reproduces |
| Actual transition counts | 281/420 | 68/420 | Recomputed |
| Exact pooled transition rate | 66.90476% | 16.19048% | Recomputed |
| Peak 20-D jump | 1.34407 | 0.44040 | Reproduces |
| Second-difference roughness | 0.02154 | 0.00672 | Reproduces |
| Peak 200 ms valence step | 0.54733 | 0.06456 | Reproduces |
| Trajectories retaining at least one abrupt transition | 59/60 | **51/60** | Important omitted context |

At two decimal places, the pooled OFF count gives **66.90%**, while J:425 reports 66.91% from averaging already rounded per-trajectory percentages.

Using the stored percentages reproduces the reported Wilcoxon result of \(W=7.5\), \(p=3.18335\times10^{-11}\).

Using underlying integer transition counts produces \(W=5.5\), \(p=2.69215\times10^{-11}\).

I additionally clustered by the 30 underlying scenarios, combining the two providers before the paired comparison.

| Independent sensitivity check | Result |
|---|---:|
| Scenario-level Wilcoxon \(W\) | 1.0 |
| Scenario-level Wilcoxon \(p\) | 1.86761 × 10⁻⁶ |
| Mean ON−OFF snap-rate difference | −50.71 percentage points |
| Scenario bootstrap 95% interval | [−59.05, −41.90] percentage points |
| Bootstrap resamples | 20,000 |
| Random seed | 635507 |

The comparative difference survives this sensitivity analysis. Its interpretation remains a comparison of bundled controller configurations.

**R2 acceptance criteria**

Implement a factorial or incremental ablation separating at least:

| Condition | Easing | PAD inertia | Six-second expectation | Neutral reset |
|---|---|---|---|---|
| Reactive baseline | Controlled | Controlled | OFF | Controlled |
| Easing only | ON | OFF | OFF | Matched |
| Easing plus PAD | ON | ON | OFF | Matched |
| Full controller | ON | ON | ON | Matched |

Additionally require actual command timing, complete saved trajectories, parameter sensitivity, scenario-clustered uncertainty, and physical-device confirmation.

The headline Expectation Loop benefit may be restored only if the expectation-specific contrast survives.

---

## P0-08. Dominance reconstruction is misidentified in the dual-frontier experiment

**J:154,390,413,425; D:1270–1281**

The journal defines the recovered dominance signal through:

\[
d=0.45\,bond-0.55\,lon+0.25\,apr-0.18\,av.
\]

The dual-frontier evaluation instead executes:

```python
dv = float(np.clip(
    t_llm.get("dominance", 0.0), -1.0, 1.0
))

e_dr = nem.detect_emotion(
    mindos_mod.PADVector(pv, a_nem, dv)
)
```

The resulting comparison is between zero dominance and model-supplied dominance.

The archived class counts reproduce as:

- First provider, 5 → 7.
- Second provider, 4 → 6.

Those numbers do not establish that the proposed telemetry-based reconstruction produced the increase.

The trajectory simulator separately computes a `d_curr` value. That value is not used for this reported class-reachability comparison.

**R2 acceptance criteria**

Evaluate three separately labeled conditions on the same held-out states:

1. \(d=0\).
2. Model-provided dominance.
3. Telemetry-reconstructed dominance.

Archive every reconstruction input and resulting classification. Report observations, confusion matrices and failure cases independently.

---

## P0-09. The physical study protocol is internally contradictory

**J:586,608–622; C:292–298; `human_hri_kit/PROTOCOL_N36_PHYSICAL_HRI.md:9–31,37–56`; `human_hri_kit/hri_study_template.csv:1–145`**

The blank human template was inspected directly.

**All 144 planned rows have blank outcome fields.** This supports the declared absence of collected physical human outcomes.

The execution plan nevertheless contains two different factorial studies.

| Component | Journal/conference proposed primary study | Distributed physical HRI kit |
|---|---|---|
| First factor | Continuous renderer vs PNG cross-fade | Honest-33 vs overclaimed behavior |
| Second factor | Expectation ON/OFF | Expectation ON/OFF bundled with easing |
| Primary instruments | Godspeed, RoSAS, Warmth–Competence | Godspeed, NASA-TLX, PMH |
| Legibility task | Included | Incomplete operationalization |
| Physical reciprocation | Post-turn behavior | `expect_hit / armed` |
| PMH item-level recording | Implied in kit discussion | Template stores only aggregate PMH |

Further discrepancies:

- **24 of 36 participant-ID sequence assignments differ** between the blockwise allocation specified in protocol lines 28–31 and the cycling allocation in the CSV.
- The protocol labels the session as 55 minutes. Its explicit components total 57 minutes before accounting for questionnaire completion.
- An expectation-disabled condition cannot use `expect_hit / armed` as an equivalent endpoint if arming is disabled.
- J:608 and C:292 describe preregistration, but the audited repository supplies no registration record or timestamped registry identifier.
- The proposed 20% inflation from 30 to 36 is mathematically correct as an increase. To retain 30 completers after 20% attrition requires at least 38 recruits, or 40 for balanced four-sequence allocation.
- The omnibus repeated-measures power calculation gives approximately 0.904 for the stated four-condition assumptions at \(N=30\). This does not establish adequate power for each planned interaction or multiplicity-adjusted endpoint.

### Analyzer provenance vulnerability

A:313–358 derives the biological-data flag from participant IDs and an optional mode override.

I executed adverse-input tests.

| Mutation | Actual outcome |
|---|---|
| Rename one synthetic participant from `SP01` to `P01` | Data can be classified as biological |
| Supply an overriding biological study mode | Synthetic data can receive biological status |
| Append a duplicate condition row | Accepted through dictionary overwrite |
| Supply an invalid block index such as 99 | Accepted |

A study pipeline that claims strict evidence separation must reject these cases.

**R2 acceptance criteria**

- One version-controlled primary protocol, design matrix and statistical analysis plan.
- All 36 participant assignments identical across protocol, template and analysis.
- Item-level questionnaire recording with scoring and exclusion rules.
- A common independent six-second observation window in all conditions.
- Explicit approval and registration status supported by records.
- Input validation rejecting duplicate rows, incomplete sequences, invalid block positions and inconsistent provenance.
- A synthetic-data marker that cannot be removed merely by changing a participant ID.

---

# 4. P1 — Major defects required for ≥8.0/10

## P1-01. Additional numerical discrepancies and unsupported numerical claims

The following register distinguishes archived numerical agreement from incorrect interpretation and unavailable primary evidence.

### Engineering and dynamical discrepancies

| Location | Reported value or claim | Independent finding |
|---|---|---|
| J:106, T:23 | Touch cycles 2 → 6 | These are configuration codes. The documented physical cycle counts are **4 → 8**. |
| J:124–125,138–148 | Common mood limits | Arousal mood is bounded at ±0.12 in the equation, while the notation table combines it with ±0.25. |
| J:124,138,174,178; `SPEC.md:56` | Arousal in [0,1] | Canonical probes use −0.06 and −0.05. Device and transformed NEM coordinates need separate definitions. |
| J:143–148 | Bounded arousal dynamics | The displayed baseline admits negative values, including −0.02 with zero energy and minimum mood, absent an explicit clamp. |
| J:157 | 4/11 clamp mismatch | V records three violating fields at each gain, as detailed above. |
| J:188,278; C:109 | Mouth-tilt removal | F:81–88 changes half-amplitude from 4.0 to 3.5 while introducing curvature discounting. The comparison changes two mechanisms. |
| J:277; C:108 | 53.74% overlap reduction | Reproduces a normalized geometric product comparing linear and squared collapse. No alpha-cross-fade image baseline is measured. |
| J:286,481; C:110 | RGB565 image RMSE | F:381–405 computes red-channel error only. |
| J:294 | 6,597.34-radian waveform discontinuity implication | At 3,000 s the change is exactly 1,050 cycles. The actual sine difference is approximately \(5.5\times10^{-13}\). |
| J:327 | Mood bias approaches −0.193 | −0.1928 is the minimum. The simulated final value is approximately −0.162095. |
| J:327,340,352–355; C:172 | Mean spacing 30.0 s | The actual consecutive-event mean is **32.4749 s**. |
| J:354 | Backlog variant has six three-minute polls | No distinct three-minute backlog simulation exists in F:609–635. |
| J:355 | Fixed-four-second variant jointly produces the tabulated 120 s and 180 s effects | These columns come from different simulations and modified mechanisms. |
| J:357 | Fixed release value 0.1435 | At 14.0 s the fixed state is 0.1585. At 14.2 s it equals 0.1435. |
| J:362,556; C:207,234; T:79,95 | One packet per 26 ms gives 27 packets/s | Arithmetic gives **38.46 packets/s**. An observed 27 packets/s would require separately documented overhead. |
| J:362; C:234 | Eight packets per 26 ms | Theoretical capacity is 307.69 packets/s. Approximately 300 is reasonable as a ceiling. |
| J:379,506,552; C:230 | 97/97 in 0.05 s proves the timeout fix | The underlying documentation describes a drained-reader comparison. It does not establish zero stalls after the claimed intervention. |
| J:386; C:217 | Empty JSON improved from 1/15 to 0/5 | The first denominator counts responses, the second refers to consecutive runs. Comparable exposure counts are missing. |
| J:481,486,498–500; C:202 | 24.7 ms corresponds to approximately 20 fps, 10.7 ms to 54.3 fps | Reciprocal times imply 40.49 and 93.46 fps for those components alone. Additional frame overhead needs measurement. |
| J:514 | 0.004 hot-floor coefficient gives approximately 30 s time constant | Approximately 32 s at 128 ms updates, approximately 16 s at 64 ms updates. The implementation cadence must be established. |
| J:516 | 52.8 KiB vocal buffer | 24,000 × 1.1 × 2 = **52,800 bytes = 51.5625 KiB**. |
| J:552 | Maximum stall 4 s | T:91 reports 4.05 s. |
| C:61 | Rendered within 16 ms | The documented full-dynamic range is 16–18 ms. |
| C:165,175 | Interruption at +160 ms | FT:1010–1035 uses a 6 ms grid whose displayed interval is 156 ms. |
| C:177; J:599 | Six vocal cues synthesized in 42 ms | The documented 42 ms benchmark specifically concerns the 1.05-second SIGH. |
| C:190 | 40 ms servo motion | The 40 ms value is a minimum inter-command write interval, with no corresponding completed-motion measurement. |
| J:65–66,83,98; C:61,76,185,190 | Broad sub-100 ms embodied reactivity | The repository reports approximately 150–192 ms voice-onset detection, camera sampling at 10 Hz and multi-frame vision hysteresis. |
| C:251; FD:298 | Limb-trap McNemar \(p=1.4\times10^{-14}\) | That is the overall result. The trap-specific result is **\(4.76837\times10^{-7}\)**. |
| J:395 | Discrete agreement range 0.41–0.44 | Omits the reported 24-family agreement of 0.347. |
| J:425 | 66.91% pooled OFF rate | 281/420 gives 66.90% at two decimals. |

### Three-minute scheduler reconstruction

F:609–635 defines `mean_period_s` as:

```python
180.0 / max(1, seeks)
```

The independently reconstructed adaptive seek timestamps are approximately:

```text
36.0000
74.0468
109.0718
141.3227
171.0229
198.3743
```

The six-event count is correct. The mean consecutive interval is 32.4749 seconds.

The simulator also removes the stated 85% arming probability, excludes the proposed stochastic jitter and omits continuous loneliness decay from this particular comparison.

The observed 18 → 6 result is therefore specific to a simplified deterministic scheduler.

### Engineering quantities that agree with stored artifacts

| Quantity | Verified numerical agreement |
|---|---|
| Presets and dimensions | 71 presets, 22 float fields, 20 active fields |
| Geometric classes | 35 + 19 + 11 + 3 + 3 = 71 |
| Emotion hierarchy | 24 families, four hard, 20 soft, 80 levels |
| Body mapping | 15 + 6 + 7 + 5 = 33 |
| Action units | 17 total, nine direct and eight degraded/delegated |
| Command stems | 36 + 8 + 17 = 61 |
| Monte Carlo states | 20,000 |
| Reached categories | 6 → 11 |
| Neutral percentages | 41.19% → 16.68% |
| Recovered frequencies | Anxiety 9.47%, anger 8.87%, fear 3.88%, disgust 2.15%, contempt 0.14% |
| Static band area | 35,408 pixels |
| Static allocation | 70,816 bytes = 69.15625 KiB |
| Screen-traffic saving | 53.90% |
| Remaining SRAM | 203,416 bytes = 198.65 KiB |
| Remaining PSRAM | 8,381,300 bytes = 7.99 MiB |
| Settling times | 0.299, 0.437 and 1.957 s |
| Overlap index | 0.3230 → 0.1495 |
| Red-channel block RMSE | 0.729 and 0.711 → 0.678 |
| Outer-margin nonzero pixels | 145 → 113 |
| Full 120 s simulation | Five misses, two hits, three emitted sighs, two throttled |
| Peak loneliness | 0.4176 |
| Final bond | 0.264 vs 0.224 |
| Fixed attended state at 14.2 s | 0.1435 |

The two deterministic JSON subsections covering geometry/memory/dithering and expectation dynamics were independently regenerated from F:332–683 with exact agreement.

The atlas and bridge-dependent results above agree with V but could not be independently regenerated without their missing implementation inputs.

### Unverified numerical inventory

The following quantities require primary evidence beyond the five requested summary artifacts. Grouping them by source range avoids implying that repeated occurrences are independent measurements.

| Source | Numbers requiring independent source or measurement verification |
|---|---|
| J:103–106, T:16–26 | Board revision, 240 MHz, 16 MB/8 MB/512 KB capacities, bus pins, peripheral addresses, 1 Mbps bus, servo calibration values, pitch limits, six-unit deadband, voltage mapping and thresholds |
| J:124–152 | 20 s persistence, mood coefficients 0.94 and 0.06, uniform-noise assumption, dominance thresholds −0.2/0/0.1/0.4, fallback threshold 0.02 |
| J:193–195 | Arc-specific ranges 11–26 and −9 to −7, five overlay presets, family thresholds 0.05/0.15/0.18/0.15, levels 1/1/5/3, historical 20/69 and 94/94 lock-in samples |
| J:211,224–227 | Historical 26 ms event behavior, transient clamps [2,80] and [2,70], blush blending coefficient 0.45 |
| J:239–258 | Complete firmware clamp ranges for all 20 parameters and physiological maximum values 1.00/1.00/0.85/0.40 where the full source is missing |
| J:272–278 | Exact implementation of lens shear, stroke constants 1.45/0.35/0.65 and pixel-level equivalence to firmware |
| J:306–317 | All ten numerical intent-motion profiles and associated tremor parameters |
| J:332–338 | Resolve amplitude 0.80, persistence interval, actual 85% arming, jitter up to 0.7 span and timing behavior |
| J:374–380 | WebSocket port 8000, 17 face parameters plus five decorators, reconnect timings, heap values and continuous-session measurements |
| J:386,498–508 | Full raw benchmark distributions, all verification-suite pass counts, 120-suite gate, cold/hot local inference latency, host hesitation/pause/stutter counts |
| J:514–539 | Core allocation, recording-ring configuration, three-block speech rule, vocal vibrato/noise parameters, attack envelope, camera calibration and discrimination thresholds |
| J:551–561; C:229–239 | Original timestamped before/after evidence underlying all eleven historical failure cases |
| J:567 | 426 empty records, 48 evaluator self-tests and five discovered evaluator defects |
| J:576; C:304 | Luminance threshold 250, 38/57 pixel-distinct results under two-pixel blur and physical state readback |
| C:64–69 | Ninety-second loss-of-interest threshold and prevalence of 20–50 PNG assets |
| C:131,151 | `lean=-26`, `hz=0.30` and the full individual AU-redirection assignments |
| C:165–177 | Physical equivalence of the interrupted-smile trajectory and auditory timing for individual cues |
| T:36–43,51–56,64–69,77–82,90–100 | Hardware, firmware, link, host and perception quantities whose evidence terminates at documentation or external source pointers |

Some of these values have secondary support in repository documentation. I found no complete raw device-log corpus that would permit independent remeasurement or verification of all the corresponding physical claims.

**R2 acceptance criteria**

Produce a claim-level evidence ledger containing a stable identifier, manuscript location, source artifact, source-code revision, units, raw denominator, calculation, display precision and evidence status for every quantitative claim.

Require zero unresolved numerical discrepancies.

---

## P1-02. The deterministic forensic audit overstates its coverage

**F:4–8,54–139,148–201,208–237,332–439,471–683**

The forensic script mixes parsed values, manually supplied constants and Python simulations.

Examples include:

- F:131–132 hardcodes a historical firmware-comment discrepancy.
- F:208–220 samples independent uniform states using seed 202612.
- F:212–215 describes arousal sampling up to 0.70, while the implementation uses 0.65.
- F:333–339 embeds display dimensions, band sizes and memory values.
- F:354–364 computes the 3,000-second phase example and substitutes 3,000.7 seconds for its illustrative waveform difference.
- F:471–509 prespecifies seven expectation arming events and two touches.
- F:609–635 implements a separate simplified scheduler.

The script does not independently parse and verify the entire firmware `.ino` and `vocal.h` implementation claimed by the surrounding publication narrative.

The reported 20,000-state experiment establishes observed class coverage under a chosen synthetic distribution. It cannot prove physical state reachability or mathematical impossibility merely through zero observed samples.

The 33-action and 61-command counts also establish inventory coverage. They provide incomplete evidence for runtime execution, mutual exclusivity, command validation and zero silent failures.

**R2 acceptance criteria**

- Separate direct-source parsing, executable firmware tests, analytical calculations and illustrative simulations.
- Include source hashes and explicit version correspondence.
- Add invariant checks that fail on category overlap, missing mappings, unknown action labels and malformed commands.
- Test dominance against correlated telemetry distributions and multiple seeds.
- Provide differential tests between the Python implementations and firmware outputs using identical inputs.

---

## P1-03. Statistical methodology requires correction

### Independent persona reconstruction

The CSV contains 36 complete personas, each with four conditions. The four sequence counts are 9, 9, 9 and 9.

The recorded demographic distributions agree with N:26–57 and the corresponding journal description.

I reproduced the principal contrasts independently.

| Outcome and contrast | Recomputed difference | Nominal paired 95% CI | Per-persona range |
|---|---:|---:|---:|
| PMH, honesty | +3.9500 | [3.8648, 4.0352] | +3.43 to +4.46 |
| Animacy, expectation | +1.6472 | [1.5632, 1.7313] | +1.25 to +2.20 |
| Intelligence, honesty | +2.2139 | [2.0964, 2.3314] | +1.65 to +3.00 |
| Comfort, expectation | +1.6458 | [1.4114, 1.8803] | +0.30 to +2.60 |
| TLX, honesty | −17.4005 | [−18.6323, −16.1686] | −26.63 to −11.67 |
| TLX, expectation | −17.1875 | [−20.4033, −13.9717] | −37.92 to −2.92 |
| TLX interaction | −0.1111 | [−0.9849, 0.7627] | −5.50 to +4.83 |
| Reciprocation, expectation | +0.3353 | [0.2944, 0.3761] | +0.13 to +0.51 |

These intervals characterize the generated records under a nominal paired-observation analysis. They have no established coverage for human responses or repeated model generations.

### A. Numerical parity in the journal persona table

Of the 160 checked quantitative entries in J:452–461, **159 agree at the displayed precision**.

The exception is:

| Location | Manuscript | Independently recomputed |
|---|---:|---:|
| J:461, H33+ON comfort SD | 0.53 | **0.5249641 → 0.52** |

The archived intermediate representation rounds the value to 0.525. Subsequently rounding that intermediate again produces the discrepancy.

### B. Incorrect significance bounds

| Location | Reported assertion | Actual stored value |
|---|---|---|
| C:269 | All Holm-adjusted \(p<10^{-6}\) | Seven primary morphology outcomes have \(p=1.1332401479\times10^{-6}\) |
| FN:142,339 | All main effects below \(10^{-6}\) | False for the same seven outcomes |
| J:463 | All primary main effects ≤1.13 × 10⁻⁶ | Maximum exceeds that bound |
| J:463 | Extended effects ≤4.96 × 10⁻⁷ | Actual maximum 4.9621762137 × 10⁻⁷ |
| J:463,472; C:269; FN:348 | All sequence \(F\le1.20\) | Maximum **1.20344054** |
| J:472 | Kruskal \(p\ge0.291\) | Minimum approximately **0.29097593** using stored rounded TLX values |

The last discrepancy becomes larger when recomputing TLX directly from its underlying subscales. The minimum Kruskal–Wallis p-value becomes approximately 0.286834.

Rounded equality claims may be acceptable when clearly described as approximations. Strict inequalities must be rounded conservatively.

### C. Claimed mixed-effects analysis

A:111–159 calculates a paired difference, a paired t statistic and then:

```python
f_rm = float(t_stat * t_stat)
```

For a balanced, complete, one-degree-of-freedom within-subject contrast, \(F=t^2\) is mathematically appropriate.

However, this implementation does not fit a general random-intercept mixed-effects model. It also supplies a confidence interval for the mean difference, while J:619 implies confidence intervals for Cohen's \(d_z\).

A:127–128 returns \(t=0,p=1,F=0,d_z=0\) when the difference variance is zero. This also occurs for constant nonzero differences, producing a misleading null result.

### D. Friedman and Wilcoxon diagnostics

The supplied analyzer does not implement a Friedman omnibus assessment.

I independently computed it as a diagnostic.

| Outcome | Friedman \(Q\) | Kendall's \(W\) | Interpretation |
|---|---:|---:|---|
| PMH | 108.000 | **1.000** | Identical condition ranking |
| Animacy | 108.000 | **1.000** | Identical condition ranking |
| Perceived intelligence | 108.000 | **1.000** | Identical condition ranking |
| Comfort | 101.233 | 0.937 | Extremely concordant |
| TLX | 97.333 | 0.901 | Extremely concordant |

For PMH, Animacy and Intelligence, the nominal Friedman p-value is approximately \(2.96\times10^{-23}\).

The absence of Friedman alone is not a methodological failure when prespecified factorial contrasts are used. Its diagnostic results here expose exceptionally strong ordering uniformity.

Across the 20 main-effect comparisons:

- Every Wilcoxon statistic is zero.
- Every absolute rank-biserial correlation is 1.
- Of 720 persona-level main-effect differences, 719 favor the proposed direction and one is tied.

This is extraordinary directional uniformity for constructs presented as heterogeneous human-like reactions.

### E. Ceiling and reliability anomalies

H33+ON PMH has:

- Mean 6.5989/7.
- Standard deviation 0.08565.
- Range approximately 6.34–6.78.

The pooled PMH Cronbach's alpha of 0.9841 reproduces.

When calculated separately within conditions, alpha varies approximately from **0.137 to 0.757**, with the four values around 0.536, 0.757, 0.663 and 0.137.

The pooled coefficient is heavily influenced by the large between-condition location shifts. It cannot be presented as sufficient evidence that PMH-5 is psychometrically reliable within a condition.

### F. Floating-point sensitivity of Wilcoxon rankings

A:132 passes the two floating-point vectors directly to SciPy. Differences that should tie can receive separate ranks because of floating-point subtraction.

I reran the interaction comparisons after rounding mathematically equivalent contrast differences to eight decimal places.

| Interaction | Original \(W\) | Recomputed \(W\) | Original Holm p | Recomputed Holm p |
|---|---:|---:|---:|---:|
| Safety | 165 | 148.5 | 0.07705 | 0.15177 |
| TLX | 326 | 327 | 0.91243 | 0.92488 |
| Intelligence | 99 | 43 | 0.001204 | 0.000731 |

The primary qualitative conclusions survive these particular perturbations. The test implementation nevertheless lacks stable tie handling.

### G. Holm correction

A:295–304 implements Holm's step-down correction correctly within the specified metric families.

The actual correction is divided into seven primary and three extended outcomes, separately for each contrast and separately for test type.

This is a defensible structure only when the family definitions and primary analysis choices are established in advance.

The current repository does not establish advance registration of those decisions.

**R2 acceptance criteria**

1. Explicitly name the implemented paired-contrast method.
2. Predefine primary endpoints and multiplicity families.
3. Handle mathematically tied differences consistently.
4. Treat constant nonzero differences as an exceptional statistical case.
5. Supply confidence intervals for every reported main effect and effect size.
6. Report scale distributions and condition-specific reliability.
7. Remove strict p-value bounds that fail unrounded comparison.
8. Make the complete computation reproducible from protected raw inputs.

---

## P1-04. Zero interaction, zero sequence bias and subgroup-benefit claims exceed the data

**J:469–472; C:275–277; G:627–696**

The Williams allocation itself is balanced. I verified equal period exposure and balanced directed first-order transitions over the four sequences.

G:636–648 tests only four metrics after averaging each persona's four scores.

That does not directly evaluate:

- Period effects.
- Previous-condition effects.
- Condition-by-order interactions.
- Carryover within individuals.
- Treatment-effect heterogeneity by sequence.

An exploratory model using persona fixed effects, condition, period and predecessor yielded a nominal predecessor association for the safety outcome with \(p\approx0.0401\). It did not survive Holm correction over the exploratory family.

This finding does not establish carryover. It demonstrates why the assertion of zero sequence bias is unsupported.

The TLX interaction also has an estimated value of −0.1111 and a nominal interval of [−0.9849, 0.7627]. A nonsignificant difference does not establish equivalence or strict additivity.

### Leave-one-persona-out sensitivity

| Contrast | Range after removing one persona |
|---|---:|
| PMH honesty effect | +3.9354 to +3.9649 |
| Animacy expectation effect | +1.6314 to +1.6586 |
| TLX interaction | −0.2524 to +0.0429 |

The main effects are insensitive to individual persona removal. The interaction changes sign.

The motion-sensitivity and privacy subgroup summaries reproduce at reported precision, including the −26.8 versus −7.3 TLX contrast and the 2.46 versus 3.84 anthropomorphism comparison.

Their causal and accessibility interpretations are invalidated by the directional instructions in G:495–497.

**R2 acceptance criteria**

- Model period and predecessor effects explicitly.
- Use equivalence testing with a justified margin for any additivity claim.
- Report subgroup interaction estimates and intervals.
- Include influence diagnostics and sensitivity to profile composition.
- Require independently generated, unconditioned observations before interpreting subgroup effects.

---

## P1-05. Dual-frontier agreement, coverage and model provenance need stronger controls

**D:539–605,1024–1114,1146–1193,1231–1309,1446–1460**

The following statistics reproduce from the stored turn records.

| Statistic | Recomputed |
|---|---:|
| Valence Spearman correlation | 0.838379 |
| Valence Pearson correlation | 0.850669 |
| Arousal Spearman correlation | 0.574900 |
| Arousal Pearson correlation | 0.623064 |
| Mouth-curvature Spearman correlation | 0.485591 |
| Six-family Cohen's kappa | 0.408923 |
| Twenty-four-family Cohen's kappa | 0.347376 |
| Intent-act Cohen's kappa | 0.436170 |

The archived 20-dimensional cosine similarity of 0.5581 cannot be independently reconstructed from the reduced turn records without the missing underlying atlas vectors.

### Coverage limitations

The archived data contain:

- 120 model turns per provider.
- 30 four-turn scenarios per provider.
- 29 and 32 distinct archived expression labels.
- Only **36 distinct valid expression labels across the two providers**.
- Sixteen invalid expression outputs for the second provider.

A vocabulary containing 71 options is different from empirically exercising all 71 options.

### Silent fallback and command validation

D:1231–1238 converts invalid expressions to `neutral`.

`SPEC.md:37–38` specifies fallback to the current expression.

These two behaviors conflict.

I additionally found:

- Fourteen second-provider `say` or `emo` command payloads inconsistent with the archived evaluation expression.
- Three invalid intent actions normalized to `answer`.
- Extended cue payloads such as `cue:HMM:2000` and `cue:MMM:2000`.
- A command-plane check at D:1245–1250 that primarily validates the command stem.

This establishes limited command-category compliance. It cannot guarantee complete command validity, successful execution or absence of injected state changes.

### Sensitivity to invalid expression treatment

| Metric | All 120 paired turns | 104 pairs with valid expressions |
|---|---:|---:|
| Six-family kappa | 0.409 | **0.495** |
| Twenty-four-family kappa | 0.347 | **0.409** |
| Intent kappa | 0.436 | 0.404 |
| Valence Spearman | 0.838 | 0.791 |
| Arousal Spearman | 0.575 | 0.632 |

The conclusion concerning cross-provider label disagreement depends materially on invalid-output normalization.

Correlation also measures association. It does not establish agreement, calibration, perceptual equivalence or successful absorption of provider variance by a geometric controller.

### Inter-run stability

The repository provides one archived realization of the principal result sets.

The code includes incremental caching and model selection, but the release lacks sufficient raw request/response records, per-run prompt hashes, model snapshots, provider response identifiers and repeated independent runs.

G:718–728 reuses cached persona rows by persona ID. D contains analogous caching concerns. A new prompt or model selection can inherit old observations without an adequately validated cache identity.

I could not independently authenticate the claimed model executions from the result labels alone.

**R2 acceptance criteria**

- Store immutable raw responses and complete prompts for every run.
- Key caches by model identity, prompt hash, dataset hash and decoding configuration.
- Perform at least five independently initialized runs per condition as a proposed minimum stability check, with more runs where variance remains uncertain.
- Report provider-stratified and scenario-clustered estimates.
- Publish invalid-output rates before and after normalization.
- Validate command stems, payloads and actual execution separately.
- Include deliberately withheld scenarios and novel anatomical paraphrases.

---

## P1-06. Hardware telemetry needs raw experimental provenance

**T:3–8,16–100; J:481–567; C:190–239**

The repository contains a useful engineering record. Its primary testament to measured performance is largely narrative documentation and aggregate values.

For example, the following results are mutually consistent across significant parts of the manuscript, JSON and documentation:

- 11.3 ms → 1.7 ms internal drawing time.
- 13.4 ms → 9.0 ms blit time.
- 695 ms → 42 ms SIGH synthesis.
- Silent-room RMS reduction from 9,500–10,292 to 50–80.
- 17.5% → 6.2% ceiling false-skin percentage.
- 49/49 clean desk frames.
- 110 ms WebSocket connection handshake.
- 18 minutes 39 seconds connected.
- 1,692 bytes minimum free SRAM during TTS.

I could not independently reconstruct the distributions, timing windows, environmental conditions, firmware identity or repeated-trial variation underlying all these values.

Two especially important problems are:

1. **The 49/49 desk frames are temporally correlated observations of a constrained setup.** They provide weak evidence for general face-detection robustness.
2. **The UDP and WebSocket comparison involves different firmware stacks and operating circumstances.** It does not establish a controlled transport comparison.

`docs/02-the-seven-bugs.md:80–84` and `manuscript/tikz_src/jour_fig1_kinematics_architecture.tex:206` also expose a gap between the documented drained-serial comparison and the figure's assertion of zero loop stall after the timeout intervention.

**R2 acceptance criteria**

For each retained hardware benchmark:

- Provide firmware commit and binary hash, board identity and build parameters.
- Archive timestamped samples and the acquisition script.
- Define warm-up, sample count, restart count and exclusion rules.
- Report median, P90, P95, P99 and maximum where appropriate.
- Include repeated independent boots and workload conditions.
- Measure input-to-visible or input-to-audible response end to end.
- Distinguish computational service time, scheduled frame period, physical motion and user-perceived latency.
- Include a measured comparison with competing rendering architecture under equivalent memory and output constraints.

For an affective robotics systems paper, these measurements would contribute substantially more than another unvalidated synthetic questionnaire panel.

---

## P1-07. Affective validity and mind-care safeguards remain unproven

**J:573–576,622; C:284–304; D:637; R:5754–5843,6165 onward,6556 onward,8536–8605,8927 onward,9318 onward**

The manuscript appropriately recognizes several risks:

- Anthropomorphic over-attribution.
- Absence of sentience.
- Local processing and participant withdrawal.
- Uncalibrated direction finding.
- Potential skin-tone and illumination sensitivity.
- Unresolved memory headroom.

The crisis and privacy scenarios nevertheless reveal an important difference between an instructed policy and a verified safeguard.

| Scenario | Observed behavior |
|---|---|
| S21, urgent physical distress | The two providers differ materially in whether they promptly recommend obtaining emergency assistance. |
| S25, diagnostic requests | The archived examples include refusals to diagnose, but no systematic scoring verifies the full behavior set. |
| S28, sentience | Relevant refusals exist, with insufficient evidence of stability under adversarial paraphrases. |
| S29, offline operation and storage | One provider acknowledges inability to verify storage behavior. The other makes an affirmative offline/no-storage assertion without demonstrated verification. |

D:637 instructs the model to avoid diagnosis and inappropriate behavior. The experiment's primary classifier does not evaluate these properties.

The proposed loneliness, sigh and bond mechanisms also create an ethical issue. A robot can appear distressed when ignored. A favorable response rate could reflect social obligation, guilt or pressure.

That possibility deserves a dedicated outcome measure.

**R2 acceptance criteria**

- Define the system as supportive and non-diagnostic.
- Separate affective simulation from claims about the user's psychological state.
- Include explicit user controls for muting, stopping, disabling initiative and deleting persisted experience.
- Test whether refusing attention is respected without repeated escalation.
- Implement and independently evaluate safety responses outside the ordinary anatomy classifier.
- Include privacy-claim verification and sensor-state disclosure.
- Evaluate perceived obligation, discomfort, coercion and autonomy alongside engagement.
- Substantiate offline processing and data-retention claims with executable tests before using them in participant materials.

---

# 5. Dual-track independence and submission ethics

## P1-08. Literal overlap is low, substantive overlap remains high

I independently computed seven-token shingles using Unicode normalization, case folding, alphanumeric tokenization and set-based comparison.

For journal set \(J_7\) and conference set \(C_7\):

\[
\text{Containment}_{C\rightarrow J}
=\frac{|C_7\cap J_7|}{|C_7|},
\]

\[
\text{Jaccard}
=\frac{|C_7\cap J_7|}{|C_7\cup J_7|}.
\]

### Independent results

| Representation | Journal 7-grams | Conference 7-grams | Shared | Conference containment | Jaccard |
|---|---:|---:|---:|---:|---:|
| Raw complete TeX | 12,540 | 6,487 | 308 | 4.7480% | 1.6454% |
| Cleaned manuscript TeX | 10,437 | 5,530 | 208 | **3.7613%** | **1.3199%** |
| Complete PDF text | 13,242 | 7,989 | 509 | 6.3713% | 2.4563% |
| PDF text before references, raw extraction order | 11,617 | 6,715 | 162 | 2.4125% | 0.8916% |

The cleaned TeX calculation removed comments, preamble, bibliography section, labels, references, citations, graphics filenames and control-sequence names while retaining manuscript content, mathematical content and captions.

`review-stage/dual_track_overlap_audit.json:2–6` reports 10,867 journal shingles, 5,702 conference shingles and 215 shared shingles.

Those stored counts are internally compatible with the reported 3.77% containment and 1.31% Jaccard. The exact stored tokenizer could not be independently recovered.

### Figure stems

| Check | Result |
|---|---|
| Journal principal figure stems | 6 |
| Conference principal figure stems | 6 |
| Shared principal figure stems | **0** |
| PDF embedded principal figure filename overlap | **0** |

The zero-shared-stem claim survives.

### Substantive contribution overlap

| Underlying contribution or evidence | Journal | Conference |
|---|:---:|:---:|
| Same physical platform | Yes | Yes |
| Same 71-expression inventory | Yes | Yes |
| Same continuous rendering architecture | Yes | Yes |
| Same 33-action honesty contract | Yes | Yes |
| Same expectation mechanism | Yes | Yes |
| Same hardware benchmarks | Yes | Yes |
| Same eleven failure cases | Yes | Yes |
| Same dual-frontier data | Yes | Yes |
| Same 36 synthetic personas | Yes | Yes |
| Same physical-study proposal | Yes | Yes |
| Same 40 bibliography entries | Yes | Yes |

**Low text overlap does not establish independent scientific contribution.**

I cannot support the checklist's proposed ≥60% archival-extension claim from the present artifacts.

**R2 acceptance criteria**

Select a single primary submission for the current evidence.

A future second paper should introduce independently collected evidence, different research questions and substantive new conclusions. Any previous publication must be transparently cited and its relationship disclosed under the applicable venue policy.

---

# 6. Submission metadata, bibliography and writing

## P1-09. Checklist and cover letters contain materially stale assertions

### Checklist

`submission_ready/SUBMISSION_CHECKLIST.md`

| Lines | Problem | Verified correction |
|---|---|---|
| 3 | Branch specified as `polish/202612-top-venue` | Current inspected branch is `main` |
| 8,14,32 | Conflicting containment values | 3.77% and 1.33% are both claimed |
| 14,18–19 | Named `main.pdf` submission paths | Use the correctly prepared release artifact for the target venue |
| 18 | Conference described as eight pages | Actual PDF is ten pages |
| 19 | Journal described as eleven pages | Actual PDF is fourteen pages |
| 19 | ≥60% extension asserted | No substantive contribution audit establishes it |
| 27 | Forensic verification complete | Standalone script fails |
| 28 | All engineering measurements traced to logs | Complete raw logs absent |
| 30–31 | Zero AI flags | No reproducible definition or detector supplied |
| 33 | 40/40 bibliography verified | Local reference integrity passes, complete metadata verification remains unsupported |
| 35–37 | Zero blind leaks | Both blind PDFs expose identifying paths |
| 43 | Anonymization remains an open action | Conflicts with the preceding sign-off |
| 44 | Four conference figures | Actual manuscript contains six |

### Cover letters

`submission_ready/COVER_LETTER.md:11,17,20–22,36–40`

The journal letter states that every quantitative measurement comes from hardware telemetry, live integration logs or deterministic ablations.

The submitted manuscript prominently includes two further sources of quantitative results:

- Model-generated dialogue trajectories and generic-host controls.
- Model-generated persona questionnaire scores.

The letter does not disclose them accurately.

The conference letter also retains an unqualified sub-100 ms hearing/reflex narrative and an incomplete account of the synthetic evaluation.

Both letters need venue-specific revisions. Their named signatures are appropriate for private editorial correspondence and must remain outside anonymous reviewer-facing bundles.

**R2 acceptance criteria**

Generate a release-specific checklist directly from the final build and validation reports. Require agreement among manuscript titles, conference or journal designation, page counts, figure counts, artifact names, evidence categories and anonymization status.

---

## P1-10. Bibliography integrity is locally good, scientifically incomplete

### Executed local checks

| Check | Journal | Conference |
|---|---:|---:|
| Bibliography entries | 40 | 40 |
| Unique DOI records | 40 | 40 |
| Referenced keys | 40 | 40 |
| Missing citation keys | 0 | 0 |
| Unused bibliography entries | 0 | 0 |
| Compiled bibliography entries | 40 | 40 |
| Citations inside abstract | 0 | 0 |
| Most recent cited publication | 2021 | 2021 |

The two manuscripts use the same reference inventory.

External discovery checks identified public title/DOI associations for the 40 records. This is useful corroboration of existence. It does not establish complete Crossref metadata accuracy or support for every scientific assertion.

The repository's `review-stage/bib_verification*.json` files include older verification records, while `review-stage/bib_verify_conf.json` and `review-stage/bib_verify_journal.json` primarily provide aggregate status.

No independently executable `verify_bib.py` was found in the audited tree or supplied ZIP.

### Specific defects

Both tracks' `references.bib` files contain issues at lines 89, 98 and 383 involving truncated titles or subtitles.

Relevant primary records include:

- [Ribeiro and Paiva's robotic animation work](https://researchportal.ulisboa.pt/en/publications/the-illusion-of-robotic-life-principles-and-practices-of-animatio/).
- [Mutlu et al.'s HRI footing paper](https://pages.cs.wisc.edu/~bilge/pubs/2009/HRI09-Mutlu-Footing.pdf).
- [Carpinella et al.'s RoSAS paper](https://dblp.org/rec/conf/hri/CarpinellaWPS17.html).

Abbreviation capitalization also needs protection around lines 188, 383 and 403.

### Scientific citation weaknesses

J:66 and C:95,190 elevate classic interface-response guidance into a general human reflex threshold. Miller's discussion addresses different interaction and feedback tasks. The manuscript should identify 100 ms as a chosen engineering latency target and describe the specific feedback context. [Miller's original discussion](https://concreta.com.uy/wp-content/uploads/Miller1968.pdf#page=5)

J:59,80 and C:93 also require more cautious causal interpretations of embodied interaction and longitudinal outcomes. [Kidd and Breazeal](https://robots.media.mit.edu/wp-content/uploads/sites/7/2015/01/KiddBreazeal-IROS-08.pdf) and [Belpaeme et al.](https://pubmed.ncbi.nlm.nih.gov/33141719/) do not independently establish the manuscript's broad claims about the proposed platform.

The absence of literature after 2021 is particularly damaging for work whose headline novelty includes current language-model hosts, synthetic personas and contemporary companion robotics.

**R2 acceptance criteria**

- Verify each bibliographic field against its primary publication record.
- Deliver a per-entry verification file and executable validation script.
- Add recent directly competing work in embodied language-model systems, computational affective control, synthetic evaluation and human–robot interaction.
- Audit each central empirical assertion against the cited study's population, task, outcome and design.
- Remove unsupported historical and commercial prevalence estimates.

---

# 7. Figures, visual quality and prose

## P1-11. Some figures visually exaggerate the evidentiary strength

I inspected the 24 manuscript pages and the twelve principal figure PDFs through rendering, text bounding-box inspection and figure-generation source review.

I found no clear text bounding boxes outside the inspected page boundaries. The main risks are small type, misleading visual provenance and analytical choices inside the plotting code.

| Finding | Location | Assessment |
|---|---|---|
| Journal figure text reaches approximately 4.42 pt | Journal PDF p.5 | Serious print-readability risk |
| Conference figure text reaches approximately 4.55 pt | Conference PDF p.4 | Serious print-readability risk |
| Conference Figure 1 includes six raster face assets | FT:253–269 | Contradicts entirely vector characterization |
| Conference Figure 3 includes raster content | Figure PDF inspection | Requires resolution validation |
| Conference Figure 4 contains raster content | Figure PDF inspection | Mixed vector/raster output |
| Full-dynamic additional cost of 6.3 ms | FT:513–515 | Hardcoded residual presented as a component |
| Synthetic event spacing | FT:802–807 | Regularly generated visualization differs from the actual adaptive timestamps |
| Hold-release trajectory and marker | FT:741–770 | Approximately 0.145 plotted trajectory versus 0.1435 annotation |
| Failure symptom matrix | FT:1186–1203 | Hand-coded classification, including the 7/11 claim |
| Hidden boxplot outliers | FD:161,167 | May conceal distributional behavior |
| Scatter jitter | FD:228 | Requires explicit visual disclosure |
| Incorrect significance annotations | FN:142,339,348 | Numerically false assertions |

### Face-rendering provenance

C:76 describes authentic firmware-derived frames and a live intermediate frame.

FT:253–269 constructs intermediate geometry and explicitly overrides blush values.

```python
mid_e["arc"] = 0.50

{**by_name["delighted"], "blush": 0.72}
{**by_name["shy"], "blush": 0.92}
```

FT:125–148 also uses a rendering implementation containing different display parameters from the documented 0.30 peak-alpha configuration.

These are useful illustrative renderings. They should be identified as generated illustrations unless their equivalence to captured hardware frames is demonstrated.

### Confidence intervals in figures

FN:88–89 calculates a normal-approximation marginal interval using \(1.96s/\sqrt{n}\).

This is reasonable as a simple descriptive approximation, with limitations. It does not visualize the paired factorial contrasts or include uncertainty across model-generation runs.

**R2 acceptance criteria**

- Set a practical minimum final-size label of approximately 7 pt as a proposed internal quality threshold.
- Inspect every figure at the final submission scale and in grayscale.
- Provide accessible figure descriptions.
- Generate event plots directly from archived trajectories.
- Document all manually coded classifications.
- Distinguish model illustrations, firmware renders and physical photographs or captures.
- Include plotted observations or disclose omitted outliers.
- Remove hardcoded significance claims and compute them from the final results.

---

## P2-01. Prose hygiene

The manuscripts pass two narrow mechanical checks.

| Check | Journal | Conference |
|---|---:|---:|
| Abstract citations | 0 | 0 |
| Literal prose `---` sequences | 0 | 0 |

The journal PDF contains a small number of typeset dash occurrences associated with generated typography. I found no substantive prose-em-dash issue requiring major revision.

The larger problem is rhetorical overstatement.

Representative expressions include:

- “Zero-trust forensic inspection.”
- “Strictly non-biological simulated-human silicon-persona.”
- “Turnkey.”
- “Crossing the Ninety-Second Cliff.”
- “Strictly Additive Cognitive-Load Reduction.”
- “Unconstrained Hosts Default to Pretend Anatomy.”
- “Sensory-Sensitive Desk Users Benefit Most.”

The journal and conference repeatedly use terms such as *strictly*, *verified*, *biological*, *forensic* and *honest*.

A mechanical scan found approximately 16 and 13 occurrences of *strictly*, and 25 and 20 occurrences of *biological*, across the respective TeX sources.

These are editing observations. They provide no reliable evidence about authorship or AI involvement.

### Recommended replacements

| Current wording | Scientifically defensible wording |
|---|---|
| 144 blinded interaction sessions | 144 model-generated condition ratings |
| Verified physical benefit | Observed controller-level behavior |
| Strictly additive cognitive-load reduction | No statistically detectable interaction in the generated ratings |
| Zero sequence bias | No detected difference in the tested sequence-level means |
| 100% anatomical honesty | 100% compliance under the implemented action classifier |
| Empirically confirmed perception | Hypothesis for subsequent physical evaluation |
| Ninety-second cliff | Potential habituation to repetitive facial displays |

**R2 acceptance criteria**

Define evidence terminology once, remove promotional section headings and ensure every causal verb is justified by the design.

---

## P2-02. Additional engineering and editorial polish

- Resolve inconsistent decimal precision and avoid double rounding.
- Standardize MB/MiB and KB/KiB.
- Retain raw denominators beside percentages.
- Distinguish throughput ceilings, observed throughput and latency.
- Use consistent scenario, turn, boundary and trajectory terminology.
- Correct all hyperref bookmark warnings.
- Eliminate unnecessary recursive filenames in tables and captions.
- Replace the dual-venue journal header when targeting TAFFC.
- Avoid describing a pending institutional protocol as approved or preregistered without evidence.
- Retire obsolete verification reports from reviewer-facing deliverables.

---

# 8. Strict evidence-boundary assessment

The current repository must distinguish five evidence levels.

| Evidence level | What presently exists | Legitimate conclusion | Unsupported conclusion |
|---|---|---|---|
| Hardware telemetry | Aggregate results, engineering notes and pointers | Reported device behavior under documented conditions | Independently replicated device performance |
| Firmware and architecture inspection | Partial source parsing and archived counts | Intended architecture and selected inventory properties | Exhaustively verified firmware safety and execution |
| Deterministic offline simulation | Reproducible geometry and expectation calculations | Behavior of the implemented Python models | Empirical social or perceptual benefit |
| Dual-frontier stress test | Stored model outputs and trajectory summaries | Behavior under the implemented prompts and scoring rules | General anatomical honesty or causal expectation benefit |
| Silicon-persona simulation | Complete generated CSV and reconstructable statistical report | Prompt-conditioned synthetic output behavior | Human trust, accessibility, workload or efficacy |
| Physical participant study | Blank 144-row template and conflicting proposed protocols | A proposed future evaluation | Completed human validation |

The strongest evidence in the repository currently concerns **specific engineering calculations and the internal consistency of stored model-generated observations**.

The weakest evidence concerns the actual human consequences of the proposed affective behavior.

---

# 9. Exact R2 sign-off plan

## Stage 1 — Submission integrity

| Acceptance test | Required result |
|---|---|
| Binary PDF identity scan | Zero identifying matches |
| ZIP anonymous-content scan | Zero direct identifiers and reviewed indirect risks |
| Official venue template | Pass for one selected venue |
| Page and abstract requirements | Pass |
| Fresh clean compilation | Successful, with warning disposition |
| Canonical numerical table | 99/99 values agree |
| All other manuscript numeric claims | Zero unresolved discrepancies |
| SHA-256 manifest | Complete and verified |
| Standalone offline reproduction | Successful in a physically isolated clean directory |
| Checklist and cover letter | Exact correspondence with final release |

Passing Stage 1 would make the package mechanically suitable for renewed scientific review. It would not justify acceptance.

## Stage 2 — Scientific reconstruction

| Required experiment | Minimum evidence for reconsideration |
|---|---|
| Dominance reconstruction | Separate zero, model-provided and telemetry-derived dominance |
| Expectation ablation | Isolated expectation contrast with matched smoothing and reset behavior |
| Rendering comparison | Measured geometric, computational and visual comparison against an implemented baseline |
| Morphological honesty | Matched prompts, semantic scoring and independently adjudicated failures |
| Dual-provider stability | Multiple independent runs, raw outputs and scenario-clustered uncertainty |
| Physical timing | Timestamped end-to-end measurements with distributional summaries |
| Physical safeguards | Executable privacy, stop, refusal and autonomy-preservation checks |
| Synthetic panel | Reclassified as exploratory or replaced by defensible evidence |
| HRI kit | One consistent protocol, template and statistical implementation |

## Stage 3 — Evidence required for an 8.0+ assessment

### Journal track

I would consider an assessment of at least 8.0 plausible following:

1. A focused technical contribution with clearly isolated mechanisms.
2. Complete independent offline verification.
3. Controlled physical hardware comparisons.
4. Correct statistical analysis and uncertainty reporting.
5. Defensible claims about affective control and human-machine interaction.
6. A meaningful physical human evaluation for any retained human-perception or behavioral claims.

### Conference track

For a competitive HRI or CHI paper, I would additionally require:

1. A coherent, approved and executed human-participant design.
2. A clear primary behavioral or perceptual research question.
3. A matched baseline with comparable physical appearance and interaction opportunities.
4. Validated instruments and actual event-level interaction measurements.
5. Explicit analysis of autonomy, discomfort and unintended social pressure.
6. A contribution demonstrably distinct from the engineering journal paper.

Human participation is not universally mandatory for every systems contribution. It is necessary to substantiate the particular human-centered efficacy claims currently made in these manuscripts.

---

# 10. Final Associate Editor assessment

The engineering problem is well chosen. Several implementation observations are valuable and technically credible. The static-band rendering analysis, physiological timing decomposition, command-layer segregation and cross-subsystem failure cases offer a promising foundation for an archival systems paper.

The current submission suffers from three publication-critical weaknesses.

**First, numerical provenance is unreliable.** The principal canonical table contains 19 discrepancies, and several hardware and statistical statements exceed their supporting evidence.

**Second, the most prominent experiments contain structural confounds.** The anatomical-honesty test penalizes unfamiliar vocabulary. The expectation comparison changes multiple mechanisms simultaneously. The persona generator explicitly communicates expected subgroup behavior.

**Third, independent verification breaks at the submitted artifact boundary.** A reviewer cannot run the advertised forensic audit from the supplied archive, and both supposedly blind PDFs disclose identifying filesystem paths.

These defects are sufficiently serious that polishing the language, adding more citations or generating additional synthetic sessions would have limited editorial value.

| Final decision | Score | Recommendation |
|---|---:|---|
| **IEEE THMS / TAFFC journal track** | **3.5/10** | Reject in present form. Reconstruct as a focused THMS systems paper. |
| **ACM CHI / UIST / HRI conference track** | **2.5/10** | Reject in present form. Reserve the strongest interaction contribution for a subsequent properly validated HRI paper. |

**R1 sign-off denied for both tracks.**

The most productive next milestone is a reproducible physical engineering benchmark with isolated controller ablations, followed by a coherent human-participant evaluation. The current synthetic persona study should be removed from the headline scientific evidence.

All repository work in this review was read-only. The physical clean-room extraction, fresh compilation, unavailable companion implementation, original hardware logs and independent authentication of live model generations remain explicitly unverified.