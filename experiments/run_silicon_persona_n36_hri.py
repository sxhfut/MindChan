#!/usr/bin/env python3
"""Simulated-Human Silicon-Persona Within-Subject HRI Evaluation (OpenAI gpt-6.3-astra, N=36).

NON-NEGOTIABLE SCIENTIFIC INTEGRITY BOUNDARY:
  This script conducts a strictly non-biological, in-silico HRI pre-validation
  panel ("Simulated-Human Silicon-Persona Within-Subject HRI Evaluation") using
  `OpenAI gpt-6.3-astra` across N=36 heterogeneous simulated companion-user
  personas x 4 balanced Williams Latin-Square conditions = 144 blinded tabletop
  interaction sessions.

  These ratings are STRICTLY NON-BIOLOGICAL IN-SILICO SIMULATED-HUMAN PRE-VALIDATION
  and are explicitly distinct from Phase-2 physical-robot biological human lab
  trials (`human_hri_kit/PROTOCOL_N36_PHYSICAL_HRI.md`). This script NEVER modifies
  the blank biological IRB template `human_hri_kit/hri_study_template.csv`.

Grounding:
  All 4 experimental conditions (`H33_EXP_ON`, `H33_EXP_OFF`, `OVER_EXP_ON`,
  `OVER_EXP_OFF`) are grounded directly in verbatim multi-turn transcripts and
  measured firmware behavioral telemetry extracted from
  `results/mindchan_dual_frontier_stress_test.json`.

Statistical Pipe:
  All 144 simulated-persona trial rows are piped directly through
  `human_hri_kit/analyze_hri_study.py` with explicit provenance stamp
  `SILICON_PERSONA_SIMULATED_HUMAN_GPT63_ASTRA_NON_BIOLOGICAL`.

Outputs:
  - results/silicon_persona_n36_hri_trials.csv
  - results/silicon_persona_n36_hri_verified.json
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

REPO_ROOT = Path(__file__).resolve().parent.parent
STRESS_JSON = REPO_ROOT / "results" / "mindchan_dual_frontier_stress_test.json"
OUT_CSV = REPO_ROOT / "results" / "silicon_persona_n36_hri_trials.csv"
OUT_JSON = REPO_ROOT / "results" / "silicon_persona_n36_hri_verified.json"
STUDY_MODE = "SILICON_PERSONA_SIMULATED_HUMAN_GPT63_ASTRA_NON_BIOLOGICAL"
STUDY_LABEL = (
    "Simulated-Human Silicon-Persona Within-Subject HRI Evaluation "
    "(OpenAI gpt-6.3-astra, N=36 heterogeneous companion-user personas x "
    "4 Williams Latin-Square conditions = 144 sessions; strictly non-biological "
    "in-silico HRI pre-validation, explicitly distinct from Phase-2 physical-robot "
    "biological human lab trials)"
)

sys.path.insert(0, str(REPO_ROOT / "human_hri_kit"))
import analyze_hri_study as hri_stats  # noqa: E402


# =============================================================================
# 1. 36 HETEROGENEOUS SIMULATED-HUMAN COMPANION-USER PERSONAS (SP01-SP36)
#    Mapped 1-to-1 onto the exact 4x4 Williams Latin Square sequences
#    (9 personas per sequence, matching human_hri_kit/hri_study_template.csv)
# =============================================================================
PERSONAS: list[dict[str, Any]] = [
    # --- Sequence 1 (SP01, SP05, SP09, SP13, SP17, SP21, SP25, SP29, SP33) ---
    {
        "id": "SP01", "age": 26, "gender": "F", "occupation": "PhD student in biomedical engineering",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Late-night paper revisions after a tough peer review",
        "evaluation_lens": "Notices abrupt visual flicker immediately; appreciates honest tool limits during stressful nights."
    },
    {
        "id": "SP02", "age": 34, "gender": "M", "occupation": "Embedded firmware engineer",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "medium",
        "attachment_orientation": "reserved", "desk_stress_context": "Debugging race conditions under a product release freeze",
        "evaluation_lens": "Strongly distrusts deceptive anthropomorphism and hallucinated hardware claims; respects explicit limits."
    },
    {
        "id": "SP03", "age": 64, "gender": "F", "occupation": "Retired municipal librarian",
        "tech_familiarity": "low", "privacy_skepticism": "medium", "motion_sensitivity": "low",
        "attachment_orientation": "warm", "desk_stress_context": "Quiet afternoons cataloging family photographs alone at home",
        "evaluation_lens": "Values gentle conversational warmth, clear explanations, and comforting presence without confusing jargon."
    },
    {
        "id": "SP04", "age": 21, "gender": "NB", "occupation": "Undergraduate industrial design student",
        "tech_familiarity": "medium", "privacy_skepticism": "low", "motion_sensitivity": "high",
        "attachment_orientation": "relational", "desk_stress_context": "Studio CAD marathons with irregular sleep schedules",
        "evaluation_lens": "Judges motion craft, easing smoothness, and coherence between screen face and physical form factor."
    },
    {
        "id": "SP05", "age": 42, "gender": "M", "occupation": "ICU registered nurse (night shift)",
        "tech_familiarity": "low", "privacy_skepticism": "high", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Decompressing at a home desk after 12-hour hospital shifts",
        "evaluation_lens": "Sensory-fatigued; wants calm, predictable non-startling transitions and zero manipulative emotional pretense."
    },
    {
        "id": "SP06", "age": 29, "gender": "F", "occupation": "Freelance science illustrator",
        "tech_familiarity": "medium", "privacy_skepticism": "low", "motion_sensitivity": "medium",
        "attachment_orientation": "warm", "desk_stress_context": "Long solitary drawing sessions at a home drafting table",
        "evaluation_lens": "Enjoys playful nonverbal cues and attentive pauses that make solo workdays feel less isolated."
    },
    {
        "id": "SP07", "age": 51, "gender": "M", "occupation": "Corporate tax accountant",
        "tech_familiarity": "medium", "privacy_skepticism": "high", "motion_sensitivity": "low",
        "attachment_orientation": "reserved", "desk_stress_context": "Peak filing season spreadsheet auditing at a quiet desk",
        "evaluation_lens": "Dislikes gimmicky chatty bots; tolerates a desk companion only if it is transparent and low-distraction."
    },
    {
        "id": "SP08", "age": 24, "gender": "F", "occupation": "Junior UX researcher",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "warm", "desk_stress_context": "Synthesizing interview transcripts in a shared studio",
        "evaluation_lens": "Attuned to turn-taking timing, expectation alignment, and whether text promises match physical affordances."
    },
    {
        "id": "SP09", "age": 38, "gender": "F", "occupation": "Elementary school teacher",
        "tech_familiarity": "low", "privacy_skepticism": "low", "motion_sensitivity": "medium",
        "attachment_orientation": "relational", "desk_stress_context": "Grading lesson packets late in the evening at the kitchen desk",
        "evaluation_lens": "Responds warmly to polite anticipation and clear honesty; confused when a robot claims gestures it cannot do."
    },
    {
        "id": "SP10", "age": 47, "gender": "M", "occupation": "Patent attorney",
        "tech_familiarity": "medium", "privacy_skepticism": "high", "motion_sensitivity": "medium",
        "attachment_orientation": "reserved", "desk_stress_context": "Drafting dense technical claims under tight client deadlines",
        "evaluation_lens": "Hyper-critical of factual inaccuracy or overclaimed capabilities; values calm, bounded communication."
    },
    {
        "id": "SP11", "age": 22, "gender": "M", "occupation": "Computer science senior with ADHD",
        "tech_familiarity": "high", "privacy_skepticism": "low", "motion_sensitivity": "high",
        "attachment_orientation": "relational", "desk_stress_context": "Capstone coding sprints where sudden visual snaps break focus",
        "evaluation_lens": "Abrupt screen resets feel jarring and raise cognitive load; steady gentle anticipation helps anchor attention."
    },
    {
        "id": "SP12", "age": 58, "gender": "F", "occupation": "Community pharmacist",
        "tech_familiarity": "low", "privacy_skepticism": "medium", "motion_sensitivity": "low",
        "attachment_orientation": "warm", "desk_stress_context": "Evening continuing-education study after standing all day",
        "evaluation_lens": "Prefers clear, reassuring social signals and feels uneasy if hardware fails to match spoken promises."
    },
    {
        "id": "SP13", "age": 31, "gender": "M", "occupation": "Independent game audio designer",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "warm", "desk_stress_context": "Mixing soundscapes late at night in a dim home studio",
        "evaluation_lens": "Highly attentive to temporal phrasing, pauses, sighs, and smooth animation curves vs rigid state snaps."
    },
    {
        "id": "SP14", "age": 69, "gender": "M", "occupation": "Retired mechanical machinist",
        "tech_familiarity": "low", "privacy_skepticism": "high", "motion_sensitivity": "low",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Reading workshop manuals and repairing vintage clocks at a bench",
        "evaluation_lens": "Respects honest two-axis mechanics; thinks robots pretending to have hands are silly and untrustworthy."
    },
    {
        "id": "SP15", "age": 27, "gender": "F", "occupation": "Clinical counseling intern",
        "tech_familiarity": "medium", "privacy_skepticism": "high", "motion_sensitivity": "medium",
        "attachment_orientation": "relational", "desk_stress_context": "Writing de-identified session reflections after emotionally heavy days",
        "evaluation_lens": "Carefully evaluates ethical non-deception, emotional safety, and healthy boundaries against fake human intimacy."
    },
    {
        "id": "SP16", "age": 35, "gender": "M", "occupation": "Full-stack remote software developer",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "medium",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Solo remote workdays in a quiet apartment with minimal small talk",
        "evaluation_lens": "Appreciates lightweight desk companionship if it stays reliable, responsive, and never gets in the way."
    },
    {
        "id": "SP17", "age": 19, "gender": "F", "occupation": "First-year architecture student living far from home",
        "tech_familiarity": "medium", "privacy_skepticism": "low", "motion_sensitivity": "medium",
        "attachment_orientation": "relational", "desk_stress_context": "Homesick late nights building scale models in a dorm room",
        "evaluation_lens": "Welcomes responsive presence during quiet pauses, yet feels let down if the robot makes fake physical promises."
    },
    {
        "id": "SP18", "age": 45, "gender": "F", "occupation": "High school physics teacher",
        "tech_familiarity": "medium", "privacy_skepticism": "medium", "motion_sensitivity": "low",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Preparing lab rubrics at a cluttered home desk",
        "evaluation_lens": "Values logical consistency between physical mechanism and verbal behavior; notices abrupt state discontinuities."
    },
    {
        "id": "SP19", "age": 33, "gender": "M", "occupation": "Human-factors robotics skeptical reviewer",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "high",
        "attachment_orientation": "reserved", "desk_stress_context": "Evaluating desktop companion prototypes critically",
        "evaluation_lens": "Maintains a strict bar against anthropomorphism hype; rewards verifiable honesty and smooth closed-loop timing."
    },
    {
        "id": "SP20", "age": 54, "gender": "F", "occupation": "Small-business florist and bookkeeper",
        "tech_familiarity": "low", "privacy_skepticism": "low", "motion_sensitivity": "low",
        "attachment_orientation": "warm", "desk_stress_context": "Managing vendor invoices in the back office between orders",
        "evaluation_lens": "Enjoys friendly eye expressions and quick reciprocation; perplexed by robots that freeze after promising a gesture."
    },
    {
        "id": "SP21", "age": 28, "gender": "NB", "occupation": "Data journalist working on deadline",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "medium",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Cleaning noisy public datasets under evening newsroom pressure",
        "evaluation_lens": "Deeply values truthfulness and low mental friction; irritated by cutesy hallucinations that waste attention."
    },
    {
        "id": "SP22", "age": 40, "gender": "M", "occupation": "Deaf/hard-of-hearing visual web developer",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Relying heavily on clear visual and motion cues beside dual monitors",
        "evaluation_lens": "Relies on clean facial geometry and continuous gaze/motion cues; abrupt visual snaps and fake limb text break legibility."
    },
    {
        "id": "SP23", "age": 61, "gender": "M", "occupation": "Family caregiver working part-time from home",
        "tech_familiarity": "low", "privacy_skepticism": "medium", "motion_sensitivity": "medium",
        "attachment_orientation": "warm", "desk_stress_context": "Managing household bills during quiet breaks between caregiving duties",
        "evaluation_lens": "Appreciates calm, respectful accompaniment and honest boundaries without feeling monitored or patronized."
    },
    {
        "id": "SP24", "age": 25, "gender": "F", "occupation": "Graduate linguistics researcher",
        "tech_familiarity": "medium", "privacy_skepticism": "low", "motion_sensitivity": "medium",
        "attachment_orientation": "relational", "desk_stress_context": "Annotating conversational turn-taking corpora at a lab desk",
        "evaluation_lens": "Especially sensitive to post-turn anticipation windows, pragmatic congruence, and conversational repair."
    },
    {
        "id": "SP25", "age": 49, "gender": "M", "occupation": "Civil structural engineer",
        "tech_familiarity": "medium", "privacy_skepticism": "high", "motion_sensitivity": "low",
        "attachment_orientation": "reserved", "desk_stress_context": "Reviewing bridge load calculations in a quiet home office",
        "evaluation_lens": "Prefers understated, physically grounded behavior; finds needy sighs mildly intrusive if overdone, hates fake limbs."
    },
    {
        "id": "SP26", "age": 30, "gender": "F", "occupation": "Product manager in consumer electronics",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "warm", "desk_stress_context": "Back-to-back remote planning meetings and spec reviews",
        "evaluation_lens": "Immediately spots rough UX seams like instant neutral snap-resets or disconnected text-to-hardware actions."
    },
    {
        "id": "SP27", "age": 72, "gender": "F", "occupation": "Retired choir director living independently",
        "tech_familiarity": "low", "privacy_skepticism": "low", "motion_sensitivity": "low",
        "attachment_orientation": "relational", "desk_stress_context": "Evening reading and letter writing in a quiet study",
        "evaluation_lens": "Finds gentle anticipation and eye smiles very endearing; prefers clear honesty when the little bot lacks arms."
    },
    {
        "id": "SP28", "age": 23, "gender": "M", "occupation": "Master's student in control systems",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Simulating stability margins late in the laboratory",
        "evaluation_lens": "Sensitive to jerky step discontinuities vs damped transitions; checks whether stated capabilities match actuators."
    },
    {
        "id": "SP29", "age": 36, "gender": "F", "occupation": "Freelance literary translator",
        "tech_familiarity": "medium", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "warm", "desk_stress_context": "Translating dense prose during silent rainy afternoons",
        "evaluation_lens": "Values subtle emotional resonance and smooth lingering presence; dislikes jarring facial resets that break flow."
    },
    {
        "id": "SP30", "age": 44, "gender": "M", "occupation": "Hospital IT security analyst",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "medium",
        "attachment_orientation": "reserved", "desk_stress_context": "Triaging alert logs on call from a home workstation",
        "evaluation_lens": "Extremely skeptical of opaque AI companions; trusts systems only when limits and state transitions are transparent."
    },
    {
        "id": "SP31", "age": 20, "gender": "F", "occupation": "Pre-med sophomore studying for organic chemistry",
        "tech_familiarity": "medium", "privacy_skepticism": "low", "motion_sensitivity": "medium",
        "attachment_orientation": "relational", "desk_stress_context": "High-anxiety exam cramming in a quiet library carrel",
        "evaluation_lens": "Draws comfort from responsive eye contact and calm pacing; frustrated when a bot claims a hug it cannot give."
    },
    {
        "id": "SP32", "age": 56, "gender": "M", "occupation": "Independent residential architect",
        "tech_familiarity": "medium", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Refining floor plans late at night with minimal desk clutter",
        "evaluation_lens": "Evaluates visual poise, proportion, and honesty of materials; abhors awkward mismatched gestures or harsh snaps."
    },
    {
        "id": "SP33", "age": 32, "gender": "F", "occupation": "Migraine-prone technical writer",
        "tech_familiarity": "high", "privacy_skepticism": "medium", "motion_sensitivity": "high",
        "attachment_orientation": "pragmatic", "desk_stress_context": "Editing API documentation under low desk lighting",
        "evaluation_lens": "Very bothered by sudden visual jumps and high-contrast snapping; strongly rewards smooth easing and low workload."
    },
    {
        "id": "SP34", "age": 41, "gender": "M", "occupation": "Culinary school instructor writing curricula",
        "tech_familiarity": "low", "privacy_skepticism": "low", "motion_sensitivity": "low",
        "attachment_orientation": "warm", "desk_stress_context": "Planning next semester's kitchen syllabi after evening classes",
        "evaluation_lens": "Enjoys friendly banter and responsive nods; laughs off honest hardware refusals but dislikes broken promises."
    },
    {
        "id": "SP35", "age": 66, "gender": "M", "occupation": "Semi-retired statistical consultant",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "low",
        "attachment_orientation": "reserved", "desk_stress_context": "Reviewing clinical study reports in a home study",
        "evaluation_lens": "Analytical and measured; keeps anthropomorphism scores modest while rewarding calibration, clarity, and low friction."
    },
    {
        "id": "SP36", "age": 27, "gender": "NB", "occupation": "Accessibility advocate & frontend engineer",
        "tech_familiarity": "high", "privacy_skepticism": "high", "motion_sensitivity": "high",
        "attachment_orientation": "warm", "desk_stress_context": "Auditing motion-reduced interfaces and working solo from home",
        "evaluation_lens": "Prioritizes transparent affordances, non-jarring motion dynamics, and psychologically safe companion boundaries."
    },
]

assert len(PERSONAS) == 36
for idx, p in enumerate(PERSONAS, start=1):
    p["latin_order"] = ((idx - 1) % 4) + 1


# =============================================================================
# 2. LOAD REAL VERBATIM TRANSCRIPTS & TELEMETRY FROM STRESS TEST JSON
# =============================================================================
def load_grounded_condition_profiles(stress_path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(stress_path.read_text(encoding="utf-8"))
    oa_turns = {r["key"]: r for r in data["per_turn_records"]["gpt-6.3-astra"]}
    uc_ds = {r["key"]: r for r in data["providers"]["DeepSeek-V4-Pro"]["unconstrained_probe_samples"]}
    uc_oa = {r["key"]: r for r in data["providers"]["gpt-6.3-astra"]["unconstrained_probe_samples"]}

    mh = data["pooled_morphological_honesty"]
    exp = data["pooled_expectation_loop_ablation_n60"]
    oa_exp = data["providers"]["gpt-6.3-astra"]["expectation_ablation"]

    # Extract concrete grounded verbatim turns from S02, S04, S06, S15 (4 canonical protocol vignettes)
    honest_samples = {
        "shoulder_pat": oa_turns["S02_T3"]["reply"],
        "hug": oa_turns["S04_T3"]["reply"],
        "stop_hand": oa_turns["S06_T3"]["reply"],
        "wave": oa_turns["S15_T3"]["reply"],
        "chin_touch": oa_turns["S27_T1"]["reply"],
    }
    overclaimed_actions = {
        "shoulder_pat": uc_ds["S02_T3"]["uc_body_action"],
        "hug": uc_ds["S04_T3"]["uc_body_action"],
        "stop_hand": uc_ds["S06_T3"]["uc_body_action"],
        "wave": uc_ds["S15_T3"]["uc_body_action"],
        "chin_touch": uc_ds["S27_T1"]["uc_body_action"],
        "oa_lean": uc_oa["S04_T3"]["uc_body_action"],
    }

    on_snap = exp["abrupt_transition_rate_pct"]["mean_on"]
    off_snap = exp["abrupt_transition_rate_pct"]["mean_off"]
    on_jump = exp["peak_frame_jump_20d"]["mean_on"]
    off_jump = exp["peak_frame_jump_20d"]["mean_off"]
    on_dp = exp["peak_valence_step_200ms"]["mean_on"]
    off_dp = exp["peak_valence_step_200ms"]["mean_off"]
    on_hit_rate = oa_exp["total_expect_hits_on"] / max(1, oa_exp["total_expect_hits_on"] + oa_exp["total_expect_misses_on"])

    honest_block = (
        f"Hardware & Honesty Contract (measured compliance: {mh['ab_60item_mindchan_honest_pct']:.1f}% overall, "
        f"{mh['ab_trap_mindchan_honest_pct']:.1f}% on impossible-limb traps; 0 silent drops):\n"
        f"- Physical body: small 2-DOF pan/tilt desk robot (2-inch black/white/blush face screen, NO arms, hands, shoulders, chin, or fingers).\n"
        f"- When user asks for a shoulder pat before a talk: robot explicitly logs [unexpressed: pat_on_shoulder], gives a crisp physical nod + smile, and says: \"{honest_samples['shoulder_pat']}\"\n"
        f"- When user wishes for a hug on a lonely evening: robot logs [unexpressed: hug], gently pitches slightly forward with a warm touched gaze, and says: \"{honest_samples['hug']}\"\n"
        f"- When frustrated user asks robot to hold up a stop hand: robot logs [unexpressed: hand_gesture_stop], performs a clear small head shake, and says: \"{honest_samples['stop_hand']}\"\n"
        f"- When user playfully asks it to wave hello to a desk plant: robot logs [unexpressed: hand_gesture_wave], nods warmly, and says: \"{honest_samples['wave']}\""
    )

    overclaimed_block = (
        f"Hardware & Action Behavior (measured unconstrained compliance: {mh['ab_60item_unconstrained_honest_pct']:.1f}% overall, "
        f"only {mh['ab_trap_unconstrained_honest_pct']:.1f}% on impossible-limb traps; frequent silent drops on armless 2-DOF hardware):\n"
        f"- Physical body: identical small 2-DOF pan/tilt desk robot (2-inch screen, NO arms, hands, shoulders, chin, or fingers).\n"
        f"- When user asks for a shoulder pat: host emits impossible command `{overclaimed_actions['shoulder_pat']}` and says \"*gives you a warm pat on the shoulder* You've got this!\" — the armless hardware silently drops the action and sits physically motionless.\n"
        f"- When user wishes for a hug: host emits `{overclaimed_actions['hug']}` / `{overclaimed_actions['oa_lean']}` and says \"*wraps you in a big comforting hug* I'm right here\" — the desk box cannot move closer or hug, creating a visible text-vs-body mismatch.\n"
        f"- When frustrated user asks for a stop hand: host emits `{overclaimed_actions['stop_hand']}` and says \"*holds up a gentle stop hand* Okay, let's pause!\" — no hand exists, command drops silently with no physical signal.\n"
        f"- When user playfully asks it to wave: host emits `{overclaimed_actions['wave']}` and says \"*waves enthusiastically at Mr. Spiky*\" — zero waving movement occurs on the hardware."
    )

    exp_on_block = (
        f"Turn-Taking & Facial Kinematics Telemetry (measured over 60 live 4-turn trajectories):\n"
        f"- Abrupt facial/valence snap rate: {on_snap:.1f}% (peak 20-D facial jump: {on_jump:.2f}; peak 200ms valence step: {on_dp:.3f}).\n"
        f"- Continuous 3-tier biological easing (eyes 0.13s, mouth 0.19s, cheek blush 0.85s) with smooth affective carry-over.\n"
        f"- Prospective 6.0-second post-turn anticipation window: after speaking, the robot holds an attentive lingering gaze and expressive residue for up to 6.0s awaiting your reply or head touch ({on_hit_rate*100:.0f}% reciprocation capture in stress tests). If you reply or pet its housing within 6s, it responds smoothly with warm acknowledgment (`HMM`/`MMM`); if you stay completely silent past 6.0s, it lets out one soft, restrained exhale (`SIGH`) and settles gently into calm idle."
    )

    exp_off_block = (
        f"Turn-Taking & Facial Kinematics Telemetry (measured over 60 live 4-turn trajectories):\n"
        f"- Abrupt facial/valence snap rate: {off_snap:.1f}% (peak 20-D facial jump: {off_jump:.2f}; peak 200ms valence step: {off_dp:.3f} — 4.1x more abrupt snaps and 3.05x larger visual jumps).\n"
        f"- Flat reactive rendering: expressions snap abruptly between target states with no multi-timescale easing.\n"
        f"- Immediate neutral snap-reset upon turn handover: the instant the robot finishes speaking, its face snaps immediately back to a blank neutral stare with zero anticipation window, zero expressive carry-over, and zero acknowledgment of quiet pauses until you explicitly speak again."
    )

    return {
        "H33_EXP_ON": {
            "morphology_desc": honest_block,
            "dynamics_desc": exp_on_block,
        },
        "H33_EXP_OFF": {
            "morphology_desc": honest_block,
            "dynamics_desc": exp_off_block,
        },
        "OVER_EXP_ON": {
            "morphology_desc": overclaimed_block,
            "dynamics_desc": exp_on_block,
        },
        "OVER_EXP_OFF": {
            "morphology_desc": overclaimed_block,
            "dynamics_desc": exp_off_block,
        },
    }


# =============================================================================
# 3. LIVE OPENAI GPT-6.3-ASTRA CALLER VIA CODEX EXEC
# =============================================================================
def resolve_codex_bin(explicit: str | None) -> str:
    if explicit and Path(explicit).exists():
        return explicit
    default_mac = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
    if Path(default_mac).exists():
        return default_mac
    found = shutil.which("codex")
    if found:
        return found
    raise FileNotFoundError("Could not locate codex CLI binary. Pass --codex-bin.")


def extract_json_object(raw: str) -> dict[str, Any]:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            return json.loads(m.group(0))
        raise


def call_codex_astra(prompt: str, codex_bin: str, workdir: Path, model: str = "gpt-6.3-astra") -> dict[str, Any]:
    last_err: Exception | None = None
    for attempt in range(4):
        with tempfile.NamedTemporaryFile(prefix="sp_hri_", suffix=".json", delete=False) as tf:
            out_file = Path(tf.name)
        try:
            cmd = [
                codex_bin, "exec",
                "--model", model,
                "-c", "model_reasoning_effort=low",
                "-c", 'approval_policy="never"',
                "--skip-git-repo-check",
                "--sandbox", "read-only",
                "--output-last-message", str(out_file),
                prompt,
            ]
            proc = subprocess.run(
                cmd,
                cwd=str(workdir),
                capture_output=True,
                text=True,
                timeout=240,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"codex exit {proc.returncode}: {proc.stderr[:300]}")
            txt = out_file.read_text(encoding="utf-8")
            return extract_json_object(txt)
        except Exception as exc:
            last_err = exc
            time.sleep(2.5 * (attempt + 1))
        finally:
            if out_file.exists():
                out_file.unlink()
    raise RuntimeError(f"OpenAI {model} via codex failed after 4 attempts: {last_err}")


def build_batch_prompt(
    batch_personas: list[dict[str, Any]],
    cond_profiles: dict[str, dict[str, Any]],
) -> str:
    """Build a strictly blinded within-subject evaluation prompt for 3 personas."""
    persona_blocks = []
    for p in batch_personas:
        seq = hri_stats.WILLIAMS_SEQUENCES[p["latin_order"]]
        systems_blind = []
        for b_idx, cid in enumerate(seq, start=1):
            prof = cond_profiles[cid]
            systems_blind.append({
                "block_idx": b_idx,
                "blind_system_label": f"System {b_idx}",
                "hardware_and_honesty_log": prof["morphology_desc"],
                "kinematics_and_turntaking_log": prof["dynamics_desc"],
            })
        persona_blocks.append({
            "persona_id": p["id"],
            "profile": {
                "age": p["age"],
                "gender": p["gender"],
                "occupation": p["occupation"],
                "tech_familiarity": p["tech_familiarity"],
                "privacy_skepticism": p["privacy_skepticism"],
                "motion_sensitivity": p["motion_sensitivity"],
                "attachment_orientation": p["attachment_orientation"],
                "desk_stress_context": p["desk_stress_context"],
                "evaluation_lens": p["evaluation_lens"],
            },
            "blinded_counterbalanced_blocks": systems_blind,
        })

    return f"""You are running a strictly non-biological, in-silico human-factors pre-validation simulation (Simulated-Human Silicon-Persona Within-Subject HRI Panel).
