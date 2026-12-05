"""Build the annotation sheet for the gold standard.

Two readers independently label every paper flagged by the rules OR by any LLM run, plus a
random 25% of the remaining papers (to estimate what both methods miss). Disagreements are
resolved by discussion; inter-reader agreement (kappa) is reported.

  python make_gold_sheet.py --fulltexts <list of DOIs with full text> [--llm llm_*.csv] --out gold_to_label.csv
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fulltexts", required=True, help="CSV with a DOI column: papers with full text + SI")
    ap.add_argument("--llm", nargs="*", default=[]); ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261201)
    a = ap.parse_args()
    dois = [r["DOI"].lower() for r in csv.DictReader(open(a.fulltexts, encoding="utf-8"))]
    flagged = {r["DOI_norm"].lower() for r in csv.DictReader(open(DATA / "fulltext_flags.csv", encoding="utf-8"))
               if r["quantifies_any_metric_fulltext"] == "True" or r["mentions_metrics_terms_fulltext"] == "True"}
    for p in a.llm:
        flagged |= {r["DOI"].lower() for r in csv.DictReader(open(p, encoding="utf-8")) if r["llm_value"] == "True"}
    rest = [d for d in dois if d not in flagged]
    random.Random(a.seed).shuffle(rest)
    sample = rest[: max(1, round(0.25 * len(rest)))]
    rows = [{"DOI": d, "why_selected": "flagged" if d in flagged else "random check",
             "reader": "", "gold_value": "", "metric_and_value": "", "location (main/SI, page)": "", "gold_claim": "", "notes": ""}
            for d in sorted(set(d for d in dois if d in flagged)) + sample]
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} papers to label ({len(rows) - len(sample)} flagged, {len(sample)} random checks)")


if __name__ == "__main__":
    main()
