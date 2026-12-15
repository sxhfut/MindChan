#!/usr/bin/env python3
"""Executable BibTeX & DOI Verification Tool (Online OpenAlex + Offline Clean-Room Mode).

Usage:
  # Populate per-entry verification ledger via OpenAlex API:
  python3 experiments/verify_bib.py --online --write-ledger

  # Offline verification inside clean-room reproducibility archive:
  python3 experiments/verify_bib.py --offline --tex manuscript/journal_thms/main_blind.tex \
      --bib manuscript/journal_thms/references.bib
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
LEDGER_PATH = REPO_ROOT / "results" / "bib_verification_ledger.json"


def parse_bib(bib_path: Path) -> list[dict[str, str]]:
    txt = bib_path.read_text(encoding="utf-8")
    raw_entries = re.split(r"(?=@\w+\{)", txt)
    entries = []
    for raw in raw_entries:
        m_head = re.match(r"@(\w+)\{([^,]+),", raw.strip())
        if not m_head:
            continue
        etype, key = m_head.group(1).lower(), m_head.group(2).strip()
        rec: dict[str, str] = {"type": etype, "key": key}
        for field in ("title", "author", "year", "doi", "journal", "booktitle", "publisher"):
            m = re.search(rf"\b{field}\s*=\s*\{{((?:[^{{}}]|\{{[^{{}}]*\}})*)\}}", raw, re.I)
            if m:
                rec[field] = re.sub(r"\s+", " ", m.group(1)).strip()
        entries.append(rec)
    return entries


def extract_tex_citations(tex_path: Path) -> tuple[set[str], list[str]]:
    txt = tex_path.read_text(encoding="utf-8")
    # Strip comments
    txt = re.sub(r"(?<!\\)%.*$", "", txt, flags=re.M)
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", txt, re.S)
    abs_cites = re.findall(r"\\cite\w*\{([^}]+)\}", m_abs.group(1)) if m_abs else []
    all_cites: set[str] = set()
    for grp in re.findall(r"\\cite\w*(?:\[[^\]]*\])*\{([^}]+)\}", txt):
        for k in grp.split(","):
            ks = k.strip()
            if ks:
                all_cites.add(ks)
    return all_cites, abs_cites


def verify_doi_openalex(doi: str) -> dict[str, Any]:
    url = f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}"
    req = urllib.request.Request(url, headers={"User-Agent": "BibVerifier/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            m = json.loads(r.read().decode("utf-8"))
        return {
            "status": "VERIFIED_OPENALEX",
            "doi": doi,
            "api_title": m.get("display_name", ""),
            "api_year": m.get("publication_year"),
            "n_authors": len(m.get("authorships", [])),
        }
    except Exception as e:
        return {"status": "ERROR", "doi": doi, "error": str(e)}


def _norm_title(s: str) -> str:
    s = re.sub(r"[{}]", "", s or "")
    s = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    return s


def _titles_aligned(bib_title: str, api_title: str) -> bool:
    nb, na = _norm_title(bib_title), _norm_title(api_title)
    if not nb or not na:
        return False
    if nb == na:
        return True
    tb, ta = set(nb.split()), set(na.split())
    jaccard = len(tb & ta) / max(1, len(tb | ta))
    return jaccard >= 0.85


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--online", action="store_true")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--write-ledger", action="store_true")
    ap.add_argument("--tex", type=Path, default=None)
    ap.add_argument("--bib", type=Path, default=None)
    args = ap.parse_args()

    if args.online and args.write_ledger:
        bib_files = [
            REPO_ROOT / "manuscript" / "journal_thms" / "references.bib",
            REPO_ROOT / "manuscript" / "conference_chi_uist_hri" / "references.bib",
        ]
        all_by_key: dict[str, dict[str, str]] = {}
        for bf in bib_files:
            for e in parse_bib(bf):
                all_by_key[e["key"]] = e
        ledger: dict[str, Any] = {"n_entries": len(all_by_key), "entries": {}}
        for key, e in sorted(all_by_key.items()):
            doi = e.get("doi", "")
            res = verify_doi_openalex(doi) if doi else {"status": "MISSING_DOI"}
            ledger["entries"][key] = {
                "bib_title": e.get("title", ""),
                "bib_year": e.get("year", ""),
                "doi": doi,
                **res,
            }
            time.sleep(0.08)
        LEDGER_PATH.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        ok = sum(1 for v in ledger["entries"].values() if v["status"] == "VERIFIED_OPENALEX")
        print(f"Wrote {LEDGER_PATH}: {ok}/{len(all_by_key)} verified via OpenAlex.")
        return 0 if ok == len(all_by_key) else 1

    if args.offline:
        if not args.bib or not args.bib.exists():
            print("FAIL: --bib path required", file=sys.stderr)
            return 2
        entries = parse_bib(args.bib)
        keys = [e["key"] for e in entries]
        dups = [k for k in set(keys) if keys.count(k) > 1]
        ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8")) if LEDGER_PATH.exists() else {"entries": {}}
        unverified = []
        missing_doi = []
        title_mismatches = []
        for e in entries:
            if not e.get("doi"):
                missing_doi.append(e["key"])
            lrec = ledger["entries"].get(e["key"])
            if not lrec or lrec.get("doi") != e.get("doi") or lrec.get("status") != "VERIFIED_OPENALEX":
                unverified.append(e["key"])
            elif not _titles_aligned(e.get("title", ""), lrec.get("api_title", "")):
                title_mismatches.append({
                    "key": e["key"],
                    "bib_title": e.get("title", ""),
                    "api_title": lrec.get("api_title", ""),
                })
        missing_cites, unused_bib, abs_cites = [], [], []
        if args.tex and args.tex.exists():
            cited, abs_cites = extract_tex_citations(args.tex)
            key_set = set(keys)
            missing_cites = sorted(cited - key_set)
            unused_bib = sorted(key_set - cited)
        out = {
            "bib": str(args.bib),
            "n_entries": len(entries),
            "duplicates": dups,
            "missing_doi": missing_doi,
            "unverified_in_ledger": unverified,
            "title_mismatches": title_mismatches,
            "missing_cites": missing_cites,
            "unused_bib": unused_bib,
            "abstract_cites": abs_cites,
            "max_year": max(int(e["year"]) for e in entries if e.get("year", "").isdigit()),
        }
        print(json.dumps(out, indent=2))
        ok = not (dups or missing_doi or unverified or title_mismatches or missing_cites or unused_bib or abs_cites)
        return 0 if ok else 1

    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
