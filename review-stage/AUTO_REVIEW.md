# MindChan — 2-Round ARIS Adversarial Review & Pre-Submission Audit

- **Workspace:** `/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan` (companion reference: `mindchan-core`)
- **Branch:** `polish/202612-top-venue` (no `git push` executed)
- **Manuscripts Audited:**
  1. Conference Systems Track (UIST / HRI / CHI Systems): `manuscript/conference_chi_uist_hri/main.tex` $\to$ `main.pdf`
  2. Journal Systems & Architecture Track (IEEE THMS): `manuscript/journal_thms/main.tex` $\to$ `main.pdf`
- **Ground-Truth Audit Trace:** `data_audit/verified_telemetry.md`

---

## Round 1: Harsh Adversarial Critique (Systems & Archival Reviewers)

### R1.1 Technical Rigor & Evidence Consistency Critiques
1. **Core Bench vs. Full-Dynamic Frame Reconciliation (Major):** Reviewers noted that citing `dms = 1.7 ms`, `bms = 9.0 ms` (sum `10.7 ms`, `54.3 fps` un-gated) alongside `16–18 ms` full-dynamic frames without explicitly attributing the `5–7 ms` delta invites skepticism. *Action required:* Explicitly separate core un-gated `bench:` timing (`10.7 ms`) from full-dynamic frames (`16–18 ms` including proportional Bayer blush blending, sweat/tear primitives, B\'ezier arcs, and loop overhead) behind the `26 ms` render gate (`~38 fps`).
2. **Dirty-Band Bytes vs. Pixels Precision (Major):** `MindChan/README.md:60` informally labels `31,872 + 31,872 + 7,072` as `px`, whereas `mindchan.ino:90-99, 5003` and `docs/01-hardware-notes.md:93-97` prove those are RGB565 **bytes** (`w * h * 2`: two `96×166` eye bands = `15,936 px` / `31,872 B` each, plus one `68×52` mouth band = `3,536 px` / `7,072 B`, totaling `35,408 px` = `70,816 B`, i.e., 46.1% of the `76,800 px` screen). *Action required:* Enforce exact pixel (`35,408 px`) vs. byte (`70,816 B`) precision everywhere in prose, tables, and Fig. 3.
3. **Journal Archival Depth Gap (Major for IEEE THMS):** Initial `journal_thms/main.pdf` compiled to 10 pages and summarized the 20 facial parameters, 6 vocal cues, and 10 L2 semantic acts only in prose. An IEEE THMS reviewer expects complete, reproducible parameter tables with firmware clamp bounds and embodied posture specs. *Action required:* Add verbatim-parsed firmware tables (`Table I`: 20 active facial parameters + `faceSetField` clamp bounds; `Table II`: 10 L2 semantic intent acts + `kActMotion` body profiles; `Table V`: 6 synthesized non-verbal vocalization specs; `Table VII`: 5-axis aliveness evaluation matrix), plus a Verification-Driven Embodied Systems Discipline subsection.
4. **Diagram Semantic & Visual Defects (Major):** Initial PNG inspection of the 4 generated vector PDFs caught:
   - `fig1`: Left container title overflowed into the Host column; Analytic Renderer and bottom strip text overflowed box borders.
   - `fig2`: Panel (a) legend overlapped the `joy` bar label; Panel (c) `grieving` label touched an adjacent data point.
   - `fig3`: Panel (b) `203.4 KB free (+8.38 MB PSRAM)` collided with Panel (c) y-axis tick labels.
   - `fig4`: Panel (a) center header overflowed box width, and the dashed `↑ lon shortens next seek` feedback arrow pointed to `SPEAKING / TURN` instead of `IDLE / ALONE`; Panel (b) `miss #2` overlapped the legend and `rendered blush` remained flat at `0` because `handleTouch()`'s `blushPulse = 0.45 + 0.55*bond` excitation had been omitted from the simulation.
5. **LaTeX Typesetting & Automated Audit Defects (Major):**
   - Conference draft compiled to 11 pages (above 8–10 page target) with `17` `overfull_hbox` warnings (Eqs. 3–4 and Table 2 right column).
   - Journal draft initially triggered `todo_hits: 1` due to `lXXX` in a `tabularx` column specification matching the auditor's `XXX` regex, plus `1–2` `overfull_hbox` warnings.
6. **Bibliography API Rate-Limit Risk:** Running `verify_bib.py` against OpenAlex returned `HTTP 429: Too Many Requests` for all 37 entries (`review-stage/bib_verification.json`). *Action required:* Independently verify all 37 references via CrossRef direct DOI resolution and bibliographic search (`review-stage/bib_verification_crossref.json`), documenting both outputs transparently.

---

## Applied Fixes (Round 1 $\to$ Round 2)

1. **Vector Figures (`manuscript/generate_figures.py`):**
   - Tightened and re-wrapped all text boxes in `fig1`; relocated Panel (a) legend to upper-right and adjusted `grieving` offset in `fig2`; widened `wspace=0.58` and shortened y-tick labels in `fig3`; swapped `SPEAKING / TURN` and `IDLE / ALONE` in `fig4(a)` so the `↑ lon` feedback arrow connects directly from `EXPIRED` into `IDLE / ALONE`, added `handleTouch()`'s exact `kickS` and `blushPulse` terms to `fig4(b)` so rendered blush visibly crosses the `0.14` dead zone, and verified all 4 regenerated PDFs via `pdftoppm` + visual inspection.
2. **Conference Systems Track (`manuscript/conference_chi_uist_hri/main.tex`):**
   - Tightened geometry (`0.66in` margins, compact `\footnotesize` bibliography) to land cleanly on **10 pages**.
   - Reformatted Eqs. (3), (4), (5) and replaced Table 2's rigid `l` columns with ragged-right `p{...}` columns $\to$ reduced `overfull_hbox` from `17` to **`0`**.
   - Explicitly reconciled core bench (`10.7 ms` / `54.3 fps`) vs. full-dynamic (`16–18 ms` / `~38 fps` gated) and RGB565 bytes (`70,816 B`) vs. pixels (`35,408 px`).
3. **Journal THMS Track (`manuscript/journal_thms/main.tex`):**
   - Added 4 complete ground-truth tables (`Table I` 20 facial parameters & clamps, `Table II` 10 semantic intent acts & `kActMotion`, `Table V` 6 non-verbal vocal cues, `Table VII` 5-axis aliveness study mapping) and Section VI-D (Verification-Driven Embodied Systems Discipline), expanding to **11 dense IEEEtran pages** (with 7 tables, 4 multi-panel figures, 12 equations, 37 citations).
   - Changed `lXXX` to `l X X X` (`todo_hits`: `1` $\to$ **`0`**) and wrapped Eq. (7) and Table I footnote (`overfull_hbox`: `2` $\to$ **`0`**).
4. **Bibliography Verification (`review-stage/bib_verification_crossref.json`):**
   - Independently checked all 37 references via CrossRef API: **34/34 DOI-bearing entries resolved to the exact real papers** (32 direct `VERIFIED` + 2 subtitle-split exact DOI matches `ribeiro2012illusion` [`10.1145/2157689.2157814`] and `mutlu2009footing` [`10.1145/1514095.1514109`]), plus 3 canonical pre-DOI/workshop references (`ekman1978facs`, `vanbreemen2004bringing`, `bayer1973optimum`). **Zero hallucinated entries.**

---

## Round 2: Final Audit & Visual QA Verification

| Audit Metric | Conference Track (`conference_chi_uist_hri`) | Journal Track (`journal_thms`) |
|---|---|---|
| `compiled` | `true` (`latexmk_rc: 0`) | `true` (`latexmk_rc: 0`) |
| `pages` | **10** (target 8–10) | **11** (dense IEEEtran two-column, target ~12) |
| `overfull_hbox` | **0** | **0** |
| `undef_ref` | **0** | **0** |
| `undef_cite` | **0** | **0** |
| `missing_figures` | `[]` (4/4 embedded) | `[]` (4/4 embedded) |
| `missing_from_bib` | `[]` (37/37 matched) | `[]` (37/37 matched) |
| `unused_entries_count` | **0** | **0** |
| `todo_hits` | **0** | **0** |
| Visual QA (`_qa_pages` + full spot-check) | PASS (pages 1–5, 8 inspected: crisp vector plots, zero overlaps/clipping) | PASS (pages 1–5, 8, 10 inspected: crisp IEEEtran typography, zero overlaps/clipping) |

---

## Honest Gap Disclosure (Strict Evidence Boundaries)

1. **No Human-Subject Data Yet (`[PENDING_USER_STUDY]`):** Zero human participants have been run. Perceived aliveness, Godspeed Animacy/Likeability scores, touch–affect calibration ($N=36$), and 4-week longitudinal desk deployment remain explicitly marked `[PENDING_USER_STUDY]` in both manuscripts.
2. **Perceptual Facial Distinguishability Audit (`0/57` Human Pairs):** While `face_tour_audit.py` verified `57/57` hardware readback consistency (and `face_dev_render.py` computed `38/57` pixel-distinct faces under 2\,px blur), human pairwise visual inspection on the physical 2-inch display remains `0/57` (`mindchan-core/docs/FACE_CHANNEL.md:16,261`).
3. **Hardware & Sensing Boundaries Disclosed in Text:**
   - Stereo direction-of-arrival (DOA) is not yet calibrated on the new 24\,kHz full-duplex stereo path; an honest orienting scan is used instead.
   - On-device hearing performs non-lexical presence/VAD/transient detection (`150–192 ms` in 64\,ms duplex blocks); ASR and LLM cognition remain host-side.
   - Tightened RGB565 skin luminance floor (`sum >= 250`) risks lower sensitivity for dark skin in very dim lighting until multi-skin-tone calibration is performed.
   - Companion ESP-IDF persistent control channel observed a minimum free SRAM dip to `1,692 B` during TTS playback (`docs/CONTROL_CHANNEL.md:180`); buffer reduction is required before unattended deployment.
4. **OpenAlex Endpoint Rate Limit:** OpenAlex returned `HTTP 429` during both `verify_bib.py` runs (`review-stage/bib_verification.json`); independent CrossRef DOI verification (`review-stage/bib_verification_crossref.json`) confirmed 34/34 DOI entries + 3 canonical non-DOI works with zero hallucinations. Re-running `verify_bib.py` once the shared IP rate-limit window resets will populate OpenAlex `VERIFIED` counts directly.
