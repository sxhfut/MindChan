# Submission Readiness Checklist & Single-Submission Governance

- **Primary Submission Artifact (IEEE THMS):** `submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf` (`10` pages, `IEEEtran` two-column, `<= 10` page regular-paper limit, `0` Overfull `\hbox`/`\vbox`, `0` Underfull `10000`, `0` log/BibTeX warnings, `0` blind leaks, SHA-256 `85df6ef2c6c17a8f...`)
- **Standalone Supplemental Material (IEEE THMS):** `submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf` (`3` pages, Tables S1--S4 with all auto-generated statistical audit macros, `0` Overfull/Underfull `10000`, `0` warnings, `0` blind leaks, SHA-256 `8eee293565c5e2fe...`)
- **Anonymized Reproducibility Archive (IEEE THMS):** `submission_ready/THMS_ANONYMIZED_REPRO_PACKAGE.zip` (`50` files, `679,669` bytes, SHA-256 `34f6002a3762d180...`, `0` exclusions in private blind-leak scan, clean-room `/tmp` replay + figure regeneration + fresh LaTeX compile **PASS**)
- **Secondary Companion Draft (Reserved for Phase-2 Post-IRB HRI Submission):** `submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf` (`6` pages, official `acmart` `[sigconf,review,anonymous]`, `0` Overfull `\hbox`, `0` log/BibTeX warnings, `0` blind leaks; `1` minor `acmart` vertical-box notice; **NOT submitted concurrently**)

---

## 1. Publication Ethics & Single-Track Sequencing Policy

1. **Primary submission now:** Submit **ONLY** `submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf` (+ standalone `submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf` and `THMS_ANONYMIZED_REPRO_PACKAGE.zip`) to **IEEE Transactions on Human-Machine Systems (THMS)** as a `10`-page regular human-machine systems engineering paper. (Unredacted camera-ready `manuscript/journal_thms/main.pdf` and `supplemental.pdf` are synchronized for IEEE single-anonymous editorial handling if requested.)
2. **No concurrent submission:** Do **NOT** submit `Conf_HRI_Phase2_Companion_BLIND.pdf` in parallel. It is strictly reserved as an interaction-design companion draft for a future **ACM/IEEE HRI** submission only *after* institutional IRB approval and physical human-subject data collection are completed.
3. **Dual-track decoupling verified:** 7-gram containment = **`0.41% < 5%`**, Jaccard = **`0.13%`**, shared figure stems = **`[]`** (`jour_fig1..5.pdf` vs. `conf_fig1..4.pdf`).

---

## 2. Automated Zero-Exemption Verification Ledger (`verify_artifacts.py --offline --strict`)

- [x] **SHA-256 Snapshot & ZIP Manifest:** 12/12 `repro_snapshot/` files (including `audio_duplex.h`) match upstream `0fd541e`; `49`/`49` ZIP members verified via `SHA256SUMS.txt`.
- [x] **Auto-Generated Statistical Macros:** `228/228` auto-generated LaTeX macros (`generated_metrics_macros.tex`) and `99/99` canonical table cells (`generated_canonical_table.tex`) match verified JSONs verbatim (`0` drift).
- [x] **Claim-Evidence Ledger:** `15/15` claims deterministically recomputed and verified for exact structured equality via `generate_claim_ledger.py --verify` (`0` unresolved, `0` value drift).
- [x] **5-Condition Isolated Controller Ablation:** `run_isolated_controller_ablation.py --verify` PASS (`C0 -> C1 -> C2 -> C2b -> C3` with firmware 6.0 s post-miss hold, 60 trajectories, 720 boundaries, $N=30$ & $N=11$ scenario-clustered CIs).
- [x] **2x2 Local-LLM & Safeguards:** `run_causal_host_and_safety_eval.py --verify` PASS (`630` reparsed raw runs, `44/44` mutation tests, `96`-turn cross-model blinded adjudication with all `13` disagreements archived verbatim, offline mute gate spec).
- [x] **OpenAlex Bibliography & Title Verification:** `43/43` Journal entries (`max_year=2026`, `0` title mismatches) and `28/28` Conference entries (`max_year=2026`, `0` title mismatches) verified offline.
- [x] **Pure-Vector Figure Regeneration & Typography:** `9/9` principal figures regenerated cleanly (`0` rasters, `0` leaks, min print font `7.19 pt >= 7.0 pt`).
- [x] **Zero-Exclusion Private Blind-Leak Audit:** `audit_private_blind_leaks.py` scanned `15` PDFs and `50`/`50` ZIP members (`0` exclusions) -> **`PASS_ZERO_LEAKS`**.
- [x] **Prose & Compilation Hygiene:** `0` Overfull `\hbox`, `0` LaTeX/BibTeX warnings, `0` prose `---`, `0` AI cliché flags.
- [x] **Evidence Boundary & Blank Biological Template:** `human_hri_kit/hri_study_template.csv` verified untouched with `144/144` blank outcome rows.

---

## 3. Remaining Institutional & Physical Prerequisites (Non-Code)

- [ ] **Phase-2 IRB Filing & Public Preregistration:** Lock in the 5 proposed amendments to the archived $N=36$ kit ($N=40$ recruitment, unified sequence cycling, item-level Likert + social-obligation scale, common 6 s observation window, $\ge 60$ min session) before recruiting any biological human participants.
- [ ] **Firmware/HIL Autonomy-Mute Verification & Multi-Unit Bench Capture:** Execute end-to-end hardware-in-the-loop verification of `initiative_muted` and archive timestamped multi-unit ESP32-S3 logs for Tier T4 camera-ready expansion.
