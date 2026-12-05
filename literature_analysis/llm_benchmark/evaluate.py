"""Score keyword rules and LLM extractions against the human gold standard.

  python evaluate.py --gold gold.csv [--llm llm_<model>.csv ...]

gold.csv columns: DOI, gold_value (Y/N, full text incl. SI), gold_claim (Y/N, abstract)
Rule outputs are read from ../data (fulltext_flags.csv, hand_labels_134.csv).
Reports precision, recall, F1 and Cohen's kappa with 95% Wilson intervals.
"""
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def score(pred: dict, gold: dict) -> dict:
    keys = [k for k in gold if k in pred]
    tp = sum(pred[k] and gold[k] for k in keys); fp = sum(pred[k] and not gold[k] for k in keys)
    fn = sum(not pred[k] and gold[k] for k in keys); tn = len(keys) - tp - fp - fn
    n = len(keys)
    po = (tp + tn) / n if n else float("nan")
    pe = (((tp + fp) * (tp + fn)) + ((fn + tn) * (fp + tn))) / (n * n) if n else float("nan")
    kappa = (po - pe) / (1 - pe) if n and pe != 1 else float("nan")
    prec, rec = wilson(tp, tp + fp), wilson(tp, tp + fn)
    f1 = 2 * prec[0] * rec[0] / (prec[0] + rec[0]) if (tp and prec[0] + rec[0]) else 0.0
    return {"n": n, "TP": tp, "FP": fp, "FN": fn, "TN": tn, "precision": prec, "recall": rec, "F1": f1, "kappa": kappa}


def fmt(s: dict) -> str:
    p, r = s["precision"], s["recall"]
    return (f"n={s['n']:<4} TP {s['TP']:<3} FP {s['FP']:<3} FN {s['FN']:<3} TN {s['TN']:<4} "
            f"precision {p[0]:.2f} ({p[1]:.2f}-{p[2]:.2f})  recall {r[0]:.2f} ({r[1]:.2f}-{r[2]:.2f})  "
            f"F1 {s['F1']:.2f}  kappa {s['kappa']:.2f}")


def yn(v) -> bool:
    return str(v).strip().upper() in {"Y", "YES", "TRUE", "1"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", required=True); ap.add_argument("--llm", nargs="*", default=[])
    a = ap.parse_args()
    g = list(csv.DictReader(open(a.gold, encoding="utf-8")))
    gold_value = {r["DOI"].lower(): yn(r["gold_value"]) for r in g if r.get("gold_value", "").strip()}
    gold_claim = {r["DOI"].lower(): yn(r["gold_claim"]) for r in g if r.get("gold_claim", "").strip()}

    rules_value = {r["DOI_norm"].lower(): yn(r["quantifies_any_metric_fulltext"])
                   for r in csv.DictReader(open(DATA / "fulltext_flags.csv", encoding="utf-8"))}
    rules_claim = {r["DOI"].lower(): r["rule_flag"] == "improvement"
                   for r in csv.DictReader(open(DATA / "hand_labels_134.csv", encoding="utf-8"))}

    print("T1  numerical green-metric value for own process (full text)")
    if gold_value:
        print("  keyword rules  ", fmt(score(rules_value, gold_value)))
    print("T2  explicit claim of advantage over batch (abstract)")
    if gold_claim:
        print("  keyword rules  ", fmt(score(rules_claim, gold_claim)))
    for path in a.llm:
        L = list(csv.DictReader(open(path, encoding="utf-8")))
        name = L[0].get("model", Path(path).stem)
        if gold_value:
            print(f"T1 {name:<14}", fmt(score({r['DOI'].lower(): yn(r['llm_value']) for r in L}, gold_value)))
        if gold_claim:
            print(f"T2 {name:<14}", fmt(score({r['DOI'].lower(): yn(r['llm_claim']) for r in L}, gold_claim)))
        unv = sum(yn(r["llm_value"]) and not yn(r["value_evidence_found"]) for r in L)
        print(f"   {name}: {unv} positive value answers whose evidence quote was not found in the text")


if __name__ == "__main__":
    main()
