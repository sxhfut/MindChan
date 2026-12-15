# R4 Final Sign-Off — MindChan

**Verdict: Reproducibility certified. Scientific submission sign-off withheld.**

[Read the complete R4 forensic review report](review-stage/EXTERNAL_GPT63_ASTRA_REVIEW_R4.md)

## Score trajectory

| Track | R1 | R2 | R3 | R4 | Recommendation |
|---|---:|---:|---:|---:|---|
| IEEE THMS | 3.5 | 5.5 | 6.5 | **7.2** | Major revision |
| ACM/IEEE HRI | 2.5 | 4.0 | 4.5 | **5.0** | Hold for Phase 2 |

## Executed verification

| Check | Result |
|---|---|
| Four principal verification scripts | PASS |
| Classifier mutations | 25/25 |
| Generated macros | 217/217 |
| Canonical numerical cells | 99/99 |
| Both loneliness estimands and snap accounting | PASS |
| ZIP manifest | 47/47 |
| Blind-leak scan | 48 members, 13 PDFs, zero exclusions, zero detected leaks |
| Physical clean-room compilation | 10 pages, zero warnings, zero overfull boxes |
| All four R3 HRI regression attacks | Correctly rejected |

## Remaining blockers

- **Semantic validity.** Fourteen disagreements remain unresolved. Additional contradictory responses still receive passing classifications.
- **Wire validity.** An undocumented nonempty-reply requirement changes four 3B classifications.
- **Ledger integrity.** A deliberately incorrect subgroup estimate passed strict verification after refreshing its checksum.
- **HRI provenance.** Changing one synthetic rating caused the analyzer to classify archived synthetic data as biological human data.
- **Numerical consistency.** The HRI manuscript retains a 644 versus 645 ms discrepancy, alongside stale release documentation.

**Primary recommendation:** Finish the targeted scientific corrections and submit THMS first. Reserve HRI for the approved physical study.

The frozen commit remains `76b4f29`. All tracked files are unchanged. The requested R4 report is the sole untracked file, and both temporary verification directories have been removed.