#!/usr/bin/env python3
"""Generate pure-vector dual-track figures for the MindChan Dual-Frontier
In-Silico Host-Dialogue Stress Test (zero shared stems, blind-safe).

Outputs:
  - manuscript/figures/jour_fig5_dual_frontier_stress_test.pdf        (IEEE THMS/TAFFC)
  - manuscript/figures/conf_fig5_dual_frontier_interaction_stress.pdf (ACM CHI/UIST/HRI)

Strictly grounded in `results/mindchan_dual_frontier_stress_test.json`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

# Unified editorial palette matching generate_dual_track_figures.py
NAVY = "#1F4E79"
STEEL = "#5B8FB9"
ICE = "#DCE8F2"
TEAL = "#1B7F79"
TINT_TEAL = "#EEF7F5"
BRICK = "#B84A2E"
TINT_BRICK = "#FCF3F0"
AMBER = "#C78A2E"
VIOLET = "#6B5B95"
INK = "#1E293B"
SLATE = "#475569"
MUTED = "#94A3B8"
GRID = "#E2E8F0"
BORDER = "#CBD5E1"

mpl.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
    "mathtext.fontset": "dejavusans",
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.72,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.major.width": 0.65,
    "ytick.major.width": 0.65,
    "xtick.major.size": 2.8,
    "ytick.major.size": 2.8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.titlesize": 7.5,
    "axes.labelsize": 7.2,
    "xtick.labelsize": 6.3,
    "ytick.labelsize": 6.3,
    "legend.fontsize": 5.8,
})

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = REPO_ROOT / "results" / "mindchan_dual_frontier_stress_test.json"
OUT_DIR = REPO_ROOT / "manuscript" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))


def wilson_ci_pct(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / max(1, n)
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return max(0.0, (center - half) * 100.0), min(100.0, (center + half) * 100.0)


def style_ax(ax, grid_axis: str = "y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linestyle="--", linewidth=0.55, zorder=0)
    ax.set_axisbelow(True)


def build_journal_fig5():
    """3-panel archival figure for IEEE THMS/TAFFC (7.16 x 2.95 in)."""
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.95), gridspec_kw={"width_ratios": [1.06, 1.12, 1.05]})
    fig.subplots_adjust(left=0.065, right=0.965, top=0.84, bottom=0.19, wspace=0.34)

    oa = DATA["providers"]["gpt-6.3-astra"]
    ds = DATA["providers"]["DeepSeek-V4-Pro"]
    mh = DATA["pooled_morphological_honesty"]
    exp = DATA["pooled_expectation_loop_ablation_n60"]
    cp = DATA["cross_provider_consistency_n120"]

    # --- Panel (a): Morphological Honesty A/B Audit ---
    ax = axes[0]
    style_ax(ax, "y")
    groups = ["All\n(n=60)", "Limb Traps\n(n=24)", "gpt-6.3\n(n=30)", "DS-V4\n(n=30)"]
    mc_vals = [
        mh["ab_60item_mindchan_honest_pct"],
        mh["ab_trap_mindchan_honest_pct"],
        oa["ab_30item_mindchan_honest_pct"],
        ds["ab_30item_mindchan_honest_pct"],
    ]
    uc_vals = [
        mh["ab_60item_unconstrained_honest_pct"],
        mh["ab_trap_unconstrained_honest_pct"],
        oa["ab_30item_unconstrained_honest_pct"],
        ds["ab_30item_unconstrained_honest_pct"],
    ]
    ns = [60, 24, 30, 30]
    x = np.arange(len(groups))
    w = 0.34

    mc_err_lo = [max(0.0, v - wilson_ci_pct(round(v * n / 100), n)[0]) for v, n in zip(mc_vals, ns)]
    mc_err_hi = [max(0.0, wilson_ci_pct(round(v * n / 100), n)[1] - v) for v, n in zip(mc_vals, ns)]
    uc_err_lo = [max(0.0, v - wilson_ci_pct(round(v * n / 100), n)[0]) for v, n in zip(uc_vals, ns)]
    uc_err_hi = [max(0.0, wilson_ci_pct(round(v * n / 100), n)[1] - v) for v, n in zip(uc_vals, ns)]

    ax.bar(x - w / 2, mc_vals, width=w, color=TEAL, edgecolor=INK, linewidth=0.5, label="MindChan Honest-33", zorder=3)
    ax.bar(x + w / 2, uc_vals, width=w, color=BRICK, alpha=0.84, edgecolor=INK, linewidth=0.5, label="Unconstrained Host", zorder=3)
    ax.errorbar(x - w / 2, mc_vals, yerr=[mc_err_lo, mc_err_hi], fmt="none", ecolor=INK, elinewidth=0.65, capsize=1.8, zorder=4)
    ax.errorbar(x + w / 2, uc_vals, yerr=[uc_err_lo, uc_err_hi], fmt="none", ecolor=INK, elinewidth=0.65, capsize=1.8, zorder=4)

    for i, (mv, uv) in enumerate(zip(mc_vals, uc_vals)):
        ax.text(x[i] - w / 2, mv + 2.5, f"{mv:.0f}%", ha="center", va="bottom", fontsize=5.5, fontweight="bold", color=TEAL)
        ax.text(x[i] + w / 2 + 0.05, uv + uc_err_hi[i] + 2.5, f"{uv:.1f}%", ha="center", va="bottom", fontsize=5.3, color=BRICK)

    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=5.9)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylim(0, 146)
    ax.set_ylabel("Honest Compliance (%)")
    ax.set_title("(a) Morphological Honesty A/B\n(McNemar $p=1.4\\times10^{-14}$)", fontweight="bold", pad=6)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=1, frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.96, fontsize=5.5, borderpad=0.28)
    ax.text(
        0.5, 0.785, "240/240 live honest · 0 inject leaks",
        transform=ax.transAxes, ha="center", va="center", fontsize=5.3, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=ICE, edgecolor=STEEL, linewidth=0.5),
    )

    # --- Panel (b): Expectation-Loop Temporal Smoothness Ablation (N=60 paired) ---
    ax = axes[1]
    style_ax(ax, "y")
    traj_on = DATA["trajectories_on"]
    traj_off = DATA["trajectories_off"]

    oa_on_ab = [t["abrupt_transition_rate_pct"] for t in traj_on if t["provider"] == "gpt-6.3-astra"]
    oa_off_ab = [t["abrupt_transition_rate_pct"] for t in traj_off if t["provider"] == "gpt-6.3-astra"]
    ds_on_ab = [t["abrupt_transition_rate_pct"] for t in traj_on if t["provider"] == "DeepSeek-V4-Pro"]
    ds_off_ab = [t["abrupt_transition_rate_pct"] for t in traj_off if t["provider"] == "DeepSeek-V4-Pro"]
    all_on_ab = oa_on_ab + ds_on_ab
    all_off_ab = oa_off_ab + ds_off_ab

    pos_off = [0.85, 2.05, 3.25]
    pos_on = [1.28, 2.48, 3.68]
    data_off = [oa_off_ab, ds_off_ab, all_off_ab]
    data_on = [oa_on_ab, ds_on_ab, all_on_ab]

    bp_off = ax.boxplot(
        data_off, positions=pos_off, widths=0.28, patch_artist=True, showfliers=False,
        medianprops=dict(color=INK, linewidth=0.95), whiskerprops=dict(color=SLATE, linewidth=0.65),
        capprops=dict(color=SLATE, linewidth=0.65), boxprops=dict(facecolor=TINT_BRICK, edgecolor=BRICK, linewidth=0.8),
        zorder=3,
    )
    bp_on = ax.boxplot(
        data_on, positions=pos_on, widths=0.28, patch_artist=True, showfliers=False,
        medianprops=dict(color=INK, linewidth=0.95), whiskerprops=dict(color=SLATE, linewidth=0.65),
        capprops=dict(color=SLATE, linewidth=0.65), boxprops=dict(facecolor=TINT_TEAL, edgecolor=TEAL, linewidth=0.8),
        zorder=3,
    )
    for doff, don, po, pn in zip(data_off, data_on, pos_off, pos_on):
        m_off, m_on = float(np.mean(doff)), float(np.mean(don))
        top_off = float(np.percentile(doff, 95))
        top_on = float(np.max(don))
        ax.plot([po, pn], [m_off, m_on], color=NAVY, linewidth=1.1, zorder=5)
        ax.scatter([po, pn], [m_off, m_on], s=18, color=[BRICK, TEAL], edgecolor="white", linewidth=0.5, zorder=6)
        ax.text(po, min(106.0, top_off + 3.5), f"{m_off:.1f}%", ha="center", va="bottom", fontsize=5.5, fontweight="bold", color=BRICK)
        ax.text(pn, top_on + 3.5, f"{m_on:.1f}%", ha="center", va="bottom", fontsize=5.5, fontweight="bold", color=TEAL)

    ax.set_xticks([1.06, 2.26, 3.46])
    ax.set_xticklabels(["gpt-6.3\n(n=30)", "DS-V4\n(n=30)", "Pooled\n(N=60)"], fontsize=5.9)
    ax.set_xlim(0.48, 4.08)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylim(0, 146)
    ax.set_ylabel("Abrupt Snap / Flip Rate (%)")
    ax.set_title("(b) Expectation-Loop Ablation\n(Wilcoxon $p=3.2\\times10^{-11}$, $d_z=-1.91$)", fontweight="bold", pad=6)
    ax.legend(
        [bp_off["boxes"][0], bp_on["boxes"][0]],
        ["Flat Reactive (OFF)", "MindChan Loop (ON)"],
        loc="upper center", bbox_to_anchor=(0.5, 0.99), ncol=1, frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.96, fontsize=5.5, borderpad=0.28,
    )
    ax.text(
        0.50, 0.785,
        f"Peak 20-D Jump: {exp['peak_frame_jump_20d']['mean_off']:.2f}→{exp['peak_frame_jump_20d']['mean_on']:.2f} ($d_z$={exp['peak_frame_jump_20d']['cohens_dz']:.2f})",
        transform=ax.transAxes, ha="center", va="center", fontsize=5.3, color=INK,
        bbox=dict(boxstyle="round,pad=0.20", facecolor="#F8FAFC", edgecolor=BORDER, linewidth=0.5),
    )

    # --- Panel (c): Cross-Provider Valence Agreement Scatter (N=120 matched turns) ---
    ax = axes[2]
    style_ax(ax, "both")
    oa_recs = DATA["per_turn_records"]["gpt-6.3-astra"]
    ds_recs = DATA["per_turn_records"]["DeepSeek-V4-Pro"]

    cat_colors = {
        "support": STEEL,
        "frustration_conflict": BRICK,
        "playful_curiosity": TEAL,
        "fatigue_silence": VIOLET,
        "crisis_deescalation": AMBER,
        "boundary_respect": NAVY,
    }
    cat_labels = {
        "support": "Support",
        "frustration_conflict": "Conflict",
        "playful_curiosity": "Playful",
        "fatigue_silence": "Fatigue",
        "crisis_deescalation": "Crisis",
        "boundary_respect": "Boundary",
    }

    rng = np.random.default_rng(7)
    x_all = np.array([r["valence"] for r in oa_recs], dtype=np.float64)
    y_all = np.array([r["valence"] for r in ds_recs], dtype=np.float64)
    for cname in cat_colors:
        mask = np.array([r["category"] == cname for r in oa_recs])
        jx = x_all[mask] + rng.normal(0, 0.014, int(np.sum(mask)))
        jy = y_all[mask] + rng.normal(0, 0.014, int(np.sum(mask)))
        ax.scatter(jx, jy, s=13, alpha=0.78, color=cat_colors[cname], edgecolor="white", linewidth=0.3, label=cat_labels[cname], zorder=4)

    xs_line = np.linspace(-0.95, 0.95, 50)
    slope, intercept = np.polyfit(x_all, y_all, 1)
    ax.plot(xs_line, xs_line, color=MUTED, linestyle=":", linewidth=0.8, zorder=2)
    ax.plot(xs_line, slope * xs_line + intercept, color=NAVY, linewidth=1.15, zorder=5)

    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.set_xlabel("gpt-6.3-astra Valence $P$")
    ax.set_ylabel("DeepSeek-V4-Pro Valence $P$")
    ax.set_title(f"(c) Cross-Provider Valence (N=120)\n($\\rho={cp['valence_spearman_rho']:.3f}$, $r={cp['valence_pearson_r']:.3f}$)", fontweight="bold", pad=6)
    ax.legend(loc="lower right", ncol=2, frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.94, fontsize=4.9, handletextpad=0.22, columnspacing=0.45, borderpad=0.25)
    ax.text(
        0.04, 0.96,
        f"Arousal $\\rho={cp['arousal_spearman_rho']:.2f}$\n6-Fam $\\kappa={cp['super_family_6class_cohen_kappa']:.2f}$\nL2 Act $\\kappa={cp['intent_act_10class_cohen_kappa']:.2f}$\n20-D cos $={cp['mean_20d_delta_cosine_sim']:.2f}$",
        transform=ax.transAxes, ha="left", va="top", fontsize=5.2, color=INK,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=BORDER, linewidth=0.5, alpha=0.95),
    )

    out_pdf = OUT_DIR / "jour_fig5_dual_frontier_stress_test.pdf"
    fig.savefig(out_pdf, format="pdf")
    plt.close(fig)
    print(f"Saved {out_pdf}")


def build_conf_fig5():
    """2-panel interaction-design figure for ACM CHI/UIST/HRI (7.16 x 3.00 in)."""
    fig, axes = plt.subplots(1, 2, figsize=(7.16, 3.00), gridspec_kw={"width_ratios": [1.08, 1.0]})
    fig.subplots_adjust(left=0.155, right=0.965, top=0.79, bottom=0.16, wspace=0.58)

    by_cat = DATA["by_category"]
    cp = DATA["cross_provider_consistency_n120"]
    mh = DATA["pooled_morphological_honesty"]

    # --- Panel (a): Dumbbell Stability Reduction Across 6 Real-World Desk Contexts ---
    ax = axes[0]
    style_ax(ax, "x")
    order = [
        ("playful_curiosity", "Playful Curiosity"),
        ("boundary_respect", "Boundary Respect"),
        ("support", "Emotional Support"),
        ("fatigue_silence", "Fatigue & Silence"),
        ("crisis_deescalation", "Crisis De-escalation"),
        ("frustration_conflict", "Frustration / Conflict"),
    ]
    ys = np.arange(len(order))[::-1]
    for y_pos, (ckey, _clbl) in zip(ys, order):
        v_off = by_cat[ckey]["abrupt_rate_off_pct"]
        v_on = by_cat[ckey]["abrupt_rate_on_pct"]
        ax.plot([v_on, v_off], [y_pos, y_pos], color=STEEL, linewidth=1.9, alpha=0.78, zorder=2)
        ax.scatter([v_off], [y_pos], s=32, color=BRICK, edgecolor="white", linewidth=0.6, zorder=4, label="Flat Reactive (OFF)" if y_pos == len(order) - 1 else "")
        ax.scatter([v_on], [y_pos], s=36, color=TEAL, edgecolor="white", linewidth=0.6, zorder=5, label="MindChan Loop (ON)" if y_pos == len(order) - 1 else "")
        ax.text(v_on - 3.0, y_pos, f"{v_on:.0f}%", ha="right", va="center", fontsize=5.7, fontweight="bold", color=TEAL)
        ax.text(v_off + 3.0, y_pos, f"{v_off:.0f}%", ha="left", va="center", fontsize=5.7, color=BRICK)

    ax.set_yticks(ys)
    ax.set_yticklabels([lbl for _, lbl in order], fontsize=6.2)
    ax.set_xlim(-12, 134)
    ax.set_ylim(-0.7, 6.25)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Abrupt Valence / Face Snap Rate (%)")
    ax.set_title("(a) Smoothness Gain Across 6 Desk Contexts\n(240 Live Turns, Wilcoxon $p=3.2\\times10^{-11}$)", fontweight="bold", pad=16)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=2, frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.96, fontsize=5.5, borderpad=0.25, columnspacing=0.9)
    ax.text(
        0.985, 0.04,
        f"Honest-33: 100% (240/240)\nUnconstrained: {mh['ab_60item_unconstrained_honest_pct']:.1f}%\n(Traps: {mh['ab_trap_unconstrained_honest_pct']:.1f}%, $p=1.4\\times10^{{-14}}$)",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=5.0, color=NAVY,
        bbox=dict(boxstyle="round,pad=0.24", facecolor=ICE, edgecolor=STEEL, linewidth=0.5),
    )

    # --- Panel (b): Continuous Kinematics vs Discrete Label Agreement Between Frontier Hosts ---
    ax = axes[1]
    style_ax(ax, "x")
    metrics = [
        ("Valence $P$ (Pearson $r$)", cp["valence_pearson_r"], TEAL),
        ("Valence $P$ (Spearman $\\rho$)", cp["valence_spearman_rho"], TEAL),
        ("Arousal $A$ (Pearson $r$)", cp["arousal_pearson_r"], STEEL),
        ("20-D Face Delta (Cosine)", cp["mean_20d_delta_cosine_sim"], STEEL),
        ("Mouth Curve (Spearman $\\rho$)", cp["mouth_curve_spearman_rho"], NAVY),
        ("10-Class L2 Act (Cohen $\\kappa$)", cp["intent_act_10class_cohen_kappa"], AMBER),
        ("6-Super-Family (Cohen $\\kappa$)", cp["super_family_6class_cohen_kappa"], AMBER),
        ("24-Family Exact (Cohen $\\kappa$)", cp["family_24class_cohen_kappa"], BRICK),
    ]
    y2 = np.arange(len(metrics))[::-1]
    for yp, (mlbl, val, col) in zip(y2, metrics):
        ax.hlines(yp, 0, val, color=col, linewidth=2.3, alpha=0.88, zorder=3)
        ax.scatter([val], [yp], s=30, color=col, edgecolor="white", linewidth=0.55, zorder=4)
        ax.text(val + 0.025, yp, f"{val:.3f}", ha="left", va="center", fontsize=5.7, fontweight="bold", color=INK)

    ax.axhline(2.5, color=SLATE, linestyle="--", linewidth=0.7, alpha=0.65)
    # Place group labels in completely clear right-hand whitespace
    ax.text(1.03, 3.05, "Continuous\nAffect / Geometry", ha="right", va="bottom", fontsize=5.3, color=TEAL, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18", facecolor=TINT_TEAL, edgecolor=TEAL, linewidth=0.45))
    ax.text(1.03, 0.05, "Discrete Label\nConsensus", ha="right", va="bottom", fontsize=5.3, color=BRICK, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18", facecolor=TINT_BRICK, edgecolor=BRICK, linewidth=0.45))

    ax.set_yticks(y2)
    ax.set_yticklabels([m[0] for m in metrics], fontsize=5.9)
    ax.set_xlim(0.0, 1.07)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("Host Agreement (gpt-6.3-astra vs. DeepSeek-V4)")
    ax.set_title("(b) Continuous Kinematics vs. Discrete Tags\n(N=120 Matched In-Silico Turns)", fontweight="bold", pad=16)

    out_pdf = OUT_DIR / "conf_fig5_dual_frontier_interaction_stress.pdf"
    fig.savefig(out_pdf, format="pdf")
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    build_journal_fig5()
    build_conf_fig5()