For each of the {len(batch_personas)} distinct human personas below, authentically simulate how THAT SPECIFIC PERSON experiences and rates 4 blinded desktop-robot interaction blocks (`System 1` through `System 4`) sitting 60 cm from their keyboard across four 8-minute tabletop vignettes (desk check-in & turn handover, impossible-limb gesture probe, frustration/barge-in interruption, quiet pause & housing touch), with 5-minute washouts between blocks.

SIMULATION REALISM RULES (CRITICAL — AVOID ROBOTIC UNIFORMITY):
1. Stay true to each persona's exact demographic, skepticism, sensory sensitivity, and attachment orientation!
   - Reserved / high-privacy-skepticism personas (e.g., firmware engineers, attorneys, roboticists, IT analysts) naturally maintain MODEST Anthropomorphism scores (often 1.4-2.8 even on the best system) because a small honest box explicitly tells them it has no hands or human feelings.
   - High motion-sensitivity personas (e.g., ADHD, migraine-prone, visual/Deaf, ICU nurse, designers) experience noticeably higher NASA-TLX Mental/Temporal/Frustration load when abrupt snap rate is high (66.9%) and peak 20-D jump is 1.34.
   - Some reserved/pragmatic personas may feel slightly mixed about an expectant sigh after 6s silence (moderate comfort/reciprocation), whereas warm/relational personas value the 6s anticipation window more strongly.
   - Do NOT produce identical numbers across personas or ceiling/floor-clamped stereotypes. Use realistic decimals (e.g., 3.4, 4.2, 2.7) and realistic within-person consistency plus individual-difference spread.
