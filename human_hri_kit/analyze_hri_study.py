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
import datetime
import hashlib
import json
import math
import re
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


def holm_bonferroni(p_values: list[float | None]) -> list[float | None]:
    """Exact Holm-Bonferroni step-down adjusted p-values preserving original order.
    Skips None (e.g., undefined parametric p on degenerate zero-variance contrasts)."""
    valid_idx = [i for i, p in enumerate(p_values) if p is not None and math.isfinite(p)]
    out: list[float | None] = [None] * len(p_values)
    if not valid_idx:
        return out
    m = len(valid_idx)
    valid_ps = [float(p_values[i]) for i in valid_idx]
    order = np.argsort(valid_ps)
    running_max = 0.0
    for rank, pos in enumerate(order):
        val = (m - rank) * valid_ps[pos]
        running_max = max(running_max, val)
        out[valid_idx[pos]] = float(min(1.0, running_max))
    return out


def paired_contrast_stats(a: np.ndarray, b: np.ndarray) -> dict[str, Any]:
    """Compute Wilcoxon signed-rank (tie-stabilized to 8 decimals), rank-biserial r,
    paired t, exact 1-df within-subject F = t^2, and Cohen's d_z with 95% CI."""
    diff = np.round(np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64), 8)
    n = len(diff)
    mean_d = float(np.mean(diff))
    sd_d = float(np.std(diff, ddof=1)) if n > 1 else 0.0
    se_d = sd_d / math.sqrt(n) if n > 0 else 0.0
    t_crit = float(stats.t.ppf(0.975, df=max(1, n - 1)))
    ci_lo = mean_d - t_crit * se_d
    ci_hi = mean_d + t_crit * se_d

    degenerate_const_nonzero = False
    t_stat: float | None
    p_t: float | None
    f_rm: float | None
    dz: float | None
    dz_ci: list[float] | None
    if sd_d > 1e-12:
        t_stat = mean_d / se_d
        p_t = float(2.0 * stats.t.sf(abs(t_stat), df=n - 1))
        f_rm = float(t_stat * t_stat)  # Exact 1-df balanced within-subject contrast F(1, n-1)
        dz = mean_d / sd_d
        se_dz = math.sqrt((1.0 / n) + (dz * dz) / max(1.0, 2.0 * (n - 1)))
        dz_ci = [round(dz - t_crit * se_dz, 3), round(dz + t_crit * se_dz, 3)]
    elif abs(mean_d) > 1e-12:
        # Constant nonzero difference across all subjects: parametric t/F/d_z undefined (sd=0).
        # Rely on Wilcoxon signed-rank test; omit from parametric Holm-Bonferroni adjustment.
        degenerate_const_nonzero = True
        t_stat, p_t, f_rm, dz, dz_ci = None, None, None, None, None
    else:
        t_stat, p_t, f_rm, dz = 0.0, 1.0, 0.0, 0.0
        dz_ci = [0.0, 0.0]

    nz = diff[np.abs(diff) > 1e-12]
    if len(nz) > 0:
        w_res = stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided")
        w_stat = float(w_res.statistic)
        p_w = float(w_res.pvalue)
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
        "paired_1df_within_subject_F": round(f_rm, 3) if f_rm is not None else None,
        "paired_t": round(t_stat, 3) if t_stat is not None else None,
        "paired_t_p": p_t,
        "cohens_dz": round(dz, 3) if dz is not None else None,
        "cohens_dz_ci95": dz_ci,
        "degenerate_constant_nonzero": degenerate_const_nonzero,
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
    range_errors: list[str] = []
    for pid in complete_pids:
        for cid, r in by_p[pid].items():
            for col, _lbl, (lo, hi) in metrics:
                v = float(r[col])
                if not math.isfinite(v) or not (lo <= v <= hi):
                    range_errors.append(f"{pid}/{cid}/{col}={v} outside [{lo},{hi}]")
    if range_errors:
        raise ValueError(f"Out-of-range metric values detected ({len(range_errors)}): {range_errors[:5]}")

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

    return cell_means, effects, []


