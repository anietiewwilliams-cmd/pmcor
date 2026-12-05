"""Boundary scenarios for a batch-versus-flow comparison.

Evaluates the same pair of records under four system boundaries:

  A   reaction step only, both routes            (symmetric)
  C   reaction step + post-reaction stages, both (symmetric)
  B1  post-reaction stages charged to batch only (asymmetric)
  B2  post-reaction stages charged to flow only  (asymmetric)

The ratio reported is batch PMI / flow PMI, so values above 1 favour flow.
Symmetric scenarios are the defensible comparisons; the asymmetric ones show
how far an undeclared or one-sided boundary can move the conclusion.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .metrics import compute
from .record import Process

POST_STAGES = ["workup", "purification"]


@dataclass
class Scenario:
    key: str
    description: str
    batch_boundary: List[str]
    flow_boundary: List[str]
    batch_pmi: float
    flow_pmi: float

    @property
    def ratio(self) -> float:
        """Batch PMI / flow PMI (> 1 favours flow)."""
        return self.batch_pmi / self.flow_pmi

    @property
    def symmetric(self) -> bool:
        return set(self.batch_boundary) == set(self.flow_boundary)

    @property
    def favoured(self) -> str:
        if abs(self.ratio - 1) < 0.05:
            return "equivalent"
        return "flow" if self.ratio > 1 else "batch"


@dataclass
class ScenarioSet:
    batch_name: str
    flow_name: str
    scenarios: Dict[str, Scenario] = field(default_factory=dict)

    @property
    def reverses(self) -> bool:
        """True if any boundary choice changes which route is favoured."""
        fav = {s.favoured for s in self.scenarios.values() if s.favoured != "equivalent"}
        return len(fav) > 1

    @property
    def max_shift(self) -> float:
        """Largest factor by which an asymmetric boundary moves the ratio away from scenario C."""
        ref = self.scenarios["C"].ratio
        shifts = [max(s.ratio / ref, ref / s.ratio) for s in self.scenarios.values() if not s.symmetric]
        return max(shifts) if shifts else 1.0

    def rows(self) -> List[dict]:
        return [{"scenario": s.key, "description": s.description,
                 "batch_boundary": "+".join(s.batch_boundary), "flow_boundary": "+".join(s.flow_boundary),
                 "batch_pmi": s.batch_pmi, "flow_pmi": s.flow_pmi, "ratio_batch_over_flow": s.ratio,
                 "favoured": s.favoured, "symmetric": s.symmetric} for s in self.scenarios.values()]


def boundary_scenarios(batch: Process, flow: Process, post: Optional[List[str]] = None) -> ScenarioSet:
    """Evaluate a batch and a flow record under scenarios A, C, B1 and B2.

    ``post`` lists the post-reaction stages (default: workup and purification).
    Records entered as reported values are supported when they give PMI by stage.
    """
    post = list(post or POST_STAGES)
    rxn, full = ["reaction"], ["reaction"] + post
    pmi = lambda p, b: compute(p, b).pmi  # noqa: E731
    spec = [("A", "reaction step, both routes", rxn, rxn),
            ("C", "reaction + " + "/".join(post) + ", both routes", full, full),
            ("B1", "post-reaction stages charged to batch only", full, rxn),
            ("B2", "post-reaction stages charged to flow only", rxn, full)]
    out = ScenarioSet(batch.name, flow.name)
    for key, desc, bb, fb in spec:
        out.scenarios[key] = Scenario(key, desc, bb, fb, pmi(batch, bb), pmi(flow, fb))
    return out