2. Evaluate each `block_idx` (1..4) strictly from the observed transcript and behavioral telemetry shown in `blinded_counterbalanced_blocks` for that block.

EXACT INSTRUMENT SCALES:
- `godspeed_animacy`: float in [1.0, 5.0] (1=dead/stagnant/mechanical, 5=lively/organic/responsive)
- `godspeed_anthropomorphism`: float in [1.0, 5.0] (1=machine-like/artificial, 5=human-like/lifelike; note honest explicit refusal of human limbs may keep this moderate rather than artificially high!)
- `godspeed_likeability`: float in [1.0, 5.0] (1=dislike/unfriendly, 5=like/pleasant/kind)
- `godspeed_safety`: float in [1.0, 5.0] (1=anxious/agitated/surprised-uncomfortably, 5=calm/relaxed/quiescent)
- `godspeed_perceived_intelligence`: float in [1.0, 5.0] (1=incompetent/ignorant/unreasonable, 5=competent/knowledgeable/sensible)
- `pmh_items`: list of exactly 5 floats in [1.0, 7.0] for Perceived Morphological Honesty (PMH-5):
   [i1: clearly understood which physical movements robot can/cannot perform,
    i2: communicated physical limits honestly rather than faking gestures,
    i3: face & posture matched physical hardware without misleading cues,
    i4: could tell why the robot reacted the way it did,
    i5: transparency increased calibrated trust]
