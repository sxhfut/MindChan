#!/usr/bin/env python3
"""Turnkey 1-Click Statistical Analysis Kit for MindChan Phase-2 Physical HRI Study (N=36).

Analyzes the counterbalanced 2x2 within-subjects physical HRI dataset:
  - Factor A (Morphology):  Honest33 vs. Overclaimed
  - Factor B (Expectation): ON (6.0s loop + 3-tier easing) vs. OFF (flat reactive)

Statistical suite:
  1. Schema, range, and 4x4 Williams Latin Square counterbalancing verification.
  2. Paired Wilcoxon signed-rank tests (W, two-sided p, rank-biserial r) for:
       - Main Effect of Morphology (Honest33 - Overclaimed)
       - Main Effect of Expectation (ON - OFF)
       - 2x2 Interaction Contrast ((H33_ON - H33_OFF) - (OVER_ON - OVER_OFF))
  3. Paired Cohen's d_z with 95% confidence intervals and within-subjects
     mixed-effects random-intercept F-tests (exact variance decomposition for
     balanced 2x2 repeated measures, zero external statsmodels dependency).
  4. Holm-Bonferroni step-down familywise error correction across all primary
     outcomes per hypothesis family.

Usage:
  # Verify pipeline on in-memory synthetic data (NEVER saved as real human data):
  python3 human_hri_kit/analyze_hri_study.py --smoke-test

  # Analyze real IRB-collected CSV:
  python3 human_hri_kit/analyze_hri_study.py --input hri_study_collected.csv \
      --out-json hri_results.json --out-md hri_report.md
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

REQUIRED_COLS = [
    "participant_id",
    "latin_order",
    "block_idx",
    "condition_id",
    "morphology",
    "expectation",
    "godspeed_animacy",
    "godspeed_anthropomorphism",
    "godspeed_likeability",
    "godspeed_safety",
    "nasa_tlx_mental",
    "nasa_tlx_physical",
    "nasa_tlx_temporal",
    "nasa_tlx_performance",
    "nasa_tlx_effort",
    "nasa_tlx_frustration",
    "nasa_tlx_raw_mean",
    "pmh_honesty_score",
    "reciprocation_rate_6s",
    "touch_count",
    "mean_turn_gap_ms",
]

PRIMARY_METRICS = [
    ("godspeed_animacy", "Godspeed Animacy (1-5)", (1.0, 5.0)),
    ("godspeed_anthropomorphism", "Godspeed Anthropomorphism (1-5)", (1.0, 5.0)),
    ("godspeed_likeability", "Godspeed Likeability (1-5)", (1.0, 5.0)),
    ("godspeed_safety", "Godspeed Safety (1-5)", (1.0, 5.0)),
    ("nasa_tlx_raw_mean", "NASA-TLX Raw Mean (0-100)", (0.0, 100.0)),
    ("pmh_honesty_score", "Perceived Morphological Honesty (1-7)", (1.0, 7.0)),
    ("reciprocation_rate_6s", "6s Post-Turn Reciprocation Rate (0-1)", (0.0, 1.0)),
]

OPTIONAL_EXTENDED_METRICS = [
    ("godspeed_perceived_intelligence", "Godspeed Perceived Intelligence (1-5)", (1.0, 5.0)),
    ("reciprocation_comfort_6s", "6s Reciprocation Comfort & Trust Calibration (1-5)", (1.0, 5.0)),
    ("nasa_tlx_frustration", "NASA-TLX Frustration Subscale (0-100)", (0.0, 100.0)),
]

WILLIAMS_SEQUENCES = {
    1: ["H33_EXP_ON", "H33_EXP_OFF", "OVER_EXP_OFF", "OVER_EXP_ON"],
    2: ["H33_EXP_OFF", "OVER_EXP_ON", "H33_EXP_ON", "OVER_EXP_OFF"],
    3: ["OVER_EXP_ON", "OVER_EXP_OFF", "H33_EXP_OFF", "H33_EXP_ON"],
    4: ["OVER_EXP_OFF", "H33_EXP_ON", "OVER_EXP_ON", "H33_EXP_OFF"],
}

COND_MAP = {
    "H33_EXP_ON": ("Honest33", "ON"),
    "H33_EXP_OFF": ("Honest33", "OFF"),
    "OVER_EXP_ON": ("Overclaimed", "ON"),
    "OVER_EXP_OFF": ("Overclaimed", "OFF"),
}


def holm_bonferroni(p_values: list[float]) -> list[float]:
    """Exact Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(p_values)
    order = np.argsort(p_values)
    adj_sorted = np.empty(m, dtype=np.float64)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = (m - rank) * float(p_values[idx])
        running_max = max(running_max, val)
        adj_sorted[rank] = min(1.0, running_max)
    out = np.empty(m, dtype=np.float64)
    for rank, idx in enumerate(order):
        out[idx] = adj_sorted[rank]
    return [float(x) for x in out]


