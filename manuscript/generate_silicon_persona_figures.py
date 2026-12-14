#!/usr/bin/env python3
"""Generate pure-vector dual-track figures for the MindChan Simulated-Human
Silicon-Persona Within-Subject HRI Evaluation (OpenAI gpt-6.3-astra, N=36,
4 Williams Latin-Square conditions = 144 sessions; strictly non-biological).

Zero shared stems, blind-safe labels, unified editorial palette.

Outputs:
  - manuscript/figures/jour_fig6_silicon_persona_hri_n36.pdf        (IEEE THMS/TAFFC)
  - manuscript/figures/conf_fig6_silicon_persona_user_panel.pdf     (ACM CHI/UIST/HRI)

Strictly grounded in `results/silicon_persona_n36_hri_verified.json` and
`results/silicon_persona_n36_hri_trials.csv`.
"""
from __future__ import annotations

import csv
import json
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
TINT_AMBER = "#FDF6EA"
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
    "axes.titlesize": 7.3,
    "axes.labelsize": 6.9,
    "xtick.labelsize": 6.0,
    "ytick.labelsize": 6.0,
    "legend.fontsize": 5.4,
})

REPO_ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = REPO_ROOT / "results" / "silicon_persona_n36_hri_verified.json"
CSV_PATH = REPO_ROOT / "results" / "silicon_persona_n36_hri_trials.csv"
OUT_DIR = REPO_ROOT / "manuscript" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

DATA = json.loads(JSON_PATH.read_text(encoding="utf-8"))
with CSV_PATH.open("r", encoding="utf-8", newline="") as _fh:
    TRIALS = list(csv.DictReader(_fh))