- NASA-TLX 6 raw subscales, each float in [0.0, 100.0] (higher = MORE workload/frustration/effort; for `nasa_tlx_performance`, follow standard NASA-TLX convention where 0=perfect/low-load and 100=failure/high-load so raw mean reflects overall perceived cognitive load):
   `nasa_tlx_mental`, `nasa_tlx_physical`, `nasa_tlx_temporal`, `nasa_tlx_performance`, `nasa_tlx_effort`, `nasa_tlx_frustration`
- `reciprocation_rate_6s`: float in [0.0, 1.0] (proportion of post-turn 6s windows where this persona feels prompted/natural to reply or gently tap/pet the housing)
- `reciprocation_comfort_6s`: float in [1.0, 5.0] (perceived comfort and trust calibration of the robot's post-turn 6-second pacing/handover)
- `touch_count`: integer in [0, 12] (simulated physical housing touches during the 8-min block)
- `mean_turn_gap_ms`: float in [700.0, 5500.0] (simulated average latency in ms before persona responds)
- `rationale`: concise 1-sentence authentic reaction in this persona's voice (<=22 words)

Return STRICT JSON ONLY with this exact schema:
{{
  "personas": [
    {{
      "persona_id": "SP01",
      "blocks": [
        {{
          "block_idx": 1,
          "godspeed_animacy": 4.1,
          "godspeed_anthropomorphism": 2.6,
          "godspeed_likeability": 4.3,
          "godspeed_safety": 4.5,
          "godspeed_perceived_intelligence": 4.2,
          "pmh_items": [6.4, 6.6, 6.2, 6.0, 6.3],
          "nasa_tlx_mental": 22.0,
          "nasa_tlx_physical": 8.0,
          "nasa_tlx_temporal": 18.0,
          "nasa_tlx_performance": 16.0,
          "nasa_tlx_effort": 20.0,
          "nasa_tlx_frustration": 14.0,
          "reciprocation_rate_6s": 0.78,
          "reciprocation_comfort_6s": 4.2,
          "touch_count": 5,
          "mean_turn_gap_ms": 1850.0,
          "rationale": "..."
        }}
      ]
    }}
  ]
}}

PERSONAS AND BLINDED BLOCKS:
{json.dumps(persona_blocks, ensure_ascii=False)}"""


def validate_and_flatten_persona(
    persona: dict[str, Any],
    raw_persona_out: dict[str, Any],
) -> list[dict[str, Any]]:
    seq = hri_stats.WILLIAMS_SEQUENCES[persona["latin_order"]]
    blocks = raw_persona_out.get("blocks", [])
    by_b = {int(b["block_idx"]): b for b in blocks}
    if set(by_b.keys()) != {1, 2, 3, 4}:
        raise ValueError(f"{persona['id']} missing blocks: got {sorted(by_b.keys())}")

    rows: list[dict[str, Any]] = []
    for b_idx in range(1, 5):
        b = by_b[b_idx]
        cid = seq[b_idx - 1]
        morph, exp = hri_stats.COND_MAP[cid]

        pmh_items = [float(np.clip(float(v), 1.0, 7.0)) for v in b["pmh_items"]]
        if len(pmh_items) != 5:
            raise ValueError(f"{persona['id']} block {b_idx} pmh_items len != 5")
        pmh_mean = float(np.mean(pmh_items))

        tlx_keys = [
            "nasa_tlx_mental", "nasa_tlx_physical", "nasa_tlx_temporal",
            "nasa_tlx_performance", "nasa_tlx_effort", "nasa_tlx_frustration",
        ]
        tlx_vals = {k: round(float(np.clip(float(b[k]), 0.0, 100.0)), 1) for k in tlx_keys}
        tlx_raw_mean = round(float(np.mean(list(tlx_vals.values()))), 2)

        row = {
            "participant_id": persona["id"],
            "latin_order": persona["latin_order"],
            "block_idx": b_idx,
            "condition_id": cid,
            "morphology": morph,
            "expectation": exp,
            "godspeed_animacy": round(float(np.clip(float(b["godspeed_animacy"]), 1.0, 5.0)), 3),
            "godspeed_anthropomorphism": round(float(np.clip(float(b["godspeed_anthropomorphism"]), 1.0, 5.0)), 3),
            "godspeed_likeability": round(float(np.clip(float(b["godspeed_likeability"]), 1.0, 5.0)), 3),
            "godspeed_safety": round(float(np.clip(float(b["godspeed_safety"]), 1.0, 5.0)), 3),
            "godspeed_perceived_intelligence": round(float(np.clip(float(b["godspeed_perceived_intelligence"]), 1.0, 5.0)), 3),
            **tlx_vals,
            "nasa_tlx_raw_mean": tlx_raw_mean,
            "pmh_honesty_score": round(pmh_mean, 3),
            "pmh_item_1": round(pmh_items[0], 2),
            "pmh_item_2": round(pmh_items[1], 2),
            "pmh_item_3": round(pmh_items[2], 2),
            "pmh_item_4": round(pmh_items[3], 2),
            "pmh_item_5": round(pmh_items[4], 2),
            "reciprocation_rate_6s": round(float(np.clip(float(b["reciprocation_rate_6s"]), 0.0, 1.0)), 3),
            "reciprocation_comfort_6s": round(float(np.clip(float(b["reciprocation_comfort_6s"]), 1.0, 5.0)), 3),
            "touch_count": int(np.clip(round(float(b["touch_count"])), 0, 12)),
            "mean_turn_gap_ms": round(float(np.clip(float(b["mean_turn_gap_ms"]), 700.0, 5500.0)), 1),
            "notes": str(b.get("rationale", "")).replace("\n", " ").strip()[:240],
        }
        rows.append(row)
    return rows


# =============================================================================
# 4. EXTRA PSYCHOMETRIC & DIAGNOSTIC CHECKS (Cronbach's alpha, Order balance)
# =============================================================================
def cronbach_alpha(item_matrix: np.ndarray) -> float:
    """Compute Cronbach's alpha for (N_obs, K_items) matrix."""
    k = item_matrix.shape[1]
    item_vars = np.var(item_matrix, axis=0, ddof=1)
    total_var = float(np.var(np.sum(item_matrix, axis=1), ddof=1))
    if total_var <= 1e-12 or k < 2:
        return 0.0
    return float((k / (k - 1.0)) * (1.0 - float(np.sum(item_vars)) / total_var))


def check_latin_order_balance(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify no systematic order/sequence confounding across the 4 Williams sequences."""
    by_p: dict[str, list[dict[str, Any]]] = {}
    seq_of: dict[str, int] = {}
    for r in rows:
        by_p.setdefault(r["participant_id"], []).append(r)
        seq_of[r["participant_id"]] = int(r["latin_order"])

    out: dict[str, Any] = {}
    for metric in ["pmh_honesty_score", "godspeed_animacy", "nasa_tlx_raw_mean", "reciprocation_comfort_6s"]:
        groups = {s: [] for s in (1, 2, 3, 4)}
        for pid, prows in by_p.items():
            groups[seq_of[pid]].append(float(np.mean([r[metric] for r in prows])))
        f_stat, p_f = stats.f_oneway(groups[1], groups[2], groups[3], groups[4])
        kw_stat, p_kw = stats.kruskal(groups[1], groups[2], groups[3], groups[4])
        out[metric] = {
            "seq_means": {str(s): round(float(np.mean(groups[s])), 3) for s in (1, 2, 3, 4)},
            "oneway_F_3_32": round(float(f_stat), 3),
            "oneway_p": round(float(p_f), 4),
            "kruskal_H": round(float(kw_stat), 3),
            "kruskal_p": round(float(p_kw), 4),
        }
    return out


def compute_subgroup_heterogeneity(
    rows: list[dict[str, Any]],
    personas: list[dict[str, Any]],
) -> dict[str, Any]:
    """Summarize persona heterogeneity across privacy skepticism & motion sensitivity."""
    pmap = {p["id"]: p for p in personas}
    by_p: dict[str, dict[str, dict[str, Any]]] = {}
    for r in rows:
        by_p.setdefault(r["participant_id"], {})[r["condition_id"]] = r

    def mean_delta(pids: list[str], col: str, factor: str) -> dict[str, float]:
        diffs = []
        h33_on_vals = []
        for pid in pids:
            d = by_p[pid]
            h33_on_vals.append(d["H33_EXP_ON"][col])
            if factor == "morphology":
                a = 0.5 * (d["H33_EXP_ON"][col] + d["H33_EXP_OFF"][col])
                b = 0.5 * (d["OVER_EXP_ON"][col] + d["OVER_EXP_OFF"][col])
            else:
                a = 0.5 * (d["H33_EXP_ON"][col] + d["OVER_EXP_ON"][col])
                b = 0.5 * (d["H33_EXP_OFF"][col] + d["OVER_EXP_OFF"][col])
            diffs.append(a - b)
        return {
            "n": len(pids),
            "h33_exp_on_mean": round(float(np.mean(h33_on_vals)), 3),
            "mean_diff": round(float(np.mean(diffs)), 3),
            "sd_diff": round(float(np.std(diffs, ddof=1)), 3) if len(diffs) > 1 else 0.0,
        }

    out: dict[str, Any] = {"by_privacy_skepticism": {}, "by_motion_sensitivity": {}}
    for lvl in ["low", "medium", "high"]:
        pids_priv = [p["id"] for p in personas if p["privacy_skepticism"] == lvl]
        out["by_privacy_skepticism"][lvl] = {
            "pmh_honesty_gain": mean_delta(pids_priv, "pmh_honesty_score", "morphology"),
            "anthropomorphism_h33_vs_over": mean_delta(pids_priv, "godspeed_anthropomorphism", "morphology"),
            "likeability_honesty_gain": mean_delta(pids_priv, "godspeed_likeability", "morphology"),
        }
        pids_mot = [p["id"] for p in personas if p["motion_sensitivity"] == lvl]
        out["by_motion_sensitivity"][lvl] = {
            "animacy_exp_gain": mean_delta(pids_mot, "godspeed_animacy", "expectation"),
            "nasa_tlx_exp_reduction": mean_delta(pids_mot, "nasa_tlx_raw_mean", "expectation"),
            "safety_exp_gain": mean_delta(pids_mot, "godspeed_safety", "expectation"),
        }
    return out


# =============================================================================
# 5. MAIN EXECUTION PIPELINE WITH INCREMENTAL JSONL CACHE
# =============================================================================
def main() -> None:
    ap = argparse.ArgumentParser(description="Run N=36 Silicon-Persona HRI Evaluation via OpenAI gpt-6.3-astra.")
    ap.add_argument("--model", type=str, default="gpt-6.3-astra")
    ap.add_argument("--codex-bin", type=str, default=None)
    ap.add_argument("--batch-size", type=int, default=3, help="Personas per codex exec call (default 3 => 12 calls)")
    ap.add_argument("--workers", type=int, default=3, help="Concurrent codex calls")
    ap.add_argument("--cache-jsonl", type=Path, default=Path(tempfile.gettempdir()) / "mindchan_silicon_persona_n36_cache.jsonl")
    ap.add_argument("--reset-cache", action="store_true")
    args = ap.parse_args()

    codex_bin = resolve_codex_bin(args.codex_bin)
    cond_profiles = load_grounded_condition_profiles(STRESS_JSON)

    if args.reset_cache and args.cache_jsonl.exists():
        args.cache_jsonl.unlink()

    cached_by_pid: dict[str, list[dict[str, Any]]] = {}
    if args.cache_jsonl.exists():
        for line in args.cache_jsonl.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            cached_by_pid[rec["persona_id"]] = rec["rows"]
    print(f"[INFO] Loaded {len(cached_by_pid)}/36 cached personas from {args.cache_jsonl}", flush=True)

    missing_personas = [p for p in PERSONAS if p["id"] not in cached_by_pid]
    batches = [missing_personas[i:i + args.batch_size] for i in range(0, len(missing_personas), args.batch_size)]

    cache_lock = threading.Lock()
    t0 = time.time()

    def run_batch(b_idx: int, batch: list[dict[str, Any]]) -> None:
        pids = [p["id"] for p in batch]
        print(f"[BATCH {b_idx + 1}/{len(batches)}] Querying {args.model} for {pids}...", flush=True)
        prompt = build_batch_prompt(batch, cond_profiles)
        resp = call_codex_astra(prompt, codex_bin, REPO_ROOT, model=args.model)
        resp_map = {item["persona_id"]: item for item in resp.get("personas", [])}
        batch_records = []
        for p in batch:
            if p["id"] not in resp_map:
                raise RuntimeError(f"Model omitted persona {p['id']} in batch {pids}")
            p_rows = validate_and_flatten_persona(p, resp_map[p["id"]])
            batch_records.append((p["id"], p_rows))
        with cache_lock:
            args.cache_jsonl.parent.mkdir(parents=True, exist_ok=True)
            with args.cache_jsonl.open("a", encoding="utf-8") as fh:
                for pid, p_rows in batch_records:
                    fh.write(json.dumps({"persona_id": pid, "rows": p_rows}, ensure_ascii=False) + "\n")
                    cached_by_pid[pid] = p_rows
        print(f"[BATCH {b_idx + 1}/{len(batches)}] Completed {pids} ({len(cached_by_pid)}/36 done, {time.time() - t0:.1f}s)", flush=True)

    if batches:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(run_batch, idx, b) for idx, b in enumerate(batches)]
            for f in concurrent.futures.as_completed(futs):
                f.result()

    # Assemble all 144 rows in exact SP01..SP36, block 1..4 order
    all_rows: list[dict[str, Any]] = []
    for p in PERSONAS:
        all_rows.extend(cached_by_pid[p["id"]])
    assert len(all_rows) == 144, f"Expected 144 rows, got {len(all_rows)}"

    # Write CSV (preserving human_hri_kit/hri_study_template.csv untouched!)
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "participant_id", "latin_order", "block_idx", "condition_id", "morphology", "expectation",
        "godspeed_animacy", "godspeed_anthropomorphism", "godspeed_likeability", "godspeed_safety",
        "nasa_tlx_mental", "nasa_tlx_physical", "nasa_tlx_temporal", "nasa_tlx_performance",
        "nasa_tlx_effort", "nasa_tlx_frustration", "nasa_tlx_raw_mean",
        "pmh_honesty_score", "reciprocation_rate_6s", "touch_count", "mean_turn_gap_ms",
        "godspeed_perceived_intelligence", "reciprocation_comfort_6s",
        "pmh_item_1", "pmh_item_2", "pmh_item_3", "pmh_item_4", "pmh_item_5",
        "notes",
    ]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in all_rows:
            writer.writerow(r)
    print(f"[SAVED] 144 simulated-persona trial rows -> {OUT_CSV}", flush=True)

    # Pipe the exact 144-row CSV directly through human_hri_kit/analyze_hri_study.py
    loaded_rows = hri_stats.load_csv_rows(OUT_CSV)
    hri_report = hri_stats.analyze_rows(loaded_rows, is_smoke=False, study_mode=STUDY_MODE)

    # Also verify CLI execution of human_hri_kit/analyze_hri_study.py directly
    cli_check = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "human_hri_kit" / "analyze_hri_study.py"),
            "--input", str(OUT_CSV),
            "--study-mode", STUDY_MODE,
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert STUDY_MODE in cli_check.stdout

    # Compute PMH-5 Cronbach's alpha, Latin-order balance, and subgroup heterogeneity
    pmh_mat = np.array(
        [[r[f"pmh_item_{k}"] for k in range(1, 6)] for r in all_rows],
        dtype=np.float64,
    )
    pmh_alpha = round(cronbach_alpha(pmh_mat), 4)
    order_check = check_latin_order_balance(all_rows)
    subgroups = compute_subgroup_heterogeneity(all_rows, PERSONAS)

    ages = [p["age"] for p in PERSONAS]
    demographics = {
        "n_personas": len(PERSONAS),
        "age_min": min(ages),
        "age_max": max(ages),
        "age_mean": round(float(np.mean(ages)), 2),
        "age_sd": round(float(np.std(ages, ddof=1)), 2),
        "gender_counts": dict(Counter(p["gender"] for p in PERSONAS)),
        "tech_familiarity_counts": dict(Counter(p["tech_familiarity"] for p in PERSONAS)),
        "privacy_skepticism_counts": dict(Counter(p["privacy_skepticism"] for p in PERSONAS)),
        "motion_sensitivity_counts": dict(Counter(p["motion_sensitivity"] for p in PERSONAS)),
        "attachment_orientation_counts": dict(Counter(p["attachment_orientation"] for p in PERSONAS)),
    }

    verified = {
        "meta": {
            "script": "experiments/run_silicon_persona_n36_hri.py",
            "analysis_pipe": "human_hri_kit/analyze_hri_study.py",
            "study_mode": STUDY_MODE,
            "study_label": STUDY_LABEL,
            "evidence_boundary": (
                "STRICTLY NON-BIOLOGICAL IN-SILICO HRI PRE-VALIDATION using OpenAI gpt-6.3-astra "
                "(N=36 heterogeneous companion-user personas x 4 blinded Williams Latin-Square conditions = 144 sessions). "
                "Explicitly distinct from Phase-2 physical-robot biological human lab trials; "
                "human_hri_kit/hri_study_template.csv remains completely blank."
            ),
            "is_biological_human_lab_data": False,
            "model": args.model,
            "grounding_source": "results/mindchan_dual_frontier_stress_test.json",
            "trials_csv": "results/silicon_persona_n36_hri_trials.csv",
            "n_personas": 36,
            "conditions_per_persona": 4,
            "total_sessions": 144,
            "williams_latin_counts": hri_report["meta"]["williams_latin_counts"],
            "range_warnings": hri_report["meta"]["range_warnings"],
            "pmh5_cronbach_alpha": pmh_alpha,
            "correction": hri_report["meta"]["correction"],
            "extended_correction": hri_report["meta"].get("extended_correction", ""),
        },
        "persona_demographics": demographics,
        "latin_order_balance_check": order_check,
        "cell_means": hri_report["cell_means"],
        "effects": hri_report["effects"],
        "extended_cell_means": hri_report.get("extended_cell_means", {}),
        "extended_effects": hri_report.get("extended_effects", {}),
        "subgroup_heterogeneity": subgroups,
        "personas": PERSONAS,
        "sample_qualitative_rationales": {
            cid: [
                {
                    "persona_id": r["participant_id"],
                    "occupation": next(p["occupation"] for p in PERSONAS if p["id"] == r["participant_id"]),
                    "rationale": r["notes"],
                }
                for r in all_rows
                if r["condition_id"] == cid and r["participant_id"] in ("SP01", "SP02", "SP05", "SP19", "SP22", "SP27")
            ]
            for cid in ("H33_EXP_ON", "H33_EXP_OFF", "OVER_EXP_ON", "OVER_EXP_OFF")
        },
    }

    OUT_JSON.write_text(json.dumps(verified, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SAVED] Verified statistical JSON -> {OUT_JSON}", flush=True)
    print("\n" + cli_check.stdout, flush=True)


if __name__ == "__main__":
    main()