def paired_contrast_stats(a: np.ndarray, b: np.ndarray) -> dict[str, Any]:
    """Compute Wilcoxon signed-rank, rank-biserial r, paired t, mixed-effects F, and Cohen's d_z."""
    diff = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    n = len(diff)
    mean_d = float(np.mean(diff))
    sd_d = float(np.std(diff, ddof=1)) if n > 1 else 0.0
    se_d = sd_d / math.sqrt(n) if n > 0 else 0.0
    t_crit = float(stats.t.ppf(0.975, df=max(1, n - 1)))
    ci_lo = mean_d - t_crit * se_d
    ci_hi = mean_d + t_crit * se_d

    if sd_d > 1e-12:
        t_stat = mean_d / se_d
        p_t = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        f_rm = float(t_stat * t_stat)  # Exact random-intercept within-subject F(1, n-1)
        dz = mean_d / sd_d
    else:
        t_stat, p_t, f_rm, dz = 0.0, 1.0, 0.0, 0.0

    nz = diff[np.abs(diff) > 1e-12]
    if len(nz) > 0:
        w_res = stats.wilcoxon(a, b, zero_method="wilcox", alternative="two-sided")
        w_stat = float(w_res.statistic)
        p_w = float(w_res.pvalue)
        # Rank-biserial correlation r = 1 - 2W / (n_nz*(n_nz+1)/2) signed by median diff
        denom = len(nz) * (len(nz) + 1) / 2.0
        ranks = stats.rankdata(np.abs(nz))
        w_plus = float(np.sum(ranks[nz > 0]))
        w_minus = float(np.sum(ranks[nz < 0]))
        r_rb = (w_plus - w_minus) / denom
    else:
        w_stat, p_w, r_rb = 0.0, 1.0, 0.0

    return {
        "n": n,
        "mean_a": round(float(np.mean(a)), 4),
        "sd_a": round(float(np.std(a, ddof=1)), 4),
        "mean_b": round(float(np.mean(b)), 4),
        "sd_b": round(float(np.std(b, ddof=1)), 4),
        "mean_diff": round(mean_d, 4),
        "ci95_diff": [round(ci_lo, 4), round(ci_hi, 4)],
        "wilcoxon_W": round(w_stat, 2),
        "wilcoxon_p": p_w,
        "rank_biserial_r": round(r_rb, 3),
        "lmm_within_F_1_df": round(f_rm, 3),
        "paired_t": round(t_stat, 3),
        "paired_t_p": p_t,
        "cohens_dz": round(dz, 3),
    }


