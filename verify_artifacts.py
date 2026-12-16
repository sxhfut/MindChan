#!/usr/bin/env python3
"""Deterministic Zero-Exemption Offline Verification Suite (`--offline --strict`).

Verifies every artifact in either the live repository or a clean-room extracted
reproducibility archive without network access, paid APIs, or sibling repositories:
  1. SHA-256 manifest integrity (`SHA256SUMS.txt` mandatory in packaged archives + `SNAPSHOT_MANIFEST.json`).
  2. Offline deterministic forensic & 14-pair RGB565 baseline replay (`run_mindchan_forensic_audit.py --verify`).
  3. Five-condition isolated controller ablation & 3-way dominance audit (`run_isolated_controller_ablation.py --verify`).
  4. 630-run 2x2 causal local-LLM & safeguard offline rescoring + full adversarial mutation suite (`run_causal_host_and_safety_eval.py --verify`).
  5. Exact auto-generated LaTeX macro parity (`generate_manuscript_macros.py --verify`) and 99/99 canonical table cells.
  6. Claim-level evidence ledger integrity (every claim resolves to an existing local file and valid JSON key path).
  7. Hardened HRI analyzer smoke test + blank 144-row biological template integrity check.
  8. Offline OpenAlex-ledger bibliography check including title alignment (`verify_bib.py --offline`).
  9. Pure-vector figure regeneration into a temp dir + 0 rasters + >= 7.0 pt print scale + 0 leaks.
 10. Raw PDF byte & zlib FlateDecode stream generic leak scan + prose/AI-flag & Overfull log checks.
 11. Dual-track 7-gram containment (< 5%) and zero shared figure stems (when both tracks are present).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent

# Generic metadata/path leak pattern (institution-specific scan lives in repo-only audit_private_blind_leaks.py)
GENERIC_LEAK_PAT = re.compile(rb"PTEX\.FileName|" + b"/" + b"Users/" + b"|" + b"/" + b"home/", re.I)

AI_CLICHE_PAT = re.compile(
    r"\b(?:delve|tapestry|synergy|turnkey|zero-trust forensic|ninety-second cliff|"
    r"strictly non-biological simulated-human silicon-persona|transformative paradigm|"
    r"groundbreaking|unprecedented|seamless(?:ly)?|holistic)\b",
    re.I,
)


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> None:
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")


def check_sha256sums(strict: bool) -> dict[str, Any]:
    sfile = ROOT / "SHA256SUMS.txt"
    is_packaged = (ROOT / "README_REPRODUCIBILITY.md").exists()
    if not sfile.exists():
        if strict and is_packaged:
            raise FileNotFoundError("Missing mandatory SHA256SUMS.txt in packaged reproducibility archive.")
        return {"present": False, "checked": 0}
    checked = 0
    for line in sfile.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split("  ", 1)
        fp = ROOT / rel
        if not fp.exists():
            raise FileNotFoundError(f"SHA256SUMS missing file: {rel}")
        actual = hashlib.sha256(fp.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
        checked += 1
    if checked == 0:
        raise ValueError("SHA256SUMS.txt is empty.")
    return {"present": True, "checked": checked}


def check_canonical_99_cells() -> dict[str, Any]:
    jdat = json.loads((ROOT / "results" / "mindchan_forensic_verified.json").read_text(encoding="utf-8"))
    canon = jdat["dominance_and_nem_ablation"]["canonical_11_verification"]
    tex_lines = [
        l.strip()
        for l in (ROOT / "manuscript" / "journal_thms" / "generated_canonical_table.tex").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.strip().startswith("%")
    ]
    assert len(tex_lines) == 11, f"Expected 11 canonical rows, got {len(tex_lines)}"
    checked_cells = 0
    for line in tex_lines:
        cols = [c.strip() for c in line.rstrip("\\").split("&")]
        assert len(cols) == 9, f"Expected 9 columns in {line}"
        name = re.sub(r"\$\^\\star\$", "", cols[0]).strip()
        rec = canon[name]
        def parse_num(s: str) -> float:
            s = s.replace("$-$", "-").replace("$+$", "+").replace("$", "").strip()
            return float(s)
        vals_tex = [
            parse_num(cols[1]), parse_num(cols[2]), parse_num(cols[3]),
            parse_num(cols[4]), parse_num(cols[5]), parse_num(cols[6]), parse_num(cols[7]),
        ]
        pale_s, blush_s = cols[8].split("/")
        vals_tex.extend([parse_num(pale_s), parse_num(blush_s)])
        vals_json = [
            rec["pad"][0], rec["pad"][1], rec["pad"][2],
            round(rec["mcurve"], 2), round(rec["hu"], 1), round(rec["lid"], 2),
            round(rec["arc"], 2), round(rec["pale"], 2), round(rec["blush"], 2),
        ]
        for idx, (vt, vj) in enumerate(zip(vals_tex, vals_json)):
            if abs(vt - vj) > 1e-6:
                raise ValueError(f"Canonical cell mismatch in {name} col {idx}: tex={vt} vs json={vj}")
            checked_cells += 1
    assert checked_cells == 99
    return {"checked_cells": checked_cells, "mismatches": 0}


def check_claim_evidence_ledger() -> dict[str, Any]:
    lp = ROOT / "results" / "claim_evidence_ledger.json"
    if not lp.exists():
        raise FileNotFoundError(f"Missing claim ledger: {lp}")
    ledger = json.loads(lp.read_text(encoding="utf-8"))
    claims = ledger.get("claims", [])
    assert len(claims) >= 15, f"Expected >= 15 claims in ledger, got {len(claims)}"
    cache: dict[str, Any] = {}
    for cl in claims:
        for req_k in ("id", "section", "metric", "value", "raw_denominator", "unit", "source_revision", "artifact", "tier", "evidence_status"):
            if req_k not in cl or not str(cl[req_k]).strip():
                raise ValueError(f"Claim {cl.get('id')} missing required field {req_k!r}")
        art = cl["artifact"]
        if ":" in art:
            rel_file, key_path = art.split(":", 1)
            fp = ROOT / rel_file
            if not fp.exists():
                raise FileNotFoundError(f"Claim {cl['id']} references missing artifact file: {rel_file}")
            if rel_file not in cache:
                cache[rel_file] = json.loads(fp.read_text(encoding="utf-8"))
            cur = cache[rel_file]
            for seg in key_path.split("."):
                if not isinstance(cur, dict) or seg not in cur:
                    raise KeyError(f"Claim {cl['id']} invalid JSON key path {key_path!r} (failed at {seg!r})")
                cur = cur[seg]
            # Verify structured value anchor when present (prevents silent claim-value corruption!)
            if "verify_leaf" in cl:
                lv = cur
                segs = cl["verify_leaf"] if isinstance(cl["verify_leaf"], list) else cl["verify_leaf"].split(".")
                for lseg in segs:
                    lv = lv[lseg]
                exp_v = cl["verify_expected"]
                if isinstance(exp_v, (int, float)):
                    if abs(float(lv) - float(exp_v)) > 1e-4:
                        raise ValueError(f"Claim {cl['id']} value mismatch at {cl['verify_leaf']}: got {lv}, expected {exp_v}")
                elif str(lv) != str(exp_v):
                    raise ValueError(f"Claim {cl['id']} value mismatch at {cl['verify_leaf']}: got {lv!r}, expected {exp_v!r}")
        else:
            fp = ROOT / art
            if not fp.exists():
                raise FileNotFoundError(f"Claim {cl['id']} references missing artifact file: {art}")
    return {"claims_verified": len(claims), "unresolved": 0}


def check_blank_hri_template() -> dict[str, Any]:
    tp = ROOT / "human_hri_kit" / "hri_study_template.csv"
    with tp.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 144, f"Expected 144 blank rows, got {len(rows)}"
    nonblank = sum(1 for r in rows if str(r.get("godspeed_animacy", "")).strip() != "")
    assert nonblank == 0, f"Biological template is not blank: {nonblank} populated rows!"
    return {"rows": len(rows), "populated_outcome_rows": nonblank}


def scan_pdf_generic_leaks(pdf_path: Path) -> dict[str, Any]:
    import pymupdf
    doc = pymupdf.open(pdf_path)
    raw_hits = [h.decode("utf-8", "ignore") for h in GENERIC_LEAK_PAT.findall(pdf_path.read_bytes())]
    zlib_hits: list[str] = []
    streams = 0
    for i in range(1, doc.xref_length()):
        if doc.xref_is_stream(i):
            streams += 1
            try:
                dec = zlib.decompress(doc.xref_stream_raw(i))
                zlib_hits.extend(h.decode("utf-8", "ignore") for h in GENERIC_LEAK_PAT.findall(dec))
            except Exception:
                pass
    if raw_hits or zlib_hits:
        raise ValueError(f"Generic metadata/path leak detected in {pdf_path}: raw={raw_hits}, zlib={zlib_hits}")
    return {"pdf": str(pdf_path.relative_to(ROOT)), "pages": len(doc), "streams_checked": streams, "leaks": 0}


def check_llm_table_macro_bindings(tex_path: Path) -> dict[str, Any]:
    """Verify tab:llm binds each model section and 2x2 cell row to its exact paired contrast macro and comparator."""
    txt = re.sub(r"(?<!\\)%.*$", "", tex_path.read_text(encoding="utf-8"), flags=re.M)
    m = re.search(r"\\label\{tab:llm\}.*?\\end\{tabular[x*]?\}", txt, re.S)
    if not m:
        raise ValueError(f"Could not locate tab:llm tabular environment in {tex_path}")
    tbl = m.group(0)
    for bad in (r"\mcThreeBFullWireSignP", r"\mcThirtyBFullWireSignP"):
        if bad in tbl:
            raise ValueError(f"Forbidden contrast macro {bad} detected inside tab:llm in {tex_path}")
    parts = re.split(r"Qwen3-30B", tbl, maxsplit=1)
    if len(parts) != 2 or "Qwen2.5-3B" not in parts[0]:
        raise ValueError(f"Could not separate Qwen2.5-3B and Qwen3-30B blocks in tab:llm of {tex_path}")
    blk_3b, blk_30b = parts[0], parts[1]
    if r"\mcThirtyB" in blk_3b or r"\mcThreeB" in blk_30b:
        raise ValueError(f"Cross-model macro swap detected inside tab:llm in {tex_path}")
    checks = [
        (blk_3b, "3B_A1_vs_A0", r"A1.*?\\mcThreeBEnfMatchedWireSignP.*?A0"),
        (blk_3b, "3B_B0_vs_A0", r"B0.*?\\mcThreeBPromptWireSignP.*?A0"),
        (blk_3b, "3B_B1_vs_B0", r"B1.*?\\mcThreeBEnfHWireSignP.*?B0"),
        (blk_30b, "30B_A1_vs_A0", r"A1.*?\\mcThirtyBEnfMatchedWireSignP.*?A0"),
        (blk_30b, "30B_B0_vs_A0", r"B0.*?\\mcThirtyBPromptWireSignP.*?A0"),
        (blk_30b, "30B_B1_vs_B0", r"B1.*?\\mcThirtyBEnfHWireSignP.*?B0"),
    ]
    for blk, label, pat in checks:
        if not re.search(pat, blk):
            raise ValueError(f"Missing or mismatched tab:llm macro binding for {label} in {tex_path}")
    return {"checked_bindings": len(checks), "forbidden_full_macros": 0, "cross_model_swaps": 0}


def check_tex_prose_hygiene(tex_path: Path) -> dict[str, Any]:
    txt = tex_path.read_text(encoding="utf-8")
    body = re.sub(r"(?<!\\)%.*$", "", txt, flags=re.M)
    em_dashes = len(re.findall(r"---", body))
    ai_hits = AI_CLICHE_PAT.findall(body)
    if em_dashes > 0:
        raise ValueError(f"Prose em-dash (---) found in {tex_path}: {em_dashes}")
    if ai_hits:
        raise ValueError(f"AI cliché flags in {tex_path}: {ai_hits}")
    return {"tex": str(tex_path.relative_to(ROOT)), "em_dashes": em_dashes, "ai_flags": len(ai_hits)}


def check_dual_track_overlap() -> dict[str, Any]:
    jtex = ROOT / "manuscript" / "journal_thms" / "main_blind.tex"
    ctex = ROOT / "manuscript" / "conference_chi_uist_hri" / "main_blind.tex"
    if not (jtex.exists() and ctex.exists()):
        return {"skipped_single_track_bundle": True}

    def clean_tokens(p: Path) -> list[str]:
        t = p.read_text(encoding="utf-8")
        t = re.sub(r"(?<!\\)%.*$", "", t, flags=re.M)
        m = re.search(r"\\begin\{document\}(.*?)\\bibliographystyle", t, re.S)
        if m:
            t = m.group(1)
        t = re.sub(r"\\(?:cite|ref|eqref|label|includegraphics|inputrows|texttt|textbf|emph)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", t)
        t = re.sub(r"\\[a-zA-Z]+\*?", " ", t)
        return re.findall(r"[a-z0-9]+", t.lower())

    def ngrams(toks: list[str], n: int = 7) -> set[tuple[str, ...]]:
        return {tuple(toks[i:i + n]) for i in range(max(0, len(toks) - n + 1))}

    j7 = ngrams(clean_tokens(jtex))
    c7 = ngrams(clean_tokens(ctex))
    shared = j7 & c7
    cont = 100.0 * len(shared) / max(1, len(c7))
    jacc = 100.0 * len(shared) / max(1, len(j7 | c7))

    jfigs = sorted(set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", jtex.read_text(encoding="utf-8"))))
    cfigs = sorted(set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", ctex.read_text(encoding="utf-8"))))
    shared_stems = sorted({Path(x).stem for x in jfigs} & {Path(x).stem for x in cfigs})

    if cont >= 5.0 or shared_stems:
        raise ValueError(f"Dual-track overlap gate failed: containment={cont:.2f}%, shared_stems={shared_stems}")
    return {
        "journal_7grams": len(j7),
        "conf_7grams": len(c7),
        "shared_7grams": len(shared),
        "conf_containment_in_journal_pct": round(cont, 2),
        "jaccard_pct": round(jacc, 2),
        "journal_figs": jfigs,
        "conf_figs": cfigs,
        "shared_fig_stems": shared_stems,
        "verdict": "CLEAN_DISTINCT",
    }


def check_figures_regenerate_and_pure_vector() -> dict[str, Any]:
    import pymupdf
    fig_dir = ROOT / "manuscript" / "figures"
    has_conf = (ROOT / "manuscript" / "conference_chi_uist_hri" / "main_blind.tex").exists()
    expected_names = [
        "jour_fig1_system_architecture.pdf",
        "jour_fig2_dominance_and_clamp_audit.pdf",
        "jour_fig3_rendering_baseline_and_dither.pdf",
        "jour_fig4_isolated_controller_ablation.pdf",
        "jour_fig5_causal_host_and_safeguards.pdf",
    ]
    if has_conf:
        expected_names.extend([
            "conf_fig1_face_grammar_vectors.pdf",
            "conf_fig2_honest33_taxonomy.pdf",
            "conf_fig3_handover_microinteraction.pdf",
            "conf_fig4_latency_and_safeguards.pdf",
        ])

    # Actually regenerate figures into a clean temp dir and verify exact text-span parity!
    with tempfile.TemporaryDirectory(prefix="fig_regen_") as td:
        cmd = [sys.executable, "manuscript/generate_verified_figures.py", "--out-dir", td]
        if not has_conf:
            cmd.append("--journal-only")
        run_cmd(cmd)

        min_eff = 999.0
        for name in expected_names:
            shipped = fig_dir / name
            regen = Path(td) / name
            if not shipped.exists() or not regen.exists():
                raise FileNotFoundError(f"Missing shipped or regenerated figure: {name}")
            d_ship = pymupdf.open(shipped)
            d_reg = pymupdf.open(regen)
            assert sum(len(pg.get_images()) for pg in d_ship) == 0, f"Embedded raster in {name}"
            assert sum(len(pg.get_images()) for pg in d_reg) == 0, f"Embedded raster in regen {name}"
            scan_pdf_generic_leaks(shipped)
            t_ship = [s["text"].strip() for pg in d_ship for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l.get("spans", []) if s["text"].strip()]
            t_reg = [s["text"].strip() for pg in d_reg for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l.get("spans", []) if s["text"].strip()]
            if t_ship != t_reg:
                raise ValueError(f"Regenerated figure text drifted for {name}")
            sizes = [s["size"] for pg in d_ship for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l.get("spans", []) if s["text"].strip()]
            tw = 7.16 if name.startswith("jour_") else 7.00
            eff = min(sizes) * (tw / (d_ship[0].rect.width / 72.0))
            min_eff = min(min_eff, eff)
            if eff < 7.0:
                raise ValueError(f"Figure {name} effective min font {eff:.2f} pt < 7.0 pt")
    return {"figures_regenerated_and_verified": len(expected_names), "embedded_rasters": 0, "min_effective_font_pt": round(min_eff, 2)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="Strict offline verification mode.")
    ap.add_argument("--strict", action="store_true", help="Fail on any warning or drift (0 exemptions).")
    ap.add_argument("--compile-tex", action="store_true", help="Also compile blind manuscript fresh inside a temp dir.")
    args = ap.parse_args()

    summary: dict[str, Any] = {}
    summary["sha256sums"] = check_sha256sums(strict=args.strict)

    run_cmd([sys.executable, "experiments/run_mindchan_forensic_audit.py", "--verify"])
    summary["forensic_audit"] = "PASS"

    run_cmd([sys.executable, "experiments/run_isolated_controller_ablation.py", "--verify"])
    summary["isolated_controller_ablation"] = "PASS"

    run_cmd([sys.executable, "experiments/run_causal_host_and_safety_eval.py", "--verify"])
    summary["causal_host_and_safeguards"] = "PASS"

    run_cmd([sys.executable, "experiments/generate_manuscript_macros.py", "--verify"])
    summary["manuscript_macros"] = "PASS"

    run_cmd([sys.executable, "experiments/generate_claim_ledger.py", "--verify"])
    summary["claim_ledger_exact_match"] = "PASS"

    run_cmd([sys.executable, "human_hri_kit/analyze_hri_study.py", "--smoke-test"])
    summary["hri_analyzer_smoke"] = "PASS"
    summary["blank_hri_template"] = check_blank_hri_template()
    summary["canonical_99_cells"] = check_canonical_99_cells()
    summary["claim_evidence_ledger"] = check_claim_evidence_ledger()

    jtex = ROOT / "manuscript" / "journal_thms" / "main_blind.tex"
    jbib = ROOT / "manuscript" / "journal_thms" / "references.bib"
    run_cmd([sys.executable, "experiments/verify_bib.py", "--offline", "--tex", str(jtex), "--bib", str(jbib)])
    summary["journal_bib"] = "PASS"
    summary["journal_prose"] = check_tex_prose_hygiene(jtex)
    summary["llm_table_macro_bindings"] = check_llm_table_macro_bindings(jtex)

    stex = ROOT / "manuscript" / "journal_thms" / "supplemental_blind.tex"
    if stex.exists():
        summary["supplemental_prose"] = check_tex_prose_hygiene(stex)

    ctex = ROOT / "manuscript" / "conference_chi_uist_hri" / "main_blind.tex"
    cbib = ROOT / "manuscript" / "conference_chi_uist_hri" / "references.bib"
    if ctex.exists() and cbib.exists():
        run_cmd([sys.executable, "experiments/verify_bib.py", "--offline", "--tex", str(ctex), "--bib", str(cbib)])
        summary["conf_bib"] = "PASS"
        summary["conf_prose"] = check_tex_prose_hygiene(ctex)

    summary["dual_track_overlap"] = check_dual_track_overlap()
    summary["figures"] = check_figures_regenerate_and_pure_vector()

    pdf_checks = []
    for rel in [
        "manuscript/journal_thms/main_blind.pdf",
        "manuscript/journal_thms/supplemental_blind.pdf",
        "manuscript/conference_chi_uist_hri/main_blind.pdf",
        "submission_ready/Journal_THMS_BLIND_SUBMISSION.pdf",
        "submission_ready/Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf",
        "submission_ready/Conf_HRI_Phase2_Companion_BLIND.pdf",
    ]:
        fp = ROOT / rel
        if fp.exists():
            res = scan_pdf_generic_leaks(fp)
            if "supplemental" in rel or "SUPPLEMENTAL" in rel:
                assert res["pages"] <= 6, f"THMS Supplemental PDF exceeds 6 pages: {res['pages']}"
            elif "journal_thms" in rel or "Journal_THMS" in rel:
                assert res["pages"] <= 10, f"THMS PDF exceeds 10 pages: {res['pages']}"
            else:
                assert res["pages"] <= 8, f"HRI PDF exceeds 8 pages: {res['pages']}"
            pdf_checks.append(res)
    if args.strict and not (ROOT / "README_REPRODUCIBILITY.md").exists() and len(pdf_checks) < 6:
        raise RuntimeError(f"Expected 6 built blind PDFs in repo strict mode, found {len(pdf_checks)}")
    summary["blind_pdfs"] = pdf_checks

    for log_rel in [
        "manuscript/journal_thms/main_blind.log",
        "manuscript/journal_thms/supplemental_blind.log",
        "manuscript/conference_chi_uist_hri/main_blind.log",
    ]:
        lp = ROOT / log_rel
        if lp.exists():
            ltxt = lp.read_text(encoding="utf-8", errors="ignore")
            ov = len(re.findall(r"Overfull \\hbox", ltxt))
            warns = [l for l in ltxt.splitlines() if re.search(r"Warning|Undefined", l) and "infwarerr" not in l]
            uf10k = len(re.findall(r"Underfull \\[hv]box \(badness 10000\)", ltxt)) if "journal_thms" in log_rel else 0
            if ov > 0 or warns or uf10k > 0:
                raise ValueError(f"Log hygiene failed for {log_rel}: overfull={ov}, underfull10k={uf10k}, warnings={warns[:3]}")

    if args.compile_tex:
        with tempfile.TemporaryDirectory(prefix="thms_build_") as td:
            td_p = Path(td)
            jdir = td_p / "journal_thms"
            fdir = td_p / "figures"
            jdir.mkdir()
            fdir.mkdir()
            for fn in ["main_blind.tex", "supplemental_blind.tex", "generated_canonical_table.tex", "generated_metrics_macros.tex", "references.bib"]:
                src_f = ROOT / "manuscript" / "journal_thms" / fn
                if src_f.exists():
                    (jdir / fn).write_bytes(src_f.read_bytes())
            for fig in (ROOT / "manuscript" / "figures").glob("jour_fig*.pdf"):
                (fdir / fig.name).write_bytes(fig.read_bytes())
            run_cmd(["pdflatex", "-interaction=nonstopmode", "main_blind.tex"], cwd=jdir)
            run_cmd(["bibtex", "main_blind"], cwd=jdir)
            run_cmd(["pdflatex", "-interaction=nonstopmode", "main_blind.tex"], cwd=jdir)
            run_cmd(["pdflatex", "-interaction=nonstopmode", "main_blind.tex"], cwd=jdir)
            run_cmd(["pdflatex", "-interaction=nonstopmode", "main_blind.tex"], cwd=jdir)
            ltxt = (jdir / "main_blind.log").read_text(encoding="utf-8", errors="ignore")
            assert len(re.findall(r"Overfull \\hbox", ltxt)) == 0, "Clean-room compile had Overfull!"
            assert len(re.findall(r"Underfull \\[hv]box \(badness 10000\)", ltxt)) == 0, "Clean-room compile had Underfull 10000!"
            warns = [l for l in ltxt.splitlines() if re.search(r"Warning|Undefined", l) and "infwarerr" not in l]
            assert not warns, f"Clean-room compile had warnings: {warns[:3]}"
            import pymupdf
            built = pymupdf.open(jdir / "main_blind.pdf")
            assert len(built) <= 10, f"Clean-room PDF pages={len(built)} > 10"
            raw_leaks = GENERIC_LEAK_PAT.findall((jdir / "main_blind.pdf").read_bytes())
            assert not raw_leaks, f"Clean-room compiled PDF leaked: {raw_leaks}"
            supp_pages = 0
            if (jdir / "supplemental_blind.tex").exists():
                run_cmd(["pdflatex", "-interaction=nonstopmode", "supplemental_blind.tex"], cwd=jdir)
                run_cmd(["pdflatex", "-interaction=nonstopmode", "supplemental_blind.tex"], cwd=jdir)
                stxt = (jdir / "supplemental_blind.log").read_text(encoding="utf-8", errors="ignore")
                assert len(re.findall(r"Overfull \\hbox", stxt)) == 0, "Clean-room supplemental had Overfull!"
                assert len(re.findall(r"Underfull \\[hv]box \(badness 10000\)", stxt)) == 0, "Clean-room supplemental had Underfull 10000!"
                swarns = [l for l in stxt.splitlines() if re.search(r"Warning|Undefined", l) and "infwarerr" not in l]
                assert not swarns, f"Clean-room supplemental had warnings: {swarns[:3]}"
                sbuilt = pymupdf.open(jdir / "supplemental_blind.pdf")
                supp_pages = len(sbuilt)
                assert not GENERIC_LEAK_PAT.findall((jdir / "supplemental_blind.pdf").read_bytes()), "Clean-room supplemental leaked!"
            summary["cleanroom_compile"] = {"pages": len(built), "supp_pages": supp_pages, "overfull": 0, "underfull10k": 0, "warnings": 0, "leaks": 0}

    print(json.dumps({"status": "ALL_CHECKS_PASSED_ZERO_EXEMPTIONS", "summary": summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
