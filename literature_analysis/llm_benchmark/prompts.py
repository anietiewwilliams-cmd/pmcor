"""Prompts and output schema for the LLM extraction benchmark (Referee 2, comment 5).

Two tasks, matching the hand labels used in the article:
  T1  full text: does the paper report a numerical green-metric value for the authors' own process?
  T2  abstract: does the abstract explicitly claim an advantage of the flow/continuous process over batch
      or conventional processing?
Every positive answer must quote verbatim evidence, which is checked against the source text.
"""

METRICS = ("process mass intensity (PMI), E-factor, mass intensity, solvent intensity, "
           "energy intensity or energy consumption per amount of product, carbon footprint or "
           "other life-cycle assessment result, atom economy, reaction mass efficiency, space-time yield")

SYSTEM = ("You are a careful annotator of chemistry papers. Answer only from the text provided. "
          "Reply with a single JSON object and nothing else.")

T1 = """Task: decide whether this excerpt of a flow-chemistry paper reports a NUMERICAL value of a green or
sustainability metric for the AUTHORS' OWN process. Metrics: {metrics}.

Count it only if a number is given for a process the authors ran or modelled in this paper.
Do NOT count: values quoted from other papers, values in the reference list, metrics named without a number,
yields, conversions, selectivities or productivity alone.

Return JSON: {{"reports_value": true|false, "metric": "<name or null>", "value": "<number with unit or null>",
"evidence": "<exact sentence copied from the text, or null>"}}

Text:
<<<
{text}
>>>"""

T2 = """Task: decide whether this ABSTRACT explicitly claims that the flow / continuous process is better than
batch or conventional processing (for example higher yield, shorter time, safer, greener, less solvent,
easier scale-up), as a comparison stated by the authors.

Do NOT count: generic praise of flow chemistry without a comparison to batch or conventional methods,
improvements attributed only to a new catalyst or reagent, or comparisons between flow conditions.

Return JSON: {{"claims_advantage": true|false, "evidence": "<exact phrase copied from the abstract, or null>"}}

Abstract:
<<<
{text}
>>>"""


def t1(text: str) -> str:
    return T1.format(metrics=METRICS, text=text)


def t2(text: str) -> str:
    return T2.format(text=text)