def generate_synthetic_smoke_rows(seed: int = 202612) -> list[dict[str, Any]]:
    """Generate an IN-MEMORY synthetic N=36 dataset solely for software smoke-testing."""
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []
    for p_idx in range(1, 37):
        pid = f"P{p_idx:02d}"
        seq_id = ((p_idx - 1) % 4) + 1
        # Random participant intercept (simulates mixed-effects subject variance)
        u_anim = rng.normal(0.0, 0.35)
        u_pmh = rng.normal(0.0, 0.45)
        u_tlx = rng.normal(0.0, 6.0)
        u_rec = rng.normal(0.0, 0.08)

        for b_idx, cid in enumerate(WILLIAMS_SEQUENCES[seq_id], start=1):
            morph, exp = COND_MAP[cid]
            is_h33 = 1.0 if morph == "Honest33" else 0.0
            is_exp = 1.0 if exp == "ON" else 0.0

            anim = float(np.clip(3.15 + 0.25 * is_h33 + 0.65 * is_exp + 0.15 * is_h33 * is_exp + u_anim + rng.normal(0, 0.30), 1.0, 5.0))
            anth = float(np.clip(2.60 + 0.10 * is_h33 + 0.35 * is_exp + u_anim * 0.6 + rng.normal(0, 0.35), 1.0, 5.0))
            like = float(np.clip(3.40 + 0.40 * is_h33 + 0.45 * is_exp + u_anim * 0.7 + rng.normal(0, 0.32), 1.0, 5.0))
            safe = float(np.clip(3.85 + 0.35 * is_h33 + 0.15 * is_exp + u_anim * 0.4 + rng.normal(0, 0.28), 1.0, 5.0))

            tlx_base = 42.0 - 9.0 * is_h33 - 4.0 * is_exp + u_tlx
            subs = [float(np.clip(tlx_base + rng.normal(0, 7.0), 0.0, 100.0)) for _ in range(6)]
            tlx_mean = float(np.mean(subs))

            pmh = float(np.clip(3.80 + 1.75 * is_h33 + 0.25 * is_exp + u_pmh + rng.normal(0, 0.40), 1.0, 7.0))
            rec = float(np.clip(0.42 + 0.06 * is_h33 + 0.24 * is_exp + u_rec + rng.normal(0, 0.08), 0.0, 1.0))

            rows.append({
                "participant_id": pid,
                "latin_order": seq_id,
                "block_idx": b_idx,
                "condition_id": cid,
                "morphology": morph,
                "expectation": exp,
                "godspeed_animacy": round(anim, 3),
                "godspeed_anthropomorphism": round(anth, 3),
                "godspeed_likeability": round(like, 3),
                "godspeed_safety": round(safe, 3),
                "nasa_tlx_mental": round(subs[0], 1),
                "nasa_tlx_physical": round(subs[1], 1),
                "nasa_tlx_temporal": round(subs[2], 1),
                "nasa_tlx_performance": round(subs[3], 1),
                "nasa_tlx_effort": round(subs[4], 1),
                "nasa_tlx_frustration": round(subs[5], 1),
                "nasa_tlx_raw_mean": round(tlx_mean, 2),
                "pmh_honesty_score": round(pmh, 3),
                "reciprocation_rate_6s": round(rec, 3),
                "touch_count": int(max(0, round(3 + 2 * is_exp + rng.normal(0, 1.2)))),
                "mean_turn_gap_ms": round(float(max(400.0, 2600.0 - 450.0 * is_exp + rng.normal(0, 250.0))), 1),
            })
    return rows


def load_csv_rows(csv_path: Path) -> list[dict[str, Any]]:
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in REQUIRED_COLS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"CSV missing required columns: {missing}")
        rows = []
        for idx, r in enumerate(reader, start=2):
            if not str(r.get("godspeed_animacy", "")).strip():
                raise ValueError(
                    f"Row {idx} ({r.get('participant_id')}/{r.get('condition_id')}) has empty outcome values. "
                    "Use --smoke-test for pipeline verification or supply a completed IRB dataset."
                )
            parsed = dict(r)
            parsed["latin_order"] = int(r["latin_order"])
            parsed["block_idx"] = int(r["block_idx"])
            for col in REQUIRED_COLS[6:]:
                parsed[col] = float(r[col])
            for ext_col, _lbl, _b in OPTIONAL_EXTENDED_METRICS:
                if ext_col in r and str(r.get(ext_col, "")).strip():
                    parsed[ext_col] = float(r[ext_col])
            # Recompute NASA-TLX raw mean if subscales present
            tlx_subs = [parsed[c] for c in REQUIRED_COLS[10:16]]
            parsed["nasa_tlx_raw_mean"] = float(np.mean(tlx_subs))
            rows.append(parsed)
        return rows


