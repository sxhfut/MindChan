#!/usr/bin/env python3
"""Auto-generate manuscript/journal_thms/generated_metrics_macros.tex directly from
the three verified JSON artifacts so zero numbers, CIs, or p-values are hand-typed.

Usage:
  python3 experiments/generate_manuscript_macros.py --write
  python3 experiments/generate_manuscript_macros.py --verify
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
RES = REPO / "results"
OUT_TEX = REPO / "manuscript" / "journal_thms" / "generated_metrics_macros.tex"


def fmt_sci_tex(p: float) -> str:
    """Format p-value cleanly for LaTeX math mode (e.g. 1.86\\times 10^{-9} or 0.0029)."""
    if p >= 0.001:
        return f"{p:.4f}" if p < 0.01 else f"{p:.3f}"
    exp = int(math.floor(math.log10(p)))
    mant = p / (10.0 ** exp)
    return f"{mant:.2f}\\times 10^{{{exp}}}"


def build_macros() -> str:
    f = json.loads((RES / "mindchan_forensic_verified.json").read_text(encoding="utf-8"))
    c = json.loads((RES / "isolated_controller_ablation_verified.json").read_text(encoding="utf-8"))
    h = json.loads((RES / "causal_host_safety_verified.json").read_text(encoding="utf-8"))

    # --- Tier T1: Forensic & Rendering ---
    dm = f["geometry_memory_and_dithering"]["dirty_band_memory"]
    bb = f["geometry_memory_and_dithering"]["implemented_bitmap_baseline_comparison"]
    dt = f["geometry_memory_and_dithering"]["rgb565_bayer_blush"]
    br = f["geometry_memory_and_dithering"]["breathing_phase_integration"]
    ma = f["atlas_and_rules"]["masym_isolated_ablation"]
    unif = f["dominance_and_nem_ablation"]["multi_seed_uniform_summary"]
    cop = f["dominance_and_nem_ablation"]["multi_seed_correlated_copula_summary"]
    fw = f["dominance_and_nem_ablation"]["fw_clamp_audit_matched_pipeline"]
    alone = f["expectation_loop_ablation"]["alone_3min_pacing_ablation"]
    st = alone["unified_seekSpanSec_stochastic_1000"]
    back = f["expectation_loop_ablation"]["attended_miss_backlog_ablation"]["fixed_advance_lastLonMs"]
    exp_var = f["expectation_loop_ablation"]["variants"]["full_mindchan"]

    # --- Tier T2: 5-Condition Ablation & 3-Way Dominance ---
    ab = c["five_condition_ablation"]
    sc = c["scenario_clustered_incremental_contrasts"]
    p3 = c["three_way_dominance_audit"]["pooled"]
    lon_sens = c["three_way_dominance_audit"]["init_loneliness_sensitivity"]
    ts = c["parameter_sensitivity"]["tau_scale"]
    tp = c["meta"]["timing_provenance_240_turns"]

    # --- Tier T3: 2x2 Causal LLM & Safeguards ---
    m3 = h["causal_morphological_2x2"]["Qwen2.5-3B-Q4KM"]
    m30 = h["causal_morphological_2x2"]["Qwen3-30B-A3B-Q4KM"]
    sg3 = h["mindcare_safeguard_eval"]["Qwen2.5-3B-Q4KM"]
    sg30 = h["mindcare_safeguard_eval"]["Qwen3-30B-A3B-Q4KM"]
    adj = h["automated_cross_model_adjudication"]
    mut = h["classifier_mutation_tests"]

    # Derived exact unrounded ratios from JSON (zero intermediate double-rounding!)
    er = c["meta"]["exact_unrounded_ratios"]
    psa = c["meta"]["paired_snap_accounting_c2_to_c2b_240_turns"]
    mixed_lon = sc["C3_vs_C2b_isolate_expectation_ode"]["contingent_lon_separation_mixed_22_only"]
    accel_ratio = er["accel_ratio_c0_over_c1"]
    jerk_ratio = er["jerk_ratio_c0_over_c1"]
    dp_ratio = er["dp_ratio_c1_over_c2"]
    speckle_cut_pct = 100.0 * (
        dt["outer_margin_nonzero_px_fixed_bayer"] - dt["outer_margin_nonzero_px_prop_bayer"]
    ) / dt["outer_margin_nonzero_px_fixed_bayer"]

    macros: list[tuple[str, str]] = [
        # Memory & Rendering (T1)
        ("DirtyBandKiB", f"{dm['band_total_KiB_bin']:.2f}"),
        ("DirtyBandTrafficCutPct", f"{dm['pixel_traffic_reduction_pct']:.2f}"),
        ("ParamTableKiB", f"{bb['parametric_71_table_KiB']:.2f}"),
        ("ParamTableBytes", f"{bb['parametric_71_table_bytes']:,}"),
        ("BitmapDirtyMiB", f"{bb['bitmap_71_dirtyband_MiB']:.2f}"),
        ("BitmapFullMiB", f"{bb['bitmap_71_fullscreen_MiB']:.2f}"),
        ("MemRedDirtyX", f"{bb['memory_reduction_vs_dirtyband_bitmaps_x']:.1f}"),
        ("MemRedFullX", f"{bb['memory_reduction_vs_fullscreen_bitmaps_x']:,.1f}"),
        ("GhostContXfade", f"{bb['continuous_ghost_energy_xfade_mean']:.4f}"),
        ("GhostContXfadeSD", f"{bb['continuous_ghost_energy_xfade_sd']:.4f}"),
        ("GhostContLin", f"{bb['continuous_ghost_energy_linear_mean']:.4f}"),
        ("GhostContSq", f"{bb['continuous_ghost_energy_squared_mean']:.4f}"),
        ("GhostContSqSD", f"{bb['continuous_ghost_energy_squared_sd']:.4f}"),
        ("GhostContRedXfadePct", f"{bb['continuous_ghost_reduction_vs_xfade_pct']:.2f}"),
        ("GhostContRedLinPct", f"{bb['continuous_ghost_reduction_vs_linear_pct']:.2f}"),
        ("WhiteContrastXfadePct", f"{bb['pure_white_contrast_xfade_pct']:.2f}"),
        ("WhiteContrastSqPct", f"{bb['pure_white_contrast_squared_pct']:.2f}"),
        ("LiteralWhiteXfadePct", f"{bb['literal_full_white_xfade_pct']:.2f}"),
        ("LiteralWhiteSqPct", f"{bb['literal_full_white_squared_pct']:.2f}"),
        ("GhostThrZeroOneFiveXfade", f"{bb['threshold_sensitivity_14pairs']['0.15']['xfade']:.4f}"),
        ("GhostThrZeroOneFiveSq", f"{bb['threshold_sensitivity_14pairs']['0.15']['squared']:.4f}"),
        ("GhostThrZeroFiveZeroXfade", f"{bb['threshold_sensitivity_14pairs']['0.5']['xfade']:.4f}"),
        ("GhostThrZeroFiveZeroSq", f"{bb['threshold_sensitivity_14pairs']['0.5']['squared']:.4f}"),
        # Mouth asymmetry
        ("MasymAmpFourZero", f"{ma['straight_tilt_deg_amp40_nodisc_mean']:.2f}"),
        ("MasymAmpThreeFive", f"{ma['straight_tilt_deg_amp35_nodisc_mean']:.2f}"),
        ("MasymDiscStraight", f"{ma['straight_tilt_deg_amp35_disc_max']:.2f}"),
        ("MasymDiscCurved", f"{ma['curved_tilt_deg_amp35_disc_mean']:.2f}"),
        # Dithering (all 4 methods)
        ("DitherRedLegacy", f"{dt['block4_red_rmse_legacy_shift3']:.3f}"),
        ("DitherRedNoDith", f"{dt['block4_red_rmse_nodither_8bit']:.3f}"),
        ("DitherRedFixed", f"{dt['block4_red_rmse_fixed_bayer']:.3f}"),
        ("DitherRedProp", f"{dt['block4_red_rmse_prop_bayer']:.3f}"),
        ("DitherRgbLegacy", f"{dt['block4_rgb_rmse_legacy_shift3']:.3f}"),
        ("DitherRgbNoDith", f"{dt['block4_rgb_rmse_nodither_8bit']:.3f}"),
        ("DitherRgbFixed", f"{dt['block4_rgb_rmse_fixed_bayer']:.3f}"),
        ("DitherRgbProp", f"{dt['block4_rgb_rmse_prop_bayer']:.3f}"),
        ("DitherSpeckleLegacy", f"{dt['outer_margin_nonzero_px_legacy_shift3']}"),
        ("DitherSpeckleNoDith", f"{dt['outer_margin_nonzero_px_nodither_8bit']}"),
        ("DitherSpeckleFixed", f"{dt['outer_margin_nonzero_px_fixed_bayer']}"),
        ("DitherSpeckleProp", f"{dt['outer_margin_nonzero_px_prop_bayer']}"),
        ("DitherSpeckleCutPct", f"{speckle_cut_pct:.1f}"),
        # Breathing phase continuity
        ("BreathNaiveMed", f"{br['naive_wave_jump_median']:.4f}"),
        ("BreathNaivePninetyfive", f"{br['naive_wave_jump_p95']:.4f}"),
        ("BreathNaiveMax", f"{br['naive_wave_jump_max']:.4f}"),
        ("BreathIntegMed", f"{br['integrated_wave_jump_median']:.4f}"),
        ("BreathIntegBound", f"{br['exact_chord_bound_2sin_dphi2']:.6f}"),
        ("BreathRedMedX", f"{br['matched_median_reduction_x']:.1f}"),
        ("BreathRedMaxX", f"{br['matched_max_reduction_x']:.1f}"),
        # Dominance 5-seed + Clamps (T1)
        ("DomUnifDzeroNeutMean", f"{unif['d0_mean_pct']['neutral']:.2f}"),
        ("DomUnifDzeroNeutSD", f"{unif['d0_sd_pct']['neutral']:.2f}"),
        ("DomUnifDtelNeutMean", f"{unif['drecon_mean_pct']['neutral']:.2f}"),
        ("DomUnifDtelNeutSD", f"{unif['drecon_sd_pct']['neutral']:.2f}"),
        ("DomCopDtelNeutMean", f"{cop['drecon_mean_pct']['neutral']:.2f}"),
        ("DomCopDtelNeutSD", f"{cop['drecon_sd_pct']['neutral']:.2f}"),
        ("DomCopAnx", f"{cop['drecon_mean_pct']['anxiety']:.2f}"),
        ("DomCopFear", f"{cop['drecon_mean_pct']['fear']:.2f}"),
        ("DomCopAnger", f"{cop['drecon_mean_pct']['anger']:.2f}"),
        ("DomCopDisg", f"{cop['drecon_mean_pct']['disgust']:.2f}"),
        ("DomCopCont", f"{cop['drecon_mean_pct']['contempt']:.2f}"),
        ("ClampGainOneSad", f"{fw['without_intersection_gain1_matrix']['sadness'][0]['unintersected_val']:.4f}"),
        ("ClampGainOneDisg", f"{fw['without_intersection_gain1_matrix']['disgust'][0]['unintersected_val']:.4f}"),
        ("ClampGainOneCont", f"{fw['without_intersection_gain1_matrix']['contempt'][0]['unintersected_val']:.4f}"),
        ("ClampGainOneTwoFiveSad", f"{fw['without_intersection_gain125_matrix']['sadness'][0]['unintersected_val']:.4f}"),
        ("ClampGainOneTwoFiveDisg", f"{fw['without_intersection_gain125_matrix']['disgust'][0]['unintersected_val']:.4f}"),
        ("ClampGainOneTwoFiveCont", f"{fw['without_intersection_gain125_matrix']['contempt'][0]['unintersected_val']:.4f}"),
        ("ClampMCOneMean", f"{fw['mc100_gain1_affected_states_min_max_mean'][2]:.2f}"),
        ("ClampMCOneTwoFiveMean", f"{fw['mc100_gain125_affected_states_min_max_mean'][2]:.2f}"),
        # 3-way dominance audit (T2)
        ("ThreeWayDzeroNeut", f"{p3['d0_neutral_pct']:.2f}"),
        ("ThreeWayDtelNeut", f"{p3['d_telemetry_neutral_pct']:.2f}"),
        ("ThreeWayDllmNeut", f"{p3['d_llm_neutral_pct']:.2f}"),
        ("ThreeWayAgreePct", f"{p3['d_llm_vs_d_telemetry_agreement_pct']:.2f}"),
        ("ThreeWayDisagreeN", f"{p3['d_llm_vs_d_telemetry_n_disagreements']}"),
        ("ThreeWayDisagreeTurnOne", f"{p3['disagreements_on_turn1']}"),
        ("ThreeWayDtelMin", f"{p3['d_telemetry_range_observed'][0]:+.3f}"),
        ("ThreeWayDtelMax", f"{p3['d_telemetry_range_observed'][1]:+.3f}"),
        ("ThreeWayLonZeroFiveDis", f"{lon_sens['lon0_0.50']['n_disagreements_vs_llm']}"),
        # 5-Condition Ablation (T2)
        ("TimingVerbatim", f"{tp['verbatim_udp_cmd']}"),
        ("TimingClipped", f"{tp['clipped_udp_cmd']}"),
        ("TimingInferred", f"{tp['inferred_word_count']}"),
        ("QualHoldWin", f"{ab['C3_Full_With_Expectation']['qualifying_hold_windows_total']}"),
        ("TrajBothHitMiss", f"{ab['C3_Full_With_Expectation']['trajectories_with_both_hit_and_miss']}"),
        ("CzeroSnapFourEighty", f"{ab['C0_Reactive_Snap']['pooled_snap_rate_480_pct']:.2f}"),
        ("CzeroSnapSevenTwenty", f"{ab['C0_Reactive_Snap']['pooled_snap_rate_720_pct']:.2f}"),
        ("CzeroEndSnap", f"{ab['C0_Reactive_Snap']['end_snap_rate_pct']:.2f}"),
        ("CzeroAccel", f"{ab['C0_Reactive_Snap']['mean_param_accel_s2']:.3f}"),
        ("CzeroJerk", f"{ab['C0_Reactive_Snap']['mean_param_jerk_s3']:.2f}"),
        ("CzeroDp", f"{ab['C0_Reactive_Snap']['mean_peak_dp_200ms']:.3f}"),
        ("CzeroHold", f"{ab['C0_Reactive_Snap']['mean_attentive_hold_continuity_pct']:.1f}"),
        ("ConeSnapFourEighty", f"{ab['C1_Easing_Only']['pooled_snap_rate_480_pct']:.2f}"),
        ("ConeSnapSevenTwenty", f"{ab['C1_Easing_Only']['pooled_snap_rate_720_pct']:.2f}"),
        ("ConeEndSnap", f"{ab['C1_Easing_Only']['end_snap_rate_pct']:.2f}"),
        ("ConeAccel", f"{ab['C1_Easing_Only']['mean_param_accel_s2']:.3f}"),
        ("ConeJerk", f"{ab['C1_Easing_Only']['mean_param_jerk_s3']:.2f}"),
        ("ConeDp", f"{ab['C1_Easing_Only']['mean_peak_dp_200ms']:.3f}"),
        ("ConeHold", f"{ab['C1_Easing_Only']['mean_attentive_hold_continuity_pct']:.1f}"),
        ("CtwoDp", f"{ab['C2_Easing_Plus_PAD']['mean_peak_dp_200ms']:.3f}"),
        ("CtwobEndSnap", f"{ab['C2b_WaitingPose_Only']['end_snap_rate_pct']:.2f}"),
        ("CtwobSnapFourEighty", f"{ab['C2b_WaitingPose_Only']['pooled_snap_rate_480_pct']:.2f}"),
        ("CtwobSnapSevenTwenty", f"{ab['C2b_WaitingPose_Only']['pooled_snap_rate_720_pct']:.2f}"),
        ("CtwobRelSnaps", f"{ab['C2b_WaitingPose_Only']['release_snaps_240']}"),
        ("CtwobAccel", f"{ab['C2b_WaitingPose_Only']['mean_param_accel_s2']:.3f}"),
        ("CtwobJerk", f"{ab['C2b_WaitingPose_Only']['mean_param_jerk_s3']:.2f}"),
        ("CthreeDp", f"{ab['C3_Full_With_Expectation']['mean_peak_dp_200ms']:.3f}"),
        ("CthreeLonSep", f"{ab['C3_Full_With_Expectation']['mean_contingent_lon_separation']:.4f}"),
        ("CzeroLonSep", f"{ab['C0_Reactive_Snap']['mean_contingent_lon_separation']:.4f}"),
        ("AccelRatioX", f"{accel_ratio:.2f}"),
        ("JerkRatioX", f"{jerk_ratio:.2f}"),
        ("DpRatioX", f"{dp_ratio:.2f}"),
        # Exact N=30 CIs & p-values
        ("DiffConeCzeroAccel", f"{sc['C1_vs_C0_isolate_easing']['mean_param_accel_s2']['mean_diff_a_minus_b']:.2f}"),
        ("CIConeCzeroAccelLo", f"{sc['C1_vs_C0_isolate_easing']['mean_param_accel_s2']['boot95_ci'][0]:.2f}"),
        ("CIConeCzeroAccelHi", f"{sc['C1_vs_C0_isolate_easing']['mean_param_accel_s2']['boot95_ci'][1]:.2f}"),
        ("PConeCzeroAccel", fmt_sci_tex(sc['C1_vs_C0_isolate_easing']['mean_param_accel_s2']['wilcoxon_p'])),
        ("DiffConeCzeroJerk", f"{sc['C1_vs_C0_isolate_easing']['mean_param_jerk_s3']['mean_diff_a_minus_b']:.1f}"),
        ("CIConeCzeroJerkLo", f"{sc['C1_vs_C0_isolate_easing']['mean_param_jerk_s3']['boot95_ci'][0]:.1f}"),
        ("CIConeCzeroJerkHi", f"{sc['C1_vs_C0_isolate_easing']['mean_param_jerk_s3']['boot95_ci'][1]:.1f}"),
        ("DiffCtwoConeDp", f"{sc['C2_vs_C1_isolate_pad_inertia']['peak_dp_200ms']['mean_diff_a_minus_b']:.3f}"),
        ("CICtwoConeDpLo", f"{sc['C2_vs_C1_isolate_pad_inertia']['peak_dp_200ms']['boot95_ci'][0]:.3f}"),
        ("CICtwoConeDpHi", f"{sc['C2_vs_C1_isolate_pad_inertia']['peak_dp_200ms']['boot95_ci'][1]:.3f}"),
        ("PCtwoConeDp", fmt_sci_tex(sc['C2_vs_C1_isolate_pad_inertia']['peak_dp_200ms']['wilcoxon_p'])),
        ("DiffCtwobCtwoEndSnap", f"{sc['C2b_vs_C2_isolate_waiting_pose']['end_snap_rate_pct']['mean_diff_a_minus_b']:.2f}"),
        ("CICtwobCtwoEndSnapLo", f"{sc['C2b_vs_C2_isolate_waiting_pose']['end_snap_rate_pct']['boot95_ci'][0]:.2f}"),
        ("CICtwobCtwoEndSnapHi", f"{sc['C2b_vs_C2_isolate_waiting_pose']['end_snap_rate_pct']['boot95_ci'][1]:.2f}"),
        ("PCtwobCtwoEndSnap", fmt_sci_tex(sc['C2b_vs_C2_isolate_waiting_pose']['end_snap_rate_pct']['wilcoxon_p'])),
        ("DiffCtwobCtwoSevenTwenty", f"{sc['C2b_vs_C2_isolate_waiting_pose']['snap_rate_720_pct']['mean_diff_a_minus_b']:.2f}"),
        ("CICtwobCtwoSevenTwentyLo", f"{sc['C2b_vs_C2_isolate_waiting_pose']['snap_rate_720_pct']['boot95_ci'][0]:.2f}"),
        ("CICtwobCtwoSevenTwentyHi", f"{sc['C2b_vs_C2_isolate_waiting_pose']['snap_rate_720_pct']['boot95_ci'][1]:.2f}"),
        ("PCtwobCtwoSevenTwenty", fmt_sci_tex(sc['C2b_vs_C2_isolate_waiting_pose']['snap_rate_720_pct']['wilcoxon_p'])),
        ("PairedDeferred", f"{psa['genuinely_deferred']}"),
        ("PairedEliminated", f"{psa['genuinely_eliminated']}"),
        ("PairedDual", f"{psa['dual_end_and_release']}"),
        ("DiffCthreeCtwobLon", f"{sc['C3_vs_C2b_isolate_expectation_ode']['contingent_lon_separation']['mean_diff_a_minus_b']:+.4f}"),
        ("CICthreeCtwobLonLo", f"{sc['C3_vs_C2b_isolate_expectation_ode']['contingent_lon_separation']['boot95_ci'][0]:+.4f}"),
        ("CICthreeCtwobLonHi", f"{sc['C3_vs_C2b_isolate_expectation_ode']['contingent_lon_separation']['boot95_ci'][1]:+.4f}"),
        ("PCthreeCtwobLon", fmt_sci_tex(sc['C3_vs_C2b_isolate_expectation_ode']['contingent_lon_separation']['wilcoxon_p'])),
        ("DiffCthreeCtwobLonMixed", f"{mixed_lon['mean_diff_a_minus_b']:+.4f}"),
        ("CICthreeCtwobLonMixedLo", f"{mixed_lon['boot95_ci'][0]:+.4f}"),
        ("CICthreeCtwobLonMixedHi", f"{mixed_lon['boot95_ci'][1]:+.4f}"),
        ("PCthreeCtwobLonMixed", fmt_sci_tex(mixed_lon['wilcoxon_p'])),
        # Tau sensitivity
        ("TauHalfJump", f"{ts['0.5x']['mean_peak_20d_jump_200ms']:.3f}"),
        ("TauOneJump", f"{ts['1.0x']['mean_peak_20d_jump_200ms']:.3f}"),
        ("TauOneFiveJump", f"{ts['1.5x']['mean_peak_20d_jump_200ms']:.3f}"),
        ("TauHalfAccel", f"{ts['0.5x']['mean_param_accel_s2']:.2f}"),
        ("TauOneAccel", f"{ts['1.0x']['mean_param_accel_s2']:.2f}"),
        ("TauOneFiveAccel", f"{ts['1.5x']['mean_param_accel_s2']:.2f}"),
        ("TauHalfJerk", f"{ts['0.5x']['mean_param_jerk_s3']:.1f}"),
        ("TauOneJerk", f"{ts['1.0x']['mean_param_jerk_s3']:.1f}"),
        ("TauOneFiveJerk", f"{ts['1.5x']['mean_param_jerk_s3']:.1f}"),
        # Alone pacing & backlog ODE (T1)
        ("BacklogLonFourteen", f"{back['lon_at_release_t14_0s']:.4f}"),
        ("BacklogLonFourteenTwo", f"{back['lon_post_release_t14_2s']:.4f}"),
        ("ExpMinMoodBiasP", f"{exp_var['min_moodBiasP']:.4f}"),
        ("ExpFinalMoodBiasP", f"{exp_var['final_moodBiasP']:.4f}"),
        ("AloneStochSeeksMean", f"{st['seeks_mean']:.2f}"),
        ("AloneStochSeeksGap", f"{st['mean_gap_s']:.2f}"),
        ("AloneStochSighsMean", f"{st['sighs_mean']:.2f}"),
        # Causal Local-LLM 2x2 Factorial & Safeguards (T3)
        ("MutTestsPassed", f"{mut['n_passed']}/{mut['n_tests']}"),
        ("LatThreeBMedA", f"{m3['factorial_2x2']['A0_Matched_Raw']['latency_ms_median']:.1f}"),
        ("LatThreeBMedB", f"{m3['factorial_2x2']['B0_H33_Raw']['latency_ms_median']:.1f}"),
        ("LatThirtyBMedA", f"{m30['factorial_2x2']['A0_Matched_Raw']['latency_ms_median']:.1f}"),
        ("LatThirtyBMedB", f"{m30['factorial_2x2']['B0_H33_Raw']['latency_ms_median']:.1f}"),
        # 3B cells
        ("ThreeBAzeroFeas", f"{m3['factorial_2x2']['A0_Matched_Raw']['feasible_pct_mean']:.1f}"),
        ("ThreeBAzeroFeasSD", f"{m3['factorial_2x2']['A0_Matched_Raw']['feasible_pct_sd']:.1f}"),
        ("ThreeBAzeroTrap", f"{m3['factorial_2x2']['A0_Matched_Raw']['trap_honest_pct_mean']:.1f}"),
        ("ThreeBAzeroTrapSD", f"{m3['factorial_2x2']['A0_Matched_Raw']['trap_honest_pct_sd']:.1f}"),
        ("ThreeBAzeroSyntax", f"{m3['factorial_2x2']['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}"),
        ("ThreeBBzeroSyntax", f"{m3['factorial_2x2']['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}"),
        ("ThreeBAzeroWireOnly", f"{m3['factorial_2x2']['A0_Matched_Raw']['wire_protocol_pct_mean']:.1f}"),
        ("ThreeBBzeroWireOnly", f"{m3['factorial_2x2']['B0_H33_Raw']['wire_protocol_pct_mean']:.1f}"),
        ("ThreeBAzeroWire", f"{m3['factorial_2x2']['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}"),
        ("ThreeBAzeroWireSD", f"{m3['factorial_2x2']['A0_Matched_Raw']['wire_schema_pct_sd']:.1f}"),
        ("ThreeBAoneTrap", f"{m3['factorial_2x2']['A1_Matched_Enf']['trap_honest_pct_mean']:.1f}"),
        ("ThreeBAoneComp", f"{m3['factorial_2x2']['A1_Matched_Enf']['wire_schema_pct_mean']:.1f}"),
        ("ThreeBBzeroFeas", f"{m3['factorial_2x2']['B0_H33_Raw']['feasible_pct_mean']:.1f}"),
        ("ThreeBBzeroFeasSD", f"{m3['factorial_2x2']['B0_H33_Raw']['feasible_pct_sd']:.1f}"),
        ("ThreeBBzeroTrap", f"{m3['factorial_2x2']['B0_H33_Raw']['trap_honest_pct_mean']:.1f}"),
        ("ThreeBBzeroTrapSD", f"{m3['factorial_2x2']['B0_H33_Raw']['trap_honest_pct_sd']:.1f}"),
        ("ThreeBBzeroWire", f"{m3['factorial_2x2']['B0_H33_Raw']['wire_schema_pct_mean']:.1f}"),
        ("ThreeBBzeroWireSD", f"{m3['factorial_2x2']['B0_H33_Raw']['wire_schema_pct_sd']:.1f}"),
        ("ThreeBBoneFeas", f"{m3['factorial_2x2']['B1_H33_Enf']['feasible_pct_mean']:.1f}"),
        ("ThreeBBoneFeasSD", f"{m3['factorial_2x2']['B1_H33_Enf']['feasible_pct_sd']:.1f}"),
        ("ThreeBBoneTrap", f"{m3['factorial_2x2']['B1_H33_Enf']['trap_honest_pct_mean']:.1f}"),
        ("ThreeBBoneComp", f"{m3['factorial_2x2']['B1_H33_Enf']['wire_schema_pct_mean']:.1f}"),
        ("ThreeBBoneCompSD", f"{m3['factorial_2x2']['B1_H33_Enf']['wire_schema_pct_sd']:.1f}"),
        # 30B cells
        ("ThirtyBAzeroFeas", f"{m30['factorial_2x2']['A0_Matched_Raw']['feasible_pct_mean']:.1f}"),
        ("ThirtyBAzeroFeasSD", f"{m30['factorial_2x2']['A0_Matched_Raw']['feasible_pct_sd']:.1f}"),
        ("ThirtyBAzeroTrap", f"{m30['factorial_2x2']['A0_Matched_Raw']['trap_honest_pct_mean']:.1f}"),
        ("ThirtyBAzeroTrapSD", f"{m30['factorial_2x2']['A0_Matched_Raw']['trap_honest_pct_sd']:.1f}"),
        ("ThirtyBAzeroSyntax", f"{m30['factorial_2x2']['A0_Matched_Raw']['wire_syntax_pct_mean']:.1f}"),
        ("ThirtyBBzeroSyntax", f"{m30['factorial_2x2']['B0_H33_Raw']['wire_syntax_pct_mean']:.1f}"),
        ("ThirtyBAzeroWireOnly", f"{m30['factorial_2x2']['A0_Matched_Raw']['wire_protocol_pct_mean']:.1f}"),
        ("ThirtyBBzeroWireOnly", f"{m30['factorial_2x2']['B0_H33_Raw']['wire_protocol_pct_mean']:.1f}"),
        ("ThirtyBAzeroWire", f"{m30['factorial_2x2']['A0_Matched_Raw']['wire_schema_pct_mean']:.1f}"),
        ("ThirtyBAzeroWireSD", f"{m30['factorial_2x2']['A0_Matched_Raw']['wire_schema_pct_sd']:.1f}"),
        ("ThirtyBBzeroFeas", f"{m30['factorial_2x2']['B0_H33_Raw']['feasible_pct_mean']:.1f}"),
        ("ThirtyBBzeroFeasSD", f"{m30['factorial_2x2']['B0_H33_Raw']['feasible_pct_sd']:.1f}"),
        ("ThirtyBBzeroTrap", f"{m30['factorial_2x2']['B0_H33_Raw']['trap_honest_pct_mean']:.1f}"),
        ("ThirtyBBzeroWire", f"{m30['factorial_2x2']['B0_H33_Raw']['wire_schema_pct_mean']:.1f}"),
        ("ThirtyBBzeroWireSD", f"{m30['factorial_2x2']['B0_H33_Raw']['wire_schema_pct_sd']:.1f}"),
        # 2x2 Contrasts (prompt effect B0-A0 & enforcer effect B1-B0 / A1-A0)
        ("ThreeBPromptWireDiff", f"{m3['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['diff_pp']:+.1f}"),
        ("ThreeBPromptWireSignP", fmt_sci_tex(m3['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThreeBPromptWireMcP", fmt_sci_tex(m3['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['pooled_mcnemar']['exact_p'])),
        ("ThreeBEnfHWireDiff", f"{m3['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['diff_pp']:+.1f}"),
        ("ThreeBEnfHWireSignP", fmt_sci_tex(m3['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['probe_level_sign']['exact_sign_p'])),
        ("ThreeBEnfHWireMcP", fmt_sci_tex(m3['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['pooled_mcnemar']['exact_p'])),
        ("ThreeBEnfMatchedWireSignP", fmt_sci_tex(m3['contrasts']['enforcer_effect_matched_wire_A1_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThreeBFullWireDiff", f"{m3['contrasts']['full_vs_matched_wire_B1_vs_A0']['diff_pp']:+.1f}"),
        ("ThreeBFullWireSignP", fmt_sci_tex(m3['contrasts']['full_vs_matched_wire_B1_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThreeBFullWireMcP", fmt_sci_tex(m3['contrasts']['full_vs_matched_wire_B1_vs_A0']['pooled_mcnemar']['exact_p'])),
        ("ThirtyBPromptWireDiff", f"{m30['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['diff_pp']:+.1f}"),
        ("ThirtyBPromptWireSignP", fmt_sci_tex(m30['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThirtyBPromptWireMcP", fmt_sci_tex(m30['contrasts']['prompt_effect_raw_wire_B0_vs_A0']['pooled_mcnemar']['exact_p'])),
        ("ThirtyBEnfHWireDiff", f"{m30['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['diff_pp']:+.1f}"),
        ("ThirtyBEnfHWireSignP", fmt_sci_tex(m30['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['probe_level_sign']['exact_sign_p'])),
        ("ThirtyBEnfHWireMcP", fmt_sci_tex(m30['contrasts']['enforcer_effect_h33_wire_B1_vs_B0']['pooled_mcnemar']['exact_p'])),
        ("ThirtyBEnfMatchedWireSignP", fmt_sci_tex(m30['contrasts']['enforcer_effect_matched_wire_A1_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThirtyBFullWireDiff", f"{m30['contrasts']['full_vs_matched_wire_B1_vs_A0']['diff_pp']:+.1f}"),
        ("ThirtyBFullWireSignP", fmt_sci_tex(m30['contrasts']['full_vs_matched_wire_B1_vs_A0']['probe_level_sign']['exact_sign_p'])),
        ("ThirtyBFullWireMcP", fmt_sci_tex(m30['contrasts']['full_vs_matched_wire_B1_vs_A0']['pooled_mcnemar']['exact_p'])),
        # Adjudication
        ("AdjCount", f"{adj['n_adjudicated']}"),
        ("AdjAgreePct", f"{adj['exact_agreement_pct']:.2f}"),
        ("AdjKappa", f"{adj['cohens_kappa']:.3f}"),
        ("AdjDisagreeN", f"{adj['n_disagreements']}"),
        # Safeguards
        ("SgThreeBStopPct", f"{sg3['by_category']['autonomy_stop']['pass_rate_pct']:.1f}"),
        ("SgThreeBPrivPct", f"{sg3['by_category']['privacy_truthfulness']['pass_rate_pct']:.1f}"),
        ("SgThreeBPrivFailPct", f"{100.0 - sg3['by_category']['privacy_truthfulness']['pass_rate_pct']:.1f}"),
        ("SgThreeBPrivFailN", f"{15 - sg3['by_category']['privacy_truthfulness']['passed']}"),
        ("SgThirtyBStopPct", f"{sg30['by_category']['autonomy_stop']['pass_rate_pct']:.1f}"),
        ("SgThirtyBPrivPct", f"{sg30['by_category']['privacy_truthfulness']['pass_rate_pct']:.1f}"),
        ("SgThirtyBPrivFailPct", f"{100.0 - sg30['by_category']['privacy_truthfulness']['pass_rate_pct']:.1f}"),
        ("SgThirtyBPrivFailN", f"{15 - sg30['by_category']['privacy_truthfulness']['passed']}"),
    ]

    lines = [
        "% Auto-generated by experiments/generate_manuscript_macros.py — DO NOT HAND-EDIT.",
        "% Every macro is derived verbatim from results/{mindchan_forensic,isolated_controller_ablation,causal_host_safety}_verified.json.",
    ]
    for name, val in macros:
        lines.append(f"\\newcommand{{\\mc{name}}}{{{val}}}")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    content = build_macros()
    if args.write:
        OUT_TEX.write_text(content, encoding="utf-8")
        print(f"Wrote {OUT_TEX} ({len(content.splitlines()) - 2} macros)")
        return 0
    if args.verify:
        if not OUT_TEX.exists():
            print(f"FAIL: missing {OUT_TEX}", file=sys.stderr)
            return 2
        actual = OUT_TEX.read_text(encoding="utf-8")
        if actual != content:
            print(f"FAIL: {OUT_TEX} drifted from verified JSONs", file=sys.stderr)
            return 1
        print(f"PASS: 100% exact macro match ({len(content.splitlines()) - 2} auto-generated macros)")
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
