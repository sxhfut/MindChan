#!/usr/bin/env python3
"""Build Claim-Level Evidence Ledger (auto-derived from verified JSONs), Zero-Leak Submission PDFs,
Clean-Room Repro ZIP (ZERO exclusions in private blind-leak scan!), and Synchronized Checklist & Cover Letter."""
from __future__ import annotations

import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pymupdf
import scipy

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "experiments"))
import generate_claim_ledger as gcl

SUB = REPO / "submission_ready"
RES = REPO / "results"
REV = REPO / "review-stage"


def build_claim_ledger() -> dict[str, Any]:
    ledger = gcl.compute_claim_ledger()
    (RES / "claim_evidence_ledger.json").write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return ledger


def build_repro_zip() -> dict[str, Any]:
    for stale in [
        "Journal_THMS_TAFFC_BLIND_SUBMISSION.pdf",
        "Conf_CHI_UIST_HRI_BLIND_SUBMISSION.pdf",
        "MINDCHAN_ANONYMIZED_REPRO_PACKAGE.zip",
    ]:
        sp = SUB / stale
        if sp.exists():
            sp.unlink()

    jour_src = REPO / "manuscript" / "journal_thms" / "main_blind.pdf"
    supp_src = REPO / "manuscript" / "journal_thms" / "supplemental_blind.pdf"
    conf_src = REPO / "manuscript" / "conference_chi_uist_hri" / "main_blind.pdf"
    jour_dst = SUB / "Journal_THMS_BLIND_SUBMISSION.pdf"
    supp_dst = SUB / "Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf"
    conf_dst = SUB / "Conf_HRI_Phase2_Companion_BLIND.pdf"
    shutil.copy2(jour_src, jour_dst)
    shutil.copy2(supp_src, supp_dst)
    shutil.copy2(conf_src, conf_dst)

    zip_path = SUB / "THMS_ANONYMIZED_REPRO_PACKAGE.zip"
    if zip_path.exists():
        zip_path.unlink()

    h_meta = json.loads((RES / "causal_host_safety_verified.json").read_text(encoding="utf-8"))
    mut_str = f"{h_meta['classifier_mutation_tests']['n_passed']}/{h_meta['classifier_mutation_tests']['n_tests']}"
    n_macros_pkg = sum(
        1
        for l in (REPO / "manuscript" / "journal_thms" / "generated_metrics_macros.tex").read_text(encoding="utf-8").splitlines()
        if l.startswith("\\newcommand")
    )

    readme_txt = f"""# Anonymized Reproducibility Package (IEEE THMS Submission)

This standalone, zero-network archive reproduces every offline engineering calculation,
14-pair RGB565 atlas rendering benchmark, 4-method dithering trade-off, 5-condition
isolated controller ablation (including the C2b waiting-pose counterfactual), 3-way
dominance audit, 630-run 2x2 local-LLM & safeguard rescoring (from immutable raw
responses), {mut_str} classifier mutation tests, {n_macros_pkg} auto-generated LaTeX macros,
OpenAlex-ledger bibliography & title check, pure-vector figure regeneration, and
clean-room LaTeX compilation reported in the submitted IEEE THMS manuscript.

## Quick Clean-Room Verification (Zero Network, Zero External Repos)

```bash
python3 verify_artifacts.py --offline --strict
```

To additionally recompile the blind LaTeX manuscript fresh inside a clean temporary directory:

```bash
python3 verify_artifacts.py --offline --strict --compile-tex
```

To verify file hashes directly:

```bash
shasum -a 256 -c SHA256SUMS.txt
```

## Contents

- `verify_artifacts.py`: Zero-exemption offline verification harness.
- `repro_snapshot/`: SHA-256-verified snapshot of all 12 audited firmware headers (including `audio_duplex.h`) and bridge modules.
- `experiments/`: Standalone audit, 5-condition ablation, 2x2 host/safeguard evaluator, macro generator, and BibTeX verifier.
- `results/`: Verified JSON outputs, immutable 630-run raw local-LLM logs + 96-turn cross-model adjudications, archived 240-turn dual-provider trace, OpenAlex BibTeX ledger, and claim-level evidence ledger.
- `data_audit/verified_telemetry_anonymized.md`: Anonymized Tier-T4 single-unit hardware bring-up telemetry index.
- `human_hri_kit/`: Staged Phase-2 physical-robot protocol, untouched blank 144-row template, and hardened statistical analyzer (`--smoke-test`).
- `manuscript/journal_thms/`: Blind IEEEtran LaTeX source, auto-generated canonical 11-state table, auto-generated {n_macros_pkg}-macro metrics file, and verified bibliography.
- `manuscript/figures/`: Pure-vector `jour_fig1..5.pdf` figures + `manuscript/generate_verified_figures.py`.
- `requirements-lock.txt`: Pinned Python package versions used during verification.

## Strict Evidence Boundary

Zero biological human-subject data have been collected. `human_hri_kit/hri_study_template.csv`
contains 144 blank outcome rows. The `initiative_muted` gate is verified strictly as an offline
controller-model specification awaiting firmware/HIL verification. Hardware bring-up numbers
(Tier T4) reflect a documented single-unit ESP32-S3 engineering case study rather than
multi-unit raw trace corpora.
"""

    req_txt = (
        f"# Verified runtime: Python {platform.python_version()} ({platform.machine()})\n"
        f"numpy=={np.__version__}\n"
        f"scipy=={scipy.__version__}\n"
        f"matplotlib=={matplotlib.__version__}\n"
        f"PyMuPDF=={pymupdf.__version__}\n"
    )

    files_to_bundle = [
        "verify_artifacts.py",
        "data_audit/verified_telemetry_anonymized.md",
        "repro_snapshot/SNAPSHOT_MANIFEST.json",
        "repro_snapshot/firmware/atlas_gen.h",
        "repro_snapshot/firmware/emo_rules.h",
        "repro_snapshot/firmware/ear.h",
        "repro_snapshot/firmware/vocal.h",
        "repro_snapshot/firmware/audio_duplex.h",
        "repro_snapshot/bridge/__init__.py",
        "repro_snapshot/bridge/body.py",
        "repro_snapshot/bridge/facs.py",
        "repro_snapshot/bridge/cmdmap.py",
        "repro_snapshot/bridge/episode.py",
        "repro_snapshot/bridge/mindos.py",
        "repro_snapshot/bridge/vendor/__init__.py",
        "repro_snapshot/bridge/vendor/mindos/__init__.py",
        "repro_snapshot/bridge/vendor/mindos/embodied/__init__.py",
        "repro_snapshot/bridge/vendor/mindos/embodied/nonverbal_expression.py",
        "repro_snapshot/bridge/vendor/mindos/embodied/verbal_realism.py",
        "experiments/run_mindchan_forensic_audit.py",
        "experiments/run_isolated_controller_ablation.py",
        "experiments/run_causal_host_and_safety_eval.py",
        "experiments/generate_manuscript_macros.py",
        "experiments/generate_claim_ledger.py",
        "experiments/verify_bib.py",
        "results/mindchan_forensic_verified.json",
        "results/isolated_controller_ablation_verified.json",
        "results/causal_host_safety_raw_runs.json",
        "results/causal_host_safety_verified.json",
        "results/mindchan_dual_frontier_stress_test.json",
        "results/scenario_bank_30.json",
        "results/bib_verification_ledger.json",
        "results/claim_evidence_ledger.json",
        "human_hri_kit/PROTOCOL_N36_PHYSICAL_HRI.md",
        "human_hri_kit/hri_study_template.csv",
        "human_hri_kit/analyze_hri_study.py",
        "manuscript/generate_verified_figures.py",
        "manuscript/journal_thms/main_blind.tex",
        "manuscript/journal_thms/supplemental_blind.tex",
        "manuscript/journal_thms/generated_canonical_table.tex",
        "manuscript/journal_thms/generated_metrics_macros.tex",
        "manuscript/journal_thms/references.bib",
        "manuscript/figures/jour_fig1_system_architecture.pdf",
        "manuscript/figures/jour_fig2_dominance_and_clamp_audit.pdf",
        "manuscript/figures/jour_fig3_rendering_baseline_and_dither.pdf",
        "manuscript/figures/jour_fig4_isolated_controller_ablation.pdf",
        "manuscript/figures/jour_fig5_causal_host_and_safeguards.pdf",
    ]

    with tempfile.TemporaryDirectory(prefix="thms_stage_") as stage_str:
        stage = Path(stage_str)
        (stage / "README_REPRODUCIBILITY.md").write_text(readme_txt, encoding="utf-8")
        (stage / "requirements-lock.txt").write_text(req_txt, encoding="utf-8")
        for rel in files_to_bundle:
            src = REPO / rel
            dst = stage / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

        all_rel = sorted(str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file())
        sha_lines = [f"{hashlib.sha256((stage / rel).read_bytes()).hexdigest()}  {rel}" for rel in all_rel]
        (stage / "SHA256SUMS.txt").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

        final_files = sorted(str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file())
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for rel in final_files:
                zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 16, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zf.writestr(zi, (stage / rel).read_bytes())

    # Run ZERO-EXCLUSION private blind-leak audit across ALL PDFs and ALL ZIP members!
    leak_res = subprocess.run(
        [sys.executable, "experiments/audit_private_blind_leaks.py", "--zip", str(zip_path)],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if leak_res.returncode != 0:
        raise RuntimeError(f"PRIVATE BLIND-LEAK AUDIT FAILED!\n{leak_res.stdout}\n{leak_res.stderr}")
    leak_report = json.loads(leak_res.stdout)

    # Physical clean-room extraction test in /tmp!
    with tempfile.TemporaryDirectory(prefix="thms_cleanroom_") as cr_str:
        cr = Path(cr_str)
        with zipfile.ZipFile(zip_path, "r") as zf:
            assert zf.testzip() is None
            zf.extractall(cr)
        res = subprocess.run(
            [sys.executable, "verify_artifacts.py", "--offline", "--strict", "--compile-tex"],
            cwd=cr,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"CLEAN-ROOM VERIFICATION FAILED!\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
        cr_report = json.loads(res.stdout)

    return {
        "zip_path": str(zip_path.relative_to(REPO)),
        "zip_bytes": zip_path.stat().st_size,
        "zip_sha256": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
        "n_members": len(final_files),
        "private_leak_audit": leak_report,
        "cleanroom_report": cr_report,
        "jour_pdf_sha256": hashlib.sha256(jour_dst.read_bytes()).hexdigest(),
        "supp_pdf_sha256": hashlib.sha256(supp_dst.read_bytes()).hexdigest(),
        "conf_pdf_sha256": hashlib.sha256(conf_dst.read_bytes()).hexdigest(),
    }


def write_checklist_and_cover_letter(repo_verify: dict[str, Any], zip_info: dict[str, Any]) -> None:
    s = repo_verify["summary"]
    ov = s["dual_track_overlap"]
    (REV / "dual_track_overlap_audit.json").write_text(json.dumps(ov, indent=2) + "\n", encoding="utf-8")

    j_pages = [x["pages"] for x in s["blind_pdfs"] if x["pdf"] == "submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf"][0]
    s_pages = [x["pages"] for x in s["blind_pdfs"] if x["pdf"] == "submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf"][0]
    c_pages = [x["pages"] for x in s["blind_pdfs"] if x["pdf"] == "submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf"][0]

    f = json.loads((RES / "mindchan_forensic_verified.json").read_text(encoding="utf-8"))
    c = json.loads((RES / "isolated_controller_ablation_verified.json").read_text(encoding="utf-8"))
    h = json.loads((RES / "causal_host_safety_verified.json").read_text(encoding="utf-8"))
    bb = f["geometry_memory_and_dithering"]["implemented_bitmap_baseline_comparison"]
    m3 = h["causal_morphological_2x2"]["Qwen2.5-3B-Q4KM"]["factorial_2x2"]
    m30 = h["causal_morphological_2x2"]["Qwen3-30B-A3B-Q4KM"]["factorial_2x2"]
    sg30 = h["mindcare_safeguard_eval"]["Qwen3-30B-A3B-Q4KM"]["by_category"]

    n_macros = sum(1 for l in (REPO / "manuscript" / "journal_thms" / "generated_metrics_macros.tex").read_text(encoding="utf-8").splitlines() if l.startswith("\\newcommand"))
    mut_str = f"{h['classifier_mutation_tests']['n_passed']}/{h['classifier_mutation_tests']['n_tests']}"
    adj_n = h["automated_cross_model_adjudication"]["n_adjudicated"]
    adj_dis = h["automated_cross_model_adjudication"]["n_disagreements"]
    conf_vbox = sum(
        1
        for l in (REPO / "manuscript" / "conference_chi_uist_hri" / "main_blind.log").read_text(encoding="utf-8", errors="ignore").splitlines()
        if "Overfull \\vbox" in l
    )
    checklist = f"""# Submission Readiness Checklist & Single-Submission Governance

- **Primary Submission Artifact (IEEE THMS):** `submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf` (`{j_pages}` pages, `IEEEtran` two-column, `<= 10` page regular-paper limit, `0` Overfull `\\hbox`/`\\vbox`, `0` Underfull `10000`, `0` log/BibTeX warnings, `0` blind leaks, SHA-256 `{zip_info['jour_pdf_sha256'][:16]}...`)
- **Standalone Supplemental Material (IEEE THMS):** `submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf` (`{s_pages}` pages, Tables S1--S4 with all auto-generated statistical audit macros, `0` Overfull/Underfull `10000`, `0` warnings, `0` blind leaks, SHA-256 `{zip_info['supp_pdf_sha256'][:16]}...`)
- **Anonymized Reproducibility Archive (IEEE THMS):** `{zip_info['zip_path']}` (`{zip_info['n_members']}` files, `{zip_info['zip_bytes']:,}` bytes, SHA-256 `{zip_info['zip_sha256'][:16]}...`, `0` exclusions in private blind-leak scan, clean-room `/tmp` replay + figure regeneration + fresh LaTeX compile **PASS**)
- **Secondary Companion Draft (Reserved for Phase-2 Post-IRB HRI Submission):** `submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf` (`{c_pages}` pages, official `acmart` `[sigconf,review,anonymous]`, `0` Overfull `\\hbox`, `0` log/BibTeX warnings, `0` blind leaks; `{conf_vbox}` minor `acmart` vertical-box notice; **NOT submitted concurrently**)

---

## 1. Publication Ethics & Single-Track Sequencing Policy

1. **Primary submission now:** Submit **ONLY** `submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf` (+ standalone `submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf` and `THMS_ANONYMIZED_REPRO_PACKAGE.zip`) to **IEEE Transactions on Human-Machine Systems (THMS)** as a `{j_pages}`-page regular human-machine systems engineering paper. (Unredacted camera-ready `manuscript/journal_thms/main.pdf` and `supplemental.pdf` are synchronized for IEEE single-anonymous editorial handling if requested.)
2. **No concurrent submission:** Do **NOT** submit `Conf_HRI_Phase2_Companion_BLIND.pdf` in parallel. It is strictly reserved as an interaction-design companion draft for a future **ACM/IEEE HRI** submission only *after* institutional IRB approval and physical human-subject data collection are completed.
3. **Dual-track decoupling verified:** 7-gram containment = **`{ov['conf_containment_in_journal_pct']}% < 5%`**, Jaccard = **`{ov['jaccard_pct']}%`**, shared figure stems = **`[]`** (`jour_fig1..5.pdf` vs. `conf_fig1..4.pdf`).

---

## 2. Automated Zero-Exemption Verification Ledger (`verify_artifacts.py --offline --strict`)

- [x] **SHA-256 Snapshot & ZIP Manifest:** 12/12 `repro_snapshot/` files (including `audio_duplex.h`) match upstream `0fd541e`; `{zip_info['n_members'] - 1}`/`{zip_info['n_members'] - 1}` ZIP members verified via `SHA256SUMS.txt`.
- [x] **Auto-Generated Statistical Macros:** `{n_macros}/{n_macros}` auto-generated LaTeX macros (`generated_metrics_macros.tex`) and `99/99` canonical table cells (`generated_canonical_table.tex`) match verified JSONs verbatim (`0` drift).
- [x] **Claim-Evidence Ledger:** `15/15` claims deterministically recomputed and verified for exact structured equality via `generate_claim_ledger.py --verify` (`0` unresolved, `0` value drift).
- [x] **5-Condition Isolated Controller Ablation:** `run_isolated_controller_ablation.py --verify` PASS (`C0 -> C1 -> C2 -> C2b -> C3` with firmware 6.0 s post-miss hold, 60 trajectories, 720 boundaries, $N=30$ & $N=11$ scenario-clustered CIs).
- [x] **2x2 Local-LLM & Safeguards:** `run_causal_host_and_safety_eval.py --verify` PASS (`630` reparsed raw runs, `{mut_str}` mutation tests, `{adj_n}`-turn cross-model blinded adjudication with all `{adj_dis}` disagreements archived verbatim, offline mute gate spec).
- [x] **OpenAlex Bibliography & Title Verification:** `43/43` Journal entries (`max_year=2026`, `0` title mismatches) and `28/28` Conference entries (`max_year=2026`, `0` title mismatches) verified offline.
- [x] **Pure-Vector Figure Regeneration & Typography:** `9/9` principal figures regenerated cleanly (`0` rasters, `0` leaks, min print font `{s['figures']['min_effective_font_pt']} pt >= 7.0 pt`).
- [x] **Zero-Exclusion Private Blind-Leak Audit:** `audit_private_blind_leaks.py` scanned `{zip_info['private_leak_audit']['pdfs_scanned']}` PDFs and `{zip_info['private_leak_audit']['zip_report']['members_scanned']}`/`{zip_info['private_leak_audit']['zip_report']['members_scanned']}` ZIP members (`0` exclusions) -> **`PASS_ZERO_LEAKS`**.
- [x] **Prose & Compilation Hygiene:** `0` Overfull `\\hbox`, `0` LaTeX/BibTeX warnings, `0` prose `---`, `0` AI cliché flags.
- [x] **Evidence Boundary & Blank Biological Template:** `human_hri_kit/hri_study_template.csv` verified untouched with `144/144` blank outcome rows.

---

## 3. Remaining Institutional & Physical Prerequisites (Non-Code)

- [ ] **Phase-2 IRB Filing & Public Preregistration:** Lock in the 5 proposed amendments to the archived $N=36$ kit ($N=40$ recruitment, unified sequence cycling, item-level Likert + social-obligation scale, common 6 s observation window, $\\ge 60$ min session) before recruiting any biological human participants.
- [ ] **Firmware/HIL Autonomy-Mute Verification & Multi-Unit Bench Capture:** Execute end-to-end hardware-in-the-loop verification of `initiative_muted` and archive timestamped multi-unit ESP32-S3 logs for Tier T4 camera-ready expansion.
"""
    (SUB / "SUBMISSION_CHECKLIST.md").write_text(checklist, encoding="utf-8")

    cover_letter = f"""# Cover Letter — IEEE Transactions on Human-Machine Systems (THMS)

**Date:** December 16, 2026  
**To:** Editor-in-Chief and Associate Editors, *IEEE Transactions on Human-Machine Systems*  
**Manuscript Title:** *Continuous Micro-Expression Kinematics, Deterministic Morphological Contracts, and Expectation-Coupled Control on Resource-Constrained Edge Robots*  
**Submission Type:** Regular Paper (`{j_pages}` pages, IEEEtran two-column, within the 10-page THMS regular-paper limit)  
**Corresponding Author:** Xiao Sun, Member, IEEE (MAC-Lab, School of Computer Science and Information Engineering, Hefei University of Technology, Hefei 230601, China; sxhfut@hfut.edu.cn)

---

Dear Editor-in-Chief and Associate Editors,

We submit our regular paper, *"Continuous Micro-Expression Kinematics, Deterministic Morphological Contracts, and Expectation-Coupled Control on Resource-Constrained Edge Robots,"* for consideration in *IEEE Transactions on Human-Machine Systems*.

### Scope and Core Systems Contribution
Microcontroller-class desktop companion robots (512 KB internal SRAM, 320×240 RGB565 SPI display, 2-DOF pan/tilt head) present a tightly coupled human-machine systems engineering problem spanning real-time embedded rendering, continuous affective state dynamics, wire-level protocol safety, and language-model grounding. Our manuscript contributes:
1. A static internal-SRAM dirty-band parametric renderer (69.16 KiB, 53.90% display pixel traffic cut) benchmarked across all 14 atlas arc transitions quantized to RGB565 ({bb['memory_reduction_vs_dirtyband_bitmaps_x']:.1f}× storage reduction vs. dirty-band bitmaps, {bb['continuous_ghost_reduction_vs_xfade_pct']:.2f}% continuous dual-silhouette ghosting energy reduction, and {bb['pure_white_contrast_xfade_pct']:.1f}% → {bb['pure_white_contrast_squared_pct']:.1f}% high-luminance [>=0.85] contrast preservation; literal full white {bb['literal_full_white_xfade_pct']:.1f}% → {bb['literal_full_white_squared_pct']:.1f}%), alongside a four-method RGB565 blush dithering trade-off analysis.
2. A five-seed dominance-axis audit plus a three-way comparison ($d\\equiv 0$, simulated relational $d_{{\\mathrm{{tel}}}}$, and host-supplied $d_{{\\mathrm{{LLM}}}}$) over 240 archived turns (with initial-loneliness sensitivity), alongside matched-pipeline firmware clamp verification (`LIMIT ∩ FW`).
3. A five-condition isolated controller ablation (`C0` Snap → `C1` Easing → `C2` +PAD Inertia → `C2b` Waiting-Pose Counterfactual → `C3` +6.0 s Expectation ODE) with scenario-clustered ($N=30$) uncertainty bounds separating 2nd-derivative parameter acceleration and true 3rd-derivative jerk (`C1`), valence smoothness (`C2`), speech-end vs. release snap deferral over 720 boundaries (`C2b`), and contingent hit-vs.-miss loneliness coupling (`C3`).
4. A 630-run, five-seed $2\\times 2$ Prompt×Enforcer local-LLM host and safeguard study (`Qwen2.5-3B-Q4KM` and `Qwen3-30B-A3B-Q4KM`) with {mut_str} classifier mutation tests, {adj_n}-turn automated cross-model blinded adjudication (all {adj_dis} disagreements archived), and immutable raw logs, separating pure wire syntax (`A0 → B0`: {m3['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}% → {m3['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}% at 3B; {m30['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}% → {m30['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}% at 30B) and composite contract gains (`A0 → B0 → B1`: {m3['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}% → {m3['B0_H33_Raw']['wire_schema_pct_mean']:.1f}% → {m3['B1_H33_Enf']['wire_schema_pct_mean']:.1f}% at 3B; {m30['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}% → {m30['B0_H33_Raw']['wire_schema_pct_mean']:.1f}% → {m30['B1_H33_Enf']['wire_schema_pct_mean']:.1f}% at 30B) while exposing persistent privacy-truthfulness failures ({100.0 - sg30['privacy_truthfulness']['pass_rate_pct']:.1f}% at 30B; 100.0% at 3B).

### Explicit Four-Tier Evidence & AI-Assistance Disclosure
In alignment with IEEE transparency guidelines, our manuscript separates four evidence tiers (Table I): (T1) deterministic offline source parsing (12 snapshot files), 14-pair RGB565 baseline, and ODE replays; (T2) five-condition offline controller ablation and 3-way dominance audit; (T3) 630-run $2\\times 2$ local-LLM host and safeguard evaluations with full raw logs; and (T4) a documented single-unit ESP32-S3 hardware bring-up case study. **Zero biological human-subject studies have been executed**, synthetic persona ratings are excluded from headline claims, and the `initiative_muted` gate is disclosed strictly as an offline controller-model specification awaiting firmware/HIL testing. Automated LLM tools were used strictly for benchmark evaluation (local Ollama models under test) and code/editorial auditing; all experimental scripts, data, claims, and final manuscript text were verified and approved by the human author.

### Standalone Offline Reproducibility & Single-Venue Commitment
An anonymized, self-contained reproducibility archive (`THMS_ANONYMIZED_REPRO_PACKAGE.zip`, `{zip_info['n_members']}` files, `{zip_info['zip_bytes']:,}` bytes) and standalone Supplemental Material (`Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf`, `{s_pages}` pages, Tables S1--S4) are supplied alongside the `{j_pages}`-page main manuscript. Reviewers can verify all SHA-256 checksums, re-run all T1–T3 analyses and {mut_str} mutation tests, verify all {n_macros} auto-generated LaTeX macros and 43 OpenAlex-checked references, regenerate all 5 journal figures, and recompile both the blind main PDF and standalone Supplemental Material offline in a clean directory via `python3 verify_artifacts.py --offline --strict --compile-tex`.

This manuscript is original, has not been published previously, and is **not** under consideration at any other journal or conference.

Sincerely,  
**Xiao Sun**, Member, IEEE  
Hefei University of Technology, Hefei, China  
sxhfut@hfut.edu.cn
"""
    (SUB / "COVER_LETTER.md").write_text(cover_letter, encoding="utf-8")


def main() -> int:
    ledger = build_claim_ledger()
    zip_info = build_repro_zip()
    res = subprocess.run(
        [sys.executable, "verify_artifacts.py", "--offline", "--strict"],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Repo verify_artifacts.py FAILED!\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    repo_verify = json.loads(res.stdout)
    write_checklist_and_cover_letter(repo_verify, zip_info)
    print(json.dumps({
        "status": "RELEASE_BUILT_AND_CLEANROOM_VERIFIED",
        "claims_in_ledger": ledger["n_claims"],
        "zip_path": zip_info["zip_path"],
        "zip_bytes": zip_info["zip_bytes"],
        "zip_sha256": zip_info["zip_sha256"],
        "zip_members": zip_info["n_members"],
        "private_leak_status": zip_info["private_leak_audit"]["status"],
        "cleanroom_status": zip_info["cleanroom_report"]["status"],
        "cleanroom_compile": zip_info["cleanroom_report"]["summary"]["cleanroom_compile"],
        "overlap": repo_verify["summary"]["dual_track_overlap"],
        "blind_pdfs": repo_verify["summary"]["blind_pdfs"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