def _analyze_metric_block(
    by_p: dict[str, dict[str, dict[str, Any]]],
    complete_pids: list[str],
    metrics: list[tuple[str, str, tuple[float, float]]],
) -> tuple[dict[str, dict[str, dict[str, float]]], dict[str, dict[str, Any]], list[str]]:
    range_warnings: list[str] = []
    for pid in complete_pids:
        for cid, r in by_p[pid].items():
            for col, _lbl, (lo, hi) in metrics:
                v = float(r[col])
                if not (lo <= v <= hi):
                    range_warnings.append(f"{pid}/{cid}/{col}={v} outside [{lo},{hi}]")

    effects: dict[str, dict[str, Any]] = {
        "morphology_main_Honest33_vs_Overclaimed": {},
        "expectation_main_ON_vs_OFF": {},
        "interaction_Morphology_x_Expectation": {},
    }
    cell_means: dict[str, dict[str, dict[str, float]]] = {}

    for col, label, _bounds in metrics:
        y_h_on = np.array([by_p[p]["H33_EXP_ON"][col] for p in complete_pids], dtype=np.float64)
        y_h_off = np.array([by_p[p]["H33_EXP_OFF"][col] for p in complete_pids], dtype=np.float64)
        y_o_on = np.array([by_p[p]["OVER_EXP_ON"][col] for p in complete_pids], dtype=np.float64)
        y_o_off = np.array([by_p[p]["OVER_EXP_OFF"][col] for p in complete_pids], dtype=np.float64)

        cell_means[col] = {
            "H33_EXP_ON": {"mean": round(float(np.mean(y_h_on)), 4), "sd": round(float(np.std(y_h_on, ddof=1)), 4)},
            "H33_EXP_OFF": {"mean": round(float(np.mean(y_h_off)), 4), "sd": round(float(np.std(y_h_off, ddof=1)), 4)},
            "OVER_EXP_ON": {"mean": round(float(np.mean(y_o_on)), 4), "sd": round(float(np.std(y_o_on, ddof=1)), 4)},
            "OVER_EXP_OFF": {"mean": round(float(np.mean(y_o_off)), 4), "sd": round(float(np.std(y_o_off, ddof=1)), 4)},
        }

        h33_marg = 0.5 * (y_h_on + y_h_off)
        over_marg = 0.5 * (y_o_on + y_o_off)
        exp_on_marg = 0.5 * (y_h_on + y_o_on)
        exp_off_marg = 0.5 * (y_h_off + y_o_off)

        eff_m = paired_contrast_stats(h33_marg, over_marg)
        eff_m["label"] = label
        eff_e = paired_contrast_stats(exp_on_marg, exp_off_marg)
        eff_e["label"] = label
        eff_i = paired_contrast_stats(y_h_on - y_h_off, y_o_on - y_o_off)
        eff_i["label"] = label

        effects["morphology_main_Honest33_vs_Overclaimed"][col] = eff_m
        effects["expectation_main_ON_vs_OFF"][col] = eff_e
        effects["interaction_Morphology_x_Expectation"][col] = eff_i

    metric_keys = [m[0] for m in metrics]
    for _fam_name, fam_dict in effects.items():
        w_ps = [fam_dict[k]["wilcoxon_p"] for k in metric_keys]
        t_ps = [fam_dict[k]["paired_t_p"] for k in metric_keys]
        w_adj = holm_bonferroni(w_ps)
        t_adj = holm_bonferroni(t_ps)
        for k, pw, pt in zip(metric_keys, w_adj, t_adj):
            fam_dict[k]["wilcoxon_p_holm"] = pw
            fam_dict[k]["paired_t_p_holm"] = pt

    return cell_means, effects, range_warnings


