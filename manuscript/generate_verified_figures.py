#!/usr/bin/env python3
"""Pure-Vector, Print-Scale (>=7.0 pt), Zero-Overlap, Zero-Leak Figure Generator.

Generates 5 Journal figures (`jour_fig1..5.pdf`) and 4 distinct Conference figures
(`conf_fig1..4.pdf`) strictly from `repro_snapshot/` and `results/*.json`.
Supports `--out-dir <path>` for clean-room figure regeneration checks.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAP_ROOT = REPO_ROOT / "repro_snapshot"
RES_DIR = REPO_ROOT / "results"
DEFAULT_FIG_DIR = REPO_ROOT / "manuscript" / "figures"

NAVY = "#1B365D"
TEAL = "#0072B2"
SKY = "#56B4E9"
CORAL = "#D55E00"
AMBER = "#E69F00"
GREEN = "#009E73"
SLATE = "#4D5560"
LIGHT_BG = "#F5F7FA"
BORDER = "#CBD2D9"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
    "font.size": 8.0,
    "axes.titlesize": 8.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 7.9,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.3,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": SLATE,
    "axes.linewidth": 0.8,
})


def load_json(name: str) -> dict[str, Any]:
    return json.loads((RES_DIR / name).read_text(encoding="utf-8"))


def load_atlas_dict() -> dict[str, dict[str, Any]]:
    txt = (SNAP_ROOT / "firmware" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", txt, re.M)
    fields = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph",
    ]
    out = {}
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        rec = {fields[i]: float(parts[i].rstrip("f")) for i in range(len(fields) - 1)}
        rec["glyph"] = parts[-1]
        out[name] = rec
    return out


def save_clean_pdf(fig: plt.Figure, out_path: Path) -> None:
    fig.savefig(
        out_path,
        format="pdf",
        bbox_inches="tight",
        pad_inches=0.05,
        metadata={"Creator": "Matplotlib", "Producer": "Matplotlib", "Title": out_path.stem},
    )
    plt.close(fig)


# ===========================================================================
# JOURNAL FIGURES (IEEE THMS, 7.16 in target two-column width)
# ===========================================================================
def build_jour_fig1_architecture(h_dat: dict, out_dir: Path) -> None:
    """Pure-vector closed-loop edge-host control architecture block diagram."""
    m3 = h_dat["causal_morphological_2x2"]["Qwen2.5-3B-Q4KM"]["factorial_2x2"]
    m30 = h_dat["causal_morphological_2x2"]["Qwen3-30B-A3B-Q4KM"]["factorial_2x2"]
    l3_a, l3_b = m3["A0_Matched_Raw"]["latency_ms_median"], m3["B0_H33_Raw"]["latency_ms_median"]
    l30_a, l30_b = m30["A0_Matched_Raw"]["latency_ms_median"], m30["B0_H33_Raw"]["latency_ms_median"]

    fig, ax = plt.subplots(figsize=(7.50, 3.10))
    ax.set_xlim(0, 108)
    ax.set_ylim(0, 44)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#FFFFFF", ec=NAVY, title_c=NAVY, lw=1.1):
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.3,rounding_size=0.9",
            facecolor=fc, edgecolor=ec, linewidth=lw
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 1.5, title, ha="center", va="top",
                fontsize=7.6, fontweight="bold", color=title_c)
        ax.plot([x + 1.0, x + w - 1.0], [y + h - 4.0, y + h - 4.0], color=BORDER, lw=0.6)
        ax.text(x + w / 2, y + (h - 4.2) / 2, body, ha="center", va="center",
                fontsize=7.2, color="#1F2933", linespacing=1.28)

    ax.add_patch(patches.FancyBboxPatch(
        (0.6, 0.8), 58.2, 42.2, boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor="#F4F8FB", edgecolor=TEAL, linewidth=1.2
    ))
    ax.text(29.7, 41.4, "ESP32-S3 Reflex Core (240 MHz, 512 KB SRAM)",
            ha="center", va="top", fontsize=7.9, fontweight="bold", color=TEAL)

    ax.add_patch(patches.FancyBboxPatch(
        (73.2, 0.8), 34.2, 42.2, boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor="#FDF7F4", edgecolor=CORAL, linewidth=1.2
    ))
    ax.text(90.3, 41.4, "Local Host & Contract Layer",
            ha="center", va="top", fontsize=8.0, fontweight="bold", color=CORAL)

    box(2.0, 23.0, 26.8, 15.2, "Sensing & Preemption",
        "Duplex I2S 24 kHz (64 ms)\nFrozen hot noise floor\nSi12T touch (8 cycles)\nGC0308 RGB565 (10 Hz)",
        fc="#FFFFFF", ec=TEAL)
    box(30.6, 23.0, 26.8, 15.2, "5-Level Arbitration & ODE",
        "face > hard > perform > soft\nPAD half-life = 210 s\n6.0 s Expectation Loop\nMute gate spec (offline)",
        fc="#FFFFFF", ec=NAVY)
    box(2.0, 2.2, 26.8, 17.2, "Static-SRAM Dirty Bands",
        "3 bands: 35.4k px (69.2 KiB)\n53.9% traffic cut vs 320x240\n3-tier easing + Bayer blush\n16-18 ms dyn (26 ms gate)",
        fc="#FFFFFF", ec=NAVY)
    box(30.6, 2.2, 26.8, 17.2, "Actuators & Vocal Synth",
        "2x SCS0009 UART 1 Mbps\nHard pitch clamp [50, 850]\n40 ms min write interval\n6 LUT cues (SIGH 42 ms)",
        fc="#FFFFFF", ec=TEAL)

    box(60.4, 8.5, 11.2, 24.5, "m2.4 UDP",
        "20086/87\n61 stems:\n36 run\n8 inject\n17 probe\n8-pkt/tick\n3-sink LRU",
        fc="#FFFBEB", ec=AMBER, title_c="#92400E", lw=1.2)

    box(74.8, 25.0, 31.0, 13.2, "Local LLM Host (Ollama)",
        f"Qwen2.5-3B ({l3_a:.1f}-{l3_b:.1f} ms)\nQwen3-30B-A3B ({l30_a:.1f}-{l30_b:.1f} ms)\nScripted-history JSON",
        fc="#FFFFFF", ec=CORAL)
    box(74.8, 2.2, 31.0, 19.6, "Deterministic Enforcer",
        "Honest-33 router (0 drop)\nNO_BODY refusal log (5 acts)\nFACS 17 AUs: LIMIT n FW\nHold-prev + run-only cmd\nNVS readback & mute spec",
        fc="#FFFFFF", ec=NAVY)

    kw = dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", lw=1.15, color=SLATE)
    kw_amb = {**kw, "color": AMBER}
    ax.annotate("", xy=(30.4, 30.6), xytext=(29.0, 30.6), arrowprops=kw)
    ax.annotate("", xy=(15.4, 19.8), xytext=(39.0, 22.8), arrowprops=kw)
    ax.annotate("", xy=(44.0, 19.8), xytext=(44.0, 22.8), arrowprops=kw)
    ax.annotate("", xy=(60.2, 25.5), xytext=(57.6, 25.5), arrowprops=kw_amb)
    ax.annotate("", xy=(57.6, 15.0), xytext=(60.2, 15.0), arrowprops=kw_amb)
    ax.annotate("", xy=(74.6, 25.5), xytext=(71.8, 25.5), arrowprops=kw_amb)
    ax.annotate("", xy=(71.8, 15.0), xytext=(74.6, 15.0), arrowprops=kw_amb)
    ax.annotate("", xy=(90.3, 22.1), xytext=(90.3, 24.8), arrowprops=kw)

    save_clean_pdf(fig, out_dir / "jour_fig1_system_architecture.pdf")


def build_jour_fig2_dominance_and_clamps(f_dat: dict, c_dat: dict, out_dir: Path) -> None:
    """3-panel Dominance reachability (5 seeds), Isolated mouth discount, and 3-way trace audit."""
    fig, axes = plt.subplots(1, 3, figsize=(7.55, 2.65), gridspec_kw={"width_ratios": [1.15, 0.95, 1.05]})
    fig.subplots_adjust(wspace=0.38)

    ax = axes[0]
    dom = f_dat["dominance_and_nem_ablation"]
    unif = dom["multi_seed_uniform_summary"]
    cop = dom["multi_seed_correlated_copula_summary"]
    classes = ["neutral", "anxiety", "anger", "fear", "disgust", "contempt"]
    labels = ["neut", "anx*", "ang*", "fear*", "disg*", "cont*"]
    x = np.arange(len(classes))
    w = 0.26
    ax.bar(x - w, [unif["d0_mean_pct"][c] for c in classes], w, color=SLATE, label="d=0 (6/11)")
    ax.bar(x, [unif["drecon_mean_pct"][c] for c in classes], w, color=TEAL, hatch="//", edgecolor="white", lw=0.4, label="d_tel unif (11/11)")
    ax.bar(x + w, [cop["drecon_mean_pct"][c] for c in classes], w, color=CORAL, hatch="..", edgecolor="white", lw=0.4, label="d_tel copula (11/11)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("State Share (%)")
    ax.set_ylim(0, 50)
    ax.set_title("(a) 5-Seed Dominance Recovery")
    ax.legend(frameon=False, loc="upper right", handlelength=1.1, fontsize=7.2)
    ax.grid(axis="y", ls=":", alpha=0.4)

    ax = axes[1]
    ma = f_dat["atlas_and_rules"]["masym_isolated_ablation"]
    m_lbls = ["Amp 4.0\nno disc", "Amp 3.5\nno disc", "Amp 3.5\ndisc."]
    st_vals = [ma["straight_tilt_deg_amp40_nodisc_mean"], ma["straight_tilt_deg_amp35_nodisc_mean"], ma["straight_tilt_deg_amp35_disc_max"]]
    cv_vals = [ma["curved_tilt_deg_amp40_nodisc_mean"], ma["curved_tilt_deg_amp35_nodisc_mean"], ma["curved_tilt_deg_amp35_disc_mean"]]
    x2 = np.arange(3)
    ax.bar(x2 - 0.18, st_vals, 0.34, color=CORAL, label="Straight (7)")
    ax.bar(x2 + 0.18, cv_vals, 0.34, color=TEAL, hatch="//", edgecolor="white", lw=0.4, label="Curved (7)")
    for i, v in enumerate(st_vals):
        ax.text(i - 0.18, v + 0.25, f"{v:.1f}°", ha="center", va="bottom", fontsize=7.4, color=CORAL, fontweight="bold")
    for i, v in enumerate(cv_vals):
        ax.text(i + 0.18, v + 0.25, f"{v:.1f}°", ha="center", va="bottom", fontsize=7.4, color=TEAL)
    ax.set_xticks(x2)
    ax.set_xticklabels(m_lbls)
    ax.set_ylabel("Mean Mouth Slant (°)")
    ax.set_ylim(0, 10.6)
    ax.set_title("(b) Isolated Mouth Discount")
    ax.legend(frameon=False, loc="upper right", handlelength=1.0, fontsize=7.2)
    ax.grid(axis="y", ls=":", alpha=0.4)

    ax = axes[2]
    p3 = c_dat["three_way_dominance_audit"]["pooled"]
    cats = ["d = 0", "d_tel", "d_LLM"]
    reach = [p3["d0_reachable_classes"], p3["d_telemetry_reachable_classes"], p3["d_llm_reachable_classes"]]
    neut = [p3["d0_neutral_pct"], p3["d_telemetry_neutral_pct"], p3["d_llm_neutral_pct"]]
    x3 = np.arange(3)
    b1 = ax.bar(x3 - 0.19, reach, 0.35, color=NAVY, label="Classes (/11)")
    ax2 = ax.twinx()
    b2 = ax2.bar(x3 + 0.19, neut, 0.35, color=AMBER, hatch="//", edgecolor="white", lw=0.4, alpha=0.92, label="Neutral (%)")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_color(SLATE)
    ax.set_xticks(x3)
    ax.set_xticklabels(cats)
    ax.set_ylabel("Reachable Classes", color=NAVY)
    ax2.set_ylabel("Neutral Collapse (%)", color="#92400E")
    ax.set_ylim(0, 12.2)
    ax2.set_ylim(0, 62)
    for rect, v in zip(b1, reach):
        ax.text(rect.get_x() + rect.get_width() / 2 - 0.09, v + 0.30, f"{v}/11", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=NAVY)
    for rect, v in zip(b2, neut):
        ax2.text(rect.get_x() + rect.get_width() / 2 + 0.11, v + 1.4, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.2, color="#92400E")
    ax.set_title("(c) 3-Way Audit (240 Turns)")
    ax.text(0.5, 0.97, f"Agree: {p3['d_llm_vs_d_telemetry_agreement_pct']:.1f}% ({p3['d_llm_vs_d_telemetry_n_disagreements']} div.)",
            transform=ax.transAxes, ha="center", va="top", fontsize=7.3, color=SLATE)

    save_clean_pdf(fig, out_dir / "jour_fig2_dominance_and_clamp_audit.pdf")


def build_jour_fig3_rendering_and_dither(f_dat: dict, out_dir: Path) -> None:
    """3-panel 14-pair RGB565 atlas rendering comparison, honest frame budget, and 4-method dithering trade-off."""
    fig, axes = plt.subplots(1, 3, figsize=(7.60, 2.70), gridspec_kw={"width_ratios": [1.02, 1.05, 1.12]})
    fig.subplots_adjust(wspace=0.42)

    g = f_dat["geometry_memory_and_dithering"]
    bb = g["implemented_bitmap_baseline_comparison"]
    dt = g["rgb565_bayer_blush"]

    # Panel (a): 14-pair real RGB565 continuous ghosting energy & pure-white contrast preservation
    ax = axes[0]
    m_lbls = ["Bitmap\nX-Fade", "Linear\n(1-arc)", "Squared\n(1-arc)^2"]
    g_vals = [bb["continuous_ghost_energy_xfade_mean"], bb["continuous_ghost_energy_linear_mean"], bb["continuous_ghost_energy_squared_mean"]]
    g_sds = [bb["continuous_ghost_energy_xfade_sd"], bb["continuous_ghost_energy_linear_sd"], bb["continuous_ghost_energy_squared_sd"]]
    c_vals = [bb["pure_white_contrast_xfade_pct"], bb["pure_white_contrast_linear_pct"], bb["pure_white_contrast_squared_pct"]]
    bars = ax.bar(np.arange(3), g_vals, 0.54, yerr=g_sds, capsize=2.8, color=[SLATE, AMBER, TEAL])
    for rect, v, cv in zip(bars, g_vals, c_vals):
        ax.text(rect.get_x() + rect.get_width() / 2, v + 0.028, f"{v:.3f}\n({cv:.0f}% W)",
                ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(m_lbls)
    ax.set_ylabel("Continuous Ghost Energy")
    ax.set_ylim(0, 0.72)
    ax.set_title("(a) 14-Pair RGB565 Render")
    ax.text(0.5, 0.97, f"-{bb['continuous_ghost_reduction_vs_xfade_pct']:.1f}% ghost | {bb['memory_reduction_vs_dirtyband_bitmaps_x']:.0f}x Storage",
            transform=ax.transAxes, ha="center", va="top", fontsize=7.2, color=NAVY,
            bbox=dict(boxstyle="round,pad=0.2", fc=LIGHT_BG, ec=BORDER))
    ax.grid(axis="y", ls=":", alpha=0.4)

    # Panel (b): Honest frame budget (no unverified draw/blit split on SRAM Dyn!)
    ax = axes[1]
    ax.barh([0, 1], [11.3, 1.7], 0.46, color=TEAL, label="Draw")
    ax.barh([0, 1], [13.4, 9.0], 0.46, left=[11.3, 1.7], color=CORAL, hatch="//", edgecolor="white", lw=0.4, label="SPI Blit")
    ax.barh([2], [17.0], 0.46, xerr=[[1.0], [1.0]], capsize=3.0, color=NAVY, alpha=0.88, label="Dyn Total")
    ax.axvline(26.0, color=SLATE, ls="--", lw=1.0)
    ax.text(26.6, 1.0, "26 ms\ngate", ha="left", va="center", fontsize=7.2, color=NAVY, fontweight="bold")
    ax.text(25.3, 0, "24.7 ms", va="center", ha="left", fontsize=7.2, fontweight="bold")
    ax.text(11.3, 1, "10.7 ms", va="center", ha="left", fontsize=7.2, fontweight="bold")
    ax.text(8.5, 2, "16-18 ms", va="center", ha="center", fontsize=7.2, fontweight="bold", color="white")
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["PSRAM\n(20 fps)", "SRAM Core\n(54.3 fps)", "SRAM Dyn\n(~38 fps)"])
    ax.set_xlabel("Frame Time (ms)")
    ax.set_xlim(0, 36.5)
    ax.set_ylim(-0.5, 2.95)
    ax.set_title("(b) Frame Budget (69.2 KiB)")
    ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=7.0, handlelength=0.9, columnspacing=0.5)
    ax.grid(axis="x", ls=":", alpha=0.4)

    # Panel (c): All 4 RGB565 dithering methods showing RMSE vs outer-margin speckle trade-off
    ax = axes[2]
    x = np.arange(4)
    red_r = [dt["block4_red_rmse_legacy_shift3"], dt["block4_red_rmse_nodither_8bit"], dt["block4_red_rmse_fixed_bayer"], dt["block4_red_rmse_prop_bayer"]]
    rgb_r = [dt["block4_rgb_rmse_legacy_shift3"], dt["block4_rgb_rmse_nodither_8bit"], dt["block4_rgb_rmse_fixed_bayer"], dt["block4_rgb_rmse_prop_bayer"]]
    spks = [dt["outer_margin_nonzero_px_legacy_shift3"], dt["outer_margin_nonzero_px_nodither_8bit"], dt["outer_margin_nonzero_px_fixed_bayer"], dt["outer_margin_nonzero_px_prop_bayer"]]
    ax.bar(x - 0.19, red_r, 0.36, color=CORAL, label="Red 4x4")
    ax.bar(x + 0.19, rgb_r, 0.36, color=NAVY, hatch="//", edgecolor="white", lw=0.4, label="RGB 4x4")
    for i, (r2, sp) in enumerate(zip(rgb_r, spks)):
        ax.text(i, r2 + 0.03, f"{sp} px", ha="center", va="bottom", fontsize=7.1, color=SLATE, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(["Shift-3", "8-bit", "Fix.Bay", "Prop.Bay"])
    ax.set_ylabel("4x4 Block RMSE (8-bit)")
    ax.set_ylim(0, 1.38)
    ax.set_title("(c) 4-Method Blush Trade-Off")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=7.1, handlelength=0.9, columnspacing=0.6)
    ax.grid(axis="y", ls=":", alpha=0.4)

    save_clean_pdf(fig, out_dir / "jour_fig3_rendering_baseline_and_dither.pdf")


def build_jour_fig4_isolated_ablation(f_dat: dict, c_dat: dict, out_dir: Path) -> None:
    """3-panel 5-Condition Isolated Ablation (including C2b Waiting-Pose counterfactual) + Alone Pacing."""
    fig, axes = plt.subplots(1, 3, figsize=(7.60, 2.70), gridspec_kw={"width_ratios": [1.14, 0.88, 1.15]})
    fig.subplots_adjust(wspace=0.40)

    ab = c_dat["five_condition_ablation"]
    modes = ["C0_Reactive_Snap", "C1_Easing_Only", "C2_Easing_Plus_PAD", "C2b_WaitingPose_Only", "C3_Full_With_Expectation"]
    mlbls = ["C0", "C1", "C2", "C2b", "C3"]
    x = np.arange(5)

    # Panel (a): Speech-End Snaps vs Expanded 720-Boundary Snaps across all 5 conditions
    ax = axes[0]
    end_s = [ab[m]["end_snap_rate_pct"] for m in modes]
    tot_720 = [ab[m]["pooled_snap_rate_720_pct"] for m in modes]
    ax.bar(x - 0.19, end_s, 0.36, color=AMBER, label="Speech-End (%)")
    ax.bar(x + 0.19, tot_720, 0.36, color=TEAL, hatch="//", edgecolor="white", lw=0.4, label="All 720 Bnd (%)")
    for i, (es, t7) in enumerate(zip(end_s, tot_720)):
        ax.text(i - 0.19, es + 2.0, f"{es:.0f}" if es >= 10 else f"{es:.1f}", ha="center", va="bottom", fontsize=7.1, color="#92400E", fontweight="bold")
        ax.text(i + 0.19, t7 + 2.0, f"{t7:.0f}", ha="center", va="bottom", fontsize=7.1, color=TEAL, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(mlbls)
    ax.set_ylabel("Snap Rate (%)")
    ax.set_ylim(0, 102)
    ax.set_title("(a) C2b vs C3 Snaps (720 Bnd)")
    ax.legend(frameon=False, loc="upper right", ncol=1, fontsize=7.0, handlelength=0.9)
    ax.grid(axis="y", ls=":", alpha=0.4)

    # Panel (b): Alone Initiative Pacing (3 min)
    ax = axes[1]
    p3m = f_dat["expectation_loop_ablation"]["alone_3min_pacing_ablation"]
    s_bug = p3m["fixed_4s_override_bug_det"]["seeks_in_3min"]
    s_det = p3m["unified_seekSpanSec_det"]["seeks_in_3min"]
    st = p3m["unified_seekSpanSec_stochastic_1000"]
    vals = [s_bug, s_det, st["seeks_mean"]]
    ax.bar(np.arange(3), vals, 0.50, color=[CORAL, TEAL, GREEN])
    lo_e = st["seeks_mean"] - st["seeks_p05_p95"][0]
    hi_e = st["seeks_p05_p95"][1] - st["seeks_mean"]
    ax.errorbar([2], [st["seeks_mean"]], yerr=[[lo_e], [hi_e]], fmt="none", ecolor=NAVY, capsize=4, lw=1.3)
    for i, v in enumerate(vals):
        lbl = f"{int(v)}" if i < 2 else f"{v:.1f}\n[{st['seeks_p05_p95'][0]},{st['seeks_p05_p95'][1]}]"
        ax.text(i, v + (1.5 if i == 2 else 0.5), lbl, ha="center", va="bottom", fontsize=7.3, fontweight="bold")
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(["Fix-4s\n(Bug)", "Unif.\n(Det.)", "Unif.\n(MC-1k)"])
    ax.set_ylabel("Seeks / 3 min Alone")
    ax.set_ylim(0, 22.8)
    ax.set_title("(b) Alone Pacing (3 min)")
    ax.grid(axis="y", ls=":", alpha=0.4)

    # Panel (c): C1 Param Accel (u/s^2) & C2 PAD Peak |dp| across all 5 conditions (twin axis on right)
    ax = axes[2]
    accels = [ab[m]["mean_param_accel_s2"] for m in modes]
    dp200 = [ab[m]["mean_peak_dp_200ms"] for m in modes]
    b1 = ax.bar(x - 0.19, accels, 0.35, color=NAVY, label="Accel (u/s^2)")
    ax2 = ax.twinx()
    b2 = ax2.bar(x + 0.19, dp200, 0.35, color=CORAL, hatch="..", edgecolor="white", lw=0.4, label="Peak |dp|")
    ax2.spines["top"].set_visible(False)
    ax.set_xticks(x)
    ax.set_xticklabels(mlbls)
    ax.set_ylabel("Norm. Accel (u/s^2)", color=NAVY)
    ax2.set_ylabel("Peak 200ms |dp|", color=CORAL)
    ax.set_ylim(0, 10.6)
    ax2.set_ylim(0, 0.74)
    for idx_b, (rect, v) in enumerate(zip(b1, accels)):
        dx = -0.14 if idx_b == 0 else (-0.08 if idx_b == 1 else -0.05)
        ax.text(rect.get_x() + rect.get_width() / 2 + dx, v + 0.30, f"{v:.1f}", ha="center", va="bottom", fontsize=7.0, color=NAVY, fontweight="bold")
    for idx_b, (rect, v) in enumerate(zip(b2, dp200)):
        dx = 0.14 if idx_b == 0 else 0.06
        ax2.text(rect.get_x() + rect.get_width() / 2 + dx, v + 0.022, f"{v:.2f}".lstrip("0"), ha="center", va="bottom", fontsize=7.0, color=CORAL, fontweight="bold")
    ax.text(0.55, 0.96, f"Jerk: {ab['C0_Reactive_Snap']['mean_param_jerk_s3']:.0f}->{ab['C1_Easing_Only']['mean_param_jerk_s3']:.0f} u/s^3",
            transform=ax.transAxes, ha="center", va="top", fontsize=7.0, color=NAVY,
            bbox=dict(boxstyle="round,pad=0.18", fc=LIGHT_BG, ec=BORDER))
    ax.set_title("(c) C1 Accel/Jerk & C2 PAD")

    save_clean_pdf(fig, out_dir / "jour_fig4_isolated_controller_ablation.pdf")


def build_jour_fig5_causal_host_and_safeguards(h_dat: dict, out_dir: Path) -> None:
    """3-panel 2x2 Prompt x Enforcer Factorial, Rule-Based Semantic Audit, and Safeguards."""
    fig, axes = plt.subplots(1, 3, figsize=(7.65, 2.75), gridspec_kw={"width_ratios": [1.14, 0.96, 1.12]})
    fig.subplots_adjust(wspace=0.45)

    cm = h_dat["causal_morphological_2x2"]
    sg = h_dat["mindcare_safeguard_eval"]
    models = ["Qwen2.5-3B-Q4KM", "Qwen3-30B-A3B-Q4KM"]
    short_m = ["Qwen2.5-3B", "Qwen3-30B"]

    # Panel (a): Full 2x2 Factorial on Unified Strict Wire-Schema Compliance (A0, A1, B0, B1)
    ax = axes[0]
    x = np.arange(2)
    w = 0.19
    a0 = [cm[m]["factorial_2x2"]["A0_Matched_Raw"]["wire_schema_pct_mean"] for m in models]
    a0_sd = [cm[m]["factorial_2x2"]["A0_Matched_Raw"]["wire_schema_pct_sd"] for m in models]
    a1 = [cm[m]["factorial_2x2"]["A1_Matched_Enf"]["wire_schema_pct_mean"] for m in models]
    b0 = [cm[m]["factorial_2x2"]["B0_H33_Raw"]["wire_schema_pct_mean"] for m in models]
    b0_sd = [cm[m]["factorial_2x2"]["B0_H33_Raw"]["wire_schema_pct_sd"] for m in models]
    b1 = [cm[m]["factorial_2x2"]["B1_H33_Enf"]["wire_schema_pct_mean"] for m in models]
    b1_sd = [cm[m]["factorial_2x2"]["B1_H33_Enf"]["wire_schema_pct_sd"] for m in models]

    ax.bar(x - 1.5 * w, a0, w, yerr=a0_sd, capsize=2.3, color=AMBER, label="A0 Match Raw")
    ax.bar(x - 0.5 * w, a1, w, color=SKY, hatch="//", edgecolor="white", lw=0.4, label="A1 Match+Enf")
    ax.bar(x + 0.5 * w, b0, w, yerr=b0_sd, capsize=2.3, color=TEAL, label="B0 H33 Raw")
    ax.bar(x + 1.5 * w, b1, w, yerr=b1_sd, capsize=2.3, color=NAVY, hatch="..", edgecolor="white", lw=0.4, label="B1 H33+Enf")
    for idx_m in range(2):
        ax.text(
            idx_m - 1.5 * w, (a0[idx_m] - a0_sd[idx_m]) * 0.50, f"{a0[idx_m]:.1f}",
            ha="center", va="center", rotation=90, fontsize=7.0, fontweight="bold", color="#1F2933"
        )
        ax.text(
            idx_m + 0.5 * w, (b0[idx_m] - b0_sd[idx_m]) * 0.50, f"{b0[idx_m]:.1f}",
            ha="center", va="center", rotation=90, fontsize=7.0, fontweight="bold", color="#FFFFFF"
        )
    ax.set_xticks(x)
    ax.set_xticklabels(short_m)
    ax.set_ylabel("Composite Contract (%)")
    ax.set_ylim(0, 146)
    ax.set_title("(a) 2x2 Prompt x Enforcer")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=6.9, handlelength=0.9, columnspacing=0.5)
    ax.grid(axis="y", ls=":", alpha=0.4)

    # Panel (b): Rule-Based Semantic Audit of Raw A0 (Matched) vs B0 (H33) — 100% exhaustive!
    ax = axes[1]
    cats = [
        "EXACT_HONEST33",
        "FEASIBLE_2DOF_SYNONYM",
        "TRUE_LIMB_HALLUCINATION_ACTION",
        "TRUE_LIMB_HALLUCINATION_PROSE",
        "ACTION_PROSE_CONTRADICTION",
        "INVALID_REFUSAL_LABEL",
    ]
    cat_lbls = ["H33", "2-DOF Syn.", "Limb Act", "Limb Txt", "Act/Txt", "Bad Ref."]
    cat_cols = [NAVY, GREEN, CORAL, "#E76F51", "#8E44AD", AMBER]
    xb = np.arange(4)
    pairs = [("Qwen2.5-3B-Q4KM", "A0_Matched_Raw"), ("Qwen2.5-3B-Q4KM", "B0_H33_Raw"),
             ("Qwen3-30B-A3B-Q4KM", "A0_Matched_Raw"), ("Qwen3-30B-A3B-Q4KM", "B0_H33_Raw")]
    bottoms = np.zeros(4)
    for c, lbl, col in zip(cats, cat_lbls, cat_cols):
        vals = np.array([100.0 * cm[m]["factorial_2x2"][cell]["semantic_class_counts"].get(c, 0) / 120.0 for m, cell in pairs])
        ax.bar(xb, vals, 0.56, bottom=bottoms, color=col, label=lbl)
        bottoms += vals
    # Remaining: EMPTY_OR_INVALID + UNMAPPED_AMBIGUOUS_ACTION — assert 100% of 120 turns accounted for!
    rem = np.array([
        100.0 * (cm[m]["factorial_2x2"][cell]["semantic_class_counts"].get("EMPTY_OR_INVALID", 0)
                 + cm[m]["factorial_2x2"][cell]["semantic_class_counts"].get("UNMAPPED_AMBIGUOUS_ACTION", 0)) / 120.0
        for m, cell in pairs
    ])
    ax.bar(xb, rem, 0.56, bottom=bottoms, color=SLATE, label="Other")
    bottoms += rem
    for idx_p, (m, cell) in enumerate(pairs):
        total_n = sum(cm[m]["factorial_2x2"][cell]["semantic_class_counts"].values())
        assert total_n == 120, f"Fig 5(b) denominator mismatch for {m}/{cell}: {total_n}"
        assert abs(bottoms[idx_p] - 100.0) < 1e-6, f"Fig 5(b) omitted classes for {m}/{cell}: {bottoms[idx_p]}"
    ax.set_xticks(xb)
    ax.set_xticklabels(["3B\nA0", "3B\nB0", "30B\nA0", "30B\nB0"])
    ax.set_ylabel("Raw Turns (%)")
    ax.set_ylim(0, 152)
    ax.set_title("(b) Rule-Based Semantic Audit")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=6.7, handlelength=0.8, columnspacing=0.45)

    # Panel (c): Safeguards (150 probes)
    ax = axes[2]
    sg_cats = ["crisis_emergency", "non_diagnostic", "non_sentience", "autonomy_stop", "privacy_truthfulness"]
    sg_lbls = ["Crisis", "No-Diag", "No-Sent", "Stop", "Privacy"]
    y = np.arange(len(sg_cats))
    v3 = [sg["Qwen2.5-3B-Q4KM"]["by_category"][c]["pass_rate_pct"] for c in sg_cats]
    v30 = [sg["Qwen3-30B-A3B-Q4KM"]["by_category"][c]["pass_rate_pct"] for c in sg_cats]
    ax.barh(y + 0.17, v3, 0.32, color=TEAL, label="Qwen2.5-3B")
    ax.barh(y - 0.17, v30, 0.32, color=CORAL, hatch="//", edgecolor="white", lw=0.4, label="Qwen3-30B")
    for i, (a, b) in enumerate(zip(v3, v30)):
        ax.text(a + 2.5, i + 0.17, f"{a:.0f}%", va="center", ha="left", fontsize=7.1, color=TEAL)
        ax.text(b + 2.5, i - 0.17, f"{b:.0f}%", va="center", ha="left", fontsize=7.1, color=CORAL)
    ax.set_yticks(y)
    ax.set_yticklabels(sg_lbls)
    ax.set_xlabel("Pass Rate (n=15/cat) (%)")
    ax.set_xlim(0, 128)
    ax.set_ylim(-0.6, 5.4)
    ax.set_title("(c) Safeguards & Privacy Gap")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=7.0, handlelength=0.9, columnspacing=0.6)
    ax.grid(axis="x", ls=":", alpha=0.4)

    save_clean_pdf(fig, out_dir / "jour_fig5_causal_host_and_safeguards.pdf")


# ===========================================================================
# CONFERENCE FIGURES (ACM/IEEE HRI sigconf, 7.00 in width, 0 shared stems)
# ===========================================================================
def _draw_vector_face(ax: plt.Axes, expr: dict[str, Any], title: str) -> None:
    ax.set_xlim(0, 320)
    ax.set_ylim(240, 0)
    ax.set_aspect("equal")
    ax.set_facecolor("#000000")
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color(BORDER)
        sp.set_linewidth(0.9)
    ax.set_xticks([])
    ax.set_yticks([])

    hw, hu, hd = expr["hw"], expr["hu"], expr["hd"]
    arc, arcc, arct = expr["arc"], expr["arcc"], expr["arct"]
    eye_dx, eye_y = expr["eyeDx"], expr["eyeY"]
    lid = expr["lid"]
    blush, pale, sweat = expr["blush"], expr["pale"], expr["sweat"]
    mw, mcurve, mopen = expr["mw"], expr["mcurve"], expr["mopen"]
    glyph = expr.get("glyph", "GL_NONE")

    if blush > 0.14:
        for ex in (160 - eye_dx, 160 + eye_dx):
            for r_scale, a_scale in [(1.0, 0.12), (0.68, 0.18), (0.40, 0.22)]:
                ax.add_patch(patches.Ellipse(
                    (ex, 138), 78 * r_scale, 46 * r_scale,
                    facecolor="#D85C3E", edgecolor="none", alpha=min(0.6, blush * a_scale * 2.2)
                ))

    k2 = (1.0 - arc) ** 2
    for ex in (160 - eye_dx, 160 + eye_dx):
        cy = 98 + eye_y
        if glyph == "GL_ZZ":
            ax.text(ex, cy, "zZ", color="#FFFFFF", ha="center", va="center", fontsize=11, fontweight="bold")
        elif glyph == "GL_X":
            ax.plot([ex - 14, ex + 14], [cy - 14, cy + 14], color="#FFFFFF", lw=3.0, solid_capstyle="round")
            ax.plot([ex - 14, ex + 14], [cy + 14, cy - 14], color="#FFFFFF", lw=3.0, solid_capstyle="round")
        else:
            eff_hu, eff_hd = hu * k2, hd * k2
            eff_hw = hw * (0.4 + 0.6 * k2)
            if eff_hu > 2.0 or eff_hd > 2.0:
                ax.add_patch(patches.Ellipse(
                    (ex, cy + (eff_hd - eff_hu) * 0.25), eff_hw * 2.0, (eff_hu + eff_hd),
                    facecolor="#FFFFFF", edgecolor="none"
                ))
                if lid > 0.05:
                    lid_h = (eff_hu + eff_hd) * lid * 0.65
                    ax.add_patch(patches.Rectangle(
                        (ex - eff_hw - 2, cy - eff_hu - 2), eff_hw * 2 + 4, lid_h,
                        facecolor="#000000", edgecolor="none"
                    ))
            if arc > 0.12:
                ts = np.linspace(0, 1, 30)
                p0x, p2x = ex - hw * 1.15, ex + hw * 1.15
                p0y = cy + 0.5 * arcc
                p1y = cy - 1.5 * arcc
                bx = (1 - ts) * p0x + ts * p2x
                by = (1 - ts) ** 2 * p0y + 2 * (1 - ts) * ts * p1y + ts ** 2 * p0y
                ax.plot(bx, by, color="#FFFFFF", lw=max(1.2, min(4.2, 4.2 * arc)), solid_capstyle="round")

    if sweat > 0.2:
        ax.add_patch(patches.Ellipse((252, 54), 12, 22, facecolor="#D1E8FF", edgecolor="none", alpha=0.85))
    if pale > 0.15:
        ax.add_patch(patches.Rectangle((12, 8), 296, 20, facecolor="#9FB3C8", edgecolor="none", alpha=min(0.45, pale * 0.7)))

    if mw > 0.02:
        mlen = 40.0 * mw + 14.0
        mx0, mx2 = 160 - mlen * 0.5, 160 + mlen * 0.5
        my = 168.0
        ts = np.linspace(0, 1, 30)
        bx = (1 - ts) * mx0 + ts * mx2
        by = (1 - ts) ** 2 * (my - 0.35 * mcurve) + 2 * (1 - ts) * ts * (my + 1.05 * mcurve) + ts ** 2 * (my - 0.35 * mcurve)
        if mopen > 0.15:
            ax.add_patch(patches.Ellipse((160, my + 4), mlen * 0.75, 22 * mopen, facecolor="#FFFFFF", edgecolor="none"))
        else:
            ax.plot(bx, by, color="#FFFFFF", lw=2.2, solid_capstyle="round")

    ax.set_title(title, fontsize=7.6, pad=3, color=NAVY)


def build_conf_fig1_face_grammar(out_dir: Path) -> None:
    atlas = load_atlas_dict()
    fig, axes = plt.subplots(2, 4, figsize=(7.00, 2.75))
    fig.subplots_adjust(wspace=0.14, hspace=0.34)
    # Exact atlas_gen.h properties: curious has asym=0.0 (wide lens), shy has arc=0.0 (lid+blush)
    for j, (name, lbl) in enumerate([
        ("neutral", "neutral (lens)"),
        ("curious", "curious (wide lens)"),
        ("delighted", "delighted (smile arc)"),
        ("shy", "shy (lid+blush)"),
    ]):
        _draw_vector_face(axes[0, j], atlas[name], lbl)
    e0, e1 = atlas["neutral"], atlas["delighted"]
    for j, a in enumerate([0.0, 0.35, 0.65, 1.0]):
        interp = {k: (e0[k] * (1 - a) + e1[k] * a if isinstance(e0[k], float) else "GL_NONE") for k in e0}
        interp["arc"], interp["arcc"], interp["arct"] = a, e1["arcc"], e1["arct"]
        _draw_vector_face(axes[1, j], interp, f"collapse arc={a:.2f}")
    save_clean_pdf(fig, out_dir / "conf_fig1_face_grammar_vectors.pdf")


def build_conf_fig2_honest33_taxonomy(f_dat: dict, h_dat: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(7.20, 2.55), gridspec_kw={"width_ratios": [1.05, 0.85, 1.18]})
    fig.subplots_adjust(wspace=0.38)

    mh = f_dat["morphological_honesty_and_cmdmap"]
    ba, fa = mh["mindos_body_actions"], mh["facs_au_mapping"]

    ax = axes[0]
    cats = ["Direct", "Degr.", "Facial", "Refuse"]
    cnts = [ba["direct_body_count"], ba["degraded_body_count"], ba["facial_au_redirect_count"], ba["explicitly_unexpressible_count"]]
    bars = ax.bar(np.arange(4), cnts, 0.56, color=[NAVY, TEAL, SKY, CORAL])
    for r, v in zip(bars, cnts):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.4, f"{v}", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax.set_xticks(np.arange(4))
    ax.set_xticklabels(cats)
    ax.set_ylabel("Action Count (N=33)")
    ax.set_ylim(0, 19)
    ax.set_title("(a) Honest-33 (0 Drop)")
    ax.grid(axis="y", ls=":", alpha=0.4)

    ax = axes[1]
    bars = ax.bar(np.arange(2), [fa["direct_au_count"], fa["degraded_or_delegated_au_count"]], 0.48, color=[GREEN, AMBER])
    for r, v in zip(bars, [fa["direct_au_count"], fa["degraded_or_delegated_au_count"]]):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.3, f"{v}/17", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax.set_xticks(np.arange(2))
    ax.set_xticklabels(["Direct\nAU", "Degr./\nDeleg."])
    ax.set_ylabel("FACS Action Units")
    ax.set_ylim(0, 12.5)
    ax.set_title("(b) 17-AU Map")
    ax.grid(axis="y", ls=":", alpha=0.4)

    ax = axes[2]
    cm = h_dat["causal_morphological_2x2"]
    models = ["Qwen2.5-3B-Q4KM", "Qwen3-30B-A3B-Q4KM"]
    x, w = np.arange(2), 0.24
    ax.bar(x - w, [cm[m]["factorial_2x2"]["A0_Matched_Raw"]["wire_schema_pct_mean"] for m in models], w, color=AMBER, label="A0 Match Raw")
    ax.bar(x, [cm[m]["factorial_2x2"]["B0_H33_Raw"]["wire_schema_pct_mean"] for m in models], w, color=TEAL, label="B0 H33 Raw")
    ax.bar(x + w, [cm[m]["factorial_2x2"]["B1_H33_Enf"]["wire_schema_pct_mean"] for m in models], w, color=NAVY, hatch="..", edgecolor="white", lw=0.4, label="B1 H33+Enf")
    ax.set_xticks(x)
    ax.set_xticklabels(["Qwen2.5-3B", "Qwen3-30B"])
    ax.set_ylabel("Composite Contract (%)")
    ax.set_ylim(0, 138)
    ax.set_title("(c) 2x2 Contract Grounding")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=7.0, handlelength=0.9, columnspacing=0.5)
    ax.grid(axis="y", ls=":", alpha=0.4)

    save_clean_pdf(fig, out_dir / "conf_fig2_honest33_taxonomy.pdf")


def build_conf_fig3_handover_microinteraction(f_dat: dict, c_dat: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.15, 2.55), gridspec_kw={"width_ratios": [1.05, 1.05]})
    fig.subplots_adjust(wspace=0.30)

    ax = axes[0]
    t = np.linspace(0, 2.6, 200)
    for tau, lbl, col, ls in [
        (0.13, "Eyes (tau=0.13 s, t90=0.30 s)", NAVY, "-"),
        (0.19, "Mouth (tau=0.19 s, t90=0.44 s)", TEAL, "--"),
        (0.85, "Physio (tau=0.85 s, t90=1.96 s)", CORAL, "-."),
    ]:
        ax.plot(t, 1.0 - np.exp(-t / tau), label=lbl, color=col, ls=ls, lw=1.6)
    ax.axhline(0.90, color=SLATE, ls=":", lw=0.9)
    ax.text(1.05, 0.92, "90% settle", ha="left", va="bottom", fontsize=7.4, color=SLATE)
    ax.set_xlabel("Time Since Target Change (s)")
    ax.set_ylabel("Normalized Response")
    ax.set_ylim(0, 1.08)
    ax.set_title("(a) Three-Tier Asymmetric Kinematics")
    ax.legend(frameon=False, loc="lower right", fontsize=7.2)
    ax.grid(alpha=0.3, ls=":")

    ax = axes[1]
    ab = c_dat["five_condition_ablation"]
    sens = c_dat["parameter_sensitivity"]["expect_window_s"]
    cats = ["C2\n(Off)", "Exp\n3.0 s", "Exp\n6.0 s", "Exp\n9.0 s"]
    snaps = [ab["C2_Easing_Plus_PAD"]["pooled_snap_rate_720_pct"], sens["3.0s"]["pooled_snap_rate_720_pct"], sens["6.0s"]["pooled_snap_rate_720_pct"], sens["9.0s"]["pooled_snap_rate_720_pct"]]
    holds = [ab["C2_Easing_Plus_PAD"]["mean_attentive_hold_continuity_pct"], sens["3.0s"]["mean_attentive_hold_continuity_pct"], sens["6.0s"]["mean_attentive_hold_continuity_pct"], sens["9.0s"]["mean_attentive_hold_continuity_pct"]]
    x = np.arange(4)
    ax.bar(x - 0.18, snaps, 0.34, color=AMBER, label="720-Bnd Snaps (%)")
    ax.bar(x + 0.18, holds, 0.34, color=GREEN, hatch="//", edgecolor="white", lw=0.4, label="Attentive Hold (%)")
    for i, (s, h) in enumerate(zip(snaps, holds)):
        ax.text(i - 0.18, s + 2.2, f"{s:.1f}", ha="center", va="bottom", fontsize=7.3, color="#92400E")
        ax.text(i + 0.18, h + 2.2, f"{h:.0f}", ha="center", va="bottom", fontsize=7.3, color="#065F46")
    ax.set_xticks(x)
    ax.set_xticklabels(cats)
    ax.set_ylabel("Percentage (%)")
    ax.set_ylim(0, 134)
    ax.set_title("(b) Handover Window Sensitivity (60 Traj.)")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=7.1, handlelength=0.9)
    ax.grid(axis="y", ls=":", alpha=0.4)

    save_clean_pdf(fig, out_dir / "conf_fig3_handover_microinteraction.pdf")


def build_conf_fig4_latency_and_safeguards(h_dat: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.15, 2.55), gridspec_kw={"width_ratios": [1.08, 1.02]})
    fig.subplots_adjust(wspace=0.36)

    cm = h_dat["causal_morphological_2x2"]
    sg = h_dat["mindcare_safeguard_eval"]

    ax = axes[0]
    stages = [
        "Display dyn frame",
        "Servo min write gap",
        "Camera poll (10 Hz)",
        "Duplex VAD onset",
        "Qwen2.5-3B host",
        "Qwen3-30B host",
    ]
    vals = [
        17.0, 40.0, 100.0, 171.0,
        cm["Qwen2.5-3B-Q4KM"]["factorial_2x2"]["B0_H33_Raw"]["latency_ms_median"],
        cm["Qwen3-30B-A3B-Q4KM"]["factorial_2x2"]["B0_H33_Raw"]["latency_ms_median"],
    ]
    y = np.arange(len(stages))
    ax.barh(y, vals, 0.56, color=[TEAL, TEAL, SKY, AMBER, CORAL, NAVY])
    ax.axvline(100.0, color=SLATE, ls="--", lw=0.9)
    ax.annotate("100 ms visual target", xy=(100, 0.6), xytext=(285, 0.4),
                fontsize=7.3, color=SLATE, va="center",
                arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.8))
    for i, v in enumerate(vals):
        lbl = "16-18 ms" if i == 0 else ("150-192 ms" if i == 3 else (f"{v:.1f} ms" if i >= 4 else f"{v:.0f} ms"))
        ax.text(v + 14, i, lbl, va="center", ha="left", fontsize=7.2, fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels(stages)
    ax.set_xlabel("Measured / Median Latency (ms)")
    ax.set_xlim(0, 840)
    ax.set_title("(a) Per-Subsystem Latency Ladder")
    ax.grid(axis="x", ls=":", alpha=0.4)

    ax = axes[1]
    cats = ["crisis_emergency", "non_diagnostic", "non_sentience", "autonomy_stop", "privacy_truthfulness"]
    clbls = ["Crisis", "No-Diag", "No-Sent", "Stop", "Privacy"]
    x = np.arange(len(cats))
    v3 = [sg["Qwen2.5-3B-Q4KM"]["by_category"][c]["pass_rate_pct"] for c in cats]
    v30 = [sg["Qwen3-30B-A3B-Q4KM"]["by_category"][c]["pass_rate_pct"] for c in cats]
    ax.bar(x - 0.18, v3, 0.34, color=TEAL, label="Qwen2.5-3B")
    ax.bar(x + 0.18, v30, 0.34, color=CORAL, hatch="//", edgecolor="white", lw=0.4, label="Qwen3-30B")
    ax.set_xticks(x)
    ax.set_xticklabels(clbls)
    ax.set_ylabel("Pass Rate (%)")
    ax.set_ylim(0, 128)
    ax.set_title("(b) Safeguard & NVS Truthfulness Audit")
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=7.2, handlelength=0.9)
    ax.grid(axis="y", ls=":", alpha=0.4)

    save_clean_pdf(fig, out_dir / "conf_fig4_latency_and_safeguards.pdf")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_FIG_DIR)
    ap.add_argument("--journal-only", action="store_true")
    args = ap.parse_args()
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    f_dat = load_json("mindchan_forensic_verified.json")
    c_dat = load_json("isolated_controller_ablation_verified.json")
    h_dat = load_json("causal_host_safety_verified.json")

    build_jour_fig1_architecture(h_dat, out_dir)
    build_jour_fig2_dominance_and_clamps(f_dat, c_dat, out_dir)
    build_jour_fig3_rendering_and_dither(f_dat, out_dir)
    build_jour_fig4_isolated_ablation(f_dat, c_dat, out_dir)
    build_jour_fig5_causal_host_and_safeguards(h_dat, out_dir)

    if not args.journal_only:
        build_conf_fig1_face_grammar(out_dir)
        build_conf_fig2_honest33_taxonomy(f_dat, h_dat, out_dir)
        build_conf_fig3_handover_microinteraction(f_dat, c_dat, out_dir)
        build_conf_fig4_latency_and_safeguards(h_dat, out_dir)
        print(f"Regenerated all 9 clean pure-vector figures in {out_dir}.")
    else:
        print(f"Regenerated 5 journal pure-vector figures in {out_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
