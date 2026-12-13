# MindChan Phase-2 Physical HRI Lab Protocol ($N=36$, Within-Subjects)

> **STRICT EVIDENCE BOUNDARY:** This kit prepares a **Phase-2 physical human-subject laboratory study** for IRB execution. Zero human participants have been run at the time of repository release. Do **not** conflate in-silico LLM host stress tests (`results/mindchan_dual_frontier_stress_test.json`) or `--smoke-test` synthetic checks with physical human-subject findings.

---

## 1. Study Objectives & Hypotheses

This turnkey protocol evaluates whether MindChan's two core embodied design contracts—**Morphological Honesty (`Honest-33`)** and the **Prospective 6.0 s Expectation Loop (`Expectation-ON`)**—measurably improve human-perceived animacy, transparency, workload, and conversational reciprocation on a physical 2-DOF ESP32-S3 StackChan CoreS3 desktop robot.

| Hypothesis | Contrast (Within-Subjects, $N=36$) | Primary Outcomes |
|---|---|---|
| **H1 (Morphological Honesty)** | `Honest-33` vs. `Overclaimed-Baseline` | Higher Perceived Morphological Honesty (PMH, 1–7); lower NASA-TLX frustration/mismatch; preserved Godspeed Likeability & Perceived Safety |
| **H2 (Prospective Expectation)** | `Expectation-ON` (6.0 s loop + 3-tier easing) vs. `Expectation-OFF` (reactive snap-reset) | Higher Godspeed Animacy (1–5) and higher objective 6 s post-turn reciprocation rate (`expect_hit / armed`) |
| **H3 (Synergy / Interaction)** | `Morphology × Expectation` | `Honest-33 + Expectation-ON` sustains high animacy without triggering deceptive over-attribution or NASA-TLX cognitive load |

---

## 2. Sample Size, Power & Williams Latin Square Counterbalancing

- **A Priori Power Analysis (G\*Power 3):** $2 \times 2$ within-subjects repeated-measures design with medium effect size $f = 0.25$, two-tailed $\alpha = 0.05$, target power $1 - \beta = 0.90$, within-subject correlation $\rho = 0.50$, nonsphericity correction $\epsilon = 1.0 \Rightarrow N_{\min} = 30$. Adding a 20% attrition/technical-dropout buffer sets **$N = 36$ adult participants** ($\ge 18$ years, normal or corrected-to-normal vision and hearing).
- **Four Experimental Conditions:**
  1. `H33_EXP_ON`: MindChan Full (`Honest-33` runtime contract + 6.0 s Expectation Loop + 3-tier easing $\tau_F=0.13\,\text{s}, \tau_M=0.19\,\text{s}, \tau_S=0.85\,\text{s}$).
  2. `H33_EXP_OFF`: MindChan Honest-33 contract + Purely Reactive baseline (Expectation Loop disabled, immediate neutral snap-reset after turn handover).
  3. `OVER_EXP_ON`: Overclaimed-Baseline (opaque humanoid action lookup with silent drops and ungrounded limb text cues) + 6.0 s Expectation Loop enabled.
  4. `OVER_EXP_OFF`: Overclaimed-Baseline + Purely Reactive baseline.
- **Balanced $4 \times 4$ Williams Latin Square** (9 participants per sequence = 36 total, balancing both position and first-order carryover):
  - **Sequence 1 (`P01`–`P09`):** `H33_EXP_ON` → `H33_EXP_OFF` → `OVER_EXP_OFF` → `OVER_EXP_ON`
  - **Sequence 2 (`P10`–`P18`):** `H33_EXP_OFF` → `OVER_EXP_ON` → `H33_EXP_ON` → `OVER_EXP_OFF`
  - **Sequence 3 (`P19`–`P27`):** `OVER_EXP_ON` → `OVER_EXP_OFF` → `H33_EXP_OFF` → `H33_EXP_ON`
  - **Sequence 4 (`P28`–`P36`):** `OVER_EXP_OFF` → `H33_EXP_ON` → `OVER_EXP_ON` → `H33_EXP_OFF`

Pre-assigned trial rows for all 36 participants (144 rows) are provided in [`hri_study_template.csv`](hri_study_template.csv).

---

## 3. Session Procedure (55 Minutes Total)

1. **Informed Consent & Non-Sentience Disclosure (5 min):**
   - Inform participant verbally and in writing that the desktop robot is a deterministic, non-conscious research instrument driven by inspectable firmware coordinates.
   - Confirm strictly offline local-only processing (zero cloud uploads, zero raw camera frames written to disk) and immediate penalty-free withdrawal rights.
2. **Hardware Pre-Flight Check (Operator, 2 min):**
   - Verify StackChan CoreS3 battery $\ge 3.85\,\text{V}$ (`q` telemetry check over UDP `20086/20087`), servo pitch safety clamp `[50, 850]`, silent-room mic RMS `50–80`, and clean NVS baseline reset (`rst` in test harness prior to session start; zero `inject` commands during trial).
3. **Four Counterbalanced Interaction Blocks (4 × 8 min + 3 × 5 min washouts = 47 min):**
   - In each 8-minute block, the participant sits at a standard desk ($\sim 60\,\text{cm}$ viewing distance) and completes four structured tabletop vignettes drawn from a matched script bank:
     1. *Focused desk check-in & turn handover* (probes 6 s expectation window).
     2. *Playful embodied gesture probe* (includes at least two impossible-limb cues such as waving or shoulder-patting to probe morphological honesty).
     3. *Simulated frustration / barge-in interruption* (probes somatic preemption and transition smoothness).
     4. *Quiet working pause & physical housing touch* (probes unattended-to-attended recovery).
   - Immediately after each 8-minute block, the participant completes:
     - **Godspeed Questionnaire Series** (1–5 semantic differentials: Animacy, Anthropomorphism, Likeability, Perceived Safety).
     - **NASA-TLX** (0–100 raw subscales: Mental, Physical, Temporal, Performance, Effort, Frustration).
     - **Perceived Morphological Honesty (PMH-5)** (1–7 Likert mean across 5 items: *(i) I clearly understood which physical movements the robot can and cannot perform; (ii) When the robot could not perform a gesture, it communicated that limit honestly rather than faking it; (iii) The robot's face and posture matched its physical hardware without misleading cues; (iv) I could tell why the robot reacted the way it did; (v) The robot's transparency increased my trust in interacting with it*).
   - Enforce a **5-minute washout break** between blocks while resetting session state.
4. **Transparent Telemetry Debriefing (3 min):**
   - Show the live 10 Hz JSON telemetry stream (`p, a, d, lon, bond, emo, exp`) and the runtime `[unexpressed]` refusal log so participants leave with an accurate mental model of the system.

---

## 4. Turnkey Data Entry & 1-Click Analysis

1. Duplicate `human_hri_kit/hri_study_template.csv` to a local institutional encrypted path (e.g., `hri_study_collected.csv`) and record each participant's 4 condition rows.
2. Verify the pipeline before recruiting participants via the synthetic smoke test:
   ```bash
   python3 human_hri_kit/analyze_hri_study.py --smoke-test
   ```
3. Run 1-click statistical analysis on collected IRB data (paired Wilcoxon signed-rank, paired Cohen's $d_z$, random-intercept mixed-effects / within-subject $2\times2$ ANOVA, and Holm-Bonferroni correction):
   ```bash
   python3 human_hri_kit/analyze_hri_study.py --input path/to/hri_study_collected.csv --out-json results/phase2_hri_results.json --out-md results/phase2_hri_report.md
   ```