IRB_PROTOCOL_RE = re.compile(r"^(?:IRB|REC|EC|HREC)-[A-Z0-9]{2,12}-(?:202[5-9]|203\d)-[A-Z0-9]{2,12}$")
IRB_DATE_RE = re.compile(r"^20(?:2[5-9]|3\d)-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])$")
FORBIDDEN_IRB_TOKENS = ("TEST", "FAKE", "DUMMY", "DEMO", "MOCK", "SAMPLE", "TBD", "PENDING", "NONE", "NULL", "XXX")
NON_BIO_MODE_TOKENS = ("NON_BIOLOGICAL", "SIMULATED", "SYNTHETIC", "SILICON", "IN_SILICO", "SMOKE", "MOCK", "LLM")


def _validate_irb_credentials(irb_protocol_id: str | None, irb_approval_date: str | None, study_mode: str | None) -> bool:
    """Validate strict institutional IRB credentials; reject test placeholders, invalid calendar dates, or conflicting modes."""
    if not irb_protocol_id:
        return False
    pid_up = irb_protocol_id.strip().upper()
    if any(tok in pid_up for tok in FORBIDDEN_IRB_TOKENS):
        raise ValueError(f"Rejected placeholder/test --irb-protocol-id={irb_protocol_id!r}.")
    if not IRB_PROTOCOL_RE.match(pid_up):
        raise ValueError(
            f"Invalid --irb-protocol-id={irb_protocol_id!r}; expected institutional format "
            "like 'IRB-INST-2026-0042' (regex: ^(IRB|REC|EC|HREC)-[A-Z0-9]{2,12}-(2025..2039)-[A-Z0-9]{2,12}$)."
        )
    if not irb_approval_date or not IRB_DATE_RE.match(irb_approval_date.strip()):
        raise ValueError(
            "Biological IRB verification requires explicit --irb-approval-date YYYY-MM-DD (2025-2039)."
        )
    try:
        parsed_date = datetime.date.fromisoformat(irb_approval_date.strip())
    except ValueError as exc:
        raise ValueError(f"Invalid calendar date --irb-approval-date={irb_approval_date!r}: {exc}") from exc
    if parsed_date > datetime.date.today():
        raise ValueError(
            f"Provenance lock violation: future --irb-approval-date={irb_approval_date!r} cannot certify collected data."
        )
    if study_mode:
        norm_mode = re.sub(r"[\s\-]+", "_", study_mode.strip().upper())
        if any(tok in norm_mode for tok in NON_BIO_MODE_TOKENS):
            raise ValueError(
                f"Provenance lock violation: conflicting --study-mode={study_mode!r} cannot be paired with --irb-protocol-id."
            )
    return True


def _row_outcome_hashes(rows: list[dict[str, Any]]) -> list[str]:
    """Per-row 8-hex-char outcome fingerprints (robust to single-cell edits or participant renaming)."""
    out = []
    for r in rows:
        tup = (
            str(r["condition_id"]).strip(),
            round(float(r["godspeed_animacy"]), 3),
            round(float(r["godspeed_anthropomorphism"]), 3),
            round(float(r["godspeed_likeability"]), 3),
            round(float(r["godspeed_safety"]), 3),
            round(float(r["pmh_honesty_score"]), 3),
            round(float(r["reciprocation_rate_6s"]), 3),
        )
        out.append(hashlib.sha256(json.dumps(tup).encode("utf-8")).hexdigest()[:8])
    return out


def _row_numeric_fingerprint(rows: list[dict[str, Any]]) -> str:
    """Order- and participant-ID-invariant SHA-256 fingerprint of outcome rows."""
    return hashlib.sha256(json.dumps(sorted(_row_outcome_hashes(rows))).encode("utf-8")).hexdigest()


