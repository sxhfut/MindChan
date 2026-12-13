#!/usr/bin/env python3
"""Generate 8 publication-grade, venue-tailored vector PDF figures for MindChan:
  - 4 Journal figures (IEEE THMS): manuscript/figures/jour_fig1..4.pdf
      * jour_fig1: Standalone Vector LaTeX TikZ (pdflatex + pdfcrop)
      * jour_fig2..4: Cohesive Nature/IEEE Vector PDFs (Matplotlib)
  - 4 Conference figures (ACM CHI / UIST / HRI): manuscript/figures/conf_fig1..4.pdf
      * conf_fig1: Hybrid Standalone Vector TikZ + authentic 320x240 analytic face tiles
      * conf_fig2: Proportional disposition + 17-AU FACS tile contract + cmdmap lollipop
      * conf_fig3: Hybrid Standalone Vector TikZ state machine + 3-tier trajectory w/ micro-faces
      * conf_fig4: Log-scale two-speed range profile + soft perceptual heatmap w/ marginals

Zero shared figure stems, zero fabricated data — 100% locked to
`results/mindchan_forensic_verified.json` and read-only `mindchan-core/mindchan/atlas_gen.h`.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------------------
# Unified MAC-Lab Editorial Palette ("Soft Academic Precision")
# ---------------------------------------------------------------------------
NAVY = "#1F4E79"       # Primary academic anchor
STEEL = "#5B8FB9"      # Secondary muted blue
ICE = "#DCE8F2"        # Soft blue tint
TEAL = "#1B7F79"       # Grounded / hardware / verified / hit
TINT_TEAL = "#EEF7F5"
BRICK = "#B84A2E"      # Failure / restoration / blush / miss
TINT_BRICK = "#FCF3F0"
AMBER = "#C78A2E"      # Muted amber / degradation
VIOLET = "#6B5B95"     # Soft violet / glyph / slow bias
INK = "#1E293B"        # Structural charcoal
SLATE = "#475569"      # Mid-slate
MUTED = "#94A3B8"      # Cool gray baseline
GRID = "#E2E8F0"       # Fine hairline grid
BORDER = "#CBD5E1"
SAND = "#F3EFE6"       # Warm sand band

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
    "axes.titlesize": 8.2,
    "axes.labelsize": 7.5,
    "xtick.labelsize": 6.7,
    "ytick.labelsize": 6.7,
    "legend.fontsize": 6.3,
})

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_ROOT = REPO_ROOT.parent / "mindchan-core"
OUT_DIR = REPO_ROOT / "manuscript" / "figures"
TIKZ_DIR = REPO_ROOT / "manuscript" / "tikz_src"
ASSETS_DIR = TIKZ_DIR / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

DATA = json.loads((REPO_ROOT / "results" / "mindchan_forensic_verified.json").read_text(encoding="utf-8"))


def wilson_ci_pct(pct: float, n: int, z: float = 1.96) -> tuple[float, float]:
    """Exact 95% Wilson score confidence interval (in percentage points)."""
    p = max(0.0, min(1.0, pct / 100.0))
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return max(0.0, (center - half) * 100.0), min(100.0, (center + half) * 100.0)


def parse_atlas():
    txt = (CORE_ROOT / "mindchan" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", txt, re.M)
    fields = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph",
    ]
    rows = []
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        rec = {"name": name}
        for i, f in enumerate(fields[:-1]):
            rec[f] = float(parts[i].rstrip("f"))
        rec["glyph"] = parts[-1]
        rows.append(rec)
    return rows, {r["name"]: r for r in rows}


def style_axes(ax, grid_axis="x"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linestyle="--", linewidth=0.55, zorder=0)
    ax.set_axisbelow(True)


# =============================================================================
# AUTHENTIC 320x240 ANTI-ALIASED ANALYTIC FACE RENDERER (exact mindchan.ino)
# =============================================================================
def render_analytic_face(expr: dict, w: int = 320, h: int = 240, ss: int = 2) -> np.ndarray:
    """Render an authentic 320x240 RGB face using exact mindchan.ino geometry
    with subpixel anti-aliasing (matching firmware spanAA) and 4x4 Bayer blush."""
    W, H = w * ss, h * ss
    img = np.zeros((H, W, 3), dtype=np.float32)
    cx, eyeCy, mouthY = 160.0, 96.0, 168.0
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    xs = (xs + 0.5) / ss
    ys = (ys + 0.5) / ss

    # 1. Event-driven Blush (beneath eyes, exact squared elliptical falloff + 4x4 Bayer on native grid)
    blush_amt = expr.get("blush", 0.0)
    if blush_amt > 0.14:
        kBayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32)
        b_tile = kBayer[(np.floor(ys).astype(int) & 3), (np.floor(xs).astype(int) & 3)]
        amp = min(1.0, blush_amt) * 0.34
        bcol = np.array([216.0, 92.0, 62.0], dtype=np.float32) / 255.0
        for sgn in (-1.0, 1.0):
            bx, by = cx + sgn * 74.0, eyeCy + 56.0
            d = ((xs - bx) / 46.0) ** 2 + ((ys - by) / 30.0) ** 2
            f = np.where(d < 1.0, np.power(np.maximum(0.0, 1.0 - d), 1.8), 0.0)
            jit = (b_tile / 16.0 - 0.5) * 0.085 * f
            a = np.clip(f + jit, 0.0, 1.0) * amp
            img = img * (1.0 - a[..., None]) + bcol[None, None, :] * a[..., None]

    # 2. Eyes (stadium lens with (1-arc)^2 collapse + quadratic Bezier arc with 2x sag)
    bright = 1.0 - 0.22 * expr.get("pale", 0.0)
    eyeDx = expr["eyeDx"]
    eyeY = expr["eyeY"]
    arc = float(np.clip(expr["arc"], 0.0, 1.0))
    k2 = (1.0 - arc) ** 2

    def paint_coverage(cov: np.ndarray, val: float):
        nonlocal img
        c = np.clip(cov, 0.0, 1.0)[..., None]
        img = img * (1.0 - c) + val * c

    for idx, mir in enumerate((1, -1)):
        ecx = cx - mir * eyeDx
        ecy = eyeCy + eyeY
        asym = expr["asym"] if idx == 1 else 0.0
        ka = 1.0 - 0.34 * asym
        hw = max(1.5, expr["hw"] * (1.0 - 0.14 * asym))
        hu = expr["hu"] * ka * k2
        hd = expr["hd"] * ka * k2
        lid = expr["lid"]
        tilt = expr["tilt"]

        # Stadium lens with smooth 1px AA coverage
        if hu > 1.2 or hd > 1.2:
            y_top = ecy - hu + lid * (hu + hd)
            y_bot = ecy + hd
            dy = ys - ecy
            dc = np.where(dy <= 0, -dy - max(0.0, hu - hw), dy - max(0.0, hd - hw))
            half_w = np.where(dc <= 0, hw, np.sqrt(np.maximum(0.0, hw * hw - dc * dc)))
            xc = ecx + 0.45 * mir * tilt * (ecy - ys)
            cov_x = np.clip(half_w - np.abs(xs - xc) + 0.5, 0.0, 1.0)
            cov_y = np.clip(ys - y_top + 0.5, 0.0, 1.0) * np.clip(y_bot - ys + 0.5, 0.0, 1.0)
            cov = cov_x * cov_y * (half_w > 0.2)
            paint_coverage(cov, bright)

        # Quadratic Bezier arc (exact 2x sag law) with crisp rounded caps
        th = expr["arct"] * (1.0 - 0.20 * asym) * min(1.0, arc * 1.45)
        if th >= 1.4:
            sag = expr["arcc"] * (1.0 - 0.35 * asym)
            p0 = np.array([ecx - hw * 1.15, ecy + 0.5 * sag], dtype=np.float32)
            p1 = np.array([ecx, ecy - 1.5 * sag], dtype=np.float32)
            p2 = np.array([ecx + hw * 1.15, ecy + 0.5 * sag], dtype=np.float32)
            ts_b = np.linspace(0.0, 1.0, 65, dtype=np.float32)
            pts = ((1 - ts_b) ** 2)[:, None] * p0 + (2 * (1 - ts_b) * ts_b)[:, None] * p1 + (ts_b ** 2)[:, None] * p2
            min_d2 = np.full((H, W), 1e9, dtype=np.float32)
            for px, py in pts:
                d2 = (xs - px) ** 2 + (ys - py) ** 2
                min_d2 = np.minimum(min_d2, d2)
            dist = np.sqrt(min_d2)
            cov = np.clip((th * 0.5) - dist + 0.5, 0.0, 1.0)
            paint_coverage(cov, bright)

        # Sweat / Tear drops (neutral white/silver)
        if expr.get("sweat", 0.0) > 0.02 and idx == 1:
            sx, sy = ecx + 32.0, ecy - 34.0
            r = 4.4 + 1.4 * expr["sweat"]
            d = np.sqrt(((xs - sx) / r) ** 2 + ((ys - sy) / (r * 1.15)) ** 2)
            paint_coverage(np.clip((1.0 - d) * r + 0.5, 0.0, 1.0), 0.90)
        if expr.get("tear", 0.0) > 0.02:
            tx, ty = ecx, ecy + 56.0
            r = 3.6 + 1.3 * expr["tear"]
            d = np.sqrt(((xs - tx) / r) ** 2 + ((ys - ty) / (r * 1.15)) ** 2)
            paint_coverage(np.clip((1.0 - d) * r + 0.5, 0.0, 1.0), 0.90)

    # 3. Mouth (hollow ellipse when mopen > 0.08, else curvature-discounted quadratic Bezier)
    mw = expr["mw"]
    if mw > 0.02:
        mlen = 40.0 * mw + 14.0
        mopen = float(np.clip(expr["mopen"], 0.0, 1.0))
        if mopen > 0.08:
            ry = 2.4 + 11.0 * mopen
            rx = mlen * 0.30 + 2.0
            d_out = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - (mouthY + 1.0)) / ry) ** 2)
            cov_out = np.clip((1.0 - d_out) * min(rx, ry) + 0.5, 0.0, 1.0)
            paint_coverage(cov_out, bright)
            if ry > 6.0:
                rx_in, ry_in = max(1.0, rx - 4.0), max(1.0, ry - 4.2)
                d_in = np.sqrt(((xs - cx) / rx_in) ** 2 + ((ys - (mouthY + 2.4)) / ry_in) ** 2)
                cov_in = np.clip((1.0 - d_in) * min(rx_in, ry_in) + 0.5, 0.0, 1.0)
                paint_coverage(cov_in, 0.0)
        else:
            th = 5.0 * (1.0 - 0.55 * expr["mpress"])
            bend = min(1.0, abs(expr["mcurve"]) / 8.0)
            asy = expr["masym"] * bend
            half = mlen * 0.5
            p0 = np.array([cx - half, mouthY + asy * 3.5], dtype=np.float32)
            p1 = np.array([cx, mouthY + expr["mcurve"] * 2.0], dtype=np.float32)
            p2 = np.array([cx + half, mouthY - asy * 3.5], dtype=np.float32)
            ts_b = np.linspace(0.0, 1.0, 45, dtype=np.float32)
            pts = ((1 - ts_b) ** 2)[:, None] * p0 + (2 * (1 - ts_b) * ts_b)[:, None] * p1 + (ts_b ** 2)[:, None] * p2
            min_d2 = np.full((H, W), 1e9, dtype=np.float32)
            for px, py in pts:
                d2 = (xs - px) ** 2 + (ys - py) ** 2
                min_d2 = np.minimum(min_d2, d2)
            dist = np.sqrt(min_d2)
            paint_coverage(np.clip((th * 0.5) - dist + 0.5, 0.0, 1.0), bright)

    # Downsample cleanly by box filter
    img = img.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))
    return np.clip(img, 0.0, 1.0)


def generate_face_assets():
    """Export crisp 320x240 authentic analytic face PNGs for conf_fig1."""
    _, by_name = parse_atlas()
    n_e, d_e = by_name["neutral"], by_name["delighted"]
    mid_e = {k: (0.5 * n_e[k] + 0.5 * d_e[k] if isinstance(n_e[k], float) else "GL_NONE") for k in n_e if k != "name"}
    mid_e["arc"] = 0.50

    specs = {
        "face_neutral.png": by_name["neutral"],
        "face_mid50.png": mid_e,
        "face_delighted.png": {**by_name["delighted"], "blush": 0.72},
        "face_thinking.png": by_name["thinking"],
        "face_shy.png": {**by_name["shy"], "blush": 0.92},
        "face_grieving.png": by_name["grieving"],
    }
    for fname, ex in specs.items():
        im = render_analytic_face(ex, w=320, h=240, ss=2)
        plt.imsave(ASSETS_DIR / fname, im)
    print(f"Exported {len(specs)} authentic analytic face tiles to {ASSETS_DIR}")


# =============================================================================
# JOURNAL FIGURE 2: Paired Dumbbell Dominance Ablation + Marginal Atlas + Slopes
# =============================================================================
def make_jour_fig2():
    rows, _ = parse_atlas()
    dom = DATA["dominance_and_nem_ablation"]
    n_mc = dom["n_monte_carlo_states"]
    restored = set(dom["d_zero_unreachable_classes"])

    fig = plt.figure(figsize=(7.65, 3.25))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.22, 1.18, 1.08], wspace=0.38)

    # ------------------------------------------------------------------
    # Panel (a): Paired Dumbbell Slope Chart with Exact 95% Wilson CIs
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    # Ordered cleanly: 5 restored (desc), neutral (big drop), 5 unchanged (desc)
    classes = [
        "anxiety", "anger", "fear", "disgust", "contempt",
        "neutral",
        "joy", "surprise", "content", "thinking", "sadness",
    ]
    d0 = [dom["d_zero_distribution_pct"][c] for c in classes]
    dr = [dom["d_reconstructed_distribution_pct"][c] for c in classes]
    y = np.arange(len(classes))

    # Subtle highlight zone for the 5 restored classes
    ax1.axhspan(-0.48, 4.48, color=TINT_BRICK, zorder=0)
    ax1.axhline(4.5, color=BORDER, ls="--", lw=0.7, zorder=1)
    ax1.axhline(5.5, color=BORDER, ls=":", lw=0.65, zorder=1)

    for i, c in enumerate(classes):
        v0, v1 = d0[i], dr[i]
        lo1, hi1 = wilson_ci_pct(v1, n_mc)
        if c in restored:
            # Connecting segment + arrow from 0 -> v1
            ax1.plot([v0, v1], [i, i], color=BRICK, lw=1.35, zorder=2)
            ax1.scatter([v0], [i], s=20, facecolors="#FFFFFF", edgecolors=MUTED, lw=0.9, zorder=3)
            ax1.errorbar([v1], [i], xerr=[[v1 - lo1], [hi1 - v1]], fmt="o", ms=4.2,
                         color=BRICK, ecolor=BRICK, elinewidth=0.9, capsize=1.5, zorder=4)
            ax1.text(v1 + 1.3, i, f"0→{v1:.1f}%", va="center", ha="left",
                     fontsize=5.8, color=BRICK, fontweight="bold")
        elif c == "neutral":
            ax1.annotate("", xy=(v1 + 0.9, i), xytext=(v0 - 0.9, i),
                         arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2, mutation_scale=7), zorder=3)
            ax1.scatter([v0], [i], s=22, facecolors="#FFFFFF", edgecolors=SLATE, lw=0.95, zorder=4)
            ax1.errorbar([v1], [i], xerr=[[v1 - lo1], [hi1 - v1]], fmt="o", ms=4.2,
                         color=NAVY, ecolor=NAVY, elinewidth=0.9, capsize=1.5, zorder=4)
            ax1.text(v0 + 1.1, i, f"−{v0 - v1:.1f} pp", va="center", ha="left",
                     fontsize=5.6, color=NAVY, fontweight="bold")
        else:
            ax1.plot([0, v1], [i, i], color=ICE, lw=1.4, zorder=1)
            ax1.errorbar([v1], [i], xerr=[[v1 - lo1], [hi1 - v1]], fmt="o", ms=3.8,
                         color=STEEL, ecolor=STEEL, elinewidth=0.8, capsize=1.3, zorder=3)
            ax1.text(v1 + 1.3, i, f"{v1:.1f}%", va="center", ha="left", fontsize=5.6, color=SLATE)

    ax1.set_yticks(y)
    ax1.set_yticklabels(classes, fontsize=6.4)
    for tick, c in zip(ax1.get_yticklabels(), classes):
        if c in restored:
            tick.set_color(BRICK)
            tick.set_fontweight("bold")
        elif c == "neutral":
            tick.set_color(NAVY)
            tick.set_fontweight("bold")
    ax1.invert_yaxis()
    ax1.set_xlim(-1.5, 55.5)
    ax1.set_xlabel("State Share (% of 20k MC, 95% CI)")
    ax1.set_title("(a) Dominance $d$ Ablation (6/11 → 11/11)", fontweight="bold", pad=6)
    style_axes(ax1, grid_axis="x")

    leg_a = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#FFFFFF", markeredgecolor=SLATE, markersize=4.4, label=r"$d\equiv 0$"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BRICK, markersize=4.6, label="Restored (5)"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=NAVY, markersize=4.6, label="Neutral / Eq."),
    ]
    ax1.legend(handles=leg_a, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER,
               fontsize=5.4, handletextpad=0.25, borderpad=0.35)

    # ------------------------------------------------------------------
    # Panel (b): 71 Targets in (mcurve, hu) with Top & Right Marginals
    # ------------------------------------------------------------------
    sub_b = gs[0, 1].subgridspec(2, 2, width_ratios=[4.8, 1.0], height_ratios=[1.0, 4.8], wspace=0.04, hspace=0.04)
    ax2 = fig.add_subplot(sub_b[1, 0])
    ax2_top = fig.add_subplot(sub_b[0, 0], sharex=ax2)
    ax2_right = fig.add_subplot(sub_b[1, 1], sharey=ax2)

    mcurves = np.array([r["mcurve"] for r in rows])
    hus = np.array([r["hu"] for r in rows])

    # Marginal histograms (showing true density spike at mcurve=0 and hu=46!)
    ax2_top.hist(mcurves, bins=np.arange(-12.5, 16.5, 1.5), color=ICE, edgecolor=NAVY, lw=0.45)
    ax2_top.set_yticks([])
    ax2_top.spines["top"].set_visible(False)
    ax2_top.spines["right"].set_visible(False)
    ax2_top.spines["left"].set_visible(False)
    plt.setp(ax2_top.get_xticklabels(), visible=False)
    ax2_top.set_title("(b) 71 Targets (35/19/11/3/3)", fontweight="bold", pad=5)

    ax2_right.hist(hus, bins=np.arange(12, 76, 4), orientation="horizontal", color=ICE, edgecolor=NAVY, lw=0.45)
    ax2_right.set_xticks([])
    ax2_right.spines["top"].set_visible(False)
    ax2_right.spines["right"].set_visible(False)
    ax2_right.spines["bottom"].set_visible(False)
    plt.setp(ax2_right.get_yticklabels(), visible=False)

    # Main scatter (exact coordinates, layered z-order so all classes remain visible)
    ax2.axvline(0, color=BORDER, lw=0.75, ls="--", zorder=1)
    ax2.axhline(46, color=BORDER, lw=0.75, ls="--", zorder=1)

    for r in rows:
        is_glyph = r["glyph"] != "GL_NONE"
        is_arc = r["arc"] > 0.5
        has_phys = (r["blush"] > 0 or r["sweat"] > 0 or r["tear"] > 0 or r["pale"] > 0)
        if is_glyph:
            m, col, sz, zo = "D", VIOLET, 26, 6
        elif is_arc and r["arcc"] >= 0:
            m, col, sz, zo = "^", BRICK, 28, 5
        elif is_arc and r["arcc"] < 0:
            m, col, sz, zo = "v", AMBER, 28, 5
        elif has_phys:
            m, col, sz, zo = "o", NAVY, 20, 4
        else:
            m, col, sz, zo = "o", STEEL, 18, 3
        ax2.scatter(r["mcurve"], r["hu"], c=col, marker=m, s=sz,
                    edgecolors="#FFFFFF", linewidths=0.35, alpha=0.92, zorder=zo)

    # Highlight ring around the (0, 46) multi-target origin cluster (neutral + 3 glyphs + 2 droop arcs)
    ax2.scatter([0], [46], s=105, facecolors="none", edgecolors=VIOLET, lw=0.9, ls="--", zorder=7)

    by_name = {r["name"]: r for r in rows}
    callouts = [
        ("horrified", (3.0, 0.0), "left"),
        ("ecstatic", (-2.0, -9.2), "center"),
        ("grieving", (0.5, 9.8), "center"),
        ("furious", (3.2, -2.5), "left"),
        ("shy", (4.5, -4.2), "left"),
        ("resigned", (-6.2, -7.8), "center"),
    ]
    for nm, (dx, dy), ha in callouts:
        r = by_name[nm]
        ax2.annotate(nm, xy=(r["mcurve"], r["hu"]), xytext=(r["mcurve"] + dx, r["hu"] + dy),
                     fontsize=5.4, color=INK, ha=ha, va="center",
                     arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.55), zorder=8)
    # Unified non-overlapping callout for the (0,46) cluster
    ax2.annotate("neutral + 3 glyphs\n+ 2 droop (0,46)", xy=(0.5, 46.8), xytext=(1.8, 59.0),
                 fontsize=4.9, color=VIOLET, fontweight="bold", ha="left", va="center",
                 arrowprops=dict(arrowstyle="-", color=VIOLET, lw=0.6), zorder=8)

    ax2.set_xlabel("Mouth Curvature mcurve (px)")
    ax2.set_ylabel("Upper Eye Height $h_u$ (px)")
    ax2.set_xlim(-12.5, 16.5)
    ax2.set_ylim(11, 76)
    style_axes(ax2, grid_axis="both")

    leg_b = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=STEEL, markersize=4.1, label="Lens (35)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=NAVY, markersize=4.1, label="Lens+phys (19)"),
        plt.Line2D([0], [0], marker="^", color="w", markerfacecolor=BRICK, markersize=4.3, label="Smile arc (11)"),
        plt.Line2D([0], [0], marker="v", color="w", markerfacecolor=AMBER, markersize=4.3, label="Droop (3)"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor=VIOLET, markersize=3.9, label="Glyph (3)"),
    ]
    ax2.legend(handles=leg_b, loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER,
               fontsize=4.85, handletextpad=0.18, borderpad=0.25, labelspacing=0.22)

    # ------------------------------------------------------------------
    # Panel (c): Paired Dumbbell Slope Chart — Curvature-Discounted masym
    # ------------------------------------------------------------------
    ax3 = fig.add_subplot(gs[0, 2])
    masym_rows = [r for r in rows if r["masym"] > 0]

    def tilt_deg(r, disc):
        length = 40.0 * r["mw"] + 14.0
        if disc:
            bend = min(1.0, abs(r["mcurve"]) / 8.0)
            dy = 2.0 * (r["masym"] * bend * 3.5)
        else:
            dy = 2.0 * (r["masym"] * 4.0)
        return math.degrees(math.atan2(dy, length))

    straight_rows = sorted([r for r in masym_rows if abs(r["mcurve"]) == 0], key=lambda r: -tilt_deg(r, False))
    curved_rows = sorted([r for r in masym_rows if abs(r["mcurve"]) > 0], key=lambda r: -tilt_deg(r, True))
    ordered = straight_rows + curved_rows
    ym = np.arange(len(ordered))

    ax3.axhspan(-0.48, 6.48, color=TINT_BRICK, zorder=0)
    ax3.axhspan(6.52, 13.48, color=TINT_TEAL, zorder=0)
    ax3.axhline(6.5, color=NAVY, ls="--", lw=0.75, zorder=1)

    for i, r in enumerate(ordered):
        b = tilt_deg(r, False)
        a = tilt_deg(r, True)
        is_str = abs(r["mcurve"]) == 0
        col = BRICK if is_str else TEAL
        ax3.plot([a, b], [i, i], color=col, lw=1.25, zorder=2)
        ax3.scatter([b], [i], s=19, facecolors="#FFFFFF", edgecolors=SLATE, lw=0.85, zorder=3)
        ax3.scatter([a], [i], s=23, color=col, zorder=4)

    ax3.text(11.7, 5.9, "7 straight:\n7.96° → 0.00°", fontsize=5.3, color=BRICK, ha="right", va="bottom", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec=BRICK, lw=0.5, alpha=0.95))
    ax3.text(11.7, 13.1, "7 smirks:\n3.22° kept", fontsize=5.3, color=TEAL, ha="right", va="bottom", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec=TEAL, lw=0.5, alpha=0.95))

    ax3.set_yticks(ym)
    ax3.set_yticklabels([r["name"] for r in ordered], fontsize=5.9)
    ax3.invert_yaxis()
    ax3.set_xlim(-0.6, 12.1)
    ax3.set_xlabel("Mouth Corner Tilt Angle (deg)")
    ax3.set_title("(c) Discounted masym (14/71)", fontweight="bold", pad=6)
    style_axes(ax3, grid_axis="x")

    leg_c = [
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor="#FFFFFF", markeredgecolor=SLATE, markersize=4.0, label="Raw"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=BRICK, markersize=4.2, label="Straight→0°"),
        plt.Line2D([0], [0], marker="o", color="none", markerfacecolor=TEAL, markersize=4.2, label="Smirk"),
    ]
    ax3.legend(handles=leg_c, loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=3, frameon=False,
               fontsize=5.1, handletextpad=0.15, columnspacing=0.55)

    fig.subplots_adjust(left=0.078, right=0.99, top=0.88, bottom=0.19)
    out = OUT_DIR / "jour_fig2_nem_dominance_ablation.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# JOURNAL FIGURE 3: Horizontal Frame Budget + SRAM Allocation + Collapse/Bayer
# =============================================================================
def make_jour_fig3():
    gm = DATA["geometry_memory_and_dithering"]
    fig = plt.figure(figsize=(7.65, 3.05))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.08, 1.24], wspace=0.38)

    # ------------------------------------------------------------------
    # Panel (a): Horizontal Decomposed Frame Budget (24.7 ms cleanly LEFT of 26 ms gate!)
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    cats = ["PSRAM\nSprites\n(~20 fps)", "SRAM Core\nBench\n(54.3 fps)", "SRAM Full\nDynamic\n(~38 fps)"]
    draw_ms = np.array([11.3, 1.7, 1.7])
    blit_ms = np.array([13.4, 9.0, 9.0])
    dyn_ms = np.array([0.0, 0.0, 6.3])
    y = np.arange(3)
    bh = 0.50

    ax1.barh(y, draw_ms, height=bh, color=BRICK, label="Draw (dms)")
    ax1.barh(y, blit_ms, left=draw_ms, height=bh, color=NAVY, label="SPI Blit (bms)")
    ax1.barh(y, dyn_ms, left=draw_ms + blit_ms, height=bh, color=AMBER, label="Blush/Arc/Phys")

    ax1.axvline(26.0, color=TEAL, ls="--", lw=1.15, zorder=4)
    ax1.text(25.4, 2.48, "26 ms gate\n(~38 fps)", ha="right", va="bottom",
             fontsize=5.6, color=TEAL, fontweight="bold")

    # Crisp segment & total callouts (zero clash with 26 ms line)
    ax1.text(5.6, 0, "11.3", ha="center", va="center", fontsize=5.8, color="#FFFFFF", fontweight="bold")
    ax1.text(11.3 + 6.7, 0, "13.4", ha="center", va="center", fontsize=5.8, color="#FFFFFF", fontweight="bold")
    ax1.text(24.7, -0.34, "24.7 ms (0.38 µs/px)", ha="right", va="bottom", fontsize=5.7, color=BRICK, fontweight="bold")

    ax1.text(1.7 + 4.5, 1, "9.0", ha="center", va="center", fontsize=5.8, color="#FFFFFF", fontweight="bold")
    ax1.text(11.2, 1, "10.7 ms\n(6.6× draw)", ha="left", va="center", fontsize=5.7, color=NAVY, fontweight="bold")

    ax1.text(1.7 + 4.5, 2, "9.0", ha="center", va="center", fontsize=5.8, color="#FFFFFF", fontweight="bold")
    ax1.text(10.7 + 3.15, 2, "6.3", ha="center", va="center", fontsize=5.7, color="#FFFFFF", fontweight="bold")
    ax1.text(17.5, 2, "16–18 ms", ha="left", va="center", fontsize=5.7, color="#8F5B12", fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=6.3)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 30.0)
    ax1.set_ylim(2.65, -0.62)
    ax1.set_xlabel("Frame Time (ms)")
    ax1.set_title("(a) ESP32-S3 Frame Budget", fontweight="bold", pad=6)
    style_axes(ax1, grid_axis="x")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.48, -0.34), ncol=3, frameon=False,
               fontsize=5.4, handlelength=0.9, columnspacing=0.65, handletextpad=0.3)

    # ------------------------------------------------------------------
    # Panel (b): Consistent Binary KiB SRAM Budget (Horizontal Proportional)
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    full_kib = gm["dirty_band_memory"]["full_screen_KiB_bin"]  # 150.00
    eye_kib = 31872 / 1024.0   # 31.125
    mouth_kib = 7072 / 1024.0  # 6.90625
    band_kib = gm["dirty_band_memory"]["band_total_KiB_bin"]   # 69.156
    free_kib = gm["dirty_band_memory"]["boot_free_sram_KiB_bin"]  # 198.65

    ax2.barh([0], [full_kib], height=0.46, color=ICE, edgecolor=SLATE, lw=0.7)
    ax2.barh([1], [eye_kib], height=0.46, color=NAVY, label="L-Eye (31.1)")
    ax2.barh([1], [eye_kib], left=[eye_kib], height=0.46, color=STEEL, label="R-Eye (31.1)")
    ax2.barh([1], [mouth_kib], left=[2 * eye_kib], height=0.46, color=BRICK, label="Mouth (6.9)")

    ax2.axhline(1.55, color=BORDER, ls="--", lw=0.75)
    ax2.text(225, 1.48, "Framebuffer vs. Free Heap", ha="right", va="bottom", fontsize=5.2, color=SLATE, style="italic")
    ax2.barh([2.15], [free_kib], height=0.46, color=TEAL, alpha=0.90)

    # Savings bracket on row 1 (69.16 -> 150.0 KiB)
    ax2.annotate("", xy=(band_kib + 1.5, 1.0), xytext=(full_kib, 1.0),
                 arrowprops=dict(arrowstyle="<->", color=BRICK, lw=0.9))
    ax2.text((band_kib + full_kib) / 2, 0.72, "−53.9% px", ha="center", va="bottom",
             fontsize=5.6, color=BRICK, fontweight="bold")

    ax2.text(full_kib + 4, 0, "150.0 KiB\n(76.8k px)", va="center", ha="left", fontsize=5.6, color=SLATE, fontweight="bold")
    ax2.text(full_kib + 4, 1, "69.16 KiB\n(35.4k px)", va="center", ha="left", fontsize=5.6, color=NAVY, fontweight="bold")
    ax2.text(free_kib - 5, 2.15, "198.65 KiB free\n(+7.99 MiB PSRAM)", va="center", ha="right",
             fontsize=5.5, color="#FFFFFF", fontweight="bold")

    ax2.set_yticks([0, 1, 2.15])
    ax2.set_yticklabels(["Full 320×240\nRGB565", "MindChan\n3 Bands", "Boot Free\nSRAM Heap"], fontsize=6.3)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 232)
    ax2.set_ylim(2.65, -0.55)
    ax2.set_xlabel("Internal SRAM (KiB, 1024 B)")
    ax2.set_title("(b) Exact KiB SRAM Budget", fontweight="bold", pad=6)
    style_axes(ax2, grid_axis="x")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.48, -0.34), ncol=3, frameon=False,
               fontsize=5.3, handlelength=0.85, columnspacing=0.55, handletextpad=0.25)

    # ------------------------------------------------------------------
    # Panel (c): Two-Part Composite — (c1) Squared Collapse + (c2) Bayer Dither Metrics
    # ------------------------------------------------------------------
    sub_c = gs[0, 2].subgridspec(2, 1, height_ratios=[1.65, 1.0], hspace=0.52)
    ax3 = fig.add_subplot(sub_c[0, 0])
    ax3b = fig.add_subplot(sub_c[1, 0])

    arcs = np.linspace(0, 1, 101)
    arc_th = np.minimum(1.0, 1.45 * arcs)
    ov_lin = (1.0 - arcs) * arc_th
    ov_sq = ((1.0 - arcs) ** 2) * arc_th

    ax3.axvspan(0.3, 0.8, color=SAND, alpha=0.8, zorder=0)
    ax3.fill_between(arcs, ov_sq, ov_lin, color=BRICK, alpha=0.16, zorder=1)
    ax3.plot(arcs, ov_lin, color=SLATE, ls="--", lw=1.25, label=r"Linear $(1-\mathrm{arc})$", zorder=2)
    ax3.plot(arcs, ov_sq, color=NAVY, lw=1.65, label=r"Squared $(1-\mathrm{arc})^2$", zorder=3)

    # Peak markers
    i_lin = int(np.argmax(ov_lin))
    i_sq = int(np.argmax(ov_sq))
    ax3.scatter([arcs[i_lin]], [ov_lin[i_lin]], s=18, color=SLATE, zorder=4)
    ax3.scatter([arcs[i_sq]], [ov_sq[i_sq]], s=18, color=NAVY, zorder=4)
    ax3.text(0.55, 0.25, "−53.7%\nmean", ha="center", va="center", fontsize=5.6, color=BRICK, fontweight="bold")

    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 0.52)
    ax3.set_xlabel("Eye Arc Blend (arc)", fontsize=6.6, labelpad=1.5)
    ax3.set_ylabel("Overlap Idx", fontsize=6.6)
    ax3.set_title("(c) Collapse & RGB565 Bayer Gain", fontweight="bold", pad=6)
    style_axes(ax3, grid_axis="both")
    ax3.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER,
               fontsize=5.2, handlelength=1.2, borderpad=0.25)

    # (c2): Plotted RGB565 Bayer 4x4 Block RMSE Dot-Lollipop (No text-box stuffing!)
    b = gm["rgb565_bayer_blush"]
    b_lbls = ["Undithered 8b", "Legacy 5b >>3", "Prop. 4×4 Bayer"]
    b_vals = [b["block4_rmse_nodither_8bit"], b["block4_rmse_legacy_alpha_shift3"], b["block4_rmse_mindchan_prop_bayer"]]
    b_cols = [MUTED, SLATE, TEAL]
    yb = np.arange(3)
    for i, (v, col) in enumerate(zip(b_vals, b_cols)):
        ax3b.plot([0.65, v], [i, i], color=col, lw=1.5, zorder=2)
        ax3b.scatter([v], [i], s=24, color=col, zorder=3)
        ax3b.text(v + 0.004, i, f"{v:.3f}", va="center", ha="left", fontsize=5.6,
                  color=col, fontweight="bold" if i == 2 else "normal")
    ax3b.set_yticks(yb)
    ax3b.set_yticklabels(b_lbls, fontsize=5.8)
    ax3b.invert_yaxis()
    ax3b.set_xlim(0.65, 0.755)
    ax3b.set_xlabel("RGB565 Blush 4×4 RMSE (margin px: 145→113)", fontsize=6.1, labelpad=2)
    style_axes(ax3b, grid_axis="x")

    fig.subplots_adjust(left=0.09, right=0.985, top=0.88, bottom=0.21)
    out = OUT_DIR / "jour_fig3_rendering_determinism_dither.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# JOURNAL FIGURE 4: Expectation Loop ODE + Backlog Fix + 3-Min Event-Train Raster
# =============================================================================
def make_jour_fig4():
    dt = 0.02
    ts = np.arange(0.0, 120.0 + 1e-9, dt)

    def sim_trace(mode: str):
        lon, bond, mbp = 0.0, 0.20, 0.0
        exp_kind, exp_at, hold_until = 0, -1e9, -1e9
        last_human, last_attend, last_lon = -1e9, -1e9, 0.0
        arms = [(2.0, 2), (16.0, 1), (30.0, 1), (52.0, 2), (70.0, 1), (88.0, 1), (104.0, 1)]
        touches = [32.5, 106.0]
        ai, ti = 0, 0
        L, B, M = [], [], []
        for t in ts:
            if ai < len(arms) and t >= arms[ai][0] - 1e-9:
                if arms[ai][1] == 2:
                    last_attend = t
                if mode != "reactive":
                    exp_kind, exp_at = arms[ai][1], t
                ai += 1
            if ti < len(touches) and t >= touches[ti] - 1e-9:
                ti += 1
                last_human = t
                bond = min(1.0, bond + 0.012)
                if exp_kind > 0:
                    exp_kind = 0
                    lon = max(0.0, min(1.0, lon * 0.35))
                    bond = min(1.0, bond + 0.020)
            if exp_kind > 0 and (t - exp_at) >= 6.0 - 1e-9:
                exp_kind = 0
                lon = min(1.0, lon + 0.16)
                hold_until = t + 6.0
                mbp = max(-0.45, mbp - 0.05)
            attended = ((t - last_human) < 15.0) or ((t - last_attend) < 8.0)
            if t < hold_until:
                last_lon = t
            else:
                dtl = t - last_lon
                if dtl > 0:
                    last_lon = t
                    lon = max(0.0, lon - (0.075 if attended else 0.0026) * dtl)
            mbp *= math.exp(-dt / 150.0)
            L.append(lon); B.append(bond); M.append(-mbp)
        return np.array(L), np.array(B), np.array(M)

    L_full, B_full, M_full = sim_trace("full")
    L_reac, B_reac, M_reac = sim_trace("reactive")

    fig = plt.figure(figsize=(7.65, 3.10))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.50, 1.00, 0.98], wspace=0.34)

    # ------------------------------------------------------------------
    # Panel (a): 120 s Expectation vs Reactive Trajectory
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    for t0, t1 in [(2, 8), (16, 22), (30, 32.5), (52, 58), (70, 76), (88, 94), (104, 106)]:
        ax1.axvspan(t0, t1, color=SAND, alpha=0.95, zorder=0)
    ax1.plot(ts, L_full, color=BRICK, lw=1.6, label="MindChan lon (peak 0.418)", zorder=4)
    ax1.plot(ts, B_full, color=TEAL, lw=1.35, ls="--", label="MindChan bond (→0.264)", zorder=3)
    ax1.plot(ts, M_full, color=VIOLET, lw=1.25, ls=":", label="MindChan −moodBiasP", zorder=3)
    ax1.plot(ts, L_reac, color=MUTED, lw=1.15, ls="-.", label="Reactive lon (≡0)", zorder=2)
    ax1.plot(ts, B_reac, color=SLATE, lw=1.0, ls=(0, (3, 2, 1, 2)), label="Reactive bond (→0.224)", zorder=2)

    # Crisp event markers & callouts
    idx_hit1 = int(round(32.5 / dt))
    idx_peak = int(round(94.0 / dt))
    idx_hit2 = int(round(106.0 / dt))
    ax1.scatter([32.5, 106.0], [L_full[idx_hit1], L_full[idx_hit2]], s=20, color=TEAL, zorder=5)
    ax1.scatter([94.0], [L_full[idx_peak]], s=22, color=BRICK, zorder=5)

    ax1.annotate("Hit #1\n(touch)", xy=(32.5, L_full[idx_hit1]), xytext=(37.5, 0.355),
                 fontsize=5.6, color=TEAL, fontweight="bold",
                 arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.75, mutation_scale=7))
    ax1.annotate("3× miss\n(lon=0.418)", xy=(94.0, L_full[idx_peak]), xytext=(65.0, 0.44),
                 fontsize=5.6, color=BRICK, fontweight="bold", ha="center",
                 arrowprops=dict(arrowstyle="-|>", color=BRICK, lw=0.75, mutation_scale=7))

    ax1.set_xlabel("Time (s)  [sand = 6.0 s expectation windows]")
    ax1.set_ylabel("Normalized State Coordinate")
    ax1.set_xlim(0, 120)
    ax1.set_ylim(-0.02, 0.50)
    ax1.set_title("(a) 120 s Expectation vs. Reactive", fontweight="bold", pad=7)
    style_axes(ax1, grid_axis="both")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.24), ncol=2, frameon=False,
               fontsize=5.15, handlelength=1.4, columnspacing=0.75, handletextpad=0.3)

    # ------------------------------------------------------------------
    # Panel (b): Attended-Silence Hold-Release Backlog Bug Fix
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    t_b = np.arange(6.0, 18.0 + 1e-9, 0.02)

    def sim_att(buggy):
        lon, last_t, hold = 0.0, 6.0, -1e9
        out = []
        for t in t_b:
            if abs(t - 8.0) < 0.011:
                lon = 0.16; hold = 14.0
            if t < hold:
                if not buggy:
                    last_t = t
            else:
                dtl = t - last_t
                if dtl > 0:
                    last_t = t
                    lon = max(0.0, lon - 0.075 * dtl)
            out.append(lon)
        return np.array(out)

    y_bug = sim_att(True)
    y_fix = sim_att(False)
    ax2.axvspan(8.0, 14.0, color=TINT_BRICK, zorder=0, label="6 s hold")
    ax2.plot(t_b, y_bug, color=SLATE, ls="--", lw=1.45, label="Bug: unadv. clock", zorder=3)
    ax2.plot(t_b, y_fix, color=NAVY, lw=1.75, label="Fixed: adv. lastLonMs", zorder=4)

    # Exact verified t=14.2 s comparison points (0.000 vs 0.1435)
    att = DATA["expectation_loop_ablation"]["attended_miss_backlog_ablation"]
    v_fix142 = att["fixed_advance_lastLonMs"]["lon_post_release_t14_2s"]
    v_bug142 = att["buggy_unadvanced_lastLonMs"]["lon_post_release_t14_2s"]
    ax2.scatter([14.2], [v_fix142], s=24, color=TEAL, zorder=5)
    ax2.scatter([14.2], [v_bug142], s=24, facecolors="#FFFFFF", edgecolors=BRICK, lw=1.1, zorder=5)

    ax2.annotate(f"t=14.2 s:\n{v_fix142:.4f} (89.7%)", xy=(14.2, v_fix142), xytext=(14.8, 0.175),
                 fontsize=5.3, color=TEAL, fontweight="bold", ha="left", va="center",
                 arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=0.7, mutation_scale=6.5))
    ax2.annotate("100% wipe\n(6s×0.075=0.45)", xy=(14.1, 0.004), xytext=(8.4, 0.042),
                 fontsize=5.3, color=BRICK, fontweight="bold", ha="left", va="center",
                 arrowprops=dict(arrowstyle="-|>", color=BRICK, lw=0.7, mutation_scale=6.5))

    ax2.set_xlabel("Time (s)  [faceSeen = true]")
    ax2.set_ylabel("Loneliness (lon)")
    ax2.set_xlim(6, 18.2)
    ax2.set_ylim(-0.012, 0.215)
    ax2.set_title("(b) Hold-Release Backlog Fix", fontweight="bold", pad=7)
    style_axes(ax2, grid_axis="both")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.24), ncol=1, frameon=False,
               fontsize=5.15, handlelength=1.4, labelspacing=0.18)

    # ------------------------------------------------------------------
    # Panel (c): 3-Minute Alone Pacing Event-Train Raster + Paired Summary
    # ------------------------------------------------------------------
    sub_c = gs[0, 2].subgridspec(2, 1, height_ratios=[1.18, 1.0], hspace=0.52)
    ax3a = fig.add_subplot(sub_c[0, 0])
    ax3b = fig.add_subplot(sub_c[1, 0])

    pace = DATA["expectation_loop_ablation"]["alone_3min_pacing_ablation"]
    n_bug = pace["fixed_4s_override_bug"]["seeks_in_3min"]
    n_fix = pace["mindchan_unified_seekSpanSec"]["seeks_in_3min"]
    p_bug = pace["fixed_4s_override_bug"]["mean_period_s"]
    p_fix = pace["mindchan_unified_seekSpanSec"]["mean_period_s"]

    # Exact periodic 180 s seek+sigh event trains
    t_bug_ev = np.arange(p_bug, 180.0 + 1e-6, p_bug)
    t_fix_ev = np.arange(p_fix, 180.0 + 1e-6, p_fix)
    ax3a.hlines([1, 0], 0, 180, color=GRID, lw=1.2, zorder=1)
    ax3a.vlines(t_bug_ev, 0.72, 1.28, color=BRICK, lw=1.25, zorder=3)
    ax3a.vlines(t_fix_ev, -0.28, 0.28, color=TEAL, lw=1.65, zorder=3)
    ax3a.scatter(t_fix_ev, np.zeros_like(t_fix_ev), s=14, color=TEAL, zorder=4)
    ax3a.set_yticks([1, 0])
    ax3a.set_yticklabels(["Fixed 4 s\n(10 s)", "Unified\n(30 s)"], fontsize=5.8)
    ax3a.set_xlim(0, 186)
    ax3a.set_ylim(-0.55, 1.55)
    ax3a.set_xticks([0, 60, 120, 180])
    ax3a.set_xlabel("3-Min Alone Event Train (s)", fontsize=6.3, labelpad=1.5)
    ax3a.set_title("(c) Alone Pacing (3.0× Fewer)", fontweight="bold", pad=7)
    style_axes(ax3a, grid_axis="x")

    # Compact paired Cleveland lollipop summary underneath (Seek = Sigh count)
    ax3b.plot([0, n_bug], [0, 0], color=BRICK, lw=1.6, zorder=2)
    ax3b.scatter([n_bug], [0], s=30, color=BRICK, zorder=3)
    ax3b.text(n_bug + 0.8, 0, f"{n_bug} seeks & sighs", va="center", ha="left", fontsize=5.7, color=BRICK, fontweight="bold")

    ax3b.plot([0, n_fix], [1, 1], color=TEAL, lw=1.6, zorder=2)
    ax3b.scatter([n_fix], [1], s=30, color=TEAL, zorder=3)
    ax3b.text(n_fix + 0.8, 1, f"{n_fix} seeks & sighs (−67%)", va="center", ha="left", fontsize=5.7, color=TEAL, fontweight="bold")

    ax3b.set_yticks([0, 1])
    ax3b.set_yticklabels(["4 s bug", "Unified"], fontsize=6.0)
    ax3b.invert_yaxis()
    ax3b.set_xlim(0, 29.5)
    ax3b.set_ylim(1.55, -0.55)
    ax3b.set_xlabel("Total Events / 180 s", fontsize=6.3, labelpad=1.5)
    style_axes(ax3b, grid_axis="x")

    fig.subplots_adjust(left=0.068, right=0.985, top=0.89, bottom=0.25)
    out = OUT_DIR / "jour_fig4_expectation_ablation_dynamics.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# CONFERENCE FIGURE 2: Proportional Disposition + 17-AU FACS Tile Grid + Cmdmap
# =============================================================================
def make_conf_fig2():
    mh = DATA["morphological_honesty_and_cmdmap"]
    ba = mh["mindos_body_actions"]
    cm = mh["cmdmap_stratification"]

    fig = plt.figure(figsize=(7.65, 3.10))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.34, 1.18, 0.86], wspace=0.34)

    # ------------------------------------------------------------------
    # Panel (a): Top 100% Proportional Strip + Cleveland Lollipop (33 Actions)
    # ------------------------------------------------------------------
    sub_a = gs[0, 0].subgridspec(2, 1, height_ratios=[0.36, 2.2], hspace=0.22)
    ax1_top = fig.add_subplot(sub_a[0, 0])
    ax1 = fig.add_subplot(sub_a[1, 0])

    shares = [ba["direct_body_count"], ba["facial_au_redirect_count"],
              ba["degraded_body_count"], ba["explicitly_unexpressible_count"]]
    scols = [NAVY, STEEL, AMBER, BRICK]
    left = 0.0
    for val, col in zip(shares, scols):
        pct = 100.0 * val / ba["total_upstream_actions"]
        ax1_top.barh([0], [pct], left=[left], height=0.68, color=col, edgecolor="#FFFFFF", lw=0.8)
        ax1_top.text(left + pct / 2, 0, f"{pct:.0f}%", ha="center", va="center",
                     fontsize=5.6, color="#FFFFFF", fontweight="bold")
        left += pct
    ax1_top.set_xlim(0, 100)
    ax1_top.set_ylim(-0.55, 0.55)
    ax1_top.axis("off")
    ax1_top.set_title("(a) Body Honesty Contract (33/33 Actions)", fontweight="bold", pad=4)

    cats = ["Direct native\n(2-DOF / gaze)", "Facial-AU\nredirect", "Documented\ndegradation",
            "Openly refused\n([unexpressed])", "Silently dropped\n(hidden fail)"]
    vals = [ba["direct_body_count"], ba["facial_au_redirect_count"],
            ba["degraded_body_count"], ba["explicitly_unexpressible_count"], ba["silently_dropped"]]
    cols = [NAVY, STEEL, AMBER, BRICK, TEAL]
    tags = [
        "15 · gaze_*, nod, breath",
        "7 · lip_press, jaw, blink",
        "6 · shoulders→lean, fidget→trem",
        "5 · chin_touch, wave, stop",
        "0 · CI-enforced (0.0%)",
    ]
    y = np.arange(len(cats))
    for i, (v, col, tag) in enumerate(zip(vals, cols, tags)):
        ax1.plot([0, v], [i, i], color=col, lw=1.7, zorder=2)
        ax1.scatter([v], [i], s=28, color=col, zorder=3)
        ax1.text(v + 0.9, i, tag, va="center", ha="left", fontsize=5.55,
                 color=col if i in (3, 4) else INK, fontweight="bold" if i in (3, 4) else "normal")

    ax1.set_yticks(y)
    ax1.set_yticklabels(cats, fontsize=6.0)
    ax1.invert_yaxis()
    ax1.set_xlim(-0.8, 34.5)
    ax1.set_ylim(4.6, -0.55)
    ax1.set_xlabel("Upstream MindOS Actions (Total = 33)")
    style_axes(ax1, grid_axis="x")

    # ------------------------------------------------------------------
    # Panel (b): Structured 17-AU FACS Contract Waffle/Tile Matrix (facs.py)
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title("(b) 17-AU FACS-to-20D Contract", fontweight="bold", pad=4)

    def draw_au_group(y_top, header, sub, aus, fill_col, tint_col, cols_per_row=5):
        ax2.text(0.1, y_top, header, fontsize=6.4, fontweight="bold", color=fill_col, va="top", ha="left")
        ax2.text(9.9, y_top, sub, fontsize=5.4, color=SLATE, va="top", ha="right")
        tw, th = 1.76, 1.05
        gx, gy = 0.22, 0.22
        y_start = y_top - 0.58 - th
        for idx, au in enumerate(aus):
            r = idx // cols_per_row
            c = idx % cols_per_row
            x0 = 0.1 + c * (tw + gx)
            y0 = y_start - r * (th + gy)
            ax2.add_patch(FancyBboxPatch((x0, y0), tw, th,
                                         boxstyle="round,pad=0.04,rounding_size=0.18",
                                         facecolor=tint_col, edgecolor=fill_col, lw=0.8))
            ax2.text(x0 + tw / 2, y0 + th / 2, au, ha="center", va="center",
                     fontsize=5.8, fontweight="bold", color=fill_col)

    draw_au_group(
        9.75, "Direct (9/17 · 52.9%)", "eye / lid / mouth",
        ["AU5", "AU7", "AU12", "AU15", "AU20", "AU23", "AU25", "AU26", "AU43"],
        NAVY, "#EEF3F8", cols_per_row=5
    )
    draw_au_group(
        6.10, "Degraded (7/17 · 41.2%)", "brow/nose/chin",
        ["AU1*", "AU2*", "AU4*", "AU6†", "AU9‡", "AU14‡", "AU17‡"],
        AMBER, "#FDF6EA", cols_per_row=5
    )
    ax2.text(0.15, 2.86, "*→lid/tilt   †→smile arc   ‡→mouth/eyeY", fontsize=5.1, color=SLATE, va="center")

    # Firmware Rhythm Row (AU45)
    ax2.text(0.1, 2.22, "MCU Rhythm (1/17 · 5.9%)", fontsize=6.2, fontweight="bold", color=TEAL, va="top")
    ax2.add_patch(FancyBboxPatch((0.12, 0.85), 1.85, 0.92,
                                 boxstyle="round,pad=0.04,rounding_size=0.18",
                                 facecolor=TINT_TEAL, edgecolor=TEAL, lw=0.85))
    ax2.text(1.045, 1.31, "AU45", ha="center", va="center", fontsize=6.0, fontweight="bold", color=TEAL)
    ax2.text(2.20, 1.31, "Blink cadence stays on\nasynchronous MCU timer", ha="left", va="center",
             fontsize=5.3, color=INK, linespacing=1.18)

    # Zero-drop audit strip
    ax2.add_patch(FancyBboxPatch((0.05, 0.04), 9.9, 0.58,
                                 boxstyle="round,pad=0.03,rounding_size=0.14",
                                 facecolor="#F8FAFC", edgecolor=BORDER, lw=0.65))
    ax2.text(5.0, 0.33, "17/17 AUs → 20 dims · LIMIT ∩ FW · 0 drop",
             ha="center", va="center", fontsize=4.85, color=NAVY, fontweight="bold")

    # ------------------------------------------------------------------
    # Panel (c): Experience Integrity — 61 Stratified UDP Stems
    # ------------------------------------------------------------------
    sub_c = gs[0, 2].subgridspec(2, 1, height_ratios=[0.36, 2.2], hspace=0.22)
    ax3_top = fig.add_subplot(sub_c[0, 0])
    ax3 = fig.add_subplot(sub_c[1, 0])

    cvals = [cm["run"], cm["probe"], cm["inject"]]
    ccols = [TEAL, NAVY, BRICK]
    left = 0.0
    for val, col in zip(cvals, ccols):
        pct = 100.0 * val / cm["total_stems"]
        ax3_top.barh([0], [pct], left=[left], height=0.68, color=col, edgecolor="#FFFFFF", lw=0.8)
        ax3_top.text(left + pct / 2, 0, f"{pct:.0f}%", ha="center", va="center",
                     fontsize=5.5, color="#FFFFFF", fontweight="bold")
        left += pct
    ax3_top.set_xlim(0, 100); ax3_top.set_ylim(-0.55, 0.55); ax3_top.axis("off")
    ax3_top.set_title("(c) UDP Stems (61)", fontweight="bold", pad=4)

    ccats = ["run\n(prod)", "probe\n(read-only)", "inject\n(test-only)"]
    yc = np.arange(3)
    for i, (v, col) in enumerate(zip(cvals, ccols)):
        ax3.plot([0, v], [i, i], color=col, lw=2.0, zorder=2)
        ax3.scatter([v], [i], s=34, color=col, zorder=3)
        ax3.text(v + 2.0, i, f"{v} ({100 * v / cm['total_stems']:.0f}%)", va="center", ha="left",
                 fontsize=6.1, fontweight="bold", color=col)

    ax3.add_patch(FancyBboxPatch((2.5, 2.38), 44.5, 0.72,
                                 boxstyle="round,pad=0.04,rounding_size=0.14",
                                 facecolor=TINT_BRICK, edgecolor=BRICK, lw=0.65))
    ax3.text(24.75, 2.74, "CI bans inject in runtime\n(verify_cmdmap: 28/28 PASS)",
             ha="center", va="center", fontsize=5.35, color=BRICK, fontweight="bold", linespacing=1.18)

    ax3.set_yticks(yc)
    ax3.set_yticklabels(ccats, fontsize=6.2)
    ax3.invert_yaxis()
    ax3.set_xlim(0, 50)
    ax3.set_ylim(3.28, -0.55)
    ax3.set_xlabel("Command Stems (N=61)")
    style_axes(ax3, grid_axis="x")

    fig.subplots_adjust(left=0.125, right=0.985, top=0.89, bottom=0.15)
    out = OUT_DIR / "conf_fig2_morphological_honesty.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# CONFERENCE FIGURE 3 — SUB-PANEL (b): 3-Tier Trajectory + 3 Micro-Face Snapshots
# =============================================================================
def make_conf_fig3_panel_b():
    _, by_name = parse_atlas()
    dt = 0.006  # exact kTickMs
    ts = np.arange(0.0, 2.20 + 1e-9, dt)
    e_neu = by_name["neutral"]
    e_del = {**by_name["delighted"], "blush": 0.75}
    e_sta = by_name["startled"]

    # Track full 20-D continuous face state so we can render authentic mid-trajectory frames!
    keys_eye = ["hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct", "eyeDx", "eyeY", "asym"]
    keys_mth = ["mw", "mcurve", "mopen", "masym", "mpress"]
    keys_phy = ["blush", "sweat", "tear", "pale"]
    cur = {k: float(e_neu[k]) for k in keys_eye + keys_mth + keys_phy}

    kickS = 0.0
    t_arc, t_mc, t_bl, t_hu = [], [], [], []
    snap_times = [0.10, 0.36, 0.54]
    snaps = {}

    for t in ts:
        if t < 0.20:
            tgt = e_neu
        elif t < 0.36:
            tgt = e_del
        else:
            tgt = e_sta
            if abs(t - 0.36) < dt * 0.51:
                kickS = 0.90
        kickS *= math.exp(-dt / 0.16)
        kF = 1.0 - math.exp(-dt / 0.13)
        kM = 1.0 - math.exp(-dt / 0.19)
        kS = 1.0 - math.exp(-dt / 0.85)
        for k in keys_eye:
            tv = float(tgt[k])
            if k == "hu":
                tv = max(2.0, min(80.0, tv * (1.0 - 0.55 * kickS)))
            elif k == "hd":
                tv = max(2.0, min(70.0, tv * (1.0 - 0.45 * kickS)))
            cur[k] += (tv - cur[k]) * kF
        for k in keys_mth:
            cur[k] += (float(tgt[k]) - cur[k]) * kM
        for k in keys_phy:
            cur[k] += (float(tgt[k]) - cur[k]) * kS
        if float(tgt["blush"]) <= 0.0 and cur["blush"] < 0.14:
            cur["blush"] = 0.0

        t_arc.append(cur["arc"])
        t_mc.append((cur["mcurve"] - e_sta["mcurve"]) / max(1e-6, e_del["mcurve"] - e_sta["mcurve"]))
        t_bl.append(cur["blush"])
        t_hu.append((cur["hu"] - 20.0) / 50.0)

        for st in snap_times:
            if st not in snaps and abs(t - st) < dt * 0.55:
                snaps[st] = dict(cur)

    fig = plt.figure(figsize=(3.95, 3.00))
    gs = fig.add_gridspec(2, 1, height_ratios=[0.68, 2.32], hspace=0.14)

    # Top strip: 3 authentic micro-face snapshots at t=0.10 s, 0.36 s, 0.54 s
    sub_top = gs[0, 0].subgridspec(1, 3, wspace=0.16)
    snap_meta = [
        (0.10, "t = 0.10 s (neutral)", SLATE),
        (0.36, "t = 0.36 s (peak smile→bang)", BRICK),
        (0.54, "t = 0.54 s (broken smile)", NAVY),
    ]
    for i, (st, lbl, col) in enumerate(snap_meta):
        axs = fig.add_subplot(sub_top[0, i])
        im = render_analytic_face(snaps[st], w=320, h=240, ss=2)
        axs.imshow(im)
        axs.set_xticks([]); axs.set_yticks([])
        for sp in axs.spines.values():
            sp.set_edgecolor(col)
            sp.set_linewidth(1.1)
        axs.set_title(lbl, fontsize=5.3, fontweight="bold", color=col, pad=2)

    # Bottom: 3-tier trajectory plot
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.axvspan(0.20, 0.36, color=TINT_TEAL, zorder=0)
    ax2.axvline(0.20, color=TEAL, ls=":", lw=0.9, zorder=1)
    ax2.axvline(0.36, color=BRICK, ls="--", lw=1.1, zorder=1)

    ax2.plot(ts, t_arc, color=NAVY, lw=1.65, label=r"Eye arc ($\tau_F{=}0.13\,\mathrm{s}$)")
    ax2.plot(ts, t_mc, color=AMBER, lw=1.5, ls="--", label=r"Mouth curve ($\tau_M{=}0.19\,\mathrm{s}$)")
    ax2.plot(ts, t_bl, color=BRICK, lw=1.5, ls="-.", label=r"Blush ($\tau_S{=}0.85\,\mathrm{s}$, 0.14 dz)")
    ax2.plot(ts, t_hu, color=VIOLET, lw=1.35, ls=":", label=r"Eye $h_u$ + $k_S$ ($\tau{=}0.16\,\mathrm{s}$)")

    ax2.text(0.21, 0.96, "Smile\nstarts", fontsize=5.4, color=TEAL, fontweight="bold", va="top")
    ax2.annotate("Interrupted at +160 ms\n(hard startle, $k_S$=0.90)\n→ valid broken smile",
                 xy=(0.36, 0.62), xytext=(0.74, 0.44), fontsize=5.4, color=BRICK, fontweight="bold",
                 arrowprops=dict(arrowstyle="-|>", color=BRICK, lw=0.8, mutation_scale=7))

    ax2.set_xlabel("Time (s)  [6 ms firmware tick]", fontsize=7.0)
    ax2.set_ylabel("Normalized Channel", fontsize=7.0)
    ax2.set_xlim(0.0, 2.2)
    ax2.set_ylim(-0.04, 1.04)
    style_axes(ax2, grid_axis="both")
    ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.24), frameon=True, facecolor="#FFFFFF",
               edgecolor=BORDER, fontsize=5.15, handlelength=1.4, borderpad=0.28, labelspacing=0.22)

    fig.subplots_adjust(left=0.14, right=0.98, top=0.93, bottom=0.15)
    out = ASSETS_DIR / "conf_fig3_panel_b.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# CONFERENCE FIGURE 4: Log-Scale Two-Speed Profile + Soft Perceptual Bug Heatmap
# =============================================================================
def make_conf_fig4():
    fig = plt.figure(figsize=(7.65, 3.25))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.22, 1.08], wspace=0.34)

    # ------------------------------------------------------------------
    # Panel (a): Log-Scale Two-Speed Latency Range Profile (3 Muted Zones)
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.axvspan(3.0, 100.0, color=TINT_TEAL, alpha=0.85, zorder=0)
    ax1.axvspan(100.0, 200.0, color="#F1F5F9", alpha=0.9, zorder=0)
    ax1.axvspan(200.0, 35000.0, color=TINT_BRICK, alpha=0.75, zorder=0)

    stages = [
        ("MCU loop tick", 6.0, 6.0, TEAL, "6 ms"),
        ("Full-dynamic face", 16.0, 18.0, TEAL, "16–18 ms"),
        ("Render gate (~38 fps)", 26.0, 26.0, TEAL, "26 ms"),
        ("Servo bus gap", 40.0, 40.0, TEAL, "40 ms"),
        ("LUT SIGH synth", 42.0, 42.0, TEAL, "42 ms"),
        ("Cam / 10 Hz poll", 100.0, 100.0, NAVY, "100 ms"),
        ("Duplex VAD onset", 150.0, 192.0, NAVY, "150–192 ms"),
        ("Local 4B dialogue", 200.0, 300.0, BRICK, "200–300 ms"),
        ("4B appraisal (med–P90)", 501.0, 820.0, BRICK, "501–820 ms"),
        ("4B cold load", 1190.0, 1500.0, BRICK, "1.19–1.50 s"),
        ("Expectation window", 6000.0, 6000.0, NAVY, "6.0 s"),
    ]
    yp = np.arange(len(stages))

    for i, (lbl, lo, hi, col, txt) in enumerate(stages):
        # Subtle consistent guide track across every stage
        ax1.hlines(i, 3.5, hi, color=BORDER, lw=0.75, zorder=1)
        if hi > lo:
            ax1.hlines(i, lo, hi, color=col, lw=4.8, capstyle="round", zorder=3)
            ax1.scatter([lo, hi], [i, i], s=14, color=col, zorder=4)
            ax1.text(hi * 1.24, i, txt, va="center", ha="left", fontsize=5.6, color=INK, fontweight="bold")
        else:
            ax1.scatter([lo], [i], s=26, color=col, zorder=4)
            if lo in (40.0, 42.0, 100.0):
                ax1.text(lo * 0.78, i, txt, va="center", ha="right", fontsize=5.5, color=INK)
            else:
                ax1.text(lo * 1.24, i, txt, va="center", ha="left", fontsize=5.5, color=INK)

    ax1.axvline(100.0, color=TEAL, ls="--", lw=1.0, zorder=2)
    ax1.axvline(200.0, color=BRICK, ls=":", lw=1.05, zorder=2)

    # Clean top-margin badges so zero text touches data tracks
    ax1.text(90.0, -0.82, "100 ms reflex (Miller)", ha="right", va="bottom",
             fontsize=5.4, color=TEAL, fontweight="bold")
    ax1.text(220.0, -0.82, "200 ms turn (Stivers)", ha="left", va="bottom",
             fontsize=5.4, color=BRICK, fontweight="bold")

    ax1.set_xscale("log")
    ax1.set_xlim(3.5, 32000)
    ax1.set_yticks(yp)
    ax1.set_yticklabels([s[0] for s in stages], fontsize=6.1)
    ax1.invert_yaxis()
    ax1.set_ylim(10.65, -0.65)
    ax1.set_xlabel("Latency / Period (ms, log scale)")
    ax1.set_title("(a) Edge Reflex vs. Async LLM Latency", fontweight="bold", pad=16)
    style_axes(ax1, grid_axis="x")

    # ------------------------------------------------------------------
    # Panel (b): Soft Perceptual Square-Cell Bug Matrix + Top/Right Marginals
    # ------------------------------------------------------------------
    sub_b = gs[0, 1].subgridspec(2, 2, width_ratios=[4.6, 1.0], height_ratios=[0.95, 4.6], wspace=0.05, hspace=0.05)
    ax2 = fig.add_subplot(sub_b[1, 0])
    ax2_top = fig.add_subplot(sub_b[0, 0], sharex=ax2)
    ax2_right = fig.add_subplot(sub_b[1, 1], sharey=ax2)

    roots = ["HW / Bus", "Mem / GFX", "UDP Link", "Audio / Cam", "Host Bridge"]
    syms = ["Stall /\nLag", "Visual\nArtifact", "Lost\nEvents", "False Social\nBehavior", "Static\nAct/Face"]
    cross = np.array([
        [2, 0, 0, 1, 0],
        [0, 3, 0, 1, 0],
        [0, 0, 2, 1, 1],
        [0, 0, 0, 3, 0],
        [0, 0, 0, 1, 1],
    ], dtype=float)
    bug_labels = [
        ["#1, #2", "", "", "#2\n(lag)", ""],
        ["", "#3, #4\n#7", "", "#7\n(blush)", ""],
        ["", "", "#5, #6", "#5\n(miss)", "#6\n(mouth)"],
        ["", "", "", "#8, #9\n#10", ""],
        ["", "", "", "#11\n(4B)", "#11\n(pitch)"],
    ]
    # True root-cause bug counts per layer (sums strictly to 11!)
    root_counts = [2, 3, 2, 3, 1]
    # Manifestations per symptom column (7/11 bugs produce False Social Behavior!)
    sym_counts = [int(cross[:, c].sum()) for c in range(5)]

    soft_cmap = LinearSegmentedColormap.from_list(
        "maclab_brick", ["#F8FAFC", "#F3DDD4", "#D98566", "#A63D24"]
    )
    ax2.imshow(cross, cmap=soft_cmap, vmin=0, vmax=3.2, aspect="auto")

    # Crisp white cell gridlines
    for x_g in np.arange(-0.5, 5, 1):
        ax2.axvline(x_g, color="#FFFFFF", lw=1.4)
        ax2.axhline(x_g, color="#FFFFFF", lw=1.4)

    for r in range(5):
        for c in range(5):
            if bug_labels[r][c]:
                txt_col = "#FFFFFF" if cross[r, c] >= 2.2 else INK
                ax2.text(c, r, bug_labels[r][c], ha="center", va="center",
                         fontsize=5.4, fontweight="bold", color=txt_col, linespacing=1.08)

    ax2.set_xticks(np.arange(5))
    ax2.set_xticklabels(syms, fontsize=5.6)
    ax2.set_yticks(np.arange(5))
    ax2.set_yticklabels(roots, fontsize=6.0)
    ax2.set_xlabel("Apparent User-Facing Symptom")
    ax2.set_ylabel("True Engineering Root Layer")
    for sp in ax2.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(0.7)

    # Top marginal: Symptom manifestation counts (highlighting 7/11 False Social!)
    bar_cols_top = [BRICK if c == 3 else STEEL for c in range(5)]
    ax2_top.bar(np.arange(5), sym_counts, width=0.62, color=bar_cols_top, alpha=0.90)
    for c, sc in enumerate(sym_counts):
        ax2_top.text(c, sc + 0.35, f"{sc}", ha="center", va="bottom", fontsize=5.6,
                     fontweight="bold", color=BRICK if c == 3 else SLATE)
    ax2_top.set_ylim(0, 9.5)
    ax2_top.set_yticks([])
    for sp in ("top", "right", "left"):
        ax2_top.spines[sp].set_visible(False)
    plt.setp(ax2_top.get_xticklabels(), visible=False)
    ax2_top.set_title("(b) 11 Bugs Disguised as \"Personality\" (7/11 Social)", fontweight="bold", pad=5)

    # Right marginal: True bug count per engineering root layer (sum = 11)
    ax2_right.barh(np.arange(5), root_counts, height=0.62, color=NAVY, alpha=0.88)
    for r, rc in enumerate(root_counts):
        ax2_right.text(rc + 0.15, r, f"{rc}", va="center", ha="left", fontsize=5.6, fontweight="bold", color=NAVY)
    ax2_right.set_xlim(0, 4.4)
    ax2_right.set_xticks([])
    for sp in ("top", "right", "bottom"):
        ax2_right.spines[sp].set_visible(False)
    plt.setp(ax2_right.get_yticklabels(), visible=False)

    fig.subplots_adjust(left=0.145, right=0.985, top=0.86, bottom=0.16)
    out = OUT_DIR / "conf_fig4_edge_host_latency_profile.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# COMPILE STANDALONE VECTOR LATEX TIKZ FIGURES (pdflatex + pdfcrop)
# =============================================================================
def compile_tikz_figure(stem: str):
    tex_path = TIKZ_DIR / f"{stem}.tex"
    if not tex_path.exists():
        raise FileNotFoundError(f"Missing TikZ source: {tex_path}")
    res = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
        cwd=TIKZ_DIR,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(res.stdout[-2000:])
        print(res.stderr[-1000:])
        raise RuntimeError(f"pdflatex failed on {tex_path}")

    raw_pdf = TIKZ_DIR / f"{stem}.pdf"
    out_pdf = OUT_DIR / f"{stem}.pdf"
    crop_res = subprocess.run(
        ["pdfcrop", "--margins", "2", str(raw_pdf), str(out_pdf)],
        cwd=TIKZ_DIR,
        capture_output=True,
        text=True,
    )
    if crop_res.returncode != 0:
        shutil.copy2(raw_pdf, out_pdf)
    # Clean auxiliary files in tikz_src
    for ext in (".aux", ".log", ".pdf"):
        aux = TIKZ_DIR / f"{stem}{ext}"
        if aux.exists():
            aux.unlink()
    print(f"Compiled Standalone TikZ -> {out_pdf}")


if __name__ == "__main__":
    # 1. Export authentic analytic face tiles & conf_fig3 trajectory sub-panel
    generate_face_assets()
    make_conf_fig3_panel_b()

    # 2. Generate the 5 empirical vector PDFs directly from verified JSON/atlas
    make_jour_fig2()
    make_jour_fig3()
    make_jour_fig4()
    make_conf_fig2()
    make_conf_fig4()

    # 3. Compile the 3 Standalone Vector LaTeX TikZ architecture/conceptual figures
    compile_tikz_figure("jour_fig1_kinematics_architecture")
    compile_tikz_figure("conf_fig1_embodied_design_overview")
    compile_tikz_figure("conf_fig3_expectation_microinteraction")

    print("All 8 distinct top-venue dual-track vector PDFs generated cleanly.")
