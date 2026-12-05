"""Run an LLM over full texts (T1) and abstracts (T2) and save its answers.

Works with any OpenAI-compatible chat endpoint. Recommended for reproducibility:
an open-weights model served locally (e.g. with Ollama: base URL http://localhost:11434/v1),
so that the exact model can be re-run and no text leaves the machine.

  python run_llm.py --base-url http://localhost:11434/v1 --model <model-tag> \
      --texts ../txt --abstracts abstracts.csv --out llm_<model-tag>.csv

texts:      folder of plain-text full texts named <DOI with / replaced by _>.txt
            (main text + SI concatenated, reference lists removed, as produced by 03_fulltext.py)
abstracts:  CSV with columns DOI, Abstract
Settings are fixed for reproducibility: temperature 0, one call per chunk, JSON output.
Long texts are split into overlapping chunks; a paper is positive if any chunk is positive.
Evidence quotes are checked against the source text; positives with unmatched evidence are flagged.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import time
import urllib.request
from pathlib import Path

import prompts

CHUNK, OVERLAP = 24000, 1500   # characters; fits 8k-token-context models with room for the prompt


def chat(base_url: str, model: str, user: str, api_key: str = "none") -> str:
    body = json.dumps({"model": model, "temperature": 0, "seed": 0,
                       "messages": [{"role": "system", "content": prompts.SYSTEM},
                                    {"role": "user", "content": user}]}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def parse(reply: str) -> dict:
    m = re.search(r"\{.*\}", reply, re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        return {}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip().lower()


def chunks(text: str):
    i = 0
    while i < len(text):
        yield text[i:i + CHUNK]
        i += CHUNK - OVERLAP


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True); ap.add_argument("--model", required=True)
    ap.add_argument("--api-key", default="none"); ap.add_argument("--texts", required=True)
    ap.add_argument("--abstracts", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    abstracts = {r["DOI"].lower(): r["Abstract"] for r in csv.DictReader(open(a.abstracts, encoding="utf-8"))}
    rows = []
    for doi, abstract in abstracts.items():
        t0 = time.time()
        path = Path(a.texts) / (doi.replace("/", "_") + ".txt")
        full = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
        t1 = {"reports_value": False}
        for ch in chunks(full):
            r = parse(chat(a.base_url, a.model, prompts.t1(ch), a.api_key))
            if r.get("reports_value"):
                t1 = r
                break
        t2 = parse(chat(a.base_url, a.model, prompts.t2(abstract), a.api_key))
        rows.append({
            "DOI": doi, "has_fulltext": bool(full),
            "llm_value": bool(t1.get("reports_value")), "metric": t1.get("metric"), "value": t1.get("value"),
            "value_evidence": t1.get("evidence"),
            "value_evidence_found": bool(t1.get("evidence")) and norm(t1["evidence"])[:80] in norm(full),
            "llm_claim": bool(t2.get("claims_advantage")), "claim_evidence": t2.get("evidence"),
            "claim_evidence_found": bool(t2.get("evidence")) and norm(t2["evidence"])[:60] in norm(abstract),
            "seconds": round(time.time() - t0, 1), "model": a.model,
        })
        print(doi, rows[-1]["llm_value"], rows[-1]["llm_claim"])
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
