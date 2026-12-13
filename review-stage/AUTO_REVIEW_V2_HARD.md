# Hard Adversarial Top-Venue Review (V2) — `MindChan` Dual-Track Elevation

- **Audit Target:**
  1. **Journal Track (IEEE THMS / TAFFC):** `manuscript/journal_thms/main.tex` $\to$ `main.pdf` (11 pages)
  2. **Conference Track (ACM CHI / UIST / HRI):** `manuscript/conference_chi_uist_hri/main.tex` $\to$ `main.pdf` (8 pages)
- **Standards Applied:** `VENUE_STYLE_BIBLE.md` & `MAC_LAB_CRITICAL_PUBLISHING_STANDARD.md` (All 6 Hard Gates)

---

## Gate-by-Gate Hard Verification Matrix

| Hard Gate | Requirement | Journal Track (`journal_thms`) | Conference Track (`conference_chi_uist_hri`) | Verdict |
|---|---|---|---|---|
| **Gate 1: Zero-Trust Forensic Audit** | Verify against live `mindchan-core/` code; fix discrepancies & run reproducible CPU ablations | 7 discrepancies caught & fixed; `experiments/run_mindchan_forensic_audit.py` executed | Same forensic ledger locked to `results/mindchan_forensic_verified.json` | **PASS** |
| **Gate 2: Evidence-Locked Accounting** | 100% numeric traceability; zero fabricated human data; ready-to-run Phase-2 IRB protocol | All 10 tables & 4 figures traced to JSON/HW; full Appendix IRB protocol ($N=36$, G*Power 3) | All 3 tables & 4 figures traced to JSON/HW; concise Section 7.2 Phase-2 IRB protocol | **PASS** |
| **Gate 3: Top-Venue Abstract & Style** | 150–200w IEEE / 120–180w CHI, $\le 4$ numbers, 0 cites/math/raw tags, `overstuffed_flag == false` | **187 words**, **4 numbers**, `has_cite: false`, `overstuffed_flag: false` | **156 words**, **2 numbers**, `has_cite: false`, `overstuffed_flag: false` | **PASS** |
| **Gate 4: Dual-Track Anti-Overlap** | `conf_containment_in_journal_pct < 8%` (target `< 5%`), `shared_fig_stems == []` | `conf_containment_in_journal_pct = 1.33%`, `jaccard = 0.52%`, **`shared_fig_stems = []`** (`jour_fig1..4` vs `conf_fig1..4`) | Verdict: **`CLEAN_DISTINCT`** (`review-stage/dual_track_overlap_audit.json`) | **PASS** |
| **Gate 5: 100% Verified BibTeX** | CrossRef/DBLP/arXiv verified via `verify_bib.py`; 0 missing, 0 unused | **40/40 VERIFIED** (`bib_verify_journal.json`), 0 missing, 0 unused | **40/40 VERIFIED** (`bib_verify_conf.json`), 0 missing, 0 unused | **PASS** |
| **Gate 6: Typesetting & Visual QA** | `compiled: true`, `0 undef ref/cite`, **`0 overfull`**, `0 todo`, 150 dpi `pdftoppm` visual inspection | `11 pp`, `overfull_hbox: 0`, `undef_ref: 0`, `undef_cite: 0`, `todo_hits: 0`; pages 1,3,6,8,10 visually verified | `8 pp`, `overfull_hbox: 0`, `undef_ref: 0`, `undef_cite: 0`, `todo_hits: 0`; pages 1,2,4,5,6,7,8 visually verified | **PASS** |

---

## Adversarial Reviewer Kill-Arguments Tested & Resolved

1. **Kill-Argument 1 ("Your two papers look like a sliced duplicate using identical figures"):**
   - *Resolution:* Completely decoupled into two orthogonal compositions with **zero shared figure files** (`jour_fig1..4` vs. `conf_fig1..4`) and **`1.33%` 7-gram containment** (`0.52%` Jaccard). The Journal manuscript targets IEEE THMS/TAFFC control, kinematics, dominance/ODE ablations, and protocol engineering; the Conference manuscript targets CHI/UIST/HRI visual design grammar (including actual synthesized 3-colour analytic face renders on Page 2), morphological honesty, conversational micro-interactions, and personality-disguised field bugs.
2. **Kill-Argument 2 ("Abstracts read like AI experiment logs stuffed with 25–30 numbers and internal `[PENDING_USER_STUDY]` tags"):**
   - *Resolution:* Rewrote both abstracts to top-venue exemplar structure: Journal = **187 words / 4 numbers**, Conference = **156 words / 2 numbers**, zero raw tags, zero citations, zero equations, zero AI clichés.
3. **Kill-Argument 3 ("Did you verify firmware comments against actual C++/Python code?"):**
   - *Resolution:* Zero-trust parsing proved three comment/draft errors: (i) `d ≡ 0` disabled **5/11** MindOS classes (including `anxiety`), not 4; (ii) **7/14** asymmetric presets have `mcurve == 0` (including `sarcastic`), not 6; and (iii) mutually-exclusive atlas classes are **35/19/11/3/3**, not 32/22. All three were fixed in code, JSON, figures, and both manuscripts.
4. **Kill-Argument 4 ("You claim perceived aliveness without running human participants"):**
   - *Resolution:* Both papers enforce an explicit hardware-vs-human evidence boundary—claiming zero human ratings while supplying a concrete, G*Power-analyzed ($N=36$, $1-\beta=0.90$), Williams-Latin-square-counterbalanced Phase-2 IRB protocol using Godspeed, RoSAS, and Warmth--Competence instruments with non-deceptive debriefing ethics.

---

## Residual Pre-Submission Notes (Transparent Disclosure)
- **Human-Subject Execution:** Phase-2 IRB studies ($N=36$) remain unexecuted; target submission framing is explicitly *Systems / Architecture / Design-Grammar + Hardware Telemetry & Deterministic Ablations* (or execute Phase-2 IRB study prior to empirical-HRI submission).
- **Open Hardware Hardening:** Stereo DOA calibration, dark-skin low-illuminance RGB565 calibration, and reducing peak TTS SRAM usage on the companion ESP-IDF WebSocket stack (`1,692 B` minimum free SRAM observed) remain explicitly disclosed in Limitations.