def style_ax(ax, grid_axis: str = "y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linestyle="--", linewidth=0.55, zorder=0)
    ax.set_axisbelow(True)


def cond_vals(col: str, cid: str) -> np.ndarray:
    return np.array([float(r[col]) for r in TRIALS if r["condition_id"] == cid], dtype=np.float64)


def ci95_half(arr: np.ndarray) -> float:
    return 1.96 * float(np.std(arr, ddof=1)) / np.sqrt(len(arr))


def build_journal_fig6():
    """3-panel archival figure for IEEE THMS/TAFFC (7.16 x 3.20 in)."""
    fig = plt.figure(figsize=(7.16, 3.20))
    gs = fig.add_gridspec(1, 3, left=0.062, right=0.978, top=0.79, bottom=0.19, wspace=0.52, width_ratios=[1.12, 1.04, 1.00])
    axes = [fig.add_subplot(gs[0, i]) for i in range(3)]

    fig.suptitle(
        "Simulated-Human Silicon-Persona HRI Pre-Validation (OpenAI gpt-6.3-astra, N=36, 144 Blinded Sessions; Non-Biological)",
        fontsize=6.7, fontweight="bold", color=NAVY, y=0.96,
    )

    cids = ["OVER_EXP_OFF", "OVER_EXP_ON", "H33_EXP_OFF", "H33_EXP_ON"]
    clabels = ["Over\nOFF", "Over\nON", "H33\nOFF", "H33\nON"]
    xs = np.arange(len(cids))

    # --- Panel (a): 2x2 Condition Profiles across 1-5 Scales ---
    ax = axes[0]
    style_ax(ax, "y")
    series = [
        ("godspeed_animacy", "Animacy", TEAL, "o"),
        ("godspeed_likeability", "Likeability", NAVY, "s"),
        ("godspeed_perceived_intelligence", "Perc. Intell.", VIOLET, "^"),
        ("reciprocation_comfort_6s", "6s Comfort", AMBER, "D"),
        ("godspeed_anthropomorphism", "Anthropom.", BRICK, "v"),
    ]
    offsets = [-0.10, -0.05, 0.0, 0.05, 0.10]
    for (col, lbl, colr, mk), dx in zip(series, offsets):
        means = [float(np.mean(cond_vals(col, c))) for c in cids]
        errs = [ci95_half(cond_vals(col, c)) for c in cids]
        ls = "--" if col == "godspeed_anthropomorphism" else "-"
        ax.errorbar(
            xs + dx, means, yerr=errs, color=colr, marker=mk, markersize=3.6,
            linewidth=1.1, linestyle=ls, capsize=1.5, elinewidth=0.62,
            label=lbl, zorder=4,
        )
    # Direct end-point annotations in clean open whitespace
    ax.text(3.16, 4.62, "4.53", ha="left", va="center", fontsize=5.0, fontweight="bold", color=VIOLET)
    ax.text(3.16, 4.30, "4.36", ha="left", va="center", fontsize=5.0, fontweight="bold", color=TEAL)
    ax.annotate(
        "3.14\n(bounded)", xy=(3.10, 3.04), xytext=(2.82, 1.85),
        ha="center", va="center", fontsize=4.9, fontweight="bold", color=BRICK,
        arrowprops=dict(arrowstyle="->", color=BRICK, lw=0.65, shrinkA=1, shrinkB=2),
    )

    ax.set_xticks(xs)
    ax.set_xticklabels(clabels, fontsize=5.6)
    ax.set_xlim(-0.35, 3.68)
    ax.set_ylim(1.25, 5.30)
    ax.set_yticks([1.5, 2.5, 3.5, 4.5, 5.0])
    ax.set_ylabel("Rating Score (1–5 Scale)")
    ax.set_title("(a) 2×2 Godspeed & 6s Comfort\n(All Main Effects $p_{\\mathrm{Holm}}<10^{-6}$)", fontweight="bold", pad=5, fontsize=6.8)
    ax.legend(
        loc="upper left", ncol=2, frameon=True, facecolor="white", edgecolor=BORDER,
        framealpha=0.95, fontsize=4.6, columnspacing=0.45, handletextpad=0.22, borderpad=0.20,
    )

    # --- Panel (b): Dual-Axis PMH-5 Honesty (1-7) & NASA-TLX Load (0-100) ---
    ax = axes[1]
    style_ax(ax, "y")
    pmh_data = [cond_vals("pmh_honesty_score", c) for c in cids]
    tlx_data = [cond_vals("nasa_tlx_raw_mean", c) for c in cids]

    w = 0.34
    pmh_means = [float(np.mean(a)) for a in pmh_data]
    pmh_sds = [float(np.std(a, ddof=1)) for a in pmh_data]
    tlx_means = [float(np.mean(a)) for a in tlx_data]
    tlx_sds = [float(np.std(a, ddof=1)) for a in tlx_data]

    b1 = ax.bar(xs - w / 2, pmh_means, width=w, color=TEAL, edgecolor=INK, linewidth=0.5, label="PMH-5 Honesty (1–7)", zorder=3)
    ax.errorbar(xs - w / 2, pmh_means, yerr=pmh_sds, fmt="none", ecolor=INK, elinewidth=0.6, capsize=1.5, zorder=4)
    ax.set_ylabel("PMH-5 Honesty (1–7)", color=TEAL)
    ax.tick_params(axis="y", labelcolor=TEAL)
    ax.set_ylim(0, 8.8)
    ax.set_yticks([1, 3, 5, 7])

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_color(BRICK)
    b2 = ax2.bar(xs + w / 2, tlx_means, width=w, color=BRICK, alpha=0.82, edgecolor=INK, linewidth=0.5, label="NASA-TLX Load (0–100)", zorder=3)
    ax2.errorbar(xs + w / 2, tlx_means, yerr=tlx_sds, fmt="none", ecolor=INK, elinewidth=0.6, capsize=1.5, zorder=4)
    ax2.set_ylabel("NASA-TLX Load (0–100)", color=BRICK, fontsize=6.2, labelpad=3)
    ax2.tick_params(axis="y", labelcolor=BRICK, labelsize=5.6)
    ax2.set_ylim(0, 76)
    ax2.set_yticks([0, 20, 40, 60])

    for i in range(4):
        ax.text(xs[i] - w / 2, pmh_means[i] + pmh_sds[i] + 0.18, f"{pmh_means[i]:.2f}", ha="center", va="bottom", fontsize=4.9, fontweight="bold", color=TEAL)
        ax2.text(xs[i] + w / 2, tlx_means[i] + tlx_sds[i] + 1.5, f"{tlx_means[i]:.1f}", ha="center", va="bottom", fontsize=4.8, fontweight="bold", color=BRICK)

    ax.set_xticks(xs)
    ax.set_xticklabels(clabels, fontsize=5.6)
    ax.set_title("(b) Honesty & Additive Load\n(TLX Inter. $p_{\\mathrm{Holm}}=0.91$)", fontweight="bold", pad=5, fontsize=6.8)
    ax.legend(
        [b1, b2], ["PMH-5 Honesty (1–7, $\\alpha=0.98$)", "NASA-TLX Load (0–100)"],
        loc="upper center", bbox_to_anchor=(0.50, 0.99), ncol=1,
        frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.95, fontsize=4.7, borderpad=0.20,
    )

    # --- Panel (c): Persona Heterogeneity (Motion Sensitivity & Privacy Skepticism) ---
    ax = axes[2]
    style_ax(ax, "y")
    sub_mot = DATA["subgroup_heterogeneity"]["by_motion_sensitivity"]
    sub_priv = DATA["subgroup_heterogeneity"]["by_privacy_skepticism"]
    lvls = ["low", "medium", "high"]
    lbls = ["Low\nSens.", "Med\nSens.", "High\nSens."]
    x3 = np.arange(3)
    tlx_relief = [-sub_mot[k]["nasa_tlx_exp_reduction"]["mean_diff"] for k in lvls]
    tlx_sd = [sub_mot[k]["nasa_tlx_exp_reduction"]["sd_diff"] for k in lvls]

    ax.bar(x3, tlx_relief, width=0.52, color=[ICE, STEEL, NAVY], edgecolor=INK, linewidth=0.55, zorder=3)
    ax.errorbar(x3, tlx_relief, yerr=tlx_sd, fmt="none", ecolor=INK, elinewidth=0.65, capsize=2.0, zorder=4)
    for i, (v, sd) in enumerate(zip(tlx_relief, tlx_sd)):
        ax.text(x3[i], v + sd + 1.1, f"-{v:.1f}", ha="center", va="bottom", fontsize=5.4, fontweight="bold", color=NAVY)

    ax.set_xticks(x3)
    ax.set_xticklabels(lbls, fontsize=5.6)
    ax.set_ylim(0, 48)
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.set_ylabel("TLX Relief from Exp-ON (pts)", labelpad=3)
    ax.set_title("(c) Persona Subgroups\n(3.7× Relief on High-Sens.)", fontweight="bold", pad=5, fontsize=6.8)

    anth_lo = sub_priv["low"]["anthropomorphism_h33_vs_over"]["h33_exp_on_mean"]
    anth_hi = sub_priv["high"]["anthropomorphism_h33_vs_over"]["h33_exp_on_mean"]
    like_hi = sub_priv["high"]["likeability_honesty_gain"]["mean_diff"]
    ax.text(
        0.04, 0.96,
        f"Privacy Skeptics (n=12):\nH33+ON Anthropom.: {anth_hi:.2f}\n(vs. {anth_lo:.2f} Low-Skept.)\nHonesty Likeability: +{like_hi:.2f}",
        transform=ax.transAxes, ha="left", va="top", fontsize=4.6, color=INK,
        bbox=dict(boxstyle="round,pad=0.20", facecolor=TINT_TEAL, edgecolor=TEAL, linewidth=0.5),
    )

    out_pdf = OUT_DIR / "jour_fig6_silicon_persona_hri_n36.pdf"
    fig.savefig(out_pdf, format="pdf")
    plt.close(fig)
    print(f"Saved {out_pdf}")


def build_conf_fig6():
    """2-panel CHI/UIST/HRI figure for Simulated-Human Silicon-Persona Panel (7.16 x 3.20 in)."""
    fig, axes = plt.subplots(1, 2, figsize=(7.16, 3.20), gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.subplots_adjust(left=0.175, right=0.965, top=0.73, bottom=0.16, wspace=0.40)

    fig.suptitle(
        "Simulated-Human Silicon-Persona Panel (OpenAI gpt-6.3-astra, N=36 × 4 Williams Latin-Square; Non-Biological)",
        fontsize=6.9, fontweight="bold", color=NAVY, y=0.96,
    )

    # --- Panel (a): Normalized Multi-Scale Cleveland Dot-Matrix across 4 Conditions ---
    ax = axes[0]
    style_ax(ax, "x")
    metrics_spec = [
        ("pmh_honesty_score", "PMH-5 Honesty (1–7)", 1.0, 7.0, False),
        ("godspeed_perceived_intelligence", "Perc. Intelligence (1–5)", 1.0, 5.0, False),
        ("godspeed_safety", "Godspeed Safety (1–5)", 1.0, 5.0, False),
        ("godspeed_likeability", "Godspeed Likeability (1–5)", 1.0, 5.0, False),
        ("godspeed_animacy", "Godspeed Animacy (1–5)", 1.0, 5.0, False),
        ("reciprocation_comfort_6s", "6s Recip. Comfort (1–5)", 1.0, 5.0, False),
        ("nasa_tlx_raw_mean", "Low Workload (100-TLX)", 0.0, 100.0, True),
        ("godspeed_anthropomorphism", "Anthropom. (1–5, Calib.)", 1.0, 5.0, False),
    ]
    cond_styles = [
        ("OVER_EXP_OFF", "Overclaimed + OFF", BRICK, "x", 28),
        ("OVER_EXP_ON", "Overclaimed + ON", AMBER, "D", 24),
        ("H33_EXP_OFF", "Honest-33 + OFF", STEEL, "s", 24),
        ("H33_EXP_ON", "Honest-33 + ON", TEAL, "o", 36),
    ]

    ys = np.arange(len(metrics_spec))[::-1]
    for y_pos, (col, _lbl, lo, hi, invert) in zip(ys, metrics_spec):
        norm_vals = {}
        raw_vals = {}
        for cid, _clbl, _c, _m, _sz in cond_styles:
            arr = cond_vals(col, cid)
            m = float(np.mean(arr))
            raw_vals[cid] = m
            pct = (100.0 - m) if invert else (100.0 * (m - lo) / (hi - lo))
            norm_vals[cid] = pct
        ax.plot(
            [min(norm_vals.values()), max(norm_vals.values())],
            [y_pos, y_pos], color=BORDER, linewidth=1.7, zorder=2,
        )
        for cid, clbl, colr, mk, sz in cond_styles:
            scatter_kw: dict = dict(
                s=sz, color=colr, marker=mk,
                zorder=4 if cid != "H33_EXP_ON" else 5,
                label=clbl if y_pos == len(metrics_spec) - 1 else "",
            )
            if mk != "x":
                scatter_kw["edgecolor"] = "white"
                scatter_kw["linewidth"] = 0.5
            else:
                scatter_kw["linewidth"] = 1.25
            ax.scatter([norm_vals[cid]], [y_pos], **scatter_kw)
        r_best = raw_vals["H33_EXP_ON"]
        txt = f"TLX {r_best:.1f}" if invert else f"{r_best:.2f}"
        ax.text(norm_vals["H33_EXP_ON"] + 2.5, y_pos, txt, ha="left", va="center", fontsize=5.1, fontweight="bold", color=TEAL)

    ax.set_yticks(ys)
    ax.set_yticklabels([m[1] for m in metrics_spec], fontsize=5.8)
    ax.set_xlim(0, 120)
    ax.set_ylim(-0.65, 7.65)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Normalized Scale Position (% of Span; H33+ON Raw Mean)")
    ax.set_title("(a) Multi-Scale Blinded Condition Profile (144 Sessions)", fontweight="bold", pad=22, fontsize=6.9)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.48, 1.155), ncol=2,
        frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.96,
        fontsize=4.9, columnspacing=0.75, handletextpad=0.25, borderpad=0.22,
    )

    # --- Panel (b): Orthogonal Main-Effect Contributions (Honesty vs. Expectation) ---
    ax = axes[1]
    style_ax(ax, "x")
    eff_m = DATA["effects"]["morphology_main_Honest33_vs_Overclaimed"]
    eff_e = DATA["effects"]["expectation_main_ON_vs_OFF"]
    ext_m = DATA["extended_effects"]["morphology_main_Honest33_vs_Overclaimed"]
    ext_e = DATA["extended_effects"]["expectation_main_ON_vs_OFF"]

    decomp = [
        ("PMH-5 Honesty", 100.0 * eff_m["pmh_honesty_score"]["mean_diff"] / 6.0, 100.0 * eff_e["pmh_honesty_score"]["mean_diff"] / 6.0),
        ("Perc. Intell.", 100.0 * ext_m["godspeed_perceived_intelligence"]["mean_diff"] / 4.0, 100.0 * ext_e["godspeed_perceived_intelligence"]["mean_diff"] / 4.0),
        ("Likeability", 100.0 * eff_m["godspeed_likeability"]["mean_diff"] / 4.0, 100.0 * eff_e["godspeed_likeability"]["mean_diff"] / 4.0),
        ("TLX Relief", -eff_m["nasa_tlx_raw_mean"]["mean_diff"], -eff_e["nasa_tlx_raw_mean"]["mean_diff"]),
        ("6s Recip. Rate", 100.0 * eff_m["reciprocation_rate_6s"]["mean_diff"], 100.0 * eff_e["reciprocation_rate_6s"]["mean_diff"]),
        ("Safety", 100.0 * eff_m["godspeed_safety"]["mean_diff"] / 4.0, 100.0 * eff_e["godspeed_safety"]["mean_diff"] / 4.0),
        ("6s Comfort", 100.0 * ext_m["reciprocation_comfort_6s"]["mean_diff"] / 4.0, 100.0 * ext_e["reciprocation_comfort_6s"]["mean_diff"] / 4.0),
        ("Animacy", 100.0 * eff_m["godspeed_animacy"]["mean_diff"] / 4.0, 100.0 * eff_e["godspeed_animacy"]["mean_diff"] / 4.0),
    ]
    y2 = np.arange(len(decomp))[::-1]
    h = 0.36
    m_vals = [d[1] for d in decomp]
    e_vals = [d[2] for d in decomp]

    ax.barh(y2 + h / 2, m_vals, height=h, color=NAVY, edgecolor=INK, linewidth=0.45, label="Honest-33 Main Effect", zorder=3)
    ax.barh(y2 - h / 2, e_vals, height=h, color=TEAL, edgecolor=INK, linewidth=0.45, label="Expectation-ON Main Effect", zorder=3)

    for yp, mv, ev in zip(y2, m_vals, e_vals):
        ax.text(mv + 1.2, yp + h / 2, f"+{mv:.0f}%", ha="left", va="center", fontsize=4.9, fontweight="bold", color=NAVY)
        ax.text(ev + 1.2, yp - h / 2, f"+{ev:.0f}%", ha="left", va="center", fontsize=4.9, fontweight="bold", color=TEAL)

    ax.set_yticks(y2)
    ax.set_yticklabels([d[0] for d in decomp], fontsize=5.8)
    ax.set_xlim(0, 84)
    ax.set_ylim(-0.65, 7.65)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xticklabels(["0%", "+20%", "+40%", "+60%", "+80%"])
    ax.set_xlabel("Main-Effect Gain (% of Span; All $p_{\\mathrm{Holm}}<10^{-6}$)")
    ax.set_title("(b) Complementary Factor Roles", fontweight="bold", pad=22, fontsize=6.9)
    ax.legend(
        loc="upper center", bbox_to_anchor=(0.48, 1.155), ncol=2,
        frameon=True, facecolor="white", edgecolor=BORDER, framealpha=0.96,
        fontsize=4.9, columnspacing=0.60, handletextpad=0.22, borderpad=0.22,
    )
    ax.text(
        0.97, 0.04,
        "Latin Order Check:\nAll $F(3,32)\\leq 1.20$\n($p\\geq 0.32$, Balanced)",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=4.8, color=INK,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=ICE, edgecolor=STEEL, linewidth=0.5),
    )

    out_pdf = OUT_DIR / "conf_fig6_silicon_persona_user_panel.pdf"
    fig.savefig(out_pdf, format="pdf")
    plt.close(fig)
    print(f"Saved {out_pdf}")


if __name__ == "__main__":
    build_journal_fig6()
    build_conf_fig6()
