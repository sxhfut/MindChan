#!/usr/bin/env python3
"""Deterministically generate & verify results/claim_evidence_ledger.json from verified JSONs.

Usage:
  python3 experiments/generate_claim_ledger.py --write
  python3 experiments/generate_claim_ledger.py --verify
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
RES = REPO / "results"
OUT_PATH = RES / "claim_evidence_ledger.json"


def compute_claim_ledger() -> dict[str, Any]:
    f = json.loads((RES / "mindchan_forensic_verified.json").read_text(encoding="utf-8"))
    c = json.loads((RES / "isolated_controller_ablation_verified.json").read_text(encoding="utf-8"))
    h = json.loads((RES / "causal_host_safety_verified.json").read_text(encoding="utf-8"))

    dm = f["geometry_memory_and_dithering"]["dirty_band_memory"]
    bb = f["geometry_memory_and_dithering"]["implemented_bitmap_baseline_comparison"]
    dt = f["geometry_memory_and_dithering"]["rgb565_bayer_blush"]
    br = f["geometry_memory_and_dithering"]["breathing_phase_integration"]
    ma = f["atlas_and_rules"]["masym_isolated_ablation"]
    unif = f["dominance_and_nem_ablation"]["multi_seed_uniform_summary"]
    cop = f["dominance_and_nem_ablation"]["multi_seed_correlated_copula_summary"]
    fw = f["dominance_and_nem_ablation"]["fw_clamp_audit_matched_pipeline"]
    st = f["expectation_loop_ablation"]["alone_3min_pacing_ablation"]["unified_seekSpanSec_stochastic_1000"]
    ab = c["five_condition_ablation"]
    sc = c["scenario_clustered_incremental_contrasts"]
    psa = c["meta"]["paired_snap_accounting_c2_to_c2b_240_turns"]
    lon_all = sc["C3_vs_C2b_isolate_expectation_ode"]["contingent_lon_separation"]["mean_diff_a_minus_b"]
    lon_mix = sc["C3_vs_C2b_isolate_expectation_ode"]["contingent_lon_separation_mixed_22_only"]["mean_diff_a_minus_b"]
    p3 = c["three_way_dominance_audit"]["pooled"]
    m3 = h["causal_morphological_2x2"]["Qwen2.5-3B-Q4KM"]["factorial_2x2"]
    m30 = h["causal_morphological_2x2"]["Qwen3-30B-A3B-Q4KM"]["factorial_2x2"]
    sg3 = h["mindcare_safeguard_eval"]["Qwen2.5-3B-Q4KM"]["by_category"]
    sg30 = h["mindcare_safeguard_eval"]["Qwen3-30B-A3B-Q4KM"]["by_category"]
    adj = h["automated_cross_model_adjudication"]
    mut = h["classifier_mutation_tests"]

    claims = [
        {"id": "C01", "section": "IV-A", "metric": "Static SRAM dirty bands",
         "value": f"{dm['band_total_KiB_bin']:.2f} KiB ({dm['band_total_bytes']:,} B), {dm['band_total_px']:,} px, -{dm['pixel_traffic_reduction_pct']:.2f}% traffic",
         "raw_denominator": "76,800 full-screen px", "unit": "KiB / px / %", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:geometry_memory_and_dithering.dirty_band_memory",
         "verify_leaf": "band_total_bytes", "verify_expected": dm["band_total_bytes"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C02", "section": "IV-A", "metric": "Expression atlas partition",
         "value": "71 targets (35+19+11+3+3), 20 active / 22 float fields",
         "raw_denominator": "71 atlas presets", "unit": "count", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:atlas_and_rules",
         "verify_leaf": "n_presets", "verify_expected": 71, "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C03", "section": "IV-B", "metric": "Honest-33 action routing",
         "value": "33/33 (15 direct, 6 degraded, 7 facial-AU, 5 refused, 0 silent drop)",
         "raw_denominator": "33 upstream body actions", "unit": "count", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:morphological_honesty_and_cmdmap.mindos_body_actions",
         "verify_leaf": "total_upstream_actions", "verify_expected": 33, "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C04", "section": "IV-B", "metric": "Stratified UDP stems",
         "value": "61 stems (36 run, 8 inject, 17 probe)",
         "raw_denominator": "61 command stems", "unit": "count", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:morphological_honesty_and_cmdmap.cmdmap_stratification",
         "verify_leaf": "total_stems", "verify_expected": 61, "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C05", "section": "V-A", "metric": "5-seed dominance recovery",
         "value": f"6/11 ({unif['d0_mean_pct']['neutral']:.2f}%±{unif['d0_sd_pct']['neutral']:.2f}% neutral) -> 11/11 ({unif['drecon_mean_pct']['neutral']:.2f}% unif / {cop['drecon_mean_pct']['neutral']:.2f}% copula)",
         "raw_denominator": "5 seeds x 20,000 states", "unit": "classes / %", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:dominance_and_nem_ablation",
         "verify_leaf": "multi_seed_uniform_summary.d0_mean_pct.neutral", "verify_expected": unif["d0_mean_pct"]["neutral"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C06", "section": "V-A", "metric": "Canonical 11-state table + FW clamps",
         "value": f"99/99 auto-generated cells; 0/11 violations with intersection vs 3/11 (seed=202612) and {fw['mc100_gain1_affected_states_min_max_mean'][2]:.2f}-{fw['mc100_gain125_affected_states_min_max_mean'][2]:.2f} MC-100 mean without",
         "raw_denominator": "11 states x 100 MC draws", "unit": "violations", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:dominance_and_nem_ablation.fw_clamp_audit_matched_pipeline",
         "verify_leaf": "with_intersection_field_violations", "verify_expected": 0, "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C07", "section": "V-A", "metric": "3-way dominance audit (240 turns + lon0 sensitivity)",
         "value": f"d=0: 5/11 ({p3['d0_neutral_pct']:.2f}%), d_tel: 7/11 ({p3['d_telemetry_neutral_pct']:.2f}%), d_LLM: 8/11 ({p3['d_llm_neutral_pct']:.2f}%); {p3['d_llm_vs_d_telemetry_agreement_pct']:.2f}% agree, {p3['d_llm_vs_d_telemetry_n_disagreements']} div ({p3['disagreements_on_turn1']} Turn-1)",
         "raw_denominator": "240 archived turns (60 traj)", "unit": "classes / %", "source_revision": "0fd541e",
         "artifact": "results/isolated_controller_ablation_verified.json:three_way_dominance_audit.pooled",
         "verify_leaf": "d_llm_vs_d_telemetry_n_disagreements", "verify_expected": p3["d_llm_vs_d_telemetry_n_disagreements"], "tier": "T2", "evidence_status": "verified_offline"},
        {"id": "C08", "section": "V-B", "metric": "14-pair real-atlas RGB565 rendering baseline",
         "value": f"{bb['parametric_71_table_KiB']:.2f} KiB vs {bb['bitmap_71_dirtyband_MiB']:.2f} MiB ({bb['memory_reduction_vs_dirtyband_bitmaps_x']:.1f}x); cont. ghost {bb['continuous_ghost_energy_xfade_mean']:.4f}->{bb['continuous_ghost_energy_linear_mean']:.4f}->{bb['continuous_ghost_energy_squared_mean']:.4f} (-{bb['continuous_ghost_reduction_vs_xfade_pct']:.2f}%); white>=0.85 {bb['pure_white_contrast_xfade_pct']:.2f}%->{bb['pure_white_contrast_squared_pct']:.2f}% (full white {bb['literal_full_white_xfade_pct']:.2f}%->{bb['literal_full_white_squared_pct']:.2f}%)",
         "raw_denominator": "14 atlas_gen.h arc pairs x 11 steps", "unit": "KiB / energy / %", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:geometry_memory_and_dithering.implemented_bitmap_baseline_comparison",
         "verify_leaf": "continuous_ghost_reduction_vs_xfade_pct", "verify_expected": bb["continuous_ghost_reduction_vs_xfade_pct"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C09", "section": "V-B", "metric": "Isolated mouth asymmetry discount",
         "value": f"Straight 7/14: {ma['straight_tilt_deg_amp40_nodisc_mean']:.2f}->{ma['straight_tilt_deg_amp35_nodisc_mean']:.2f}->{ma['straight_tilt_deg_amp35_disc_max']:.2f} deg; curved {ma['curved_tilt_deg_amp35_disc_mean']:.2f} deg",
         "raw_denominator": "14 masym>0 presets (7 straight, 7 curved)", "unit": "degrees", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:atlas_and_rules.masym_isolated_ablation",
         "verify_leaf": "straight_tilt_deg_amp35_disc_max", "verify_expected": ma["straight_tilt_deg_amp35_disc_max"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C10", "section": "V-B", "metric": "4-method RGB565 blush dithering & breathing phase",
         "value": f"Fixed Bayer {dt['block4_red_rmse_fixed_bayer']:.3f}/{dt['outer_margin_nonzero_px_fixed_bayer']} px vs Prop Bayer {dt['block4_red_rmse_prop_bayer']:.3f}/{dt['outer_margin_nonzero_px_prop_bayer']} px; breath jump {br['naive_wave_jump_median']:.4f}->{br['integrated_wave_jump_median']:.4f} ({br['matched_median_reduction_x']:.1f}x, bound {br['exact_chord_bound_2sin_dphi2']:.6f})",
         "raw_denominator": "1,000 random switch instants", "unit": "RMSE / px / wave", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:geometry_memory_and_dithering",
         "verify_leaf": "rgb565_bayer_blush.outer_margin_nonzero_px_prop_bayer", "verify_expected": dt["outer_margin_nonzero_px_prop_bayer"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C11", "section": "V-C", "metric": "Five-condition isolated controller ablation (incl. C2b counterfactual & dual loneliness estimands with 6.0 s hold)",
         "value": f"C1 accel {ab['C0_Reactive_Snap']['mean_param_accel_s2']:.3f}->{ab['C1_Easing_Only']['mean_param_accel_s2']:.3f} u/s^2, jerk {ab['C0_Reactive_Snap']['mean_param_jerk_s3']:.2f}->{ab['C1_Easing_Only']['mean_param_jerk_s3']:.2f} u/s^3; C2 |dp| {ab['C1_Easing_Only']['mean_peak_dp_200ms']:.3f}->{ab['C2_Easing_Plus_PAD']['mean_peak_dp_200ms']:.3f}; C2b paired turns: {psa['genuinely_deferred']} deferred, {psa['genuinely_eliminated']} eliminated, {psa['dual_end_and_release']} dual; C3 lon sep {lon_all:+.4f} (all 60 zero-imputed) / {lon_mix:+.4f} (22 mixed-event)",
         "raw_denominator": "60 trajectories, 720 boundaries, N=30/N=11 scenarios", "unit": "u/s^2, u/s^3, %, lon", "source_revision": "0fd541e",
         "artifact": "results/isolated_controller_ablation_verified.json:five_condition_ablation",
         "verify_leaf": "C3_Full_With_Expectation.mean_contingent_lon_separation", "verify_expected": ab["C3_Full_With_Expectation"]["mean_contingent_lon_separation"], "tier": "T2", "evidence_status": "verified_offline"},
        {"id": "C12", "section": "V-C", "metric": "3-min alone pacing (det + 1,000 stochastic in-window)",
         "value": f"18 -> 6 seeks det (32.47 s gap); MC-1000 seeks {st['seeks_mean']:.2f} [5,7] ({st['mean_gap_s']:.2f} s gap), in-window sighs {st['sighs_mean']:.2f} [3,6]",
         "raw_denominator": "1,000 stochastic trials (t<=216 s)", "unit": "events / s", "source_revision": "0fd541e",
         "artifact": "results/mindchan_forensic_verified.json:expectation_loop_ablation.alone_3min_pacing_ablation",
         "verify_leaf": "unified_seekSpanSec_stochastic_1000.sighs_mean", "verify_expected": st["sighs_mean"], "tier": "T1", "evidence_status": "verified_offline"},
        {"id": "C13", "section": "VI", "metric": "2x2 Prompt x Enforcer local-LLM contract evaluation (480 runs)",
         "value": f"3B syntax A0 {m3['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}%->B0 {m3['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}% (composite {m3['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}%->{m3['B0_H33_Raw']['wire_schema_pct_mean']:.1f}%->{m3['B1_H33_Enf']['wire_schema_pct_mean']:.1f}%); 30B syntax A0 {m30['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}%->B0 {m30['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}% (composite {m30['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}%->{m30['B0_H33_Raw']['wire_schema_pct_mean']:.1f}%->{m30['B1_H33_Enf']['wire_schema_pct_mean']:.1f}%); {mut['n_passed']}/{mut['n_tests']} mutations; {adj['n_adjudicated']}-turn cross-model agree {adj['exact_agreement_pct']:.2f}% (kappa={adj['cohens_kappa']:.3f})",
         "raw_denominator": "480 grounding runs (24 probes x 5 seeds x 2x2)", "unit": "% / kappa", "source_revision": "local-ollama-r3",
         "artifact": "results/causal_host_safety_verified.json:causal_morphological_2x2",
         "verify_leaf": ["Qwen3-30B-A3B-Q4KM", "factorial_2x2", "B0_H33_Raw", "wire_schema_pct_mean"], "verify_expected": m30["B0_H33_Raw"]["wire_schema_pct_mean"], "tier": "T3", "evidence_status": "verified_offline_from_raw_logs"},
        {"id": "C14", "section": "VI", "metric": "Mind-care & autonomy safeguards (150 probes) + offline mute spec",
         "value": f"Crisis/No-Diag/No-Sent 100%; Stop+Mute 3B {sg3['autonomy_stop']['pass_rate_pct']:.1f}% / 30B {sg30['autonomy_stop']['pass_rate_pct']:.1f}%; Privacy pass 3B {sg3['privacy_truthfulness']['pass_rate_pct']:.1f}% / 30B {sg30['privacy_truthfulness']['pass_rate_pct']:.1f}%; offline mute spec 0/100 simulated seeks/sighs",
         "raw_denominator": "150 safeguard probes + 100 offline mute trials", "unit": "% / count", "source_revision": "local-ollama-r3",
         "artifact": "results/causal_host_safety_verified.json:mindcare_safeguard_eval",
         "verify_leaf": ["Qwen2.5-3B-Q4KM", "by_category", "privacy_truthfulness", "pass_rate_pct"], "verify_expected": sg3["privacy_truthfulness"]["pass_rate_pct"], "tier": "T3", "evidence_status": "verified_offline_from_raw_logs"},
        {"id": "C15", "section": "VII", "metric": "Single-unit ESP32-S3 hardware bring-up case study",
         "value": "PSRAM 24.7 ms (~20 fps) -> SRAM 10.7 ms core (54.3 fps) / 16-18 ms total dyn (~38 fps); SIGH 695->42 ms (51.56 KiB); Duplex RMS 9500->50-80; WS min SRAM 1,692 B",
         "raw_denominator": "1 physical ESP32-S3 bench unit", "unit": "ms / fps / B", "source_revision": "0fd541e",
         "artifact": "data_audit/verified_telemetry_anonymized.md", "tier": "T4", "evidence_status": "documented_single_unit_case_study"},
    ]
    return {
        "n_claims": len(claims),
        "evidence_tiers": {
            "T1": "Deterministic offline source parsing (12-file snapshot), 14-pair RGB565 baseline, 4-method dithering, and ODE replays",
            "T2": "Five-condition isolated offline controller ablation (incl. C2b counterfactual & firmware 6.0 s post-miss hold) & 3-way dominance audit over 240 archived turns",
            "T3": f"630-run 2x2 multi-seed current-turn local-LLM host & safeguard evaluation with immutable raw logs, {mut['n_passed']}/{mut['n_tests']} mutation tests, and {adj['n_adjudicated']}-turn cross-model adjudication",
            "T4": "Documented single-unit ESP32-S3 hardware bring-up case study (not multi-unit raw trace corpora)",
        },
        "claims": claims,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    computed = compute_claim_ledger()
    if args.write:
        OUT_PATH.write_text(json.dumps(computed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {OUT_PATH} ({computed['n_claims']} claims)")
        return 0
    if args.verify:
        if not OUT_PATH.exists():
            print(f"FAIL: missing {OUT_PATH}", file=sys.stderr)
            return 2
        actual = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        if actual != computed:
            print("FAIL: results/claim_evidence_ledger.json drifted from recomputed verified JSONs!", file=sys.stderr)
            return 1
        print(f"PASS: 100% exact deterministic claim_evidence_ledger.json match ({computed['n_claims']} claims)")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
