"""Record a process while it runs.

Built for a pump-control script: open a run, log each material as it is used,
close with the isolated product. The record is written to disk after every
call, so a crash or a power cut loses nothing.

    from pmcor.live import LiveRun

    run = LiveRun("citronellol photooxidation", "live_citronellol.json",
                  mode="flow", boundary=["reaction", "workup", "purification"])
    run.reactant("citronellol", g=3.13, formula="C10H20O")
    run.catalyst("TPP", mg=31)
    run.solvent("acetone", mL=40)
    run.stream("feed A", mL_min=0.5, solvent="acetone")   # from the pump setting
    run.start()                                            # clock starts
    ...
    run.stop()                                             # operating time fixed
    run.solvent("ethyl acetate", mL=90, stage="workup", role="extraction")
    run.product("rose oxide", g=1.85, formula="C10H18O", limiting_mmol=20)
    print(run.report())

Every method returns the run, so calls can be chained. Nothing here talks to
hardware: pass the numbers the control script already has.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Optional

from .metrics import compute
from .record import Process
from .report import summary

__all__ = ["LiveRun"]


class LiveRun:
    """A process record that is filled in as the experiment proceeds."""

    def __init__(
        self,
        name: str,
        path: str = "live_record.json",
        mode: str = "flow",
        boundary: Optional[list] = None,
        source: str = "",
    ):
        self.path = Path(path)
        self._t0: Optional[float] = None
        self.rec: dict = {
            "name": name,
            "mode": mode,
            "declared_boundary": list(boundary or ["reaction", "workup"]),
            "source": source or "Live record written during the experiment.",
            "materials": [],
            "flow_streams": [],
            "energy": [],
            "notes": [],
        }
        self._save()

    # ---------------------------------------------------------------- inputs
    def material(
        self,
        name: str,
        g: Optional[float] = None,
        mg: Optional[float] = None,
        mL: Optional[float] = None,
        mmol: Optional[float] = None,
        role: str = "reagent",
        stage: str = "reaction",
        formula: Optional[str] = None,
        density: Optional[float] = None,
        is_water: bool = False,
        assumed: bool = False,
        note: str = "",
    ) -> "LiveRun":
        """Log one material. Give exactly one of g, mg, mL or mmol."""
        given = [x for x in (g, mg, mL, mmol) if x is not None]
        if len(given) != 1:
            raise ValueError("give exactly one of g, mg, mL, mmol")
        m: dict = {"name": name, "role": role, "stage": stage}
        if g is not None:
            m["mass_g"] = g
        if mg is not None:
            m["mass_mg"] = mg
        if mL is not None:
            m["volume_mL"] = mL
        if mmol is not None:
            m["mmol"] = mmol
        for k, v in (
            ("formula", formula),
            ("density", density),
            ("note", note or None),
        ):
            if v is not None:
                m[k] = v
        if is_water:
            m["is_water"] = True
        if assumed:
            m["assumed"] = True
        self.rec["materials"].append(m)
        return self._save()

    def reactant(self, name, **kw) -> "LiveRun":
        return self.material(name, role="reactant", **kw)

    def reagent(self, name, **kw) -> "LiveRun":
        return self.material(name, role="reagent", **kw)

    def catalyst(self, name, **kw) -> "LiveRun":
        return self.material(name, role="catalyst", **kw)

    def solvent(self, name, stage: str = "reaction", role: str = "solvent", **kw) -> "LiveRun":
        return self.material(name, role=role, stage=stage, **kw)

    def stream(
        self,
        name: str,
        mL_min: float,
        solvent: str,
        solutes: Optional[list] = None,
        role: str = "solvent",
    ) -> "LiveRun":
        """Log a pumped stream from its set point. Mass is flow rate x operating time."""
        self.rec["flow_streams"].append(
            {
                "name": name,
                "flow_rate_mL_min": mL_min,
                "solvent": solvent,
                "solutes": list(solutes or []),
                "role": role,
            }
        )
        return self._save()

    def energy(self, device: str, W: float, h: Optional[float] = None, source: str = "metered") -> "LiveRun":
        """Log a power draw. Omit h to use the run's own operating time."""
        self.rec["energy"].append(
            {"device": device, "power_W": W, "duration_h": h, "source": source}
        )
        return self._save()

    def note(self, text: str) -> "LiveRun":
        self.rec["notes"].append(text)
        return self._save()

    # ------------------------------------------------------------- the clock
    def start(self) -> "LiveRun":
        """Start the operating clock. Call it when the pumps reach steady state."""
        self._t0 = time.time()
        self.rec["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        return self._save()

    def stop(self, minutes: Optional[float] = None) -> "LiveRun":
        """Stop the clock, or set the operating time directly with minutes=..."""
        if minutes is None:
            if self._t0 is None:
                raise RuntimeError("start() was never called; pass minutes=")
            minutes = round((time.time() - self._t0) / 60.0, 2)
        self.rec["run_time_min"] = minutes
        for e in self.rec["energy"]:
            if e.get("duration_h") is None:
                e["duration_h"] = round(minutes / 60.0, 4)
        return self._save()

    # ------------------------------------------------------------- the close
    def product(
        self,
        name: str,
        g: Optional[float] = None,
        mg: Optional[float] = None,
        formula: Optional[str] = None,
        limiting_mmol: Optional[float] = None,
        yield_type: str = "isolated",
    ) -> "LiveRun":
        p: dict = {"name": name, "yield_type": yield_type}
        if g is not None:
            p["mass_g"] = g
        if mg is not None:
            p["mass_mg"] = mg
        if formula:
            p["formula"] = formula
        if limiting_mmol is not None:
            p["limiting_mmol"] = limiting_mmol
        self.rec["product"] = p
        return self._save()

    # ------------------------------------------------------------- the output
    def process(self) -> Process:
        return Process.from_dict(json.loads(json.dumps(self.rec)))

    def metrics(self, boundary: Optional[list] = None):
        return compute(self.process(), boundary or self.rec["declared_boundary"])

    def report(self, boundary: Optional[list] = None) -> str:
        p = self.process()
        return summary(compute(p, boundary or self.rec["declared_boundary"]), p)

    def pmi_so_far(self) -> Optional[float]:
        """PMI on the stages logged so far, or None before a product is set."""
        if "product" not in self.rec:
            return None
        return self.metrics().pmi

    # ------------------------------------------------------------- internals
    def _save(self) -> "LiveRun":
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(self.rec, indent=2), encoding="utf-8")
        tmp.replace(self.path)
        return self

    def __repr__(self) -> str:
        return f"<LiveRun {self.rec['name']!r} materials={len(self.rec['materials'])} path={self.path}>"