# Per-row outcome hash blocklist for archived deprecated synthetic dataset + smoke generator
# (Catches even modified copies where 1..100 cells were altered and SP->P renamed!)
KNOWN_SYNTHETIC_ROW_HASHES: set[str] = set()
_DEPRECATED_SYNTH_PATH = Path(__file__).resolve().parent.parent / "results" / "silicon_persona_n36_hri_trials.csv"
if _DEPRECATED_SYNTH_PATH.exists():
    try:
        KNOWN_SYNTHETIC_ROW_HASHES.update(_row_outcome_hashes(load_csv_rows(_DEPRECATED_SYNTH_PATH)))
    except Exception:
        pass
try:
    KNOWN_SYNTHETIC_ROW_HASHES.update(_row_outcome_hashes(generate_synthetic_smoke_rows()))
except Exception:
    pass
# Embedded compact per-row hashes of results/silicon_persona_n36_hri_trials.csv (for clean-room ZIPs)
_EMBEDDED_ARCHIVED_SYNTH_ROW_HASHES: set[str] = {
    '01997bc2', '048c949a', '051bc94b', '05970a28', '07d63cb9', '09dde9c0', '0b11fd64', '0b383200',
    '0b52c9a6', '0bcd0862', '0d5018e0', '0da1f27e', '101908cb', '1077b5bb', '13120c5d', '166ddf08',
    '17fe7dc0', '1862a2df', '188743b2', '1a109e78', '1a9a5021', '27017e41', '282a5aa1', '2933e5e9',
    '2ba2001e', '2cc9015a', '2d4e0bee', '2d97a450', '2f38dea4', '2fd4c799', '3001a277', '32358223',
    '328047ae', '35429d7b', '36f5af2a', '392b8753', '3bc51a42', '3cd6afa7', '3e308140', '3edbb233',
    '41cbd5c4', '41f4249b', '42fa526e', '447b0cc0', '44a79ce7', '45a52e51', '45cfd15d', '45dc9b4d',
    '4771dbaa', '47813248', '4aed274f', '4da63c19', '4eb9d222', '4ecbc97a', '4fe47ce6', '512c4e19',
    '52197cf8', '566ec313', '57bbab95', '58031b85', '5b6ba3a8', '5ccc3de6', '60007205', '60a848a0',
    '60c83b4e', '60fa2c67', '61ac2db3', '630bf775', '634accee', '64adedc6', '68a97ec1', '6d59d7c5',
    '6e9b725b', '704fafe2', '73e38b49', '7571d744', '7659b77b', '779bf413', '78569a1e', '7a7b2677',
    '7b43cf4c', '7c14e85f', '807eaedb', '821f0565', '867fbdcc', '880c5735', '886fb4f2', '88c183bb',
    '8fda9b03', '91cbeb8c', '943c5dcb', '96211858', '9672abb3', '97177c64', '9774f7ff', '98b3822b',
    '98b51ffb', '9b90f783', '9be42841', 'a436911d', 'a65edf69', 'a8680881', 'a96117c3', 'afc50301',
    'b01ee78f', 'b05bafc5', 'b0784e84', 'b3e0e8d3', 'b679fbec', 'b8c3048d', 'b9026d96', 'ba585850',
    'bb2446f9', 'bd335aad', 'bd3f48cc', 'c2e5646e', 'c5a987ba', 'cb7e7e97', 'ccffdbf8', 'ce057c64',
    'ce603cc5', 'd2e6082a', 'd4f2dc87', 'd8161d87', 'ddfc6fb4', 'df72a5ff', 'e352d073', 'e50aceae',
    'e6111470', 'e8c7e0f8', 'eab5b289', 'eb01c285', 'ec60b9cf', 'ee5cb52d', 'eec5ba8d', 'efb8a611',
    'f377ff37', 'f43f3aaf', 'f50bea6c', 'f5472227', 'f6447fbc', 'fc3cc356', 'fd4f7825', 'fe425451',
}
KNOWN_SYNTHETIC_ROW_HASHES.update(_EMBEDDED_ARCHIVED_SYNTH_ROW_HASHES)


