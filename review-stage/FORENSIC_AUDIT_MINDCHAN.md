# Zero-Trust Forensic Re-Audit Report — `MindChan` (+ Read-Only `mindchan-core`)

- **Audit Date:** 2026-12-13
- **Workspace / Branch:** `/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/MindChan` on branch `polish/202612-top-venue` (no `main` changes, no `git push`)
- **Companion Source Verified (Read-Only):** `/Users/sxhfut/Documents/MAC-Lab-Research-Hub/papers/mindchan-core/`
- **Reproducible CPU Audit Script:** `experiments/run_mindchan_forensic_audit.py`
- **Verified Machine-Readable Artifact:** `results/mindchan_forensic_verified.json`

---

## 1. Seven Zero-Trust Forensic Discrepancies Caught & Fixed

By auditing firmware headers (`atlas_gen.h`, `emo_rules.h`, `mindchan.ino`, `vocal.h`, `ear.h`, `audio_duplex.h`) and live host bridge code (`bridge/mindos.py`, `bridge/body.py`, `bridge/facs.py`, `bridge/cmdmap.py`, `bridge/vendor/mindos/embodied/nonverbal_expression.py`) directly rather than trusting prior manuscript drafts or code comments, we uncovered and fixed **seven concrete quantitative discrepancies**:

| # | Audited Claim | Prior Draft / Comment Error | Ground-Truth Forensic Finding (`mindchan-core`) | Fix Applied |
|---|---|---|---|---|
| 1 | **Dominance $d \equiv 0$ unreachability** | Claimed **4** affect categories unreachable (`fear`, `anger`, `disgust`, `contempt`) | `nonverbal_expression.py:95-124` proves **5 of 11** classes require $d \neq 0$: **`anxiety` ($d < 0$)** was missed! Under $d \equiv 0$, 20,000-state Monte Carlo yields only **6/11** reachable classes and collapses **41.19%** of states to `neutral`. Reconstructing $d = 0.45\,\mathrm{bond} - 0.55\,\mathrm{lon} + 0.25\,\mathrm{apr} - 0.18\,\mathrm{av}$ ($d \in [-0.73, +0.70]$) restores **11/11 (100%)** reachability and reduces `neutral` to **16.68%**. | Fixed in both manuscripts, `jour_fig2(a)`, and `Table III` (`tab:nem11`). |
| 2 | **Straight-mouth asymmetry (`masym > 0, mcurve == 0`)** | Claimed **6** of 14 presets (copied outdated comment in `mindchan.ino:2925`) | Programmatic parsing of `atlas_gen.h` proves **7** of 14 presets have `masym > 0` and `mcurve == 0`: `contemptuous`, `disgusted`, `bewildered`, `skeptical`, `awkward`, **`sarcastic`** (`masym=0.70`), `in_pain`. Curvature discounting drops straight-mouth slant from **$6.52^\circ\text{--}9.35^\circ$ (mean $7.96^\circ$)** to **$0.00^\circ$**, while preserving mean **$3.22^\circ$** curved smirks. | Fixed in both manuscripts and quantified in `jour_fig2(c)`. |
| 3 | **Mutually-exclusive 71-target taxonomy split** | Claimed `32` lens-only + `22` lens+physio in prose and old `fig2` legend | Exact mutually-exclusive parse of `atlas_gen.h` yields **35 lens-only, 19 lens+physio, 11 smile arcs, 3 droop arcs, 3 glyphs** ($35+19+11+3+3=71$; 5 arcs and 2 glyphs also carry physiological fields). | Fixed in both manuscripts and `jour_fig2(b)`. |
| 4 | **RGB565 blush radial distance definition** | Wrote $f(d) = (1-d)^{1.8}$ without specifying squared radius | `mindchan.ino:3018-3019` computes squared normalized elliptical radius $d = (\Delta x/r_x)^2 + (\Delta y/r_y)^2$ ($r_x=46, r_y=30$) over 9 distinct RGB565 red levels. Proportional $4\times4$ Bayer dithering lowers 4$\times$4 spatial RMSE ($0.729 \to 0.678$) and cuts outer-margin speckle pixels 22.1% ($145 \to 113$). | Fixed equation definition and quantified in `jour_fig3(c)`. |
| 5 | **Memory bar-chart binary KiB vs. decimal kB mixing** | Old `fig3(b)` mixed decimal `153.6` kB full screen with binary `31.125`/`198.65` KiB bars labeled `31.9`/`203.4` KB | Exact binary KiB accounting: full screen `153,600 B = 150.00 KiB`; 3 static SRAM bands `70,816 B = 69.16 KiB` (`31.125 + 31.125 + 6.906 KiB`, `35,408 px`, `46.10%` area, `-53.90%` px); boot free heap `203,416 B = 198.65 KiB`; boot free PSRAM `8,381,300 B = 7.99 MiB`. | Standardized to exact KiB (+ byte trace) across `jour_fig3(b)` and all tables. |
| 6 | **Simulation `attended` window for touch** | Old `fig4(b)` used `< 8.0 s` for touch attendance | `mindchan.ino:1519-1521` uses **`15.0 s`** for `lastHumanMs` (touch/face) and **`8.0 s`** for `lastAttendMs` (host speech). Also reproduced the attended-silence hold-backlog bug (`100.0%` instant wipe `0.16 → 0.00` vs. fixed `0.16 → 0.1435` at `+0.2 s`) and 3-min alone-pacing ablation (`18 → 6` seeks/sighs, `3.0×` reduction). | Fixed simulation in `run_mindchan_forensic_audit.py` and `jour_fig4`. |
| 7 | **Dual-track cloned figures & overstuffed abstracts** | Shared all 4 figures (`shared_fig_stems: 4`); abstracts 304w/30 nums (Journal) and 279w/22 nums (Conf) | Replaced with 8 completely distinct venue-tailored vector PDFs (`jour_fig1..4` vs. `conf_fig1..4`, `shared_fig_stems == []`), independently authored prose (`conf_containment_in_journal_pct = 1.33%`), and top-venue exemplar abstracts (187w/4 nums Journal; 156w/2 nums Conf). | Enforced across both manuscripts and verified via `audit_manuscript.py` + `check_dual_track_overlap.py`. |

