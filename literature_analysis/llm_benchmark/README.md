# Benchmark: keyword rules versus an LLM (Referee 2, comment 5)

Compares the transparent keyword rules used in the article with LLM-based extraction, both scored against human labels.

## Tasks

| Task | Input | Question | Positive class |
|---|---|---|---|
| T1 | full text + SI, reference lists removed | Does the paper report a numerical green-metric value for the authors' own process? | value for own process |
| T2 | abstract | Does the abstract explicitly claim an advantage of flow over batch or conventional processing? | explicit comparative claim |

Both tasks match the hand labels already used in the article (Fig. 3c), so the benchmark tests the same quantities the conclusions rest on.

## Gold standard

1. Run the rules (already done, `../data`) and at least one LLM (`run_llm.py`).
2. `make_gold_sheet.py` lists every paper flagged by either method, plus a random 25% of the remaining papers, so that misses by both methods can be estimated.
3. Two readers label the sheet independently (T1 needs the SI). Disagreements are resolved by discussion, and inter-reader kappa is reported.
4. `evaluate.py` reports precision, recall, F1 and kappa with 95% Wilson intervals.

T1 has few positives (3 of 134 in the current set), so its intervals will be wide. Report them as they are; the point of the benchmark is whether an LLM finds values the rules miss, especially in the SI.

## Model and settings

- Preferred: an open-weights instruction model served locally through an OpenAI-compatible endpoint (for example Ollama), so the exact model can be re-run and no text leaves the machine. Record the model name, tag and file hash.
- Optional: one hosted model, with its dated version string recorded.
- Temperature 0, fixed seed, one call per chunk, JSON output, the prompts in `prompts.py` unchanged.
- Every positive answer must quote evidence. `run_llm.py` checks the quote against the source, and `evaluate.py` reports positives whose quote is not found (a hallucination check).
- Use personal accounts and hardware for this work.

## Run

```bash
python run_llm.py --base-url http://localhost:11434/v1 --model <tag> --texts ../txt --abstracts abstracts.csv --out llm_<tag>.csv
python make_gold_sheet.py --fulltexts fulltext_dois.csv --llm llm_<tag>.csv --out gold_to_label.csv
python evaluate.py --gold gold.csv --llm llm_<tag>.csv
```

Baseline already available (T2, keyword rule on metadata versus the 134 hand labels): precision 0.25 (0.18–0.35), recall 0.75 (0.58–0.87), kappa 0.03. The rule was designed to be inclusive, which is why the paired analysis in the article rests on hand labels.
