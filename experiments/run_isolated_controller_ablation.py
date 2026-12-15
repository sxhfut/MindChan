#!/usr/bin/env python3
"""Isolated 5-Condition Controller Ablation (B2) & Archived 3-Way Dominance Audit (P0-08).

Runs 100% offline using `repro_snapshot/` and archived 240-turn interaction trajectories
in `results/mindchan_dual_frontier_stress_test.json`.

Fixes every R2 finding:
  - Separates 2nd-derivative parameter-space acceleration (||d^2 x / dt^2||, u/s^2)
    from true 3rd-derivative parameter-space jerk (||d^3 x / dt^3||, u/s^3).
  - Evaluates FIVE incremental & counterfactual configurations:
      C0: Reactive-Snap (no easing, no PAD inertia, no waiting pose, no expectation ODE)
      C1: +3-Tier Easing
      C2: +PAD Inertia
      C2b: +Scheduled Waiting Pose ONLY (no contingent bond/loneliness expectation ODE)
      C3: Full Controller (+6.0 s Expectation ODE & contingent hit/miss state coupling)
  - Reports separated Speech-Onset (240), Speech-Termination (240), and Response/Expiry
    Release (240) snaps across all 720 expanded matched boundaries (plus original 480).
  - Records exact timing provenance (216 verbatim udp_cmd, 4 clipped, 20 word-count inferred),
    qualifying hold windows (222/240), and trajectories containing both hits & misses (22/60).
  - Archives all 240 per-turn 3-way dominance records plus initial-loneliness sensitivity
    (lon_0 in {0.05, 0.25, 0.50}).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAP_ROOT = REPO_ROOT / "repro_snapshot"
TRACE_JSON = REPO_ROOT / "results" / "mindchan_dual_frontier_stress_test.json"
SCEN_JSON = REPO_ROOT / "results" / "scenario_bank_30.json"
OUT_JSON = REPO_ROOT / "results" / "isolated_controller_ablation_verified.json"

sys.path.insert(0, str(SNAP_ROOT))
from bridge import mindos as mindos_mod  # noqa: E402

FIELDS_20 = [
    "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
    "eyeDx", "eyeY", "asym", "mw", "mcurve", "mopen", "masym", "mpress",
    "blush", "sweat", "tear", "pale",
]
FAST_IDX = [FIELDS_20.index(f) for f in ("hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct", "eyeDx", "eyeY", "asym")]
MED_IDX = [FIELDS_20.index(f) for f in ("mw", "mcurve", "mopen", "masym", "mpress")]
SLOW_IDX = [FIELDS_20.index(f) for f in ("blush", "sweat", "tear", "pale")]

NORM_SCALES = np.array([
    20.0, 56.0, 38.0, 0.90, 1.85, 1.0, 35.0, 12.0,
    10.0, 18.0, 0.85, 1.0, 24.0, 0.72, 0.75, 0.90,
    1.0, 1.0, 1.0, 1.0,
], dtype=np.float64)


def load_atlas_vectors() -> dict[str, np.ndarray]:
    txt = (SNAP_ROOT / "firmware" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", txt, re.M)
    all_fields = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph",
    ]
    atlas = {}
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        rec = {all_fields[i]: float(parts[i].rstrip("f")) for i in range(len(all_fields) - 1)}
        atlas[name] = np.array([rec[f] for f in FIELDS_20], dtype=np.float64)
    return atlas


def command_duration_with_provenance(t_rec: dict[str, Any]) -> tuple[float, str]:
    cmd = str(t_rec.get("udp_cmd", ""))
    m = re.search(r":(\d{3,5})$", cmd)
    if m:
        raw_s = int(m.group(1)) / 1000.0
        clipped = float(np.clip(raw_s, 1.0, 6.5))
        prov = "verbatim_udp_cmd" if abs(clipped - raw_s) < 1e-9 else "clipped_udp_cmd"
        return round(clipped, 2), prov
    words = len(re.findall(r"\b\w+\b", str(t_rec.get("reply", ""))))
    return round(float(np.clip(0.36 * max(4, words), 1.5, 5.5)), 2), "inferred_word_count"


def simulate_trajectory(
    turns: list[dict[str, Any]],
    scen_meta: dict[str, Any],
    atlas: dict[str, np.ndarray],
    mode: str,
    expect_window_s: float = 6.0,
    tau_scale: float = 1.0,
    init_lon: float = 0.05,
) -> dict[str, Any]:
    dt = 0.05
    neutral_vec = atlas["neutral"].copy()
    cur_vec = neutral_vec.copy()
    last_valid_expr = "neutral"

    events = []
    timing_prov = Counter()
    t_cursor = 1.0
    for idx, t_rec in enumerate(turns):
        is_valid = bool(t_rec.get("raw_expression_valid", True))
        raw_expr = str(t_rec.get("expression") or "neutral")
        if is_valid and raw_expr in atlas:
            expr_name = raw_expr
            last_valid_expr = raw_expr
        else:
            expr_name = last_valid_expr
        dur, prov = command_duration_with_provenance(t_rec)
        timing_prov[prov] += 1
        s_turn = scen_meta["turns"][idx]
        ev_type = str(s_turn.get("event", "reply"))
        gap_s = float(s_turn.get("gap_s", 2.5))

        t_end = t_cursor + dur
        resp_t = None if ev_type == "silence" else (t_end + gap_s)
        release_t = (t_end + expect_window_s) if resp_t is None else min(resp_t, t_end + expect_window_s)
        total_gap = max(expect_window_s + 2.0, gap_s + 1.0) if ev_type == "silence" else (gap_s + 1.5)
        events.append({
            "turn_idx": idx,
            "t_start": t_cursor,
            "t_end": t_end,
            "release_t": release_t,
            "dur_s": dur,
            "expr": expr_name,
            "tgt_vec": atlas[expr_name].copy(),
            "p_tgt": float(np.clip(t_rec.get("valence", 0.0), -1.0, 1.0)),
            "a_tgt": float(np.clip(t_rec.get("arousal", 0.25), 0.0, 1.0)),
            "d_llm": float(np.clip(t_rec.get("dominance", 0.0), -1.0, 1.0)),
            "event": ev_type,
            "resp_t": resp_t,
        })
        t_cursor = t_end + total_gap

    total_t = t_cursor + 1.0
    n_steps = int(math.ceil(total_t / dt)) + 1

    use_easing = mode in ("C1_Easing_Only", "C2_Easing_Plus_PAD", "C2b_WaitingPose_Only", "C3_Full_With_Expectation")
    use_pad = mode in ("C2_Easing_Plus_PAD", "C2b_WaitingPose_Only", "C3_Full_With_Expectation")
    use_wait_pose = mode in ("C2b_WaitingPose_Only", "C3_Full_With_Expectation")
    use_expect_ode = mode == "C3_Full_With_Expectation"

    tau_f, tau_m, tau_s = 0.13 * tau_scale, 0.19 * tau_scale, 0.85 * tau_scale
    alpha_f = 1.0 - math.exp(-dt / tau_f)
    alpha_m = 1.0 - math.exp(-dt / tau_m)
    alpha_s = 1.0 - math.exp(-dt / tau_s)

    p_curr, a_curr = 0.0, 0.15
    lon, bond, mbp = init_lon, 0.25, 0.0
    apr, av = 0.20, 0.05

    wait_armed = False
    wait_arm_t = -1e9
    active_wait_pose = neutral_vec.copy()
    last_sigh_t = -1e9
    lon_hold_until = -1.0
    hits = misses = sighs = 0

    vec_hist = np.zeros((n_steps, 20), dtype=np.float64)
    p_hist = np.zeros(n_steps, dtype=np.float64)
    hit_lon_deltas, miss_lon_deltas = [], []
    turn_telemetry_d = []

    ev_idx = 0
    for step in range(n_steps):
        t = step * dt
        cur_ev = None
        for ev in events:
            if ev["t_start"] <= t < ev["t_end"]:
                cur_ev = ev
                break

        while ev_idx < len(events) and t >= events[ev_idx]["t_start"] - 1e-9:
            d_tel = float(np.clip(
                mindos_mod.D_BOND * bond + mindos_mod.D_LON * lon + mindos_mod.D_APR * apr + mindos_mod.D_AV * av,
                -1.0, 1.0,
            ))
            turn_telemetry_d.append({
                "turn_idx": events[ev_idx]["turn_idx"],
                "p": events[ev_idx]["p_tgt"],
                "a_dev": events[ev_idx]["a_tgt"],
                "d_llm": events[ev_idx]["d_llm"],
                "d_telemetry": round(d_tel, 4),
                "bond": round(bond, 4),
                "lon": round(lon, 4),
                "apr": round(apr, 4),
                "av": round(av, 4),
            })
            ev_idx += 1

        for ev in events:
            if abs(t - ev["t_end"]) < dt * 0.51 and use_wait_pose:
                wait_armed = True
                wait_arm_t = t
                active_wait_pose = 0.65 * ev["tgt_vec"] + 0.35 * neutral_vec
                active_wait_pose[1] = min(70.0, active_wait_pose[1] + 4.0)

            if ev["resp_t"] is not None and abs(t - ev["resp_t"]) < dt * 0.51:
                apr = min(1.0, apr + 0.25)
                av = max(0.0, av - 0.10)
                if wait_armed and (t - wait_arm_t) < expect_window_s:
                    wait_armed = False
                    if use_expect_ode:
                        hits += 1
                        l0 = lon
                        lon = max(0.0, lon * 0.35)
                        bond = min(1.0, bond + 0.020)
                        hit_lon_deltas.append(lon - l0)
                    else:
                        l0 = lon
                        if ev["event"] == "touch":
                            bond = min(1.0, bond + 0.012)
                        lon = max(0.0, lon - 0.075 * dt)
                        hit_lon_deltas.append(lon - l0)
                else:
                    l0 = lon
                    if ev["event"] == "touch":
                        bond = min(1.0, bond + 0.012)
                    lon = max(0.0, lon - 0.075 * dt)
                    hit_lon_deltas.append(lon - l0)

        if wait_armed and (t - wait_arm_t) >= expect_window_s - 1e-9:
            wait_armed = False
            if use_expect_ode:
                misses += 1
                l0 = lon
                lon = min(1.0, lon + 0.16)
                lon_hold_until = t + 6.0  # Firmware 6.0 s post-miss loneliness decay freeze (mindchan.ino)
                mbp = max(-0.45, mbp - 0.05)
                apr = max(0.0, apr - 0.15)
                av = min(1.0, av + 0.12)
                if (t - last_sigh_t) >= 20.0:
                    sighs += 1
                    last_sigh_t = t
                miss_lon_deltas.append(lon - l0)

        if cur_ev is not None:
            tgt_vec = cur_ev["tgt_vec"]
            if use_pad:
                p_curr += (cur_ev["p_tgt"] + mbp - p_curr) * (1.0 - math.exp(-dt / 0.65))
                a_curr += (cur_ev["a_tgt"] - a_curr) * (1.0 - math.exp(-dt / 0.55))
            else:
                p_curr, a_curr = cur_ev["p_tgt"], cur_ev["a_tgt"]
        else:
            tgt_vec = active_wait_pose if (use_wait_pose and wait_armed) else neutral_vec
            if use_pad:
                decay = math.exp(-math.log(2.0) * dt / 210.0)
                p_curr = (p_curr - mbp) * decay + mbp
                a_curr = 0.15 + (a_curr - 0.15) * decay
            else:
                p_curr, a_curr = 0.0, 0.15

        if use_easing:
            cur_vec[FAST_IDX] += (tgt_vec[FAST_IDX] - cur_vec[FAST_IDX]) * alpha_f
            cur_vec[MED_IDX] += (tgt_vec[MED_IDX] - cur_vec[MED_IDX]) * alpha_m
            cur_vec[SLOW_IDX] += (tgt_vec[SLOW_IDX] - cur_vec[SLOW_IDX]) * alpha_s
        else:
            cur_vec = tgt_vec.copy()

        mbp *= math.exp(-dt / 150.0)
        if t + 1e-9 >= lon_hold_until:
            lon = max(0.0, lon - 0.0026 * dt)
        apr = 0.20 + (apr - 0.20) * math.exp(-dt / 25.0)
        av = 0.05 + (av - 0.05) * math.exp(-dt / 25.0)

        vec_hist[step] = cur_vec
        p_hist[step] = p_curr

    norm_hist = vec_hist / NORM_SCALES[None, :]
    step_200ms = int(round(0.20 / dt))

    def eval_boundaries(btimes: list[float]) -> tuple[int, list[float], list[bool]]:
        snaps, jumps, flags = 0, [], []
        for bt in btimes:
            i0 = max(0, int(round(bt / dt)) - 1)
            i1 = min(n_steps - 1, i0 + step_200ms)
            lmax = max(float(np.linalg.norm(norm_hist[k + 1] - norm_hist[i0])) for k in range(i0, i1))
            jumps.append(lmax)
            hit = lmax >= 0.45
            flags.append(hit)
            if hit:
                snaps += 1
        return snaps, jumps, flags

    onset_snaps, onset_jumps, onset_flags = eval_boundaries([ev["t_start"] for ev in events])
    end_snaps, end_jumps, end_flags = eval_boundaries([ev["t_end"] for ev in events])
    rel_snaps, rel_jumps, rel_flags = eval_boundaries([ev["release_t"] for ev in events])

    # Properly distinguish 2nd derivative (acceleration, u/s^2) and 3rd derivative (jerk, u/s^3)
    acc = (norm_hist[2:] - 2.0 * norm_hist[1:-1] + norm_hist[:-2]) / (dt ** 2)
    jerk = (norm_hist[3:] - 3.0 * norm_hist[2:-1] + 3.0 * norm_hist[1:-2] - norm_hist[:-3]) / (dt ** 3)
    mean_accel_s2 = float(np.mean(np.linalg.norm(acc, axis=1)))
    mean_jerk_s3 = float(np.mean(np.linalg.norm(jerk, axis=1)))

    peak_dp_200 = float(np.max(np.abs(p_hist[step_200ms:] - p_hist[:-step_200ms])))

    attentive_hold_fracs = []
    qualifying_holds = 0
    for ev in events:
        t0, t1 = ev["t_end"], ev["release_t"]
        s0, s1 = int(round(t0 / dt)), min(n_steps - 1, int(round(t1 / dt)))
        disp_end = float(np.linalg.norm((ev["tgt_vec"] - neutral_vec) / NORM_SCALES))
        if disp_end > 0.05 and s1 > s0:
            qualifying_holds += 1
            disps = np.linalg.norm((vec_hist[s0:s1] - neutral_vec[None, :]) / NORM_SCALES[None, :], axis=1)
            attentive_hold_fracs.append(float(np.mean(disps >= 0.25 * disp_end)))

    mean_hit_drop = float(np.mean(hit_lon_deltas)) if hit_lon_deltas else 0.0
    mean_miss_rise = float(np.mean(miss_lon_deltas)) if miss_lon_deltas else 0.0

    return {
        "timing_provenance": dict(timing_prov),
        "onset_snaps": onset_snaps,
        "end_snaps": end_snaps,
        "release_snaps": rel_snaps,
        "end_snap_flags": end_flags,
        "release_snap_flags": rel_flags,
        "snaps_480": onset_snaps + end_snaps,
        "snaps_720": onset_snaps + end_snaps + rel_snaps,
        "snap_rate_480_pct": 100.0 * (onset_snaps + end_snaps) / 8.0,
        "snap_rate_720_pct": 100.0 * (onset_snaps + end_snaps + rel_snaps) / 12.0,
        "end_snap_rate_pct": 100.0 * end_snaps / 4.0,
        "peak_20d_jump_200ms": float(max(onset_jumps + end_jumps)),
        "mean_param_accel_s2": mean_accel_s2,
        "mean_param_jerk_s3": mean_jerk_s3,
        "peak_dp_200ms": peak_dp_200,
        "qualifying_hold_windows": qualifying_holds,
        "attentive_hold_continuity_pct": 100.0 * float(np.mean(attentive_hold_fracs)) if attentive_hold_fracs else 0.0,
        "has_both_hit_and_miss": bool(hits > 0 and misses > 0),
        "contingent_lon_separation": mean_miss_rise - mean_hit_drop,
        "hits": hits,
        "misses": misses,
        "sighs": sighs,
        "turn_telemetry_d": turn_telemetry_d,
        "vec_hist_digest": float(np.sum(np.abs(vec_hist))),
    }


def paired_bootstrap_ci(diff: np.ndarray, n_boot: int = 20000, seed: int = 202612) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    means = diff[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def scenario_clustered_contrast(by_scen_a: dict[str, list[float]], by_scen_b: dict[str, list[float]]) -> dict[str, Any]:
    scens = sorted(set(by_scen_a) & set(by_scen_b))
    a = np.array([float(np.mean(by_scen_a[s])) for s in scens], dtype=np.float64)
    b = np.array([float(np.mean(by_scen_b[s])) for s in scens], dtype=np.float64)
    diff = np.round(a - b, 8)
    ci_lo, ci_hi = paired_bootstrap_ci(diff)
    nz = diff[np.abs(diff) > 1e-9]
    if len(nz) > 0:
        w = stats.wilcoxon(diff, zero_method="wilcox", alternative="two-sided")
        w_stat, p_val = float(w.statistic), float(w.pvalue)
    else:
        w_stat, p_val = 0.0, 1.0
    return {
        "n_scenarios": len(scens),
        "mean_a": round(float(np.mean(a)), 4),
        "mean_b": round(float(np.mean(b)), 4),
        "mean_diff_a_minus_b": round(float(np.mean(diff)), 4),
        "boot95_ci": [round(ci_lo, 4), round(ci_hi, 4)],
        "wilcoxon_W": round(w_stat, 2),
        "wilcoxon_p": p_val,
    }


def compute_report() -> dict[str, Any]:
    trace = json.loads(TRACE_JSON.read_text(encoding="utf-8"))
    scen_bank = {s["id"]: s for s in json.loads(SCEN_JSON.read_text(encoding="utf-8"))["scenarios"]}
    atlas = load_atlas_vectors()
    nem = mindos_mod.NonverbalExpressionModule(personality=mindos_mod.Personality())

    turn_groups: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for prov_key, recs in trace["per_turn_records"].items():
        for rec in recs:
            turn_groups.setdefault((prov_key, rec["scenario_id"]), []).append(rec)
    for k in turn_groups:
        turn_groups[k].sort(key=lambda r: int(r["turn"]))

    modes = [
        "C0_Reactive_Snap",
        "C1_Easing_Only",
        "C2_Easing_Plus_PAD",
        "C2b_WaitingPose_Only",
        "C3_Full_With_Expectation",
    ]
    per_mode_runs: dict[str, list[dict[str, Any]]] = {m: [] for m in modes}
    dom_records_all: list[dict[str, Any]] = []
    timing_prov_total = Counter()

    for (prov, sid), turns in sorted(turn_groups.items()):
        for m in modes:
            res = simulate_trajectory(turns, scen_bank[sid], atlas, m)
            res["provider"], res["scenario_id"] = prov, sid
            per_mode_runs[m].append(res)
            if m == "C3_Full_With_Expectation":
                timing_prov_total.update(res["timing_provenance"])
                for td in res["turn_telemetry_d"]:
                    a_nem = float(np.clip((td["a_dev"] - mindos_mod.A_REST) * mindos_mod.A_SPAN, -1.0, 1.0))
                    e_d0 = nem.detect_emotion(mindos_mod.PADVector(td["p"], a_nem, 0.0))
                    e_llm = nem.detect_emotion(mindos_mod.PADVector(td["p"], a_nem, td["d_llm"]))
                    e_tel = nem.detect_emotion(mindos_mod.PADVector(td["p"], a_nem, td["d_telemetry"]))
                    dom_records_all.append({
                        "provider": prov, "scenario_id": sid, "turn": td["turn_idx"] + 1,
                        "p": td["p"], "a_dev": td["a_dev"], "a_nem": round(a_nem, 4),
                        "bond": td["bond"], "lon": td["lon"], "apr": td["apr"], "av": td["av"],
                        "d_llm": td["d_llm"], "d_telemetry": td["d_telemetry"],
                        "e_d0": e_d0, "e_llm": e_llm, "e_tel": e_tel,
                    })

    # Verify counterfactual geometric identity C2b == C3 across all 60 trajectories
    c2b_c3_geom_equal = sum(
        1 for a, b in zip(per_mode_runs["C2b_WaitingPose_Only"], per_mode_runs["C3_Full_With_Expectation"])
        if abs(a["vec_hist_digest"] - b["vec_hist_digest"]) < 1e-9
    )

    # Exact paired turn-level snap accounting between C2 and C2b across all 240 turns
    paired_snap_acct = {"genuinely_deferred": 0, "genuinely_eliminated": 0, "dual_end_and_release": 0, "never_snapped": 0, "other": 0}
    for r2, r2b in zip(per_mode_runs["C2_Easing_Plus_PAD"], per_mode_runs["C2b_WaitingPose_Only"]):
        for e2, e2b, rel2b in zip(r2["end_snap_flags"], r2b["end_snap_flags"], r2b["release_snap_flags"]):
            if e2 and (not e2b) and rel2b:
                paired_snap_acct["genuinely_deferred"] += 1
            elif e2 and (not e2b) and (not rel2b):
                paired_snap_acct["genuinely_eliminated"] += 1
            elif e2 and e2b and rel2b:
                paired_snap_acct["dual_end_and_release"] += 1
            elif (not e2) and (not e2b) and (not rel2b):
                paired_snap_acct["never_snapped"] += 1
            else:
                paired_snap_acct["other"] += 1
    assert sum(paired_snap_acct.values()) == 240

    # Summarize 3-way dominance + initial-loneliness sensitivity
    def summarize_dom(recs: list[dict[str, Any]]) -> dict[str, Any]:
        c0, cl, ct = Counter(r["e_d0"] for r in recs), Counter(r["e_llm"] for r in recs), Counter(r["e_tel"] for r in recs)
        n = len(recs)
        dis = [r for r in recs if r["e_llm"] != r["e_tel"]]
        return {
            "n_turns": n,
            "d0_reachable_classes": len(c0), "d0_neutral_pct": round(100.0 * c0["neutral"] / n, 2),
            "d_llm_reachable_classes": len(cl), "d_llm_neutral_pct": round(100.0 * cl["neutral"] / n, 2),
            "d_telemetry_reachable_classes": len(ct), "d_telemetry_neutral_pct": round(100.0 * ct["neutral"] / n, 2),
            "d_telemetry_negative_count": sum(1 for r in recs if r["d_telemetry"] < 0),
            "d_llm_vs_d_telemetry_agreement_pct": round(100.0 * (n - len(dis)) / n, 2),
            "d_llm_vs_d_telemetry_n_disagreements": len(dis),
            "disagreements_on_turn1": sum(1 for r in dis if r["turn"] == 1),
            "disagreements_by_provider": dict(sorted(Counter(r["provider"] for r in dis).items())),
            "d_llm_vs_d_telemetry_confusion_top": dict(Counter(f"{r['e_llm']}->{r['e_tel']}" for r in dis).most_common(8)),
            "d_telemetry_range_observed": [round(min(r["d_telemetry"] for r in recs), 4), round(max(r["d_telemetry"] for r in recs), 4)],
            "d_llm_range_observed": [round(min(r["d_llm"] for r in recs), 4), round(max(r["d_llm"] for r in recs), 4)],
        }

    init_lon_sens = {}
    for l0 in (0.05, 0.25, 0.50):
        recs_l = []
        for (prov, sid), turns in sorted(turn_groups.items()):
            r = simulate_trajectory(turns, scen_bank[sid], atlas, "C3_Full_With_Expectation", init_lon=l0)
            for td in r["turn_telemetry_d"]:
                a_nem = float(np.clip((td["a_dev"] - mindos_mod.A_REST) * mindos_mod.A_SPAN, -1.0, 1.0))
                recs_l.append({
                    "e_llm": nem.detect_emotion(mindos_mod.PADVector(td["p"], a_nem, td["d_llm"])),
                    "e_tel": nem.detect_emotion(mindos_mod.PADVector(td["p"], a_nem, td["d_telemetry"])),
                })
        ct = Counter(x["e_tel"] for x in recs_l)
        init_lon_sens[f"lon0_{l0:.2f}"] = {
            "d_telemetry_reachable_classes": len(ct),
            "n_disagreements_vs_llm": sum(1 for x in recs_l if x["e_llm"] != x["e_tel"]),
        }

    # Summarize 5 conditions
    metrics_keys = [
        "snap_rate_480_pct",
        "snap_rate_720_pct",
        "end_snap_rate_pct",
        "peak_20d_jump_200ms",
        "mean_param_accel_s2",
        "mean_param_jerk_s3",
        "peak_dp_200ms",
        "attentive_hold_continuity_pct",
        "contingent_lon_separation",
    ]
    cond_summaries = {}
    by_mode_scen: dict[str, dict[str, dict[str, list[float]]]] = {}
    for m in modes:
        runs = per_mode_runs[m]
        by_mode_scen[m] = {mk: {} for mk in metrics_keys}
        for r in runs:
            for mk in metrics_keys:
                by_mode_scen[m][mk].setdefault(r["scenario_id"], []).append(float(r[mk]))
        osn = sum(r["onset_snaps"] for r in runs)
        esn = sum(r["end_snaps"] for r in runs)
        rsn = sum(r["release_snaps"] for r in runs)
        cond_summaries[m] = {
            "n_trajectories": len(runs),
            "onset_snaps_240": osn,
            "end_snaps_240": esn,
            "release_snaps_240": rsn,
            "snaps_480_total": osn + esn,
            "pooled_snap_rate_480_pct": round(100.0 * (osn + esn) / 480.0, 2),
            "snaps_720_total": osn + esn + rsn,
            "pooled_snap_rate_720_pct": round(100.0 * (osn + esn + rsn) / 720.0, 2),
            "end_snap_rate_pct": round(100.0 * esn / 240.0, 2),
            "trajectories_with_any_480_snap": sum(1 for r in runs if r["snaps_480"] > 0),
            "mean_peak_20d_jump_200ms": round(float(np.mean([r["peak_20d_jump_200ms"] for r in runs])), 4),
            "mean_param_accel_s2": round(float(np.mean([r["mean_param_accel_s2"] for r in runs])), 4),
            "mean_param_jerk_s3": round(float(np.mean([r["mean_param_jerk_s3"] for r in runs])), 4),
            "mean_peak_dp_200ms": round(float(np.mean([r["peak_dp_200ms"] for r in runs])), 4),
            "qualifying_hold_windows_total": sum(r["qualifying_hold_windows"] for r in runs),
            "mean_attentive_hold_continuity_pct": round(float(np.mean([r["attentive_hold_continuity_pct"] for r in runs])), 2),
            "trajectories_with_both_hit_and_miss": sum(1 for r in runs if r["has_both_hit_and_miss"]),
            "mean_contingent_lon_separation": round(float(np.mean([r["contingent_lon_separation"] for r in runs])), 4),
            "total_hits": sum(r["hits"] for r in runs),
            "total_misses": sum(r["misses"] for r in runs),
            "total_sighs": sum(r["sighs"] for r in runs),
        }

    contrast_pairs = [
        ("C1_vs_C0_isolate_easing", "C1_Easing_Only", "C0_Reactive_Snap"),
        ("C2_vs_C1_isolate_pad_inertia", "C2_Easing_Plus_PAD", "C1_Easing_Only"),
        ("C2b_vs_C2_isolate_waiting_pose", "C2b_WaitingPose_Only", "C2_Easing_Plus_PAD"),
        ("C3_vs_C2b_isolate_expectation_ode", "C3_Full_With_Expectation", "C2b_WaitingPose_Only"),
        ("C3_vs_C2_combined_handover_expectation", "C3_Full_With_Expectation", "C2_Easing_Plus_PAD"),
    ]
    incremental_contrasts = {
        cname: {mk: scenario_clustered_contrast(by_mode_scen[ma][mk], by_mode_scen[mb][mk]) for mk in metrics_keys}
        for cname, ma, mb in contrast_pairs
    }

    # Explicit subgroup estimand: ONLY the 22 mixed-event trajectories (11 scenarios) having BOTH hits and misses
    mixed_c3: dict[str, list[float]] = {}
    mixed_c2b: dict[str, list[float]] = {}
    for r3, r2b in zip(per_mode_runs["C3_Full_With_Expectation"], per_mode_runs["C2b_WaitingPose_Only"]):
        if r3["has_both_hit_and_miss"]:
            mixed_c3.setdefault(r3["scenario_id"], []).append(float(r3["contingent_lon_separation"]))
            mixed_c2b.setdefault(r2b["scenario_id"], []).append(float(r2b["contingent_lon_separation"]))
    incremental_contrasts["C3_vs_C2b_isolate_expectation_ode"]["contingent_lon_separation_mixed_22_only"] = (
        scenario_clustered_contrast(mixed_c3, mixed_c2b)
    )

    # Exact unrounded ratios (avoiding intermediate double rounding)
    exact_ratios = {
        "accel_ratio_c0_over_c1": round(
            float(np.mean([r["mean_param_accel_s2"] for r in per_mode_runs["C0_Reactive_Snap"]]))
            / float(np.mean([r["mean_param_accel_s2"] for r in per_mode_runs["C1_Easing_Only"]])), 4
        ),
        "jerk_ratio_c0_over_c1": round(
            float(np.mean([r["mean_param_jerk_s3"] for r in per_mode_runs["C0_Reactive_Snap"]]))
            / float(np.mean([r["mean_param_jerk_s3"] for r in per_mode_runs["C1_Easing_Only"]])), 4
        ),
        "dp_ratio_c1_over_c2": round(
            float(np.mean([r["peak_dp_200ms"] for r in per_mode_runs["C1_Easing_Only"]]))
            / float(np.mean([r["peak_dp_200ms"] for r in per_mode_runs["C2_Easing_Plus_PAD"]])), 4
        ),
    }

    # Sensitivity sweep
    sensitivity = {"expect_window_s": {}, "tau_scale": {}}
    for ew in (3.0, 6.0, 9.0):
        s_runs = [simulate_trajectory(turns, scen_bank[sid], atlas, "C3_Full_With_Expectation", expect_window_s=ew)
                  for (_, sid), turns in sorted(turn_groups.items())]
        sensitivity["expect_window_s"][f"{ew:.1f}s"] = {
            "pooled_snap_rate_480_pct": round(100.0 * sum(r["snaps_480"] for r in s_runs) / 480.0, 2),
            "pooled_snap_rate_720_pct": round(100.0 * sum(r["snaps_720"] for r in s_runs) / 720.0, 2),
            "mean_attentive_hold_continuity_pct": round(float(np.mean([r["attentive_hold_continuity_pct"] for r in s_runs])), 2),
            "mean_contingent_lon_separation": round(float(np.mean([r["contingent_lon_separation"] for r in s_runs])), 4),
            "total_hits": sum(r["hits"] for r in s_runs),
            "total_misses": sum(r["misses"] for r in s_runs),
        }
    for ts in (0.5, 1.0, 1.5):
        s_runs = [simulate_trajectory(turns, scen_bank[sid], atlas, "C3_Full_With_Expectation", tau_scale=ts)
                  for (_, sid), turns in sorted(turn_groups.items())]
        sensitivity["tau_scale"][f"{ts:.1f}x"] = {
            "pooled_snap_rate_480_pct": round(100.0 * sum(r["snaps_480"] for r in s_runs) / 480.0, 2),
            "pooled_snap_rate_720_pct": round(100.0 * sum(r["snaps_720"] for r in s_runs) / 720.0, 2),
            "mean_peak_20d_jump_200ms": round(float(np.mean([r["peak_20d_jump_200ms"] for r in s_runs])), 4),
            "mean_param_accel_s2": round(float(np.mean([r["mean_param_accel_s2"] for r in s_runs])), 4),
            "mean_param_jerk_s3": round(float(np.mean([r["mean_param_jerk_s3"] for r in s_runs])), 4),
        }

    return {
        "meta": {
            "script": "experiments/run_isolated_controller_ablation.py",
            "trace_source": "results/mindchan_dual_frontier_stress_test.json (60 trajectories = 30 scenarios x 2 providers, 240 turns)",
            "timing_provenance_240_turns": dict(sorted(timing_prov_total.items())),
            "c2b_vs_c3_geometric_identity_count": f"{c2b_c3_geom_equal}/60",
            "paired_snap_accounting_c2_to_c2b_240_turns": paired_snap_acct,
            "exact_unrounded_ratios": exact_ratios,
            "loneliness_estimands": "Reports both all-60 zero-imputed unconditional separation (N=30 scenarios) and mixed-event subgroup (22 trajectories, N=11 scenarios having both hits and misses).",
            "background_decay_scope": "Offline fixed-rate replay uses constant 0.0026/s background decay plus exact 6.0 s (120-tick) post-miss hold; hardware sensor-gated attended decay (0.075/s) is modeled separately in standalone ODE checks.",
            "derivatives": "2nd derivative = normalized parameter-space acceleration (u/s^2); 3rd derivative = normalized parameter-space jerk (u/s^3)",
            "clustering": "Scenario-clustered paired Wilcoxon + 20,000-resample bootstrap 95% CI (N=30 independent scenarios)",
        },
        "three_way_dominance_audit": {
            "pooled": summarize_dom(dom_records_all),
            "init_loneliness_sensitivity": init_lon_sens,
            "per_turn_records_240": dom_records_all,
        },
        "five_condition_ablation": cond_summaries,
        "scenario_clustered_incremental_contrasts": incremental_contrasts,
        "parameter_sensitivity": sensitivity,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    report = compute_report()
    if args.verify:
        if not OUT_JSON.exists():
            print(f"FAIL: missing {OUT_JSON}", file=sys.stderr)
            return 2
        expected = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        if report != expected:
            print("FAIL: isolated controller ablation drifted from verified JSON!", file=sys.stderr)
            return 1
        print("PASS: 100% exact deterministic match with results/isolated_controller_ablation_verified.json")
        return 0

    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print("Timing provenance:", report["meta"]["timing_provenance_240_turns"], "C2b==C3 geom:", report["meta"]["c2b_vs_c3_geometric_identity_count"])
    print("5-Condition Summary:", json.dumps(report["five_condition_ablation"], indent=2))
    print("Init Lon Sensitivity:", json.dumps(report["three_way_dominance_audit"]["init_loneliness_sensitivity"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
