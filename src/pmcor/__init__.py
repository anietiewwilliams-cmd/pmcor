"""pmcor — Plan, Measure, Compute, Optimize & Report green metrics for flow chemistry.

Turns a machine-readable process record (materials by stage, flow streams,
product, energy) into PMI, E-factor, solvent intensity, energy intensity,
atom economy and RME, with boundary-aware batch/flow comparison and audit
flags for the most common accounting errors.
"""
from .chem import molar_mass, solvent
from .metrics import Comparison, Result, card, compare, completeness, compute
from .record import FlowStream, Material, Process, load, load_many
from .optimize import pareto, sweep
from .report import markdown_table, summary
from .live import LiveRun
from .scenarios import Scenario, ScenarioSet, boundary_scenarios

__version__ = "0.2.1"
__all__ = [
    "molar_mass", "solvent", "compute", "compare", "card", "completeness", "Result",
    "Comparison", "Process", "Material", "FlowStream", "load", "load_many",
    "markdown_table", "summary", "sweep", "pareto",
    "boundary_scenarios", "Scenario", "ScenarioSet", "example", "list_examples", "LiveRun",
]


def list_examples():
    """Names of the example records shipped with pmcor."""
    from importlib.resources import files
    return sorted(p.name[:-5] for p in files("pmcor").joinpath("examples").iterdir() if p.name.endswith(".json"))


def example(name: str) -> "Process":
    """Load a shipped example record by name, e.g. ``pmcor.example("lit_prieschl_flow_esi")``."""
    import json as _json
    from importlib.resources import files
    fname = name if name.endswith(".json") else name + ".json"
    text = files("pmcor").joinpath("examples", fname).read_text(encoding="utf-8")
    return Process.from_dict(_json.loads(text))
