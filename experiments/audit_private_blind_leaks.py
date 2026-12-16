#!/usr/bin/env python3
"""Repository-only private blind-leak audit (NEVER bundled inside the anonymized ZIP).

Checks both generic path/PDF-metadata leaks and author/institution/handle tokens across:
  - Every raw byte and decompressed zlib FlateDecode stream of blind PDFs & figures,
  - Every member of the anonymized reproducibility ZIP (ZERO file exclusions!).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
import zlib
from pathlib import Path

import pymupdf

REPO = Path(__file__).resolve().parent.parent

PRIVATE_LEAK_PAT = re.compile(
    rb"PTEX\.FileName|/Users/|/home/|sxhfut|Xiao\s*Sun|X\.\s*Sun|MAC-Lab|HFUT|Hefei|@hfut|github\.com/sxhfut",
    re.I,
)


def scan_bytes(data: bytes) -> list[str]:
    return sorted({h.decode("utf-8", "ignore") for h in PRIVATE_LEAK_PAT.findall(data)})


def scan_pdf(pdf_path: Path) -> dict:
    raw_hits = scan_bytes(pdf_path.read_bytes())
    doc = pymupdf.open(pdf_path)
    zlib_hits: set[str] = set()
    streams = 0
    for xref in range(1, doc.xref_length()):
        if doc.xref_is_stream(xref):
            streams += 1
            try:
                dec = zlib.decompress(doc.xref_stream_raw(xref))
                zlib_hits.update(scan_bytes(dec))
            except Exception:
                pass
    return {
        "file": str(pdf_path.relative_to(REPO)) if pdf_path.is_relative_to(REPO) else str(pdf_path),
        "pages": len(doc),
        "streams_checked": streams,
        "raw_hits": raw_hits,
        "zlib_hits": sorted(zlib_hits),
    }


def scan_zip(zip_path: Path) -> dict:
    leaks: dict[str, list[str]] = {}
    members = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            members += 1
            data = zf.read(info.filename)
            hits = set(scan_bytes(data))
            if info.filename.lower().endswith(".pdf"):
                doc = pymupdf.open(stream=data, filetype="pdf")
                for xref in range(1, doc.xref_length()):
                    if doc.xref_is_stream(xref):
                        try:
                            dec = zlib.decompress(doc.xref_stream_raw(xref))
                            hits.update(scan_bytes(dec))
                        except Exception:
                            pass
            if hits:
                leaks[info.filename] = sorted(hits)
    return {
        "zip": str(zip_path.relative_to(REPO)) if zip_path.is_relative_to(REPO) else str(zip_path),
        "members_scanned": members,
        "exclusions": 0,
        "leaks": leaks,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=Path, default=REPO / "submission_ready" / "THMS_ANONYMIZED_REPRO_PACKAGE.zip")
    args = ap.parse_args()

    pdf_targets = [
        REPO / "manuscript" / "journal_thms" / "main_blind.pdf",
        REPO / "manuscript" / "journal_thms" / "supplemental_blind.pdf",
        REPO / "manuscript" / "conference_chi_uist_hri" / "main_blind.pdf",
        REPO / "submission_ready" / "Journal_THMS_BLIND_SUBMISSION.pdf",
        REPO / "submission_ready" / "Journal_THMS_SUPPLEMENTAL_MATERIAL_BLIND.pdf",
        REPO / "submission_ready" / "Conf_HRI_Phase2_Companion_BLIND.pdf",
        *sorted((REPO / "manuscript" / "figures").glob("*.pdf")),
    ]
    pdf_reports = [scan_pdf(p) for p in pdf_targets if p.exists()]
    pdf_failures = [r for r in pdf_reports if r["raw_hits"] or r["zlib_hits"]]

    zip_report = scan_zip(args.zip) if args.zip.exists() else {"missing": True, "leaks": {"zip": ["missing"]}}

    out = {
        "status": "PASS_ZERO_LEAKS" if (not pdf_failures and not zip_report.get("leaks")) else "FAIL_LEAKS_DETECTED",
        "pdfs_scanned": len(pdf_reports),
        "pdf_failures": pdf_failures,
        "zip_report": zip_report,
    }
    print(json.dumps(out, indent=2))
    return 0 if out["status"] == "PASS_ZERO_LEAKS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
