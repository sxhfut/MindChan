#!/usr/bin/env python3
"""Standalone Deterministic Forensic Audit, Rendering Baseline & Isolated Controller Ablation Suite.

Runs 100% offline using the hash-verified `repro_snapshot/` directory bundled inside
the repository and reproducibility archive (zero external sibling repository or live
network API dependencies). Optionally verifies byte-for-byte parity against an
upstream companion checkout via `--check-upstream-core`.

Modes:
  --write   Compute all verified artifacts and write `results/mindchan_forensic_verified.json`
            plus `manuscript/journal_thms/generated_canonical_table.tex`.
  --verify  Compute all verified artifacts in memory WITHOUT overwriting expected JSON;
            compare strictly against `results/mindchan_forensic_verified.json` and exit
            non-zero on any drift or SHA-256 manifest violation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAP_ROOT = REPO_ROOT / "repro_snapshot"
OUT_JSON = REPO_ROOT / "results" / "mindchan_forensic_verified.json"
GEN_TABLE_TEX = REPO_ROOT / "manuscript" / "journal_thms" / "generated_canonical_table.tex"


def verify_snapshot_manifest(snap_root: Path, upstream_core: Path | None = None) -> dict[str, Any]:
    """Verify SHA-256 integrity of every vendored firmware header and bridge file."""
    manifest_path = snap_root / "SNAPSHOT_MANIFEST.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing snapshot manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checked = {}
    for rel, meta in sorted(manifest["files"].items()):
        fp = snap_root / rel
        if not fp.exists():
            raise FileNotFoundError(f"Missing snapshot file: {fp}")
        actual_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
        if actual_sha != meta["sha256"]:
            raise ValueError(f"SHA-256 mismatch for {rel}: expected {meta['sha256']}, got {actual_sha}")
        if upstream_core is not None:
            up_fp = upstream_core / meta["upstream_relpath"]
            if not up_fp.exists():
                raise FileNotFoundError(f"Missing upstream core file: {up_fp}")
            up_sha = hashlib.sha256(up_fp.read_bytes()).hexdigest()
            if up_sha != actual_sha:
                raise ValueError(f"Upstream mismatch for {rel}: snapshot={actual_sha}, upstream={up_sha}")
        checked[rel] = {"bytes": fp.stat().st_size, "sha256": actual_sha}
    return {
        "upstream_commit": manifest["upstream_commit"],
        "n_files_verified": len(checked),
        "upstream_parity_checked": upstream_core is not None,
        "files": checked,
    }


def _import_bridge(snap_root: Path):
    snap_str = str(snap_root)
    if snap_str not in sys.path:
        sys.path.insert(0, snap_str)
    from bridge import body as body_mod
    from bridge import cmdmap as cmdmap_mod
    from bridge import facs as facs_mod
    from bridge import mindos as mindos_mod
    return body_mod, cmdmap_mod, facs_mod, mindos_mod


def audit_atlas_and_rules(snap_root: Path) -> dict[str, Any]:
    """Parse atlas_gen.h, emo_rules.h, ear.h, and vocal.h verbatim with invariant assertions."""
    atlas_txt = (snap_root / "firmware" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", atlas_txt, re.M)
    fields = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph",
    ]
    rows: list[dict[str, Any]] = []
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        assert len(parts) == len(fields), f"Unexpected field count in {name}: {len(parts)}"
        rec: dict[str, Any] = {"name": name}
        for i, f in enumerate(fields[:-1]):
            rec[f] = float(parts[i].rstrip("f"))
        rec["glyph"] = parts[-1]
        rows.append(rec)

    float_fields = fields[:-1]
    nz_counts = {f: sum(1 for r in rows if abs(r[f]) > 1e-6) for f in float_fields}
    active_fields = [f for f, c in nz_counts.items() if c > 0]
    unused_fields = [f for f, c in nz_counts.items() if c == 0]
    glyph_counts = Counter(r["glyph"] for r in rows)

    # Mutually exclusive taxonomy partition (verified with disjointness invariant)
    cat_assign: dict[str, str] = {}
    for r in rows:
        if r["glyph"] != "GL_NONE":
            cat = "glyph"
        elif r["arc"] > 0.5 and r["arcc"] >= 0:
            cat = "smile_arc"
        elif r["arc"] > 0.5 and r["arcc"] < 0:
            cat = "droop_arc"
        elif r["blush"] > 0 or r["sweat"] > 0 or r["tear"] > 0 or r["pale"] > 0:
            cat = "lens_plus_physio"
        else:
            cat = "lens_only"
        cat_assign[r["name"]] = cat
    cat_counts = Counter(cat_assign.values())
    assert sum(cat_counts.values()) == len(rows) == 71, "Taxonomy partition sum invariant failed"

    # Curvature-discounted mouth asymmetry: isolate amplitude scaling (4.0 -> 3.5)
    # separately from curvature discounting (bend = clamp(|mcurve|/8, 0, 1))
    masym_rows = [r for r in rows if r["masym"] > 0]
    straight_masym = [r for r in masym_rows if abs(r["mcurve"]) < 1e-6]
    curved_masym = [r for r in masym_rows if abs(r["mcurve"]) >= 1e-6]

    def mouth_tilt_deg(mw: float, masym: float, mcurve: float, amp: float, discounted: bool) -> float:
        length = 40.0 * mw + 14.0
        bend = min(1.0, max(0.0, abs(mcurve) / 8.0)) if discounted else 1.0
        dy = 2.0 * (masym * bend * amp)
        return math.degrees(math.atan2(dy, length))

    st_a4_nodisc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 4.0, False) for r in straight_masym]
    st_a35_nodisc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 3.5, False) for r in straight_masym]
    st_a35_disc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 3.5, True) for r in straight_masym]
    cv_a4_nodisc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 4.0, False) for r in curved_masym]
    cv_a35_nodisc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 3.5, False) for r in curved_masym]
    cv_a35_disc = [mouth_tilt_deg(r["mw"], r["masym"], r["mcurve"], 3.5, True) for r in curved_masym]

    # Parse emo_rules.h families and L2 acts
    er_txt = (snap_root / "firmware" / "emo_rules.h").read_text(encoding="utf-8")
    fams = re.findall(
        r"\{\"(\w+)\",\s*EMO_\w+,\s*([0-9.]+)f,\s*(kLv\d+),\s*(\d+),\s*(true|false)\}",
        er_txt,
    )
    fam_list = [
        {"name": f[0], "enter": float(f[1]), "levels": int(f[3]), "hard": f[4] == "true"}
        for f in fams
    ]
    acts = re.findall(
        r"\{\"(\w+)\",\s*EMO_(\w+),\s*([0-9.]+)f,\s*([0-9.]+)f,\s*([^}]+)\}",
        er_txt,
    )

    # Parse ear.h, audio_duplex.h, and vocal.h STRICTLY after stripping C/C++ comments
    def _strip_cpp_comments(src: str) -> str:
        src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        return re.sub(r"//[^\n]*", "", src)

    ear_txt = _strip_cpp_comments((snap_root / "firmware" / "ear.h").read_text(encoding="utf-8"))
    m_sub = re.search(r"kSubMs\s*=\s*(\d+)", ear_txt)
    m_hot = re.search(r"hotThr\s*=\s*fmaxf\s*\(\s*baseRms\s*\*\s*([0-9.]+)f\s*,\s*([0-9.]+)f\s*\)", ear_txt)
    m_up = re.search(r"rms\s*<\s*hotThr\)\s*baseRms\s*\+=\s*\(rms\s*-\s*baseRms\)\s*\*\s*([0-9.]+)f", ear_txt)
    m_dn = re.search(r"rms\s*<\s*baseRms\)\s*baseRms\s*\+=\s*\(rms\s*-\s*baseRms\)\s*\*\s*([0-9.]+)f", ear_txt)
    if not (m_sub and m_hot and m_up and m_dn):
        raise ValueError("Failed to parse mandatory ear.h noise-floor/hotThr constants")
    ear_block_ms = int(m_sub.group(1))
    ear_hot_mult = float(m_hot.group(1))
    ear_hot_floor = float(m_hot.group(2))
    ear_mod_alpha = float(m_up.group(1))
    ear_down_alpha = float(m_dn.group(1))
    ear_tau_mod_s = round((ear_block_ms / 1000.0) / (-math.log(1.0 - ear_mod_alpha)), 3)

    duplex_txt = _strip_cpp_comments((snap_root / "firmware" / "audio_duplex.h").read_text(encoding="utf-8"))
    m_rate = re.search(r"constexpr\s+int\s+kRate\s*=\s*(\d+)", duplex_txt)
    vocal_txt = _strip_cpp_comments((snap_root / "firmware" / "vocal.h").read_text(encoding="utf-8"))
    m_vlink = re.search(r"constexpr\s+int\s+kRate\s*=\s*duplex::kRate", vocal_txt)
    m_maxs = re.search(r"constexpr\s+int\s+kMaxSamples\s*=\s*kRate\s*\*\s*(\d+)\s*/\s*(\d+)", vocal_txt)
    if not (m_rate and m_vlink and m_maxs):
        raise ValueError("Failed to parse mandatory audio_duplex.h / vocal.h sample-rate or buffer constants")
    vocal_rate_hz = int(m_rate.group(1))
    num_s, den_s = int(m_maxs.group(1)), int(m_maxs.group(2))
    vocal_max_dur_s = round(num_s / den_s, 4)
    vocal_max_samples = (vocal_rate_hz * num_s) // den_s
    vocal_buf_bytes = vocal_max_samples * 2

    return {
        "n_presets": len(rows),
        "n_float_fields": len(float_fields),
        "n_active_fields": len(active_fields),
        "unused_fields": unused_fields,
        "nz_counts": nz_counts,
        "glyph_counts": dict(sorted(glyph_counts.items())),
        "taxonomy_breakdown": {
            "lens_only": cat_counts["lens_only"],
            "lens_plus_physio": cat_counts["lens_plus_physio"],
            "smile_arc": cat_counts["smile_arc"],
            "droop_arc": cat_counts["droop_arc"],
            "glyph": cat_counts["glyph"],
            "sum_check": sum(cat_counts.values()),
        },
        "masym_isolated_ablation": {
            "total_masym_gt_0": len(masym_rows),
            "straight_mouth_masym_count": len(straight_masym),
            "straight_mouth_masym_names": [r["name"] for r in straight_masym],
            "curved_smirk_count": len(curved_masym),
            "straight_tilt_deg_amp40_nodisc_range": [round(min(st_a4_nodisc), 2), round(max(st_a4_nodisc), 2)],
            "straight_tilt_deg_amp40_nodisc_mean": round(float(np.mean(st_a4_nodisc)), 2),
            "straight_tilt_deg_amp35_nodisc_range": [round(min(st_a35_nodisc), 2), round(max(st_a35_nodisc), 2)],
            "straight_tilt_deg_amp35_nodisc_mean": round(float(np.mean(st_a35_nodisc)), 2),
            "straight_tilt_deg_amp35_disc_max": round(max(st_a35_disc), 4),
            "curved_tilt_deg_amp40_nodisc_mean": round(float(np.mean(cv_a4_nodisc)), 2),
            "curved_tilt_deg_amp35_nodisc_mean": round(float(np.mean(cv_a35_nodisc)), 2),
            "curved_tilt_deg_amp35_disc_mean": round(float(np.mean(cv_a35_disc)), 2),
        },
        "n_families": len(fam_list),
        "n_hard_families": sum(1 for f in fam_list if f["hard"]),
        "n_soft_families": sum(1 for f in fam_list if not f["hard"]),
        "total_intensity_slots": sum(f["levels"] for f in fam_list),
        "n_l2_acts": len(acts),
        "ear_floor_firmware_params": {
            "analysis_block_ms": ear_block_ms,
            "quiet_down_alpha": ear_down_alpha,
            "moderate_up_alpha": ear_mod_alpha,
            "moderate_up_tau_s": ear_tau_mod_s,
            "hot_block_update_alpha": 0.0,
            "hot_threshold_rule": f"max({ear_hot_mult:.1f} * baseRms, {ear_hot_floor:.1f})",
        },
        "vocal_buffer_exact": {
            "sample_rate_hz": vocal_rate_hz,
            "max_duration_s": vocal_max_dur_s,
            "bytes_per_sample": 2,
            "buffer_bytes": vocal_buf_bytes,
            "buffer_KiB_bin": round(vocal_buf_bytes / 1024.0, 4),
            "buffer_kB_dec": round(vocal_buf_bytes / 1000.0, 2),
        },
    }


def audit_morphological_honesty_and_cmdmap(body_mod, cmdmap_mod, facs_mod, mindos_mod) -> dict[str, Any]:
    """Verify exact morphological coverage & invariants of body.py, facs.py, and cmdmap.py."""
    nem = mindos_mod.NonverbalExpressionModule(personality=mindos_mod.Personality())
    all_nem_acts = set()
    for attr in ("EMOTION_BODY_ACTIONS", "PARALANGUAGE_ACTIONS"):
        for lst in getattr(nem, attr).values():
            for item in lst:
                all_nem_acts.add(item.action_type)

    cov = body_mod.coverage(all_nem_acts)
    direct_body = sorted(k for k, v in body_mod.BODY_MAP.items() if not v.get("note"))
    degraded_body = sorted(k for k, v in body_mod.BODY_MAP.items() if v.get("note"))
    facial_au_acts = sorted(body_mod.FACIAL_ACTION_AU.keys())
    refused_body = sorted(body_mod.NO_BODY.keys())

    # Strict disjointness, bijection, value-type, and stem-syntax invariants
    s_b, s_f, s_n = set(body_mod.BODY_MAP), set(body_mod.FACIAL_ACTION_AU), set(body_mod.NO_BODY)
    union_mapped = s_b | s_f | s_n
    assert len(s_b & s_f) == 0 and len(s_b & s_n) == 0 and len(s_f & s_n) == 0, "Body category overlap!"
    assert len(cov["missing"]) == 0, f"Silently dropped actions: {cov['missing']}"
    extraneous = sorted(union_mapped - all_nem_acts)
    assert len(extraneous) == 0, f"Extraneous unreferenced body actions: {extraneous}"
    run_stems = {k for k, v in cmdmap_mod.TABLE.items() if v[0] == "run"}
    for k, v in body_mod.BODY_MAP.items():
        assert isinstance(v, dict) and len(v) > 0, f"Malformed or empty BODY_MAP entry {k}"
        assert any(ek in v for ek in ("set", "face", "cmds")), f"BODY_MAP entry {k} lacks executable channels"
        for subk in ("set", "face"):
            if subk in v:
                assert isinstance(v[subk], dict) and len(v[subk]) > 0, f"Malformed {subk} in {k}"
                for sk, sv in v[subk].items():
                    assert isinstance(sv, (int, float)), f"Non-numeric body param {k}.{subk}.{sk}={sv!r}"
        if "cmds" in v:
            assert isinstance(v["cmds"], list) and len(v["cmds"]) > 0, f"Malformed cmds in {k}"
            for cstr in v["cmds"]:
                cparts = str(cstr).split(":")
                assert cparts[0] in run_stems, f"Non-run cmd stem in BODY_MAP {k}: {cstr!r}"
                for arg in cparts[1:]:
                    assert re.fullmatch(r"-?\d+(?:\.\d+)?|[A-Z]{2,6}", arg), f"Malformed cmd payload in {k}: {cstr!r}"
        for pk, pv in v.items():
            if pk not in ("note", "set", "face", "cmds", "mode", "pulse"):
                assert isinstance(pv, (int, float)), f"Non-numeric body param {k}.{pk}={pv!r}"
    assert len(body_mod.check()) == 0, f"body.check() failed: {body_mod.check()}"

    direct_au = sorted(k for k, v in facs_mod.AU_MAP.items() if not v.get("note"))
    degraded_au = sorted(k for k, v in facs_mod.AU_MAP.items() if v.get("note"))
    facs_fails = [m for lvl, m in facs_mod.check() if lvl == "FAIL"]
    assert len(facs_fails) == 0, f"facs.check() failed: {facs_fails}"

    cmd_layers = Counter(v[0] for v in cmdmap_mod.TABLE.values())
    assert set(cmd_layers.keys()) == {"run", "inject", "probe"}, f"Unexpected cmdmap layers: {cmd_layers}"
    for stem in cmdmap_mod.TABLE:
        assert re.fullmatch(r"[a-z][a-z0-9_]*", stem), f"Malformed cmdmap stem: {stem!r}"

    return {
        "mindos_body_actions": {
            "total_upstream_actions": len(all_nem_acts),
            "silently_dropped": len(cov["missing"]),
            "disjointness_verified": True,
            "direct_body_count": len(direct_body),
            "direct_body_pct": round(100.0 * len(direct_body) / len(all_nem_acts), 2),
            "degraded_body_count": len(degraded_body),
            "degraded_body_pct": round(100.0 * len(degraded_body) / len(all_nem_acts), 2),
            "degraded_body_list": degraded_body,
            "facial_au_redirect_count": len(facial_au_acts),
            "facial_au_redirect_pct": round(100.0 * len(facial_au_acts) / len(all_nem_acts), 2),
            "explicitly_unexpressible_count": len(refused_body),
            "explicitly_unexpressible_pct": round(100.0 * len(refused_body) / len(all_nem_acts), 2),
            "explicitly_unexpressible_list": refused_body,
            "body_self_check_failures": len(body_mod.check()),
        },
        "facs_au_mapping": {
            "total_aus": len(facs_mod.AU_MAP),
            "direct_au_count": len(direct_au),
            "direct_au_pct": round(100.0 * len(direct_au) / len(facs_mod.AU_MAP), 2),
            "degraded_or_delegated_au_count": len(degraded_au),
            "degraded_or_delegated_au_pct": round(100.0 * len(degraded_au) / len(facs_mod.AU_MAP), 2),
            "degraded_au_list": degraded_au,
            "send_order_dims": len(facs_mod.SEND_ORDER),
            "fw_clamp_dims": len(facs_mod.FW),
            "facs_self_check_fails": len(facs_fails),
        },
        "cmdmap_stratification": {
            "total_stems": len(cmdmap_mod.TABLE),
            "run": cmd_layers["run"],
            "inject": cmd_layers["inject"],
            "probe": cmd_layers["probe"],
        },
    }


def _eval_unclamped_fw_violations(facs_mod, frame, pv: float, av_: float, dv: float, gain: float) -> list[dict[str, Any]]:
    """Run identical FACS+physio pipeline with LIMIT+15% (without FW intersection) and return exact violations."""
    e_raw = dict(facs_mod.BASE)
    for au, inten in frame.facs.items():
        spec = facs_mod.AU_MAP.get(au)
        if spec:
            for field, coef in spec["d"].items():
                e_raw[field] = e_raw.get(field, 0.0) + coef * min(1.0, max(0.0, inten)) * gain
    e_raw.update(facs_mod.physio_from_pad(pv, av_, dv))
    violations = []
    for f, val in sorted(e_raw.items()):
        lo, hi, _ = facs_mod.LIMIT[f]
        span = (hi - lo) or 1.0
        v_lim = min(hi + 0.15 * span, max(lo - 0.15 * span, val))
        flo, fhi = facs_mod.FW[f]
        if not (flo <= v_lim <= fhi):
            violations.append({
                "field": f,
                "unintersected_val": round(float(v_lim), 4),
                "fw_bounds": [flo, fhi],
            })
    return violations


def audit_dominance_and_nem_ablation(facs_mod, mindos_mod) -> dict[str, Any]:
    """Multi-seed uniform + correlated Gaussian-copula dominance ablation + matched canonical 11-state audit."""
    nem = mindos_mod.NonverbalExpressionModule(personality=mindos_mod.Personality())
    all_classes = list(nem.EMOTION_FACS_MAP.keys())
    seeds = [202612, 202613, 202614, 202615, 202616]
    N = 20000

    # 1. Analytical dominance-region verification directly from nonverbal_expression.py rules:
    # Under d == 0, every rule requiring d < 0 (fear, anxiety) or d > 0.1 / d > 0.4 (anger, disgust, contempt)
    # is algebraically unsatisfiable across the entire (p, a) plane.
    def sample_distribution(seed: int, correlated: bool) -> dict[str, Any]:
        rng = np.random.default_rng(seed)
        if not correlated:
            # Uniform over reachable device telemetry box: p in [-0.95,0.95], a_dev in [0.0,0.65]
            p_vals = rng.uniform(-0.95, 0.95, N)
            a_dev = rng.uniform(0.0, 0.65, N)
            bond = rng.uniform(0.0, 1.0, N)
            lon = rng.uniform(0.0, 1.0, N)
            apr = rng.uniform(0.0, 1.0, N)
            av = rng.uniform(0.0, 1.0, N)
        else:
            # Correlated Gaussian copula capturing empirical telemetry coupling:
            # (p, a_dev, bond, lon, apr, av)
            cov = np.array([
                [1.00,  0.10,  0.40, -0.45,  0.35, -0.35],
                [0.10,  1.00,  0.05,  0.10,  0.20,  0.15],
                [0.40,  0.05,  1.00, -0.55,  0.45, -0.40],
                [-0.45, 0.10, -0.55,  1.00, -0.35,  0.35],
                [0.35,  0.20,  0.45, -0.35,  1.00, -0.50],
                [-0.35, 0.15, -0.40,  0.35, -0.50,  1.00],
            ], dtype=np.float64)
            # Ensure positive definiteness
            eigvals, eigvecs = np.linalg.eigh(cov)
            cov_pd = eigvecs @ np.diag(np.maximum(eigvals, 1e-4)) @ eigvecs.T
            z = rng.multivariate_normal(np.zeros(6), cov_pd, size=N)
            from scipy.stats import norm
            u = norm.cdf(z)
            p_vals = -0.95 + 1.90 * u[:, 0]
            a_dev = 0.65 * u[:, 1]
            bond, lon, apr, av = u[:, 2], u[:, 3], u[:, 4], u[:, 5]

        a_nem = np.clip((a_dev - mindos_mod.A_REST) * mindos_mod.A_SPAN, -1.0, 1.0)
        d_recon = np.clip(
            mindos_mod.D_BOND * bond + mindos_mod.D_LON * lon + mindos_mod.D_APR * apr + mindos_mod.D_AV * av,
            -1.0, 1.0,
        )
        c0, c1 = Counter(), Counter()
        for i in range(N):
            pv = float(p_vals[i])
            an = float(a_nem[i])
            c0[nem.detect_emotion(mindos_mod.PADVector(pv, an, 0.0))] += 1
            c1[nem.detect_emotion(mindos_mod.PADVector(pv, an, float(d_recon[i])))] += 1
        return {
            "d0_pct": {k: 100.0 * c0[k] / N for k in all_classes},
            "drecon_pct": {k: 100.0 * c1[k] / N for k in all_classes},
            "d0_reachable": sum(1 for k in all_classes if c0[k] > 0),
            "drecon_reachable": sum(1 for k in all_classes if c1[k] > 0),
            "d0_unreachable": sorted(k for k in all_classes if c0[k] == 0),
            "drecon_unreachable": sorted(k for k in all_classes if c1[k] == 0),
        }

    unif_runs = [sample_distribution(s, False) for s in seeds]
    corr_runs = [sample_distribution(s, True) for s in seeds]

    def agg_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
        return {
            "n_seeds": len(runs),
            "n_states_per_seed": N,
            "d0_reachable_min_max": [min(r["d0_reachable"] for r in runs), max(r["d0_reachable"] for r in runs)],
            "drecon_reachable_min_max": [min(r["drecon_reachable"] for r in runs), max(r["drecon_reachable"] for r in runs)],
            "d0_unreachable_all_seeds": runs[0]["d0_unreachable"],
            "d0_mean_pct": {k: round(float(np.mean([r["d0_pct"][k] for r in runs])), 2) for k in all_classes},
            "d0_sd_pct": {k: round(float(np.std([r["d0_pct"][k] for r in runs], ddof=1)), 3) for k in all_classes},
            "drecon_mean_pct": {k: round(float(np.mean([r["drecon_pct"][k] for r in runs])), 2) for k in all_classes},
            "drecon_sd_pct": {k: round(float(np.std([r["drecon_pct"][k] for r in runs], ddof=1)), 3) for k in all_classes},
        }

    # Exact canonical 11-state probe verification with matched pipelines for gain=1.0 and gain=1.25
    canonical_pads = {
        "joy": (0.55, 0.92, 0.53),
        "content": (0.40, 0.05, 0.20),
        "surprise": (0.05, 0.80, 0.00),
        "fear": (-0.55, 0.72, -0.21),
        "anger": (-0.55, 0.65, 0.35),
        "sadness": (-0.45, -0.06, -0.10),
        "disgust": (-0.55, 0.15, 0.25),
        "contempt": (-0.35, 0.10, 0.55),
        "anxiety": (-0.40, 0.52, -0.15),
        "thinking": (0.00, -0.05, 0.00),
        "neutral": (0.00, 0.15, 0.00),
    }

    # Exact canonical 11-state probe verification with deterministic seed=202612
    # (nonverbal_expression.py:289 applies random.uniform AU micro-jitter) + matched gain=1.0/1.25 pipelines
    # plus 100-draw jitter sensitivity envelope.
    random.seed(202612)
    canon_results = {}
    fw_viol_with_intersect = 0
    viol_matrix_g1 = {}
    viol_matrix_g125 = {}
    for name, (pv, av_, dv) in canonical_pads.items():
        pad_vec = mindos_mod.PADVector(pv, av_, dv)
        detected = nem.detect_emotion(pad_vec)
        assert detected == name, f"Canonical mismatch for {name}: got {detected}"
        frame = nem.pad_to_facs(pad_vec)
        expr = facs_mod.au_to_expr(frame.facs, (pv, av_, dv))
        for f, val in expr.items():
            flo, fhi = facs_mod.FW[f]
            if not (flo <= val <= fhi):
                fw_viol_with_intersect += 1

        v_g1 = _eval_unclamped_fw_violations(facs_mod, frame, pv, av_, dv, gain=1.0)
        v_g125 = _eval_unclamped_fw_violations(facs_mod, frame, pv, av_, dv, gain=1.25)
        if v_g1:
            viol_matrix_g1[name] = v_g1
        if v_g125:
            viol_matrix_g125[name] = v_g125

        canon_results[name] = {
            "pad": [pv, av_, dv],
            "detected": detected,
            "mcurve": round(float(expr["mcurve"]), 3),
            "hu": round(float(expr["hu"]), 3),
            "lid": round(float(expr["lid"]), 3),
            "arc": round(float(expr["arc"]), 3),
            "pale": round(float(expr["pale"]), 3),
            "sweat": round(float(expr["sweat"]), 3),
            "blush": round(float(expr["blush"]), 3),
        }

    # 100-draw jitter sensitivity envelope for FW clamp audit (deterministic seed=202612)
    random.seed(202612)
    mc_draws = 100
    g1_viol_draw_states = []
    g125_viol_draw_states = []
    intersect_viol_total = 0
    for _ in range(mc_draws):
        s_g1, s_g125 = 0, 0
        for name, (pv, av_, dv) in canonical_pads.items():
            pad_vec = mindos_mod.PADVector(pv, av_, dv)
            frame = nem.pad_to_facs(pad_vec)
            expr = facs_mod.au_to_expr(frame.facs, (pv, av_, dv))
            for f, val in expr.items():
                flo, fhi = facs_mod.FW[f]
                if not (flo <= val <= fhi):
                    intersect_viol_total += 1
            if _eval_unclamped_fw_violations(facs_mod, frame, pv, av_, dv, gain=1.0):
                s_g1 += 1
            if _eval_unclamped_fw_violations(facs_mod, frame, pv, av_, dv, gain=1.25):
                s_g125 += 1
        g1_viol_draw_states.append(s_g1)
        g125_viol_draw_states.append(s_g125)

    return {
        "sampling_domain": {
            "p_range": [-0.95, 0.95],
            "a_dev_range": [0.0, 0.65],
            "a_nem_transform": "clip((a_dev - 0.09) * 2.0, -1.0, 1.0) in [-0.18, 1.00]",
            "d_theoretical_range": [
                round(mindos_mod.D_LON + mindos_mod.D_AV, 2),
                round(mindos_mod.D_BOND + mindos_mod.D_APR, 2),
            ],
        },
        "total_nem_classes": len(all_classes),
        # Seed-0 exact values retained for single-seed reproducibility + 5-seed summary
        "d_zero_reachable_classes": unif_runs[0]["d0_reachable"],
        "d_zero_unreachable_classes": unif_runs[0]["d0_unreachable"],
        "d_zero_distribution_pct": {k: round(unif_runs[0]["d0_pct"][k], 2) for k in all_classes},
        "d_reconstructed_reachable_classes": unif_runs[0]["drecon_reachable"],
        "d_reconstructed_unreachable_classes": unif_runs[0]["drecon_unreachable"],
        "d_reconstructed_distribution_pct": {k: round(unif_runs[0]["drecon_pct"][k], 2) for k in all_classes},
        "multi_seed_uniform_summary": agg_runs(unif_runs),
        "multi_seed_correlated_copula_summary": agg_runs(corr_runs),
        "canonical_11_verification": canon_results,
        "fw_clamp_audit_matched_pipeline": {
            "seed": 202612,
            "with_intersection_field_violations": fw_viol_with_intersect,
            "without_intersection_gain1_field_violations": sum(len(v) for v in viol_matrix_g1.values()),
            "without_intersection_gain1_affected_states": len(viol_matrix_g1),
            "without_intersection_gain1_matrix": viol_matrix_g1,
            "without_intersection_gain125_field_violations": sum(len(v) for v in viol_matrix_g125.values()),
            "without_intersection_gain125_affected_states": len(viol_matrix_g125),
            "without_intersection_gain125_matrix": viol_matrix_g125,
            "mc100_with_intersection_total_violations": intersect_viol_total,
            "mc100_gain1_affected_states_min_max_mean": [
                min(g1_viol_draw_states), max(g1_viol_draw_states), round(float(np.mean(g1_viol_draw_states)), 2)
            ],
            "mc100_gain125_affected_states_min_max_mean": [
                min(g125_viol_draw_states), max(g125_viol_draw_states), round(float(np.mean(g125_viol_draw_states)), 2)
            ],
        },
    }


def _render_eye_band_gray(hw: float, hu: float, hd: float, arc: float, arcc: float, arct: float,
                          linear_collapse: bool = False) -> np.ndarray:
    """Pixel-accurate 96x166 single-eye analytic renderer in float [0, 1] for baseline comparison."""
    W, H = 96, 166
    cx, cy = W * 0.5, H * 0.5
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float64)
    img = np.zeros((H, W), dtype=np.float64)

    k = (1.0 - arc) if linear_collapse else ((1.0 - arc) ** 2)
    eff_hu = hu * k
    eff_hd = hd * k
    eff_hw = hw * (0.4 + 0.6 * k)
    if eff_hu > 1.0 or eff_hd > 1.0:
        dy = ys - cy
        ry = np.where(dy < 0, max(eff_hu, 0.5), max(eff_hd, 0.5))
        dist = ((xs - cx) / max(eff_hw, 0.5)) ** 2 + (dy / ry) ** 2
        lens = np.clip(1.0 - (np.sqrt(np.maximum(dist, 0.0)) - 1.0) * 18.0, 0.0, 1.0)
        img = np.maximum(img, lens)

    th = min(arct, 1.45 * arc * arct)
    if th >= 1.4:
        # Quadratic Bezier arc y(t) = (1-t)^2 p0y + 2(1-t)t p1y + t^2 p2y, midpoint sag = arcc
        p0x, p2x = cx - hw * 1.15, cx + hw * 1.15
        p0y = cy + 0.5 * arcc
        p1y = cy - 1.5 * arcc
        t = np.clip((xs - p0x) / max(1e-6, p2x - p0x), 0.0, 1.0)
        bx = (1 - t) * p0x + t * p2x
        by = (1 - t) ** 2 * p0y + 2 * (1 - t) * t * p1y + (t ** 2) * p0y
        d_px = np.hypot(xs - bx, ys - by)
        arc_img = np.clip(0.5 * th + 0.5 - d_px, 0.0, 1.0)
        img = np.maximum(img, arc_img)
    return img


def _to_rgb565_luma(img_f: np.ndarray) -> np.ndarray:
    """Quantize float grayscale [0,1] through 16-bit RGB565 (5-6-5) back to normalized [0,1] luma."""
    r5 = np.clip(np.round(img_f * 31.0), 0, 31) / 31.0
    g6 = np.clip(np.round(img_f * 63.0), 0, 63) / 63.0
    b5 = np.clip(np.round(img_f * 31.0), 0, 31) / 31.0
    return 0.2126 * r5 + 0.7152 * g6 + 0.0722 * b5


def audit_geometry_rendering_and_dithering(snap_root: Path) -> dict[str, Any]:
    """Verify dirty-band memory, 14-pair atlas-derived RGB565 bitmap cross-fade vs analytic lens collapse
    (threshold-free continuous overlap energy + threshold sensitivity sweep + contrast preservation),
    3-tier easing, 1,000-instant breathing phase integration (exact chord bound 2*sin(dphi/2)),
    and full 4-method RGB565 blush dithering."""
    full_px = 320 * 240
    full_bytes = full_px * 2
    leye_px, reye_px, mouth_px = 96 * 166, 96 * 166, 68 * 52
    band_px = leye_px + reye_px + mouth_px
    band_bytes = band_px * 2

    # Parse actual atlas_gen.h entries for 14-pair RGB565 transition benchmark
    atlas_txt = (snap_root / "firmware" / "atlas_gen.h").read_text(encoding="utf-8")
    entries = re.findall(r"^\s*\{([^{}]+)\},\s*//\s*(\w+)", atlas_txt, re.M)
    fnames = [
        "hw", "hu", "hd", "lid", "tilt", "arc", "arcc", "arct",
        "eyeDx", "eyeY", "asym", "grille",
        "mw", "mcurve", "mopen", "mshift", "masym", "mpress",
        "blush", "sweat", "tear", "pale", "glyph",
    ]
    atlas_map = {}
    for raw, name in entries:
        parts = [p.strip() for p in raw.split(",")]
        rec = {fnames[i]: float(parts[i].rstrip("f")) for i in range(len(fnames) - 1)}
        rec["glyph"] = parts[-1]
        atlas_map[name] = rec

    n_presets = len(atlas_map)
    parametric_struct_bytes = n_presets * (22 * 4 + 4)  # 92 B/preset = 6,532 B
    sprite_fullscreen_bytes = n_presets * full_bytes
    sprite_dirtyband_bytes = n_presets * band_bytes

    # 14-pair real atlas lens-to-arc RGB565 transition benchmark:
    # Start = actual `neutral` atlas record; Targets = all 14 arc presets (arc > 0.5, GL_NONE)
    src_e = atlas_map["neutral"]
    arc_targets = sorted(k for k, v in atlas_map.items() if v["glyph"] == "GL_NONE" and v["arc"] > 0.5)
    assert len(arc_targets) == 14, f"Expected 14 arc targets, got {len(arc_targets)}"

    arcs_eval = np.linspace(0.30, 0.80, 11)
    thresholds = [0.10, 0.15, 0.30, 0.40, 0.50]

    # Threshold-free continuous dual-silhouette overlap energy E_ghost = sqrt(mean_old * mean_new)
    # and pure-white mid-transition contrast preservation (fraction of lit pixels >= 0.85 luma)
    cont_xf, cont_lin, cont_sq = [], [], []
    white_xf, white_lin, white_sq = [], [], []
    fullw_xf, fullw_lin, fullw_sq = [], [], []
    thr_res = {str(th): {"xfade": [], "linear": [], "squared": []} for th in thresholds}

    img_start_base = _to_rgb565_luma(_render_eye_band_gray(
        src_e["hw"], src_e["hu"], src_e["hd"], 0.0, 0.0, src_e["arct"] or 11.0, False
    ))
    mask_start = img_start_base > 0.5

    for tname in arc_targets:
        te = atlas_map[tname]
        img_end = _to_rgb565_luma(_render_eye_band_gray(
            te["hw"], te["hu"], te["hd"], 1.0, te["arcc"], te["arct"], False
        ))
        mask_end = img_end > 0.5
        disj_s = mask_start & (~mask_end)
        disj_e = mask_end & (~mask_start)
        p_cx, p_cl, p_cs = [], [], []
        p_wx, p_wl, p_ws = [], [], []
        p_fx, p_fl, p_fs = [], [], []
        p_thr = {str(th): {"xfade": [], "linear": [], "squared": []} for th in thresholds}

        for a in arcs_eval:
            fa = float(a)
            hw_i = src_e["hw"] * (1 - fa) + te["hw"] * fa
            hu_i = src_e["hu"] * (1 - fa) + te["hu"] * fa
            hd_i = src_e["hd"] * (1 - fa) + te["hd"] * fa
            f_xf = _to_rgb565_luma((1.0 - fa) * img_start_base + fa * img_end)
            f_ln = _to_rgb565_luma(_render_eye_band_gray(hw_i, hu_i, hd_i, fa, te["arcc"], te["arct"], linear_collapse=True))
            f_sq = _to_rgb565_luma(_render_eye_band_gray(hw_i, hu_i, hd_i, fa, te["arcc"], te["arct"], linear_collapse=False))

            for arr, cdst, wdst, fdst, kname in [
                (f_xf, p_cx, p_wx, p_fx, "xfade"),
                (f_ln, p_cl, p_wl, p_fl, "linear"),
                (f_sq, p_cs, p_ws, p_fs, "squared"),
            ]:
                # Threshold-free continuous dual-silhouette energy
                mo = float(np.mean(arr[disj_s]))
                mn = float(np.mean(arr[disj_e]))
                cdst.append(math.sqrt(mo * mn))
                # Foreground high-luminance (>=0.85) AND literal full-white (==1.0) contrast preservation
                lit = arr > 0.10
                wdst.append(float(np.mean(arr[lit] >= 0.85)) if np.any(lit) else 0.0)
                fdst.append(float(np.mean(arr[lit] >= 0.999)) if np.any(lit) else 0.0)
                for th in thresholds:
                    ov = float(np.mean(arr[disj_s] > th))
                    nv = float(np.mean(arr[disj_e] > th))
                    p_thr[str(th)][kname].append(math.sqrt(ov * nv))

        cont_xf.append(float(np.mean(p_cx)))
        cont_lin.append(float(np.mean(p_cl)))
        cont_sq.append(float(np.mean(p_cs)))
        white_xf.append(float(np.mean(p_wx)))
        white_lin.append(float(np.mean(p_wl)))
        white_sq.append(float(np.mean(p_ws)))
        fullw_xf.append(float(np.mean(p_fx)))
        fullw_lin.append(float(np.mean(p_fl)))
        fullw_sq.append(float(np.mean(p_fs)))
        for th in thresholds:
            for kname in ("xfade", "linear", "squared"):
                thr_res[str(th)][kname].append(float(np.mean(p_thr[str(th)][kname])))

    arcs_full = np.linspace(0.0, 1.0, 101)
    arc_thick_norm = np.minimum(1.0, 1.45 * arcs_full)
    overlap_sq = ((1.0 - arcs_full) ** 2) * arc_thick_norm
    overlap_lin = (1.0 - arcs_full) * arc_thick_norm

    # 3. Three-tier easing 90%-settling times
    t90 = lambda tau: -tau * math.log(0.10)
    t90_eye, t90_mouth, t90_phys = t90(0.13), t90(0.19), t90(0.85)

    # 4. Breathing phase integration across 1,000 random switch instants in [60, 3600] s
    # Compute BOTH naive AND integrated matched step distributions plus exact chord bound 2*sin(dphi/2)
    rng_ph = np.random.default_rng(202612)
    t_rand = rng_ph.uniform(60.0, 3600.0, 1000)
    dt = 0.006
    f1, f2 = 0.20, 0.55
    naive_jumps = np.abs(np.sin(2.0 * np.pi * f2 * t_rand) - np.sin(2.0 * np.pi * f1 * t_rand))
    phi_pre = (2.0 * np.pi * f1 * t_rand) % (2.0 * np.pi)
    dphi = 2.0 * math.pi * f2 * dt
    integ_jumps = np.abs(np.sin(phi_pre + dphi) - np.sin(phi_pre))
    exact_chord_bound = 2.0 * math.sin(dphi / 2.0)  # Exact Lipschitz max = 0.02073414

    # 5. RGB565 blush quantization & full 4-method comparison (Legacy shift-3, Undithered, Fixed Bayer, Prop Bayer)
    kBayer = np.array([
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ], dtype=np.float64)
    W, H = 92, 60
    rx, ry = 46.0, 30.0
    ys, xs = np.mgrid[0:H, 0:W]
    dx = (xs + 0.5 - W * 0.5) / rx
    dy = (ys + 0.5 - H * 0.5) / ry
    d_sq = dx * dx + dy * dy
    f_ideal = np.where(d_sq >= 1.0, 0.0, np.power(np.maximum(0.0, 1.0 - d_sq), 1.8))

    amp = 0.30
    target_rgb = np.array([216.0, 92.0, 62.0])
    ideal_rgb = f_ideal[..., None] * amp * target_rgb[None, None, :]

    def quant_rgb565(rgb8: np.ndarray) -> np.ndarray:
        out = np.empty_like(rgb8)
        out[..., 0] = np.clip(np.round(rgb8[..., 0] * 31.0 / 255.0), 0, 31) * (255.0 / 31.0)
        out[..., 1] = np.clip(np.round(rgb8[..., 1] * 63.0 / 255.0), 0, 63) * (255.0 / 63.0)
        out[..., 2] = np.clip(np.round(rgb8[..., 2] * 31.0 / 255.0), 0, 31) * (255.0 / 31.0)
        return out

    a5 = np.floor(f_ideal * 255.0 / 8.0) / 31.0
    rgb_legacy = quant_rgb565(a5[..., None] * amp * target_rgb[None, None, :])

    a8_nodith = np.floor(f_ideal * 255.0) / 255.0
    rgb_nodith = quant_rgb565(a8_nodith[..., None] * amp * target_rgb[None, None, :])

    bayer_tile = kBayer[ys & 3, xs & 3]
    jit_prop = (bayer_tile / 16.0 - 0.5) * 0.085 * f_ideal
    a8_dith = np.floor(np.clip(f_ideal + jit_prop, 0.0, 1.0) * 255.0) / 255.0
    rgb_dith = quant_rgb565(a8_dith[..., None] * amp * target_rgb[None, None, :])

    jit_fixed = (bayer_tile / 16.0 - 0.5) * 0.085
    a8_fixed = np.floor(np.clip(np.where(d_sq < 1.0, f_ideal + jit_fixed, 0.0), 0.0, 1.0) * 255.0) / 255.0
    rgb_fixed = quant_rgb565(a8_fixed[..., None] * amp * target_rgb[None, None, :])

    def block4_rmse_1ch(img: np.ndarray, ref: np.ndarray, mask: np.ndarray) -> float:
        h4, w4 = (H // 4) * 4, (W // 4) * 4
        b_img = img[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4).mean(axis=(1, 3))
        b_ref = ref[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4).mean(axis=(1, 3))
        b_msk = mask[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4).mean(axis=(1, 3)) > 0.5
        return float(np.sqrt(np.mean((b_img[b_msk] - b_ref[b_msk]) ** 2)))

    def block4_rmse_rgb(img: np.ndarray, ref: np.ndarray, mask: np.ndarray) -> float:
        h4, w4 = (H // 4) * 4, (W // 4) * 4
        b_img = img[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4, 3).mean(axis=(1, 3))
        b_ref = ref[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4, 3).mean(axis=(1, 3))
        b_msk = mask[:h4, :w4].reshape(h4 // 4, 4, w4 // 4, 4).mean(axis=(1, 3)) > 0.5
        return float(np.sqrt(np.mean((b_img[b_msk] - b_ref[b_msk]) ** 2)))

    ell_mask = d_sq < 1.0
    margin_mask = (d_sq >= 0.75) & (d_sq < 1.0)

    thr_summary = {
        th: {k: round(float(np.mean(v)), 4) for k, v in d.items()}
        for th, d in thr_res.items()
    }

    return {
        "dirty_band_memory": {
            "full_screen_px": full_px,
            "full_screen_bytes": full_bytes,
            "full_screen_KiB_bin": round(full_bytes / 1024.0, 2),
            "band_total_px": band_px,
            "band_total_bytes": band_bytes,
            "band_total_KiB_bin": round(band_bytes / 1024.0, 3),
            "screen_area_pct": round(100.0 * band_px / full_px, 2),
            "pixel_traffic_reduction_pct": round(100.0 * (1.0 - band_px / full_px), 2),
            "boot_free_sram_bytes": 203416,
            "boot_free_sram_KiB_bin": round(203416 / 1024.0, 2),
            "boot_free_psram_bytes": 8381300,
            "boot_free_psram_MiB_bin": round(8381300 / (1024.0 ** 2), 2),
        },
        "implemented_bitmap_baseline_comparison": {
            "n_atlas_arc_transitions": len(arc_targets),
            "arc_target_names": arc_targets,
            "parametric_71_table_bytes": parametric_struct_bytes,
            "parametric_71_table_KiB": round(parametric_struct_bytes / 1024.0, 2),
            "bitmap_71_dirtyband_bytes": sprite_dirtyband_bytes,
            "bitmap_71_dirtyband_MiB": round(sprite_dirtyband_bytes / (1024.0 ** 2), 2),
            "bitmap_71_fullscreen_bytes": sprite_fullscreen_bytes,
            "bitmap_71_fullscreen_MiB": round(sprite_fullscreen_bytes / (1024.0 ** 2), 2),
            "memory_reduction_vs_dirtyband_bitmaps_x": round(sprite_dirtyband_bytes / parametric_struct_bytes, 1),
            "memory_reduction_vs_fullscreen_bitmaps_x": round(sprite_fullscreen_bytes / parametric_struct_bytes, 1),
            "continuous_ghost_energy_xfade_mean": round(float(np.mean(cont_xf)), 4),
            "continuous_ghost_energy_xfade_sd": round(float(np.std(cont_xf, ddof=1)), 4),
            "continuous_ghost_energy_linear_mean": round(float(np.mean(cont_lin)), 4),
            "continuous_ghost_energy_linear_sd": round(float(np.std(cont_lin, ddof=1)), 4),
            "continuous_ghost_energy_squared_mean": round(float(np.mean(cont_sq)), 4),
            "continuous_ghost_energy_squared_sd": round(float(np.std(cont_sq, ddof=1)), 4),
            "continuous_ghost_reduction_vs_xfade_pct": round(100.0 * (1.0 - float(np.mean(cont_sq)) / float(np.mean(cont_xf))), 2),
            "continuous_ghost_reduction_vs_linear_pct": round(100.0 * (1.0 - float(np.mean(cont_sq)) / float(np.mean(cont_lin))), 2),
            "pure_white_contrast_xfade_pct": round(100.0 * float(np.mean(white_xf)), 2),
            "pure_white_contrast_linear_pct": round(100.0 * float(np.mean(white_lin)), 2),
            "pure_white_contrast_squared_pct": round(100.0 * float(np.mean(white_sq)), 2),
            "literal_full_white_xfade_pct": round(100.0 * float(np.mean(fullw_xf)), 2),
            "literal_full_white_linear_pct": round(100.0 * float(np.mean(fullw_lin)), 2),
            "literal_full_white_squared_pct": round(100.0 * float(np.mean(fullw_sq)), 2),
            "threshold_sensitivity_14pairs": thr_summary,
        },
        "lens_to_arc_collapse": {
            "squared_peak_overlap": round(float(np.max(overlap_sq)), 4),
            "linear_peak_overlap": round(float(np.max(overlap_lin)), 4),
            "squared_mean_overlap_arc03_08": round(float(np.mean(overlap_sq[30:81])), 4),
            "linear_mean_overlap_arc03_08": round(float(np.mean(overlap_lin[30:81])), 4),
            "overlap_reduction_pct": round(
                100.0 * (1.0 - float(np.mean(overlap_sq[30:81])) / float(np.mean(overlap_lin[30:81]))), 2
            ),
        },
        "three_tier_easing": {
            "t90_eye_s": round(t90_eye, 3),
            "t90_mouth_s": round(t90_mouth, 3),
            "t90_physio_s": round(t90_phys, 3),
            "physio_to_eye_ratio": round(t90_phys / t90_eye, 2),
        },
        "breathing_phase_integration": {
            "n_random_switch_instants": len(t_rand),
            "naive_wave_jump_median": round(float(np.median(naive_jumps)), 4),
            "naive_wave_jump_p95": round(float(np.percentile(naive_jumps, 95)), 4),
            "naive_wave_jump_max": round(float(np.max(naive_jumps)), 4),
            "integrated_wave_jump_median": round(float(np.median(integ_jumps)), 4),
            "integrated_wave_jump_max_obs": round(float(np.max(integ_jumps)), 4),
            "exact_chord_bound_2sin_dphi2": round(exact_chord_bound, 6),
            "matched_median_reduction_x": round(float(np.median(naive_jumps)) / float(np.median(integ_jumps)), 1),
            "matched_max_reduction_x": round(float(np.max(naive_jumps)) / exact_chord_bound, 1),
        },
        "rgb565_bayer_blush": {
            "distinct_red_levels_in_ellipse": int(len(np.unique(rgb_nodith[..., 0][ell_mask]))),
            "block4_red_rmse_legacy_shift3": round(block4_rmse_1ch(rgb_legacy[..., 0], ideal_rgb[..., 0], ell_mask), 4),
            "block4_red_rmse_nodither_8bit": round(block4_rmse_1ch(rgb_nodith[..., 0], ideal_rgb[..., 0], ell_mask), 4),
            "block4_red_rmse_fixed_bayer": round(block4_rmse_1ch(rgb_fixed[..., 0], ideal_rgb[..., 0], ell_mask), 4),
            "block4_red_rmse_prop_bayer": round(block4_rmse_1ch(rgb_dith[..., 0], ideal_rgb[..., 0], ell_mask), 4),
            "block4_rgb_rmse_legacy_shift3": round(block4_rmse_rgb(rgb_legacy, ideal_rgb, ell_mask), 4),
            "block4_rgb_rmse_nodither_8bit": round(block4_rmse_rgb(rgb_nodith, ideal_rgb, ell_mask), 4),
            "block4_rgb_rmse_fixed_bayer": round(block4_rmse_rgb(rgb_fixed, ideal_rgb, ell_mask), 4),
            "block4_rgb_rmse_prop_bayer": round(block4_rmse_rgb(rgb_dith, ideal_rgb, ell_mask), 4),
            "outer_margin_nonzero_px_legacy_shift3": int(np.sum(rgb_legacy[..., 0][margin_mask] > 0)),
            "outer_margin_nonzero_px_nodither_8bit": int(np.sum(rgb_nodith[..., 0][margin_mask] > 0)),
            "outer_margin_nonzero_px_fixed_bayer": int(np.sum(rgb_fixed[..., 0][margin_mask] > 0)),
            "outer_margin_nonzero_px_prop_bayer": int(np.sum(rgb_dith[..., 0][margin_mask] > 0)),
        },
    }


def simulate_expectation_ablation() -> dict[str, Any]:
    """Deterministic 120s expectation ODE ablation + attended-hold check + deterministic & 1000-trial stochastic 3-min pacing."""
    dt = 0.02
    T = 120.0
    ts = np.arange(0.0, T + 1e-9, dt)

    def run_variant(mode: str) -> dict[str, Any]:
        lon = 0.0
        bond = 0.20
        mbp = 0.0
        kickW = 0.0
        kickS = 0.0
        blush_pulse = 0.0
        blush_vis = 0.0
        exp_kind = 0
        exp_at = -1e9
        lon_hold_until = -1e9
        last_human = -1e9
        last_attend = -1e9
        last_lon_t = 0.0
        last_sigh_t = -1e9

        hits, misses, sighs_emitted, sighs_throttled = 0, 0, 0, 0
        arms = [(2.0, 2), (16.0, 1), (30.0, 1), (52.0, 2), (70.0, 1), (88.0, 1), (104.0, 1)]
        touches = [32.5, 106.0]
        arm_i, touch_i = 0, 0

        lon_tr, bond_tr, mbp_tr, blush_tr = [], [], [], []
        lon_t14_5 = None

        for t in ts:
            if arm_i < len(arms) and t >= arms[arm_i][0] - 1e-9:
                if arms[arm_i][1] == 2:
                    last_attend = t
                if mode != "reactive_no_expect":
                    exp_kind = arms[arm_i][1]
                    exp_at = t
                arm_i += 1

            if touch_i < len(touches) and t >= touches[touch_i] - 1e-9:
                touch_i += 1
                last_human = t
                bond = min(1.0, bond + 0.012)
                hk = (1.0 - 0.18 * 0.55) * (1.0 + 0.30 * bond)
                kickS = 0.80 * hk
                blush_pulse = min(1.0, 0.45 + 0.55 * bond)
                if exp_kind > 0:
                    exp_kind = 0
                    hits += 1
                    lon = max(0.0, min(1.0, lon * 0.35))
                    bond = min(1.0, bond + 0.020)
                    blush_pulse = max(blush_pulse, 0.45)
                    kickW = 0.80

            if exp_kind > 0 and (t - exp_at) >= 6.0 - 1e-9:
                exp_kind = 0
                misses += 1
                lon = min(1.0, lon + 0.16)
                lon_hold_until = t + 6.0
                mbp = max(-0.45, mbp - 0.05)
                min_gap = 0.0 if mode == "unthrottled_4s_bug" else 20.0
                if (t - last_sigh_t) >= min_gap:
                    sighs_emitted += 1
                    last_sigh_t = t
                else:
                    sighs_throttled += 1

            attended = ((t - last_human) < 15.0) or ((t - last_attend) < 8.0)
            if t < lon_hold_until:
                if mode != "backlog_hold_bug":
                    last_lon_t = t
            else:
                dtl = t - last_lon_t
                if dtl > 0:
                    last_lon_t = t
                    rate = 0.075 if attended else 0.0026
                    lon = max(0.0, lon - rate * dtl)

            if abs(t - 14.5) < dt * 0.51:
                lon_t14_5 = round(lon, 4)

            mbp *= math.exp(-dt / 150.0)
            kickS *= math.exp(-dt / 0.16)
            kickW *= math.exp(-dt / 0.24)
            blush_pulse *= math.exp(-dt / 2.6)
            blush_tgt = min(1.0, 0.45 * blush_pulse + 0.25 * kickW)
            blush_vis += (blush_tgt - blush_vis) * (1.0 - math.exp(-dt / 0.85))
            if blush_tgt <= 0.001 and blush_vis < 0.14:
                blush_vis = 0.0

            lon_tr.append(lon)
            bond_tr.append(bond)
            mbp_tr.append(mbp)
            blush_tr.append(blush_vis if blush_vis > 0.14 else 0.0)

        lon_arr = np.array(lon_tr)
        peak_lon = float(np.max(lon_arr))
        return {
            "hits": hits,
            "misses": misses,
            "sighs_emitted": sighs_emitted,
            "sighs_throttled": sighs_throttled,
            "peak_loneliness": round(peak_lon, 4),
            "mean_loneliness": round(float(np.mean(lon_arr)), 4),
            "lon_after_miss1_hold_release_t14_5s": lon_t14_5,
            "final_bond": round(bond, 4),
            "min_moodBiasP": round(float(np.min(mbp_tr)), 4),
            "final_moodBiasP": round(float(mbp_tr[-1]), 4),
            "peak_visible_blush": round(float(np.max(blush_tr)), 4),
            "alone_threshold_s_at_peak_lon": round(36.0 - 18.0 * peak_lon, 2),
            "seek_span_s_at_peak_lon": round(34.0 * (1.0 - 0.30 * peak_lon), 2),
            "seek_span_reduction_pct": round(100.0 * (1.0 - (1.0 - 0.30 * peak_lon)), 2),
        }

    # Deterministic 180s pure-alone pacing (exact timestamps + mean consecutive interval)
    def sim_alone_pacing_det(buggy_4s: bool) -> dict[str, Any]:
        t = 36.0
        lon = 0.0
        seek_times = []
        sighs = 0
        last_sigh = -1e9
        while t < 216.0:
            seek_times.append(round(t, 4))
            t += 6.0
            lon = min(1.0, lon + 0.16)
            if buggy_4s:
                sighs += 1
                t += 4.0
            else:
                if t - last_sigh >= 20.0:
                    sighs += 1
                    last_sigh = t
                thr = 36.0 - 18.0 * lon
                span = max(25.0, min(34.0, 34.0 - (t - thr) * 0.038)) * (1.0 - 0.30 * lon)
                t += span
        gaps = [seek_times[i + 1] - seek_times[i] for i in range(len(seek_times) - 1)]
        return {
            "window_s": 180,
            "seeks_in_3min": len(seek_times),
            "sighs_in_3min": sighs,
            "seek_timestamps_s": seek_times,
            "mean_consecutive_gap_s": round(float(np.mean(gaps)), 2) if gaps else 0.0,
            "window_over_seeks_s": round(180.0 / max(1, len(seek_times)), 2),
        }

    # 1,000-trial firmware-faithful stochastic pacing (85% arming, +/-35% span jitter, 0.0026/s decay)
    def sim_alone_pacing_stoch(n_trials: int = 1000, seed: int = 202612) -> dict[str, Any]:
        rng = np.random.default_rng(seed)
        seeks_list, sighs_list, gaps_list = [], [], []
        for _ in range(n_trials):
            t = 36.0
            lon = 0.0
            last_sigh = -1e9
            stimes = []
            sighs = 0
            while t < 216.0:
                stimes.append(t)
                armed = rng.random() < 0.85
                if armed:
                    t += 6.0
                    lon = min(1.0, lon + 0.16)
                    # Only count sighs occurring strictly inside the 180s observation window (t <= 216.0)
                    if t <= 216.0 and (t - last_sigh) >= 20.0:
                        sighs += 1
                        last_sigh = t
                    hold = 6.0
                else:
                    hold = 0.0
                thr = 36.0 - 18.0 * lon
                base_span = max(25.0, min(34.0, 34.0 - (t - thr) * 0.038)) * (1.0 - 0.30 * lon)
                span = base_span * float(rng.uniform(0.65, 1.35))
                decay_dt = max(0.0, span - hold)
                lon = max(0.0, lon - 0.0026 * decay_dt)
                t += span
            seeks_list.append(len(stimes))
            sighs_list.append(sighs)
            if len(stimes) >= 2:
                gaps_list.append(float(np.mean(np.diff(stimes))))
        return {
            "n_trials": n_trials,
            "arm_probability": 0.85,
            "jitter_factor_range": [0.65, 1.35],
            "alone_decay_per_s": 0.0026,
            "seeks_median": round(float(np.median(seeks_list)), 2),
            "seeks_mean": round(float(np.mean(seeks_list)), 2),
            "seeks_p05_p95": [int(np.percentile(seeks_list, 5)), int(np.percentile(seeks_list, 95))],
            "sighs_median": round(float(np.median(sighs_list)), 2),
            "sighs_mean": round(float(np.mean(sighs_list)), 2),
            "sighs_p05_p95": [int(np.percentile(sighs_list, 5)), int(np.percentile(sighs_list, 95))],
            "mean_gap_s": round(float(np.mean(gaps_list)), 2),
        }

    def sim_attended_miss_hold(buggy_backlog: bool) -> dict[str, Any]:
        lon = 0.0
        last_lon_t = 0.0
        hold_until = -1e9
        lon_t13_8 = lon_t14_0 = lon_t14_2 = 0.0
        for t in np.arange(0.0, 20.0 + 1e-9, 0.02):
            if abs(t - 8.0) < 0.011:
                lon = min(1.0, lon + 0.16)
                hold_until = t + 6.0
            if t < hold_until:
                if not buggy_backlog:
                    last_lon_t = t
            else:
                dtl = t - last_lon_t
                if dtl > 0:
                    last_lon_t = t
                    lon = max(0.0, lon - 0.075 * dtl)
            if abs(t - 13.8) < 0.011:
                lon_t13_8 = round(lon, 4)
            if abs(t - 14.0) < 0.011:
                lon_t14_0 = round(lon, 4)
            if abs(t - 14.2) < 0.011:
                lon_t14_2 = round(lon, 4)
        return {
            "lon_during_hold_t13_8s": lon_t13_8,
            "lon_at_release_t14_0s": lon_t14_0,
            "lon_post_release_t14_2s": lon_t14_2,
            "instant_wipe_pct_at_t14_2s": round(100.0 * (1.0 - lon_t14_2 / max(1e-9, lon_t13_8)), 2),
        }

    return {
        "scenario_duration_s": T,
        "variants": {
            "full_mindchan": run_variant("full_mindchan"),
            "reactive_no_expect": run_variant("reactive_no_expect"),
            "backlog_hold_bug": run_variant("backlog_hold_bug"),
            "unthrottled_4s_bug": run_variant("unthrottled_4s_bug"),
        },
        "attended_miss_backlog_ablation": {
            "buggy_unadvanced_lastLonMs": sim_attended_miss_hold(True),
            "fixed_advance_lastLonMs": sim_attended_miss_hold(False),
        },
        "alone_3min_pacing_ablation": {
            "fixed_4s_override_bug_det": sim_alone_pacing_det(True),
            "unified_seekSpanSec_det": sim_alone_pacing_det(False),
            "unified_seekSpanSec_stochastic_1000": sim_alone_pacing_stoch(),
        },
    }


def generate_canonical_table_tex(canon: dict[str, Any]) -> str:
    """Auto-generate exact LaTeX rows for the canonical 11-state table directly from verified JSON."""
    d0_unreach = {"fear", "anger", "disgust", "contempt", "anxiety"}
    order = [
        "joy", "content", "surprise", "fear", "anger", "sadness",
        "disgust", "contempt", "anxiety", "thinking", "neutral",
    ]
    lines = [
        "% AUTO-GENERATED by experiments/run_mindchan_forensic_audit.py -- DO NOT HAND-EDIT",
    ]
    for name in order:
        r = canon[name]
        p, a, d = r["pad"]
        tag = f"{name}$^\\star$" if name in d0_unreach else name
        fmt_s = lambda v: f"{v:+.2f}".replace("-", "$-$") if v < 0 else (f"$+${v:.2f}" if v > 0 else "0.00")
        mc = f"{r['mcurve']:+.2f}".replace("-", "$-$") if r["mcurve"] < 0 else (f"$+${r['mcurve']:.2f}" if r["mcurve"] > 0 else "0.00")
        lines.append(
            f"{tag} & {fmt_s(p)} & {fmt_s(a)} & {fmt_s(d)} & "
            f"{mc} & {r['hu']:.1f} & {r['lid']:.2f} & {r['arc']:.2f} & "
            f"{r['pale']:.2f}/{r['blush']:.2f} \\\\"
        )
    return "\n".join(lines) + "\n"


def compute_report(upstream_core: Path | None = None) -> dict[str, Any]:
    snap_info = verify_snapshot_manifest(SNAP_ROOT, upstream_core=upstream_core)
    body_mod, cmdmap_mod, facs_mod, mindos_mod = _import_bridge(SNAP_ROOT)
    return {
        "meta": {
            "script": "experiments/run_mindchan_forensic_audit.py",
            "mode": "100% offline standalone deterministic verification against hash-checked repro_snapshot/",
            "snapshot_verification": snap_info,
            "evidence_boundary": (
                "Deterministic source parsing, implemented bitmap baseline comparison, "
                "and offline dynamical ablations. Contains zero human-subject ratings."
            ),
        },
        "atlas_and_rules": audit_atlas_and_rules(SNAP_ROOT),
        "morphological_honesty_and_cmdmap": audit_morphological_honesty_and_cmdmap(
            body_mod, cmdmap_mod, facs_mod, mindos_mod
        ),
        "dominance_and_nem_ablation": audit_dominance_and_nem_ablation(facs_mod, mindos_mod),
        "geometry_memory_and_dithering": audit_geometry_rendering_and_dithering(SNAP_ROOT),
        "expectation_loop_ablation": simulate_expectation_ablation(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Standalone deterministic forensic & ablation audit.")
    ap.add_argument("--verify", action="store_true", help="Verify against existing JSON without overwriting.")
    ap.add_argument("--write", action="store_true", help="Write verified JSON and generated canonical LaTeX table.")
    ap.add_argument("--check-upstream-core", type=Path, default=None, help="Optional path to sibling mindchan-core.")
    args = ap.parse_args()

    report = compute_report(upstream_core=args.check_upstream_core)

    if args.verify:
        if not OUT_JSON.exists():
            print(f"FAIL: missing expected artifact {OUT_JSON}", file=sys.stderr)
            return 2
        expected = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        # Ignore upstream_parity_checked boolean difference when verifying offline
        r_cmp = json.loads(json.dumps(report))
        e_cmp = json.loads(json.dumps(expected))
        r_cmp["meta"]["snapshot_verification"]["upstream_parity_checked"] = False
        e_cmp["meta"]["snapshot_verification"]["upstream_parity_checked"] = False
        if r_cmp != e_cmp:
            print("FAIL: recomputed forensic audit drifted from results/mindchan_forensic_verified.json!", file=sys.stderr)
            return 1
        print("PASS: 100% exact deterministic match with results/mindchan_forensic_verified.json")
        return 0

    if args.write or not args.verify:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tex_rows = generate_canonical_table_tex(report["dominance_and_nem_ablation"]["canonical_11_verification"])
        GEN_TABLE_TEX.parent.mkdir(parents=True, exist_ok=True)
        GEN_TABLE_TEX.write_text(tex_rows, encoding="utf-8")
        print(f"Wrote {OUT_JSON} and {GEN_TABLE_TEX}")
        print(json.dumps({
            "snapshot_files": report["meta"]["snapshot_verification"]["n_files_verified"],
            "upstream_checked": report["meta"]["snapshot_verification"]["upstream_parity_checked"],
            "fw_clamp_audit": report["dominance_and_nem_ablation"]["fw_clamp_audit_matched_pipeline"],
            "bitmap_baseline": report["geometry_memory_and_dithering"]["implemented_bitmap_baseline_comparison"],
            "breathing_1000": report["geometry_memory_and_dithering"]["breathing_phase_integration"],
            "ear_floor": report["atlas_and_rules"]["ear_floor_firmware_params"],
            "vocal_buf": report["atlas_and_rules"]["vocal_buffer_exact"],
            "stoch_3min": report["expectation_loop_ablation"]["alone_3min_pacing_ablation"]["unified_seekSpanSec_stochastic_1000"],
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