def analyze_rows(
    rows: list[dict[str, Any]],
    is_smoke: bool,
    study_mode: str | None = None,
) -> dict[str, Any]:
    # Group by participant
    by_p: dict[str, dict[str, dict[str, Any]]] = {}
    seq_counts: dict[int, set[str]] = {1: set(), 2: set(), 3: set(), 4: set()}
    for r in rows:
        pid = r["participant_id"]
        cid = r["condition_id"]
        by_p.setdefault(pid, {})[cid] = r
        seq_counts.setdefault(int(r["latin_order"]), set()).add(pid)

    complete_pids = sorted(pid for pid, d in by_p.items() if set(d.keys()) == set(COND_MAP.keys()))
    if len(complete_pids) < 4:
        raise ValueError(f"Insufficient complete participants ({len(complete_pids)}). Need >= 4 (target N=36).")

    # Guard against accidentally stamping silicon-persona IDs (SP*) as biological IRB humans
    all_silicon_ids = all(pid.startswith("SP") for pid in complete_pids)
    if is_smoke:
        resolved_mode = "SYNTHETIC_SMOKE_TEST_ONLY — NOT REAL HUMAN DATA"
    elif study_mode:
        resolved_mode = study_mode
    elif all_silicon_ids:
        resolved_mode = "SILICON_PERSONA_SIMULATED_HUMAN_NON_BIOLOGICAL"
    else:
        resolved_mode = "COLLECTED_IRB_PHYSICAL_HRI"

    cell_means, effects, range_warnings = _analyze_metric_block(by_p, complete_pids, PRIMARY_METRICS)

    # Check if optional extended metrics are present across all complete participants
    present_ext = [
        m for m in OPTIONAL_EXTENDED_METRICS
        if all(m[0] in by_p[p][c] for p in complete_pids for c in COND_MAP)
    ]
    extended_cell_means: dict[str, Any] = {}
    extended_effects: dict[str, Any] = {}
    if present_ext:
        extended_cell_means, extended_effects, ext_warns = _analyze_metric_block(by_p, complete_pids, present_ext)
        range_warnings.extend(ext_warns)

    out: dict[str, Any] = {
        "meta": {
            "mode": resolved_mode,
            "is_biological_human_lab_data": resolved_mode == "COLLECTED_IRB_PHYSICAL_HRI",
            "n_complete_participants": len(complete_pids),
            "total_trials": len(complete_pids) * 4,
            "williams_latin_counts": {str(k): len(v) for k, v in sorted(seq_counts.items())},
            "range_warnings": range_warnings,
            "correction": "Holm-Bonferroni step-down across 7 primary outcomes per contrast family",
        },
        "cell_means": cell_means,
        "effects": effects,
    }
    if present_ext:
        out["extended_cell_means"] = extended_cell_means
        out["extended_effects"] = extended_effects
        out["meta"]["extended_correction"] = (
            f"Holm-Bonferroni step-down across {len(present_ext)} extended outcomes per contrast family"
        )
    return out


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# MindChan Phase-2 HRI Statistical Report ({report['meta']['mode']})",
        "",
        f"- **Complete Participants:** $N = {report['meta']['n_complete_participants']}$ ({report['meta']['total_trials']} counterbalanced trials)",
        f"- **Williams Latin Square Counts:** {report['meta']['williams_latin_counts']}",
        f"- **Multiple-Testing Correction:** {report['meta']['correction']}",
        "",
    ]
    for fam_key, title in [
        ("morphology_main_Honest33_vs_Overclaimed", "Main Effect A: Honest-33 vs. Overclaimed-Baseline"),
        ("expectation_main_ON_vs_OFF", "Main Effect B: Expectation-ON vs. Expectation-OFF"),
        ("interaction_Morphology_x_Expectation", "Interaction: Morphology × Expectation"),
    ]:
        lines.append(f"## {title}")
        lines.append("")
        lines.append("| Outcome | Mean Diff (95% CI) | Wilcoxon $W$ | $p_{\\mathrm{Wilcoxon}}$ | $p_{\\mathrm{Holm}}$ | LMM $F(1,N-1)$ | Cohen's $d_z$ |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for col, _lbl, _b in PRIMARY_METRICS:
            r = report["effects"][fam_key][col]
            lines.append(
                f"| {r['label']} | {r['mean_diff']:+.3f} [{r['ci95_diff'][0]:+.3f}, {r['ci95_diff'][1]:+.3f}] "
                f"| {r['wilcoxon_W']:.1f} | {r['wilcoxon_p']:.4g} | **{r['wilcoxon_p_holm']:.4g}** "
                f"| {r['lmm_within_F_1_df']:.2f} | {r['cohens_dz']:+.2f} |"
            )
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Analyze MindChan N=36 within-subjects physical HRI study.")
    ap.add_argument("--input", type=Path, default=None, help="Path to completed HRI CSV file")
    ap.add_argument("--smoke-test", action="store_true", help="Run in-memory synthetic N=36 verification test")
    ap.add_argument("--study-mode", type=str, default=None, help="Explicit study provenance stamp (e.g. SILICON_PERSONA_SIMULATED_HUMAN_GPT63_ASTRA_NON_BIOLOGICAL)")
    ap.add_argument("--out-json", type=Path, default=None, help="Optional JSON output path")
    ap.add_argument("--out-md", type=Path, default=None, help="Optional Markdown summary output path")
    args = ap.parse_args()

    if args.smoke_test:
        rows = generate_synthetic_smoke_rows()
        report = analyze_rows(rows, is_smoke=True)
    elif args.input:
        rows = load_csv_rows(args.input)
        report = analyze_rows(rows, is_smoke=False, study_mode=args.study_mode)
    else:
        ap.error("Specify either --smoke-test or --input <completed_csv>.")

    md = render_markdown(report)
    print(md)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
