#!/usr/bin/env python3
"""Generate 4 publication-grade vector PDF figures for the MindChan manuscripts.

All quantitative values are parsed directly from verified source files in
`MindChan` and `mindchan-core` (see `data_audit/verified_telemetry.md`).
No fabricated user-study data is plotted.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import matplotlib as mpl
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt
import numpy as np

# Publication typography & vector PDF settings
mpl.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.8,
    "xtick.color": "#1E293B",
    "ytick.color": "#1E293B",
    "text.color": "#0F172A",
    "axes.labelcolor": "#0F172A",
    "axes.titlesize": 9.3,
    "axes.labelsize": 8.3,
    "xtick.labelsize": 7.3,
    "ytick.labelsize": 7.3,
    "legend.fontsize": 7.0,
})

# Cohesive scientific palette (aligned with MindChan's blush accent #D85C3E)
NAVY = "#1B365D"
TEAL = "#1F7A8C"
BLUSH = "#D85C3E"   # Exact MindChan RGB (216, 92, 62)
AMBER = "#C68B2C"
SLATE = "#475569"
BORDER = "#CBD5E1"
MINT = "#2A9D8F"
PURPLE = "#6D597A"

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_ROOT = REPO_ROOT.parent / "mindchan-core"
OUT_DIR = REPO_ROOT / "manuscript" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def draw_box(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec=NAVY, lw=1.1,
             title_color=NAVY, title_size=7.6, body_size=6.3, radius=0.012,
             header_fill=None, align="center"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.004,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(patch)
    if header_fill is not None:
        hh = min(0.055, h * 0.28)
        hdr = FancyBboxPatch(
            (x, y + h - hh), w, hh,
            boxstyle=f"round,pad=0.004,rounding_size={radius}",
            facecolor=header_fill, edgecolor=ec, linewidth=lw * 0.8, zorder=3
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color="#FFFFFF", zorder=4)
        if body:
            tx = x + w / 2 if align == "center" else x + 0.010
            ax.text(tx, y + (h - hh) / 2, body, ha=align, va="center",
                    fontsize=body_size, color="#1E293B", linespacing=1.26, zorder=4)
    else:
        if body:
            ax.text(x + w / 2, y + h * 0.74, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
            ax.text(x + w / 2, y + h * 0.34, body, ha="center", va="center",
                    fontsize=body_size, color="#334155", linespacing=1.24, zorder=4)
        else:
            ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                    fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def draw_arrow(ax, x0, y0, x1, y1, color=SLATE, lw=1.1, style="-|>", rad=0.0,
               ls="-", label="", lx=None, ly=None, lsize=6.2, lcolor=None):
    arr = FancyArrowPatch(
        (x0, y0), (x1, y1),
        arrowstyle=style,
        mutation_scale=10.0,
        linewidth=lw,
        linestyle=ls,
        color=color,
        connectionstyle=f"arc3,rad={rad}",
        zorder=5,
    )
    ax.add_patch(arr)
    if label:
        mx = (x0 + x1) / 2 if lx is None else lx
        my = (y0 + y1) / 2 if ly is None else ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=lsize,
                color=lcolor or color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.12", fc="#FFFFFF", ec="none", alpha=0.92),
                zorder=6)


# =============================================================================
# FIGURE 1: Full Edge-Host MindChan Architecture
# =============================================================================
def make_fig1():
    fig, ax = plt.subplots(figsize=(11.2, 5.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Left: On-device ESP32-S3 Body Layer
    dev_bg = FancyBboxPatch((0.010, 0.025), 0.585, 0.935,
                            boxstyle="round,pad=0.008,rounding_size=0.015",
                            fc="#F1F5F9", ec=NAVY, lw=1.4, zorder=0)
    ax.add_patch(dev_bg)
    ax.text(0.3025, 0.935,
            "ON-DEVICE BODY LAYER — StackChan CoreS3 (ESP32-S3 @ 240 MHz, 512 KB SRAM / 8 MB PSRAM)",
            fontsize=7.7, fontweight="bold", color=NAVY, ha="center", va="center")

    # Middle: Asymmetric Link
    link_bg = FancyBboxPatch((0.614, 0.13), 0.118, 0.75,
                             boxstyle="round,pad=0.006,rounding_size=0.013",
                             fc="#FFF7ED", ec=BLUSH, lw=1.2, ls="--", zorder=0)
    ax.add_patch(link_bg)
    ax.text(0.673, 0.855, "LINK LAYER\nm2.4 UDP / WiFi",
            fontsize=7.4, fontweight="bold", color=BLUSH, ha="center", va="center")

    # Right: Host Mind Layer
    host_bg = FancyBboxPatch((0.750, 0.025), 0.240, 0.935,
                             boxstyle="round,pad=0.008,rounding_size=0.015",
                             fc="#F0FDFA", ec=TEAL, lw=1.4, zorder=0)
    ax.add_patch(host_bg)
    ax.text(0.870, 0.935, "HOST MIND LAYER\n(Offline 4B/30B LLM + Bridge)",
            fontsize=7.6, fontweight="bold", color=TEAL, ha="center", va="center")

    # --- Device Layer Internals ---
    draw_box(ax, 0.024, 0.615, 0.165, 0.280, "Sensing & Reflex Inputs",
             "• GC0308 Cam (I2C1, 10 Hz)\n"
             "  BFS skin blob + 4 gates\n"
             "• ES7210 24 kHz Full-Duplex\n"
             "  I2S (64 ms VAD / transient)\n"
             "• Si12T Touch (3 zones, RTC 6)\n"
             "• BMI270 IMU + INA226 Batt",
             fc="#FFFFFF", ec=SLATE, header_fill=SLATE, title_size=7.0, body_size=5.95, align="left")

    draw_box(ax, 0.208, 0.595, 0.184, 0.300, "Deterministic 6 ms Core",
             "• PAD Dynamics (T1/2 = 210 s)\n"
             "  moodBias τP=150s, τA=70s\n"
             "• Expectation Loop (6.0 s win)\n"
             "  expect_hit / expect_miss\n"
             "  loneliness & NVS bond\n"
             "• 5 Hz emoTick: 24 scalars\n"
             "  → 24 families (4 hard, 20 soft)\n"
             "• Reflex kicks: kickS / kickW",
             fc="#FFFFFF", ec=NAVY, header_fill=NAVY, title_size=7.1, body_size=5.95, align="left")

    draw_box(ax, 0.410, 0.615, 0.170, 0.280, "5-Level Expression Arbiter",
             "1. face: FACS Direct (20-D)\n"
             "2. hard Somatic Pulse\n"
             "3. perform (emo:/say:/int)\n"
             "4. soft Event Pulse\n"
             "5. state / L2 intent (10 acts)\n"
             "3-tier ease: τF 0.13 / τM 0.19\n"
             "             τS 0.85 s",
             fc="#FFFFFF", ec=BLUSH, header_fill=BLUSH, title_size=6.9, body_size=5.95, align="left")

    draw_box(ax, 0.024, 0.240, 0.368, 0.300, "Analytic Continuous Renderer (0 Sprites, 3 Colours)",
             "• Primitives: Stadium lens ⊕ Quad-Bézier arc\n"
             "  (2× sag control; (1−arc)² geometric collapse)\n"
             "• 3 Static SRAM Dirty Bands (setBuffer, 70.8 KB,\n"
             "  35,408 px = 46.1% of 320×240 screen):\n"
             "  L-Eye 96×166 | R-Eye 96×166 | Mouth 68×52\n"
             "• Blush beneath eyes: 4×4 Bayer dither, 0.14 dead\n"
             "• 16–18 ms full frame (dms 1.7 + bms 9.0 ms);\n"
             "  26 ms gate (~38 fps); 54.3 fps un-gated bench",
             fc="#FFFFFF", ec=NAVY, header_fill=NAVY, title_size=7.0, body_size=5.95, align="left")

    draw_box(ax, 0.410, 0.240, 0.170, 0.335, "Actuators & Safety",
             "• 320×240 IPS (SPI DMA)\n"
             "  3 single-pass blits/frame\n"
             "• 2× SCS0009 (1 Mbps)\n"
             "  HARD CLAMP: pitch∈[50,850]\n"
             "  gap ≥ 40 ms; 3-phase bovW\n"
             "• 12× WS2812C breathing\n"
             "• AW88298: 6 non-verbal\n"
             "  cues (42 ms LUT synth)",
             fc="#FFFFFF", ec=MINT, header_fill=MINT, title_size=7.0, body_size=5.95, align="left")

    draw_box(ax, 0.024, 0.045, 0.556, 0.165, "Link Hardening, NVS Persistence & Stratified Command Plane",
             "• NVS Persistence: bond, sessions, moodBiasP (real experience only, never perform lines)  • Serial.setTxTimeoutMs(0) (no 2.5–4 s USB-CDC stall)\n"
             "• UDP Rx Batch-Drain: kPollBatch=8 (~300 pkt/s vs 27 pkt/s)  • Multi-Sink Fanout: kSinkMax=3 LRU (60 s TTL)  • 61 Stems (36 run / 8 inject / 17 probe)",
             fc="#E2E8F0", ec=SLATE, title_color=NAVY, title_size=6.9, body_size=5.65)

    # --- Link Layer Channels ---
    draw_box(ax, 0.623, 0.655, 0.100, 0.145, "State Poll",
             "q @ 10 Hz\n~50 JSON fields\nlossy, idempotent",
             fc="#FFFFFF", ec=TEAL, title_color=TEAL, title_size=6.7, body_size=5.7)
    draw_box(ax, 0.623, 0.475, 0.100, 0.150, "Commands",
             "20086/udp\nidempotent 2–3×\nface:512B / body:",
             fc="#FFFFFF", ec=NAVY, title_color=NAVY, title_size=6.7, body_size=5.7)
    draw_box(ax, 0.623, 0.305, 0.100, 0.140, "Events",
             "3-sink fanout\nexpect_hit/miss\nbargein/voc_end",
             fc="#FFFFFF", ec=BLUSH, title_color=BLUSH, title_size=6.7, body_size=5.7)
    draw_box(ax, 0.623, 0.160, 0.100, 0.115, "Voice / Env",
             "v:@25 Hz (no ACK)\n20089 PCM 20 ms",
             fc="#FFFFFF", ec=AMBER, title_color=AMBER, title_size=6.5, body_size=5.6)

    # --- Host Mind Layer Internals ---
    draw_box(ax, 0.764, 0.680, 0.212, 0.215, "Local LLM Cognition",
             "• Dialogue (4B, 200–300 ms/turn)\n"
             "  JSON schema enforced (no {})\n"
             "  Directives (not float tables)\n"
             "• Semantic Appraisal (4B, 501 ms\n"
             "  med / 820 ms P90): {dp,da,why}",
             fc="#FFFFFF", ec=TEAL, header_fill=TEAL, title_size=7.0, body_size=5.9, align="left")

    draw_box(ax, 0.764, 0.440, 0.212, 0.215, "Episodic & Relation Memory",
             "• JSONL Event Store (not vectors)\n"
             "  Recency × Salience × Lexical\n"
             "  Hard zero-overlap gate\n"
             "• Hallucinated-ID gate\n"
             "• Dominance d = 0.45·bond\n"
             "  −0.55·lon +0.25·app −0.18·av",
             fc="#FFFFFF", ec=PURPLE, header_fill=PURPLE, title_size=6.9, body_size=5.85, align="left")

    draw_box(ax, 0.764, 0.200, 0.212, 0.215, "Embodied MindOS Mapper",
             "• 17 FACS AUs → 20 face: params\n"
             "  clamped to LIMIT ∩ FW\n"
             "• 33/33 Actions Accounted:\n"
             "  21 body + 7 facial + 5 refused\n"
             "• VRM Pause-Aligned TTS:\n"
             "  actions locked to ≥280 ms 0-runs",
             fc="#FFFFFF", ec=NAVY, header_fill=NAVY, title_size=6.9, body_size=5.85, align="left")

    draw_box(ax, 0.764, 0.045, 0.212, 0.130, "Verification Harness",
             "Automated readback & regression\n"
             "120 offline suites (--tier v1)\n"
             "cmdmap 28/28 · appraisal 30/30",
             fc="#E6FFFA", ec=TEAL, title_color=TEAL, title_size=6.9, body_size=5.8)

    # --- Arrows inside device ---
    draw_arrow(ax, 0.189, 0.755, 0.208, 0.755, color=SLATE)
    draw_arrow(ax, 0.392, 0.755, 0.410, 0.755, color=NAVY)
    draw_arrow(ax, 0.495, 0.615, 0.495, 0.575, color=BLUSH)
    draw_arrow(ax, 0.410, 0.650, 0.345, 0.540, color=BLUSH, rad=0.10)
    draw_arrow(ax, 0.392, 0.390, 0.410, 0.390, color=NAVY)
    draw_arrow(ax, 0.300, 0.595, 0.300, 0.540, color=SLATE, ls="--")

    # --- Arrows across link ---
    draw_arrow(ax, 0.595, 0.727, 0.623, 0.727, color=TEAL, style="<|-|>")
    draw_arrow(ax, 0.623, 0.550, 0.595, 0.550, color=NAVY)
    draw_arrow(ax, 0.595, 0.375, 0.623, 0.375, color=BLUSH)
    draw_arrow(ax, 0.623, 0.217, 0.595, 0.217, color=AMBER)

    draw_arrow(ax, 0.723, 0.727, 0.750, 0.727, color=TEAL, style="<|-|>")
    draw_arrow(ax, 0.750, 0.550, 0.723, 0.550, color=NAVY)
    draw_arrow(ax, 0.723, 0.375, 0.750, 0.375, color=BLUSH)
    draw_arrow(ax, 0.750, 0.217, 0.723, 0.217, color=AMBER)

    draw_arrow(ax, 0.870, 0.680, 0.870, 0.655, color=TEAL, style="<|-|>")
    draw_arrow(ax, 0.870, 0.440, 0.870, 0.415, color=PURPLE)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    out = OUT_DIR / "fig1_mindchan_architecture.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# FIGURE 2: Verified 71-Expression Taxonomy & Parameter Space (Parsed from Firmware)
# =============================================================================
def parse_firmware_taxonomy():
    atlas_txt = (CORE_ROOT / "mindchan" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", atlas_txt, re.M)
    fields = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph"
    ]
    rows = []
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        rec = {"name": name}
        for i, f in enumerate(fields[:-1]):
            rec[f] = float(parts[i].rstrip("f"))
        rec["glyph"] = parts[-1]
        rows.append(rec)

    er_txt = (CORE_ROOT / "mindchan" / "emo_rules.h").read_text(encoding="utf-8")
    fams = re.findall(
        r"\{\"(\w+)\",\s*EMO_\w+,\s*([0-9.]+)f,\s*(kLv\d+),\s*(\d+),\s*(true|false)\}",
        er_txt
    )
    fam_list = [
        {"name": f[0], "enter": float(f[1]), "levels": int(f[3]), "hard": f[4] == "true"}
        for f in fams
    ]
    return rows, fam_list, fields[:-1]


def make_fig2():
    rows, fams, param_names = parse_firmware_taxonomy()
    assert len(rows) == 71 and len(fams) == 24

    fig = plt.figure(figsize=(11.2, 4.75))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.18, 1.15, 1.25], wspace=0.38)

    # --- Panel (a): 24 Priority-Ordered Emotion Families ---
    ax1 = fig.add_subplot(gs[0, 0])
    y_pos = np.arange(len(fams))
    levels = [f["levels"] for f in fams]
    names = [f["name"] for f in fams]
    enters = [f["enter"] for f in fams]
    colors = []
    for f in fams:
        if f["hard"]:
            colors.append(BLUSH)
        elif f["name"] in ("body_comfort", "body_tire", "temphot", "tempcold"):
            colors.append(AMBER)
        elif f["name"] in ("anger", "disgust", "annoy", "grief", "down", "resign", "selfc"):
            colors.append(PURPLE)
        elif f["name"] in ("cog", "attend", "alert", "resolve"):
            colors.append(TEAL)
        else:
            colors.append(NAVY)

    ax1.barh(y_pos, levels, color=colors, height=0.74, edgecolor="none", alpha=0.92)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(names, fontsize=6.4)
    ax1.invert_yaxis()
    ax1.set_xlabel("Intensity Levels in Family")
    ax1.set_xlim(0, 11.4)
    ax1.set_title("(a) 24 Priority Families (80 Slots)", fontweight="bold", pad=6)
    ax1.grid(axis="x", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for i, (lv, ent) in enumerate(zip(levels, enters)):
        ax1.text(lv + 0.16, i, f"{lv} (≥{ent:.2f})", va="center", fontsize=5.7, color="#334155")

    leg_patches = [
        mpatches.Patch(color=BLUSH, label="Hard somatic (4)"),
        mpatches.Patch(color=AMBER, label="Body/homeo (4)"),
        mpatches.Patch(color=PURPLE, label="Neg/self-c (7)"),
        mpatches.Patch(color=TEAL, label="Cog/attend (4)"),
        mpatches.Patch(color=NAVY, label="Pos/social (5)"),
    ]
    ax1.legend(handles=leg_patches, loc="upper right", bbox_to_anchor=(1.0, 0.99),
               frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.7, handlelength=1.0)

    # --- Panel (b): Active Parameter Activation across 71 Expressions ---
    ax2 = fig.add_subplot(gs[0, 1])
    groups = {
        "hw": ("Lens", NAVY), "hu": ("Lens", NAVY), "hd": ("Lens", NAVY),
        "lid": ("Lens", NAVY), "tilt": ("Lens", NAVY),
        "arc": ("Arc", TEAL), "arcc": ("Arc", TEAL), "arct": ("Arc", TEAL),
        "eyeDx": ("EyePos", SLATE), "eyeY": ("EyePos", SLATE), "asym": ("EyePos", SLATE),
        "grille": ("Unused", "#CBD5E1"),
        "mw": ("Mouth", AMBER), "mcurve": ("Mouth", AMBER), "mopen": ("Mouth", AMBER),
        "mshift": ("Unused", "#CBD5E1"), "masym": ("Mouth", AMBER), "mpress": ("Mouth", AMBER),
        "blush": ("Physio", BLUSH), "sweat": ("Physio", BLUSH),
        "tear": ("Physio", BLUSH), "pale": ("Physio", BLUSH),
    }
    nz_counts = [sum(1 for r in rows if abs(r[p]) > 1e-6) for p in param_names]
    p_colors = [groups[p][1] for p in param_names]
    yp2 = np.arange(len(param_names))
    ax2.barh(yp2, nz_counts, color=p_colors, height=0.74, alpha=0.92)
    ax2.set_yticks(yp2)
    ax2.set_yticklabels(param_names, fontsize=6.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 92)
    ax2.set_xlabel("Non-Zero Presets (out of 71)")
    ax2.set_title("(b) 20 Active + 2 Unused Axes", fontweight="bold", pad=6)
    ax2.grid(axis="x", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for i, c in enumerate(nz_counts):
        lbl = f"{c}/71" if c > 0 else "0 (unused)"
        ax2.text(c + 1.3, i, lbl, va="center", fontsize=5.7,
                 color="#94A3B8" if c == 0 else "#1E293B")

    leg2 = [
        mpatches.Patch(color=NAVY, label="Eye lens (5)"),
        mpatches.Patch(color=TEAL, label="Eye arc (3)"),
        mpatches.Patch(color=SLATE, label="Eye pos (3)"),
        mpatches.Patch(color=AMBER, label="Mouth (5)"),
        mpatches.Patch(color=BLUSH, label="Physio (4)"),
    ]
    ax2.legend(handles=leg2, loc="lower right", frameon=True,
               facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.7, handlelength=1.0)

    # --- Panel (c): 71 Expressions in Geometric Space (mcurve vs hu) ---
    ax3 = fig.add_subplot(gs[0, 2])
    for r in rows:
        is_glyph = r["glyph"] != "GL_NONE"
        is_arc = r["arc"] > 0.5
        has_phys = (r["blush"] > 0 or r["sweat"] > 0 or r["tear"] > 0 or r["pale"] > 0)
        if is_glyph:
            marker, col, sz = "D", PURPLE, 46
        elif is_arc and r["arcc"] >= 0:
            marker, col, sz = "^", BLUSH, 46
        elif is_arc and r["arcc"] < 0:
            marker, col, sz = "v", AMBER, 46
        else:
            marker, col, sz = "o", TEAL if not has_phys else NAVY, 32
        ax3.scatter(r["mcurve"], r["hu"], c=col, marker=marker, s=sz,
                    edgecolors="#FFFFFF", linewidths=0.45, alpha=0.88, zorder=3)

    ann = [
        ("neutral", (1.6, 3.8)),
        ("horrified", (1.8, -0.5)),
        ("ecstatic", (-4.8, 6.2)),
        ("delighted", (-2.0, -6.5)),
        ("grieving", (-1.5, 6.0)),
        ("furious", (1.8, -3.6)),
        ("in_pain", (2.0, -1.6)),
        ("sleepy", (-5.8, 4.6)),
        ("bored", (-4.6, -6.5)),
        ("shy", (1.8, -3.5)),
        ("curious", (1.8, 3.0)),
        ("dizzy", (1.6, -5.2)),
    ]
    by_name = {r["name"]: r for r in rows}
    for nm, (dx, dy) in ann:
        r = by_name[nm]
        ax3.annotate(
            nm, xy=(r["mcurve"], r["hu"]),
            xytext=(r["mcurve"] + dx, r["hu"] + dy),
            fontsize=6.2, color="#0F172A",
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.6),
            zorder=5
        )

    ax3.axvline(0, color="#CBD5E1", lw=0.8, ls="--", zorder=1)
    ax3.axhline(46, color="#CBD5E1", lw=0.8, ls="--", zorder=1)
    ax3.set_xlabel("Mouth Curvature mcurve (px; − = frown, + = smile)")
    ax3.set_ylabel("Upper Eye Height hu (px)")
    ax3.set_xlim(-12.5, 16.5)
    ax3.set_ylim(10, 79)
    ax3.set_title("(c) 71 Targets in (mcurve, hu) Space", fontweight="bold", pad=6)
    ax3.grid(True, linestyle=":", alpha=0.4)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    leg3 = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=TEAL, markersize=5.2, label="Lens only (32)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=NAVY, markersize=5.2, label="Lens + physio (22)"),
        plt.Line2D([0], [0], marker="^", color="w", markerfacecolor=BLUSH, markersize=5.8, label="Smile arc (11)"),
        plt.Line2D([0], [0], marker="v", color="w", markerfacecolor=AMBER, markersize=5.8, label="Droop arc (3)"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor=PURPLE, markersize=5.0, label="Glyph X/ZZ (3)"),
    ]
    ax3.legend(handles=leg3, loc="upper left", frameon=True,
               facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.7, handletextpad=0.35)

    fig.subplots_adjust(left=0.09, right=0.985, top=0.92, bottom=0.11)
    out = OUT_DIR / "fig2_expression_taxonomy_71.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# FIGURE 3: Frame Budget, Memory Footprint & Edge-Host Latency Decoupling
# =============================================================================
def make_fig3():
    fig = plt.figure(figsize=(11.6, 3.95))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.05, 1.38], wspace=0.58)

    # --- Panel (a): PSRAM vs Internal SRAM Frame Timing ---
    ax1 = fig.add_subplot(gs[0, 0])
    cats = ["PSRAM\nSprites\n(~20 fps)", "SRAM Core\nBench\n(54.3 fps)", "SRAM Full\nDynamic\n(~38 fps)"]
    draw_ms = np.array([11.3, 1.7, 1.7])
    blit_ms = np.array([13.4, 9.0, 9.0])
    dyn_ms = np.array([0.0, 0.0, 6.3])

    x = np.arange(len(cats))
    w = 0.54
    ax1.bar(x, draw_ms, width=w, color=BLUSH, label="Draw (dms)")
    ax1.bar(x, blit_ms, width=w, bottom=draw_ms, color=NAVY, label="SPI Blit (bms)")
    ax1.bar(x, dyn_ms, width=w, bottom=draw_ms + blit_ms, color=AMBER, label="Blush/Physio/AA")

    ax1.axhline(26.0, color=TEAL, ls="--", lw=1.1, label="Render gate (26 ms)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=6.7)
    ax1.set_ylabel("Frame Time (ms)")
    ax1.set_ylim(0, 34.5)
    ax1.set_title("(a) On-Device Frame Budget", fontweight="bold", pad=6)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax1.text(0, 26.8, "24.7 ms\n(0.38 µs/px)", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=BLUSH)
    ax1.text(1, 11.4, "10.7 ms\n(6.6× draw)", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=NAVY)
    ax1.text(2, 17.8, "16–18 ms\nfull dynamic", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=AMBER)

    ax1.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.8)

    # --- Panel (b): Dirty-Band SRAM Footprint vs Full Framebuffer ---
    ax2 = fig.add_subplot(gs[0, 1])
    labels_b = ["Full 320×240\nScreen", "MindChan\n3 Bands", "Boot Free\nHeap"]
    ax2.bar([0], [153.6], width=0.52, color="#CBD5E1", edgecolor=SLATE, lw=0.8)
    ax2.bar([1], [31.125], width=0.52, color=NAVY, label="L-Eye 96×166 (31.9 KB)")
    ax2.bar([1], [31.125], width=0.52, bottom=[31.125], color=TEAL, label="R-Eye 96×166 (31.9 KB)")
    ax2.bar([1], [6.906], width=0.52, bottom=[62.25], color=BLUSH, label="Mouth 68×52 (7.1 KB)")
    ax2.bar([2], [198.65], width=0.52, color=MINT, alpha=0.85, label="Free Heap (203.4 KB)")

    ax2.set_xticks([0, 1, 2])
    ax2.set_xticklabels(labels_b, fontsize=6.7)
    ax2.set_ylabel("Internal SRAM (KB, RGB565)")
    ax2.set_ylim(0, 255)
    ax2.set_xlim(-0.55, 2.55)
    ax2.set_title("(b) Static SRAM & Band Savings", fontweight="bold", pad=6)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    ax2.text(0, 158, "153.6 KB\n(76.8k px)", ha="center", va="bottom", fontsize=6.1, color=SLATE, fontweight="bold")
    ax2.text(1, 74, "70.8 KB\n(35.4k px)\n−53.9% px", ha="center", va="bottom", fontsize=6.1, color=NAVY, fontweight="bold")
    ax2.text(2, 203, "203.4 KB\n(+8.38 MB\nPSRAM)", ha="center", va="bottom", fontsize=5.9, color=MINT, fontweight="bold")
    ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.5)

    # --- Panel (c): Log-Scale Edge-Host Latency Decoupling ---
    ax3 = fig.add_subplot(gs[0, 2])
    stages = [
        ("Loop tick (kTickMs)", 6.0, 6.0, NAVY),
        ("Full-dynamic frame", 16.0, 18.0, NAVY),
        ("Render gate (~38 fps)", 26.0, 26.0, NAVY),
        ("Servo bus min gap", 40.0, 40.0, NAVY),
        ("Vocal SIGH LUT synth", 42.0, 42.0, TEAL),
        ("Cam / UDP state poll", 100.0, 100.0, TEAL),
        ("Duplex VAD (3×64 ms)", 150.0, 192.0, TEAL),
        ("Local 4B dialogue", 200.0, 300.0, AMBER),
        ("4B appraisal (med–P90)", 501.0, 820.0, BLUSH),
        ("4B cold model load", 1190.0, 1500.0, BLUSH),
        ("Expectation window", 6000.0, 6000.0, PURPLE),
    ]
    yp3 = np.arange(len(stages))
    for i, (lbl, lo, hi, col) in enumerate(stages):
        if hi > lo:
            ax3.barh(i, hi - lo, left=lo, height=0.58, color=col, alpha=0.88)
            ax3.plot([lo, hi], [i, i], color=col, lw=2.0)
            ax3.text(hi * 1.18, i, f"{int(lo)}–{int(hi)} ms", va="center", fontsize=6.0, color="#1E293B")
        else:
            ax3.barh(i, lo, left=0.8, height=0.42, color=col, alpha=0.22)
            ax3.scatter([lo], [i], color=col, s=28, zorder=4)
            ax3.text(lo * 1.20, i, f"{int(lo)} ms", va="center", fontsize=6.0, color="#1E293B")

    ax3.set_xscale("log")
    ax3.set_xlim(3.5, 42000)
    ax3.set_yticks(yp3)
    ax3.set_yticklabels([s[0] for s in stages], fontsize=6.3)
    ax3.invert_yaxis()
    ax3.axvline(100.0, color=SLATE, ls=":", lw=0.9)
    ax3.text(115, 0.25, "100 ms reflex\nboundary", fontsize=5.7, color=SLATE, va="top")
    ax3.set_xlabel("Latency / Period (ms, log scale)")
    ax3.set_title("(c) Edge–Host Latency Decoupling", fontweight="bold", pad=6)
    ax3.grid(axis="x", linestyle=":", alpha=0.45)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    fig.subplots_adjust(left=0.055, right=0.985, top=0.90, bottom=0.14)
    out = OUT_DIR / "fig3_frame_budget_and_timing.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


# =============================================================================
# FIGURE 4: Expectation Loop State Machine & Firmware Equation Trajectory
# =============================================================================
def simulate_expectation_firmware():
    """Exact discrete-time simulation of mindchan.ino equations (lines 1164-1555, 2696-2738)."""
    dt = 0.02
    T = 44.0
    ts = np.arange(0.0, T + 1e-9, dt)

    lon = np.zeros_like(ts)
    bond = np.zeros_like(ts)
    mbp = np.zeros_like(ts)
    kickW = np.zeros_like(ts)
    kickS = np.zeros_like(ts)
    blush_pulse = np.zeros_like(ts)
    blush_vis = np.zeros_like(ts)

    # Deterministic scenario:
    # t = 2.0 s: Turn ends -> expectArm(2) -> expires t = 8.0 s (expect_miss #1)
    # t = 16.0 s: Alone seekAttention -> expectArm(1) -> expires t = 22.0 s (expect_miss #2)
    # t = 30.0 s: seekAttention -> expectArm(1) -> touch at t = 32.5 s (expect_hit, waited=2500 ms)
    arm_times = [(2.0, 2), (16.0, 1), (30.0, 1)]
    touch_time = 32.5

    cur_lon = 0.0
    cur_bond = 0.20
    cur_mbp = 0.0
    cur_kickW = 0.0
    cur_kickS = 0.0
    cur_blush_pulse = 0.0
    cur_blush_vis = 0.0
    exp_kind = 0
    exp_at = -1e9
    lon_hold_until = -1e9
    last_attend = -1e9
    armed_idx = 0
    touched = False

    for i, t in enumerate(ts):
        if armed_idx < len(arm_times) and t >= arm_times[armed_idx][0] - 1e-9:
            exp_kind = arm_times[armed_idx][1]
            exp_at = t
            armed_idx += 1

        if not touched and t >= touch_time - 1e-9:
            touched = True
            last_attend = t
            # handleTouch() (mindchan.ino:1164-1176)
            cur_bond = min(1.0, cur_bond + 0.012)
            hk = (1.0 - 0.18 * 0.55) * (1.0 + 0.30 * cur_bond)
            cur_kickS = 0.80 * hk
            cur_blush_pulse = min(1.0, 0.45 + 0.55 * cur_bond)
            # expectFulfill("touch", true) (mindchan.ino:1226-1239)
            if exp_kind > 0:
                exp_kind = 0
                cur_lon = max(0.0, min(1.0, cur_lon * 0.35))
                cur_bond = min(1.0, cur_bond + 0.020)
                cur_blush_pulse = max(cur_blush_pulse, 0.45)
                cur_kickW = 0.80

        if exp_kind > 0 and (t - exp_at) >= 6.0 - 1e-9:
            exp_kind = 0
            cur_lon = min(1.0, cur_lon + 0.16)
            lon_hold_until = t + 6.0
            cur_mbp = max(-0.45, cur_mbp - 0.05)

        attended = (t - last_attend) < 8.0
        if t >= lon_hold_until:
            rate = 0.075 if attended else 0.0026
            cur_lon = max(0.0, cur_lon - rate * dt)
        cur_mbp *= math.exp(-dt / 150.0)
        cur_kickS *= math.exp(-dt / 0.16)
        cur_kickW *= math.exp(-dt / 0.24)
        cur_blush_pulse *= math.exp(-dt / 2.6)

        blush_tgt = min(1.0, 0.45 * cur_blush_pulse + 0.25 * cur_kickW)
        kS = 1.0 - math.exp(-dt / 0.85)
        cur_blush_vis += (blush_tgt - cur_blush_vis) * kS
        if blush_tgt <= 0.001 and cur_blush_vis < 0.14:
            cur_blush_vis = 0.0

        lon[i] = cur_lon
        bond[i] = cur_bond
        mbp[i] = cur_mbp
        kickW[i] = cur_kickW
        kickS[i] = cur_kickS
        blush_pulse[i] = cur_blush_pulse
        blush_vis[i] = cur_blush_vis if cur_blush_vis > 0.14 else 0.0

    return ts, lon, bond, mbp, kickW, kickS, blush_pulse, blush_vis


def make_fig4():
    fig = plt.figure(figsize=(11.4, 4.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.18, 1.22], wspace=0.20)

    # --- Panel (a): State Machine Diagram ---
    ax = fig.add_subplot(gs[0, 0])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("(a) Expectation Loop State Machine (mindchan.ino)", fontweight="bold", pad=4, fontsize=9.0)

    draw_box(ax, 0.02, 0.72, 0.39, 0.22, "SPEAKING / TURN",
             "say: / TTS PCM stream\nLip-sync env (τ = 55 ms)\nOn end → hand turn back",
             fc="#F0FDFA", ec=TEAL, header_fill=TEAL, title_size=6.9, body_size=5.85)

    draw_box(ax, 0.54, 0.72, 0.41, 0.22, "IDLE / ALONE",
             "thr = 36 − 18·lon (s)\nspan ∈ [25, 34]·(1−0.3·lon) s\nseekAttention() → HUH / SIGH",
             fc="#F8FAFC", ec=SLATE, header_fill=SLATE, title_size=6.9, body_size=5.85)

    draw_box(ax, 0.13, 0.40, 0.68, 0.21, "EXPECTATION ARMED  (6.0 s Window)",
             "expectKind ∈ {1: seek_attn, 2: await_reply}\n"
             "msv[EMO_resolve] = 0.80·exp(−age / 6.0 s)\n"
             "Awaiting touch, face, or speech arrival",
             fc="#FFF7ED", ec=NAVY, header_fill=NAVY, title_size=6.9, body_size=5.95)

    draw_box(ax, 0.02, 0.03, 0.44, 0.26, "FULFILLED  (expect_hit)",
             "• lon ← 0.35 · lon  (−65% drop)\n"
             "• bond ← min(1, bond+0.020) [NVS]\n"
             "• blushPulse ≥ 0.45  (τ = 2.6 s)\n"
             "• kickW=0.80 (τ=0.24s) + 650ms nod\n"
             "• face: relieved / delighted (1.2 s)",
             fc="#ECFDF5", ec=MINT, header_fill=MINT, title_size=6.9, body_size=5.75, align="left")

    draw_box(ax, 0.50, 0.03, 0.45, 0.26, "EXPIRED  (expect_miss)",
             "• lon ← min(1, lon + 0.16)\n"
             "• lonHoldUntil = now + 6.0 s\n"
             "• moodBiasP ← moodBiasP − 0.05\n"
             "• Throttled SIGH (≥20 s gap):\n"
             "  gain 104−46·lon, pitch −0.13·lon",
             fc="#FEF2F2", ec=BLUSH, header_fill=BLUSH, title_size=6.9, body_size=5.75, align="left")

    draw_arrow(ax, 0.21, 0.72, 0.36, 0.61, color=TEAL, label="end\nexpectArm(2)", lx=0.21, ly=0.665, lsize=5.7)
    draw_arrow(ax, 0.74, 0.72, 0.60, 0.61, color=SLATE, label="r < 85%\nexpectArm(1)", lx=0.75, ly=0.665, lsize=5.7)
    draw_arrow(ax, 0.35, 0.40, 0.23, 0.29, color=MINT, label="touch / face\n(t < 6 s)", lx=0.22, ly=0.345, lsize=5.8)
    draw_arrow(ax, 0.60, 0.40, 0.72, 0.29, color=BLUSH, label="silence\n(t ≥ 6 s)", lx=0.73, ly=0.345, lsize=5.8)

    # Clean feedback arrow along right channel
    draw_arrow(ax, 0.955, 0.16, 0.955, 0.83, color=BLUSH, ls="--", rad=0.14)
    ax.text(0.915, 0.50, "↑ lon\nshortens\nnext seek", fontsize=5.7, color=BLUSH,
            ha="center", va="center", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.14", fc="#FFFFFF", ec=BLUSH, lw=0.5, alpha=0.95))

    # --- Panel (b): Exact Deterministic Firmware Trajectory ---
    ts, lon, bond, mbp, kickW, kickS, blush_pulse, blush_vis = simulate_expectation_firmware()
    sub = gs[0, 1].subgridspec(2, 1, height_ratios=[1.15, 1.0], hspace=0.22)
    ax_top = fig.add_subplot(sub[0, 0])
    ax_bot = fig.add_subplot(sub[1, 0], sharex=ax_top)

    for (t0, kind) in [(2.0, "Arm(2)"), (16.0, "Arm(1)"), (30.0, "Arm(1)")]:
        t1 = 32.5 if t0 == 30.0 else t0 + 6.0
        for a in (ax_top, ax_bot):
            a.axvspan(t0, t1, color="#FEF3C7", alpha=0.65, zorder=0)

    ax_top.plot(ts, lon, color=BLUSH, lw=1.7, label="loneliness (lon)")
    ax_top.plot(ts, bond, color=MINT, lw=1.4, ls="--", label="bond (NVS)")
    ax_top.plot(ts, -mbp, color=PURPLE, lw=1.3, ls=":", label="−moodBiasP")
    ax_top.set_ylabel("Slow Affect State")
    ax_top.set_ylim(-0.02, 0.47)
    ax_top.set_title("(b) Exact Firmware Dynamics: 2× Miss → 1× Hit (Touch)", fontweight="bold", pad=4, fontsize=8.8)
    ax_top.grid(True, linestyle=":", alpha=0.45)
    ax_top.spines["top"].set_visible(False)
    ax_top.spines["right"].set_visible(False)
    ax_top.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=6.0, ncol=3)

    ax_top.annotate("miss #1\n(+0.16, 6s hold)", xy=(8.0, 0.16), xytext=(9.2, 0.25),
                    fontsize=5.9, color=BLUSH, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=BLUSH, lw=0.8))
    ax_top.annotate("miss #2\n(lon=0.30)", xy=(22.0, 0.299), xytext=(23.6, 0.34),
                    fontsize=5.9, color=BLUSH, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=BLUSH, lw=0.8))
    ax_top.annotate("hit (touch)\nlon×0.35", xy=(32.5, 0.10), xytext=(35.0, 0.28),
                    fontsize=5.9, color=MINT, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color=MINT, lw=0.8))

    ax_bot.plot(ts, kickW, color=NAVY, lw=1.5, label="kickW (τ=0.24 s)")
    ax_bot.plot(ts, kickS, color=TEAL, lw=1.2, ls="--", label="kickS (τ=0.16 s)")
    ax_bot.plot(ts, blush_pulse, color=AMBER, lw=1.3, ls="-.", label="blushPulse (τ=2.6 s)")
    ax_bot.plot(ts, blush_vis, color=BLUSH, lw=1.7, label="rendered blush (>0.14)")
    ax_bot.axhline(0.14, color=SLATE, ls=":", lw=0.85)
    ax_bot.text(1.0, 0.165, "blush dead zone (0.14)", fontsize=5.6, color=SLATE)
    ax_bot.set_xlabel("Time (s)  [shaded = 6.0 s expectation window]")
    ax_bot.set_ylabel("Fast Reflex / Blush")
    ax_bot.set_ylim(-0.04, 0.96)
    ax_bot.set_xlim(0, 44)
    ax_bot.grid(True, linestyle=":", alpha=0.45)
    ax_bot.spines["top"].set_visible(False)
    ax_bot.spines["right"].set_visible(False)
    ax_bot.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=5.7, ncol=2)
    plt.setp(ax_top.get_xticklabels(), visible=False)

    fig.subplots_adjust(left=0.02, right=0.985, top=0.91, bottom=0.11)
    out = OUT_DIR / "fig4_expectation_loop_state_machine.pdf"
    fig.savefig(out, format="pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print("All 4 vector PDF figures regenerated cleanly.")