---

## 2. Core Verified Telemetry & Ablation Ledger (`results/mindchan_forensic_verified.json`)

- **Expression Engine & Geometry:** `71` targets (`kAtlasN=71`), `20` active continuous fields (`2` unused: `grille`, `mshift`), `24` priority families (`4` hard somatic, `20` soft; `80` intensity slots), `10` L2 semantic intent acts (`kActMotion`), squared collapse $(1-\mathrm{arc})^2$ cuts mid-transition overlap **53.74%** (`0.3230 → 0.1495`), 3-tier easing $t_{90} = \{0.299, 0.437, 1.957\}\,\text{s}$ (`6.54×` physio lag), phase-integrated breathing eliminates **$6,597.34\,\text{rad}$** phase jump at 50 min uptime (bounded to `0.0207 rad` per 6 ms tick).
- **Hardware Throughput & Memory:** PSRAM sprites `24.7 ms` (`dms 11.3 + bms 13.4`, `~20 fps`) vs. static internal-SRAM dirty bands `10.7 ms` core bench (`dms 1.7 + bms 9.0`, `6.6×` draw speedup, `54.3 fps` un-gated) and `16–18 ms` full-dynamic frames behind `26 ms` render gate (`~38 fps`); `69.16 KiB` (`70,816 B`) static SRAM bands leaving `198.65 KiB` free heap and `7.99 MiB` PSRAM.
- **Morphological Honesty & Command Integrity:** `33/33` MindOS body actions accounted (`15` direct `45.5%`, `6` degraded `18.2%`, `7` facial-AU `21.2%`, `5` explicitly refused `15.2%`, **`0` silently dropped**); `17/17` FACS AUs mapped (`9` direct, `7` anatomically degraded, `1` firmware-delegated `AU45`; `0` FW clamp violations under `LIMIT ∩ FW` vs. `4` without intersection); `61` UDP command stems stratified (`36 run`, `8 inject`, `17 probe`, `verify_cmdmap.py` `28/28` PASS).
- **Audio, Vision & Host Latencies:** Full-duplex 24 kHz I2S reduced silent-room RMS `9,500–10,292 → 50–80` (`~130×`); 1024-pt sine LUT sped `SIGH` synthesis `695 ms → 42 ms` (`16.5×`); BE RGB565 + 4-BFS vision rejected `49/49` warm-desk false faces (`fill 0.18 → 0.524`, ceiling false skin `17.5% → 6.2%`); local 4B host dialogue `200–300 ms/turn`, semantic appraisal `501 ms` med / `820 ms` P90 (cold `1.19–1.50 s`).

---

## 3. Strict Evidence Boundary (Zero Fabricated Human Data)

- **Verified:** All hardware, firmware, memory, acoustic, vision, protocol, and offline deterministic dynamical ablation numbers above.
- **Unverified / Not Yet Executed:** Zero human-subject studies have been conducted. Perceptual distinguishability on the 2-inch physical screen (`0/57` human pairwise checks vs. `57/57` hardware readback), Godspeed/RoSAS/Warmth-Competence ratings, touch-weight calibration, and 4-week desk deployment are strictly scoped into the ready-to-run **Phase-2 IRB Human-Subject Evaluation Protocol** ($N=36$, G*Power 3 $1-\beta=0.90$, $4\times4$ Williams Latin square).
