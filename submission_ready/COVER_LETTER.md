# Cover Letters — `MindChan` Top-Venue Submissions

> Choose **one** active submission track at a time (or follow the Sequenced Conference $\to$ IEEE Journal Extension workflow detailed in `SUBMISSION_CHECKLIST.md`). Never submit both tracks concurrently.

---

## Track A: IEEE Transactions on Human-Machine Systems (THMS) / IEEE TAFFC

Dear Editor-in-Chief and Associate Editors,

We are pleased to submit our manuscript, **"MindChan: Continuous Micro-Expression Kinematics and Expectation-Driven Control on Resource-Constrained Edge Hardware,"** for consideration as a Regular Paper in *IEEE Transactions on Human-Machine Systems* (or *IEEE Transactions on Affective Computing*).

Desktop social robots sit within close human proximity for hours each day yet remain restricted to low-power microcontrollers, small displays, and two-degree-of-freedom actuators. Prevailing consumer platforms rely on discrete sprite-sheet atlases and reactive dialogue resets, resulting in visible transition artifacts and emotionally inert silences. In this paper, we formalize and experimentally verify **MindChan**, an open edge--host affective control architecture running on a commodity dual-core ESP32-S3 platform (M5Stack StackChan CoreS3) with zero spritesheets and a restrained three-colour display palette.

Our archival contributions include:
1. A complete multi-timescale dynamical formulation linking continuous PAD relaxation, auditable dominance reconstruction ($d = 0.45\,\mathrm{bond} - 0.55\,\mathrm{lon} + 0.25\,\mathrm{apr} - 0.18\,\mathrm{av}$), 24-scalar single-exit five-level arbitration across 71 targets, analytic stadium-lens and quadratic-B\'ezier rasterization with squared geometric collapse $(1-\mathrm{arc})^2$, curvature-discounted mouth asymmetry, proportional $4\times4$ Bayer RGB565 halftoning, and phase-integrated utterance body envelopes under hard servo safety bounds ($\mathrm{pitch}\in[50,850]$).
2. Verified physical-hardware telemetry and reproducible deterministic CPU ablations (`results/mindchan_forensic_verified.json`) demonstrating 16--18\,ms full-dynamic frames in 69.16\,KiB of static internal SRAM (54.3\,fps un-gated, 6.6$\times$ draw speedup over PSRAM), restoration of 11/11 upstream affect classes from 6/11 under $d \equiv 0$, elimination of straight-mouth tilt on 7/14 asymmetric presets, 53.7\% mid-transition overlap reduction, and 3.0$\times$ fewer repetitive alone attention polls.
3. A protocol-level comparison of our asymmetric plain-text UDP transport against a companion persistent ESP-IDF WebSocket/MCP control stack, an eleven-bug cross-subsystem failure-mode catalogue, and a transparent four-rule embodied verification discipline.

**Strict Evidence Boundary Disclosure:** Every numerical metric reported in this manuscript derives from physical StackChan CoreS3 hardware telemetry, live host-bridge integration logs, or reproducible deterministic ablations. No human-subject evaluation has been executed yet; we explicitly separate verified engineering results from a preregistered Phase-2 IRB human-subject evaluation protocol ($N=36$, G*Power 3, Godspeed/RoSAS/Warmth--Competence) provided in the Appendix.

This manuscript is original, has not been published previously, and is not under simultaneous review elsewhere. All 40 bibliographic references have been verified against CrossRef DOIs.

Sincerely,  
**Xiao Sun**, Member, IEEE  
MAC-Lab, School of Computer Science and Information Engineering  
Hefei University of Technology, Hefei 230601, China  
Email: `sxhfut@hfut.edu.cn`

---

## Track B: ACM CHI / UIST / HRI (Systems & Embodied Interaction Design Track)

Dear Program Chairs and Reviewers,

We submit **"Designing Honest, Continuous Micro-Interactions on Minimal Desktop Companion Robots"** for consideration in the Systems and Embodied Interaction Design track.

Rather than relying on static bitmap sprite decks or letting fluent language models mask absent physical limbs, **MindChan** introduces three concrete interactive systems contributions on a commodity ESP32-S3 desktop robot: (1) a zero-spritesheet, three-colour analytic face grammar sustaining 16--18\,ms continuous transitions with squared geometric collapse and ring-free Bayer-dithered event blush; (2) **morphological honesty** enforced as an audited runtime contract across 33/33 upstream humanoid body actions and 17/17 FACS Action Units—explicitly documenting anatomical substitutions and openly logging 5 impossible hand/chin gestures as refused with zero silent drops; and (3) a prospective six-second conversational anticipation window paired with biological multi-timescale easing ($\tau_F < \tau_M \ll \tau_S$) and sub-100\,ms non-verbal vocal/hearing reflexes cleanly decoupled from 200--820\,ms local 4B LLM latency.

We additionally contribute an eleven-bug field catalogue illustrating how low-level hardware, wireless, acoustic, and vision faults disguised themselves as high-level robot "personality" quirks during physical bring-up. In strict keeping with transparent scholarship, zero human-subject scores are claimed; all subjective animacy, warmth, and longitudinal desk evaluations are staged in a ready-to-run Phase-2 IRB study protocol ($N=36$) strictly separated from our verified hardware and deterministic ablation evidence.

Sincerely,  
**Xiao Sun**  
MAC-Lab, Hefei University of Technology  
Email: `sxhfut@hfut.edu.cn`
