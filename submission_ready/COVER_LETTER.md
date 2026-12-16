# Cover Letter — IEEE Transactions on Human-Machine Systems (THMS)

**Date:** December 16, 2026  
**To:** Editor-in-Chief and Associate Editors, *IEEE Transactions on Human-Machine Systems*  
**Manuscript Title:** *Continuous Micro-Expression Kinematics, Deterministic Morphological Contracts, and Expectation-Coupled Control on Resource-Constrained Edge Robots*  
**Submission Type:** Regular Paper (`10` pages, IEEEtran two-column, within the 10-page THMS regular-paper limit)  
**Corresponding Author:** Xiao Sun, Member, IEEE (MAC-Lab, School of Computer Science and Information Engineering, Hefei University of Technology, Hefei 230601, China; sxhfut@hfut.edu.cn)

---

Dear Editor-in-Chief and Associate Editors,

We submit our regular paper, *"Continuous Micro-Expression Kinematics, Deterministic Morphological Contracts, and Expectation-Coupled Control on Resource-Constrained Edge Robots,"* for consideration in *IEEE Transactions on Human-Machine Systems*.

### Scope and Core Systems Contribution
Microcontroller-class desktop companion robots (512 KB internal SRAM, 320×240 RGB565 SPI display, 2-DOF pan/tilt head) present a tightly coupled human-machine systems engineering problem spanning real-time embedded rendering, continuous affective state dynamics, wire-level protocol safety, and language-model grounding. Our manuscript contributes:
1. A static internal-SRAM dirty-band parametric renderer (69.16 KiB, 53.90% display pixel traffic cut) benchmarked across all 14 atlas arc transitions quantized to RGB565 (769.7× storage reduction vs. dirty-band bitmaps, 52.27% continuous dual-silhouette ghosting energy reduction, and 12.3% → 88.0% high-luminance [>=0.85] contrast preservation; literal full white 11.3% → 85.9%), alongside a four-method RGB565 blush dithering trade-off analysis.
2. A five-seed dominance-axis audit plus a three-way comparison ($d\equiv 0$, simulated relational $d_{\mathrm{tel}}$, and host-supplied $d_{\mathrm{LLM}}$) over 240 archived turns (with initial-loneliness sensitivity), alongside matched-pipeline firmware clamp verification (`LIMIT ∩ FW`).
3. A five-condition isolated controller ablation (`C0` Snap → `C1` Easing → `C2` +PAD Inertia → `C2b` Waiting-Pose Counterfactual → `C3` +6.0 s Expectation ODE) with scenario-clustered ($N=30$) uncertainty bounds separating 2nd-derivative parameter acceleration and true 3rd-derivative jerk (`C1`), valence smoothness (`C2`), speech-end vs. release snap deferral over 720 boundaries (`C2b`), and contingent hit-vs.-miss loneliness coupling (`C3`).
4. A 630-run, five-seed $2\times 2$ Prompt×Enforcer local-LLM host and safeguard study (`Qwen2.5-3B-Q4KM` and `Qwen3-30B-A3B-Q4KM`) with 44/44 classifier mutation tests, 96-turn automated cross-model blinded adjudication (all 13 disagreements archived), and immutable raw logs, separating pure wire syntax (`A0 → B0`: 37.5% → 87.5% at 3B; 45.0% → 84.2% at 30B) and composite contract gains (`A0 → B0 → B1`: 31.7% → 65.8% → 93.3% at 3B; 42.5% → 80.0% → 100.0% at 30B) while exposing persistent privacy-truthfulness failures (46.7% at 30B; 100.0% at 3B).

### Explicit Four-Tier Evidence & AI-Assistance Disclosure
In alignment with IEEE transparency guidelines, our manuscript separates four evidence tiers (Table I): (T1) deterministic offline source parsing (12 snapshot files), 14-pair RGB565 baseline, and ODE replays; (T2) five-condition offline controller ablation and 3-way dominance audit; (T3) 630-run $2\times 2$ local-LLM host and safeguard evaluations with full raw logs; and (T4) a documented single-unit ESP32-S3 hardware bring-up case study. **Zero biological human-subject studies have been executed**, synthetic persona ratings are excluded from headline claims, and the `initiative_muted` gate is disclosed strictly as an offline controller-model specification awaiting firmware/HIL testing. Automated LLM tools were used strictly for benchmark evaluation (local Ollama models under test) and code/editorial auditing; all experimental scripts, data, claims, and final manuscript text were verified and approved by the human author.

### Standalone Offline Reproducibility & Single-Venue Commitment
An anonymized, self-contained reproducibility archive (`THMS_ANONYMIZED_REPRO_PACKAGE.zip`, `50` files, `679,669` bytes) and standalone Supplemental Material (`Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf`, `3` pages, Tables S1--S4) are supplied alongside the `10`-page main manuscript. Reviewers can verify all SHA-256 checksums, re-run all T1–T3 analyses and 44/44 mutation tests, verify all 228 auto-generated LaTeX macros and 43 OpenAlex-checked references, regenerate all 5 journal figures, and recompile both the blind main PDF and standalone Supplemental Material offline in a clean directory via `python3 verify_artifacts.py --offline --strict --compile-tex`.

This manuscript is original, has not been published previously, and is **not** under consideration at any other journal or conference.

Sincerely,  
**Xiao Sun**, Member, IEEE  
Hefei University of Technology, Hefei, China  
sxhfut@hfut.edu.cn