def analyze_rows(
    rows: list[dict[str, Any]],
    is_smoke: bool,
    study_mode: str | None = None,
    irb_protocol_id: str | None = None,
    irb_approval_date: str | None = None,
    source_filename: str | None = None,
) -> dict[str, Any]:
    # Strict schema, factor-label, duplicate-row, block-index, range, and Williams balance validation
    by_p: dict[str, dict[str, dict[str, Any]]] = {}
    seq_counts: dict[int, set[str]] = {1: set(), 2: set(), 3: set(), 4: set()}
    seen_blocks: dict[str, set[int]] = {}
    pid_seq: dict[str, int] = {}
    synthetic_signals: list[str] = []

    input_row_hashes = _row_outcome_hashes(rows)
    overlap_synth_rows = sum(1 for h in input_row_hashes if h in KNOWN_SYNTHETIC_ROW_HASHES)
    if rows and (overlap_synth_rows / len(rows)) >= 0.30:
        synthetic_signals.append(
            f"synthetic_row_overlap:{overlap_synth_rows}/{len(rows)}"
        )

    if source_filename:
        fn_low = source_filename.lower()
        if any(tok in fn_low for tok in ("silicon", "simulated", "synthetic", "smoke", "mock", "llm")):
            synthetic_signals.append(f"filename:{source_filename}")

    for row_num, r in enumerate(rows, start=1):
        pid = str(r["participant_id"]).strip()
        cid = str(r["condition_id"]).strip()
        morph = str(r["morphology"]).strip()
        exp = str(r["expectation"]).strip()
        seq = int(r["latin_order"])
        bidx = int(r["block_idx"])
        if seq not in WILLIAMS_SEQUENCES:
            raise ValueError(f"Row {row_num} ({pid}): invalid latin_order={seq}; must be in {{1,2,3,4}}.")
        if bidx not in (1, 2, 3, 4):
            raise ValueError(f"Row {row_num} ({pid}): invalid block_idx={bidx}; must be in {{1,2,3,4}}.")
        if cid not in COND_MAP:
            raise ValueError(f"Row {row_num} ({pid}): unknown condition_id={cid!r}.")
        exp_morph, exp_exp = COND_MAP[cid]
        if morph != exp_morph or exp != exp_exp:
            raise ValueError(
                f"Row {row_num} ({pid}): contradictory factor labels for {cid}: "
                f"got ({morph!r}, {exp!r}), expected ({exp_morph!r}, {exp_exp!r})."
            )
        expected_cid = WILLIAMS_SEQUENCES[seq][bidx - 1]
        if cid != expected_cid:
            raise ValueError(
                f"Row {row_num} ({pid}): sequence {seq} block {bidx} expects {expected_cid}, got {cid}."
            )
        # Validate NASA-TLX subscales and behavioral non-negativity
        for sub_col in REQUIRED_COLS[10:16]:
            sv_num = float(r[sub_col])
            if not math.isfinite(sv_num) or not (0.0 <= sv_num <= 100.0):
                raise ValueError(f"Row {row_num} ({pid}/{cid}): {sub_col}={sv_num} outside [0,100].")
        if float(r["touch_count"]) < 0 or float(r["mean_turn_gap_ms"]) < 0:
            raise ValueError(f"Row {row_num} ({pid}/{cid}): negative touch_count or mean_turn_gap_ms.")
        if cid in by_p.get(pid, {}):
            raise ValueError(f"Duplicate participant/condition row detected: ({pid}, {cid}).")
        if bidx in seen_blocks.get(pid, set()):
            raise ValueError(f"Duplicate participant/block_idx row detected: ({pid}, block {bidx}).")
        if pid in pid_seq and pid_seq[pid] != seq:
            raise ValueError(
                f"Row {row_num} ({pid}): participant changed latin_order from {pid_seq[pid]} to {seq}; "
                "each participant must belong to exactly one Williams sequence."
            )
        pid_seq[pid] = seq
        by_p.setdefault(pid, {})[cid] = r
        seen_blocks.setdefault(pid, set()).add(bidx)
        seq_counts[seq].add(pid)
        # Detect embedded non-biological metadata markers independent of participant_id prefix
        for k, v in r.items():
            sv = str(v).lower()
            if any(tok in k.lower() for tok in ("persona", "silicon", "model", "synthetic", "provenance")) and (
                sv != "collected_irb_physical_hri"
            ):
                synthetic_signals.append(f"row{row_num}:{k}")
            elif any(tok in sv for tok in ("silicon", "simulated", "non_biological", "gpt-", "llm", "in_silico", "synthetic")):
                synthetic_signals.append(f"row{row_num}:{k}")

    complete_pids = sorted(pid for pid, d in by_p.items() if set(d.keys()) == set(COND_MAP.keys()))
    incomplete_pids = sorted(pid for pid, d in by_p.items() if set(d.keys()) != set(COND_MAP.keys()))
    if incomplete_pids:
        raise ValueError(f"Incomplete participant sequences detected: {incomplete_pids[:5]}")
    if len(complete_pids) < 4:
        raise ValueError(f"Insufficient complete participants ({len(complete_pids)}). Need >= 4 (target N=36).")
    # Enforce exact balanced 4x4 Williams Latin Square assignment across sequences 1..4
    seq_lens = [len(seq_counts[s]) for s in (1, 2, 3, 4)]
    if min(seq_lens) < 1 or len(set(seq_lens)) != 1:
        raise ValueError(
            f"Unbalanced Williams Latin Square sequence counts {dict(zip((1,2,3,4), seq_lens))}; "
            "all 4 sequences must have equal non-zero participant counts."
        )

    cell_means, effects, range_warnings = _analyze_metric_block(by_p, complete_pids, PRIMARY_METRICS)

    # Detect degenerate zero-variance across all 4 cells of any primary scale (signature of deterministic mock data)
    zero_var_cells = [
        f"{col}/{cid}"
        for col, cdict in cell_means.items()
        for cid, stats_d in cdict.items()
        if stats_d["sd"] == 0.0
    ]

    # Hard provenance lock: biological IRB status requires validated institutional ID + approval date,
    # zero synthetic/silicon signals, zero conflicting --study-mode, and non-degenerate human variance.
    any_silicon_id = any(pid.upper().startswith("SP") for pid in complete_pids)
    has_synthetic_provenance = is_smoke or any_silicon_id or bool(synthetic_signals)
    irb_ok = _validate_irb_credentials(irb_protocol_id, irb_approval_date, study_mode) if irb_protocol_id else False

    # Closed-set provenance resolution: never echo arbitrary caller-supplied --study-mode text
    # into report headings or metadata. Reject unrecognized or misleading labels up front.
    norm_user_mode = re.sub(r"[\s\-]+", "_", study_mode.strip().upper()) if study_mode else ""
    user_explicit_non_bio = bool(norm_user_mode) and any(tok in norm_user_mode for tok in NON_BIO_MODE_TOKENS)
    user_explicit_irb = norm_user_mode == "COLLECTED_IRB_PHYSICAL_HRI"

    if is_smoke:
        resolved_mode = "SYNTHETIC_SMOKE_TEST_ONLY — NOT REAL HUMAN DATA"
    elif has_synthetic_provenance:
        if irb_protocol_id or (norm_user_mode and not user_explicit_non_bio):
            raise ValueError(
                f"Provenance lock violation: refusing to classify dataset with synthetic/silicon markers ({synthetic_signals[:3]}) "
                f"under --study-mode={study_mode!r} or --irb-protocol-id."
            )
        resolved_mode = "NON_BIOLOGICAL_SIMULATED_DATA — NOT REAL HUMAN DATA"
    elif irb_ok:
        if zero_var_cells:
            raise ValueError(
                f"Provenance lock violation: zero-variance primary cells {zero_var_cells[:4]} cannot be certified as biological human data."
            )
        if norm_user_mode and not user_explicit_irb:
            raise ValueError(
                f"Provenance lock violation: unrecognized --study-mode={study_mode!r} for IRB-verified input; "
                "omit --study-mode or pass 'COLLECTED_IRB_PHYSICAL_HRI'."
            )
        resolved_mode = f"COLLECTED_IRB_PHYSICAL_HRI ({irb_protocol_id}, approved {irb_approval_date})"
    else:
        if norm_user_mode and norm_user_mode not in ("UNVERIFIED_PROVENANCE", "UNVERIFIED_PROVENANCE_REQUIRES_IRB_PROTOCOL_ID") and not user_explicit_non_bio:
            raise ValueError(
                f"Provenance lock violation: --study-mode={study_mode!r} is rejected without valid --irb-protocol-id and --irb-approval-date."
            )
        resolved_mode = "UNVERIFIED_PROVENANCE_REQUIRES_IRB_PROTOCOL_ID"

    is_bio_verified = (not has_synthetic_provenance) and irb_ok and (not zero_var_cells)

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
            "is_biological_human_lab_data": is_bio_verified,
            "synthetic_marker_count": len(synthetic_signals),
            "zero_variance_cells": zero_var_cells,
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
        lines.append("| Outcome | Mean Diff (95% CI) | Wilcoxon $W$ | $p_{\\mathrm{Wilcoxon}}$ | $p_{\\mathrm{Holm}}$ | Paired $F(1,N-1)$ | Cohen's $d_z$ |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for col, _lbl, _b in PRIMARY_METRICS:
            r = report["effects"][fam_key][col]
            f_str = f"{r['paired_1df_within_subject_F']:.2f}" if r["paired_1df_within_subject_F"] is not None else "N/A (const)"
            dz_str = f"{r['cohens_dz']:+.2f}" if r["cohens_dz"] is not None else "N/A (const)"
            lines.append(
                f"| {r['label']} | {r['mean_diff']:+.3f} [{r['ci95_diff'][0]:+.3f}, {r['ci95_diff'][1]:+.3f}] "
                f"| {r['wilcoxon_W']:.1f} | {r['wilcoxon_p']:.4g} | **{r['wilcoxon_p_holm']:.4g}** "
                f"| {f_str} | {dz_str} |"
            )
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Analyze MindChan N=36 within-subjects physical HRI study.")
    ap.add_argument("--input", type=Path, default=None, help="Path to completed HRI CSV file")
    ap.add_argument("--smoke-test", action="store_true", help="Run in-memory synthetic N=36 verification test")
    ap.add_argument("--study-mode", type=str, default=None, help="Explicit study provenance stamp")
    ap.add_argument("--irb-protocol-id", type=str, default=None, help="Required institutional IRB approval ID (e.g., IRB-INST-2026-0042)")
    ap.add_argument("--irb-approval-date", type=str, default=None, help="Required institutional IRB approval date (YYYY-MM-DD)")
    ap.add_argument("--out-json", type=Path, default=None, help="Optional JSON output path")
    ap.add_argument("--out-md", type=Path, default=None, help="Optional Markdown summary output path")
    args = ap.parse_args()

    if args.smoke_test:
        rows = generate_synthetic_smoke_rows()
        report = analyze_rows(rows, is_smoke=True)
    elif args.input:
        rows = load_csv_rows(args.input)
        report = analyze_rows(
            rows,
            is_smoke=False,
            study_mode=args.study_mode,
            irb_protocol_id=args.irb_protocol_id,
            irb_approval_date=args.irb_approval_date,
            source_filename=args.input.name,
        )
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
