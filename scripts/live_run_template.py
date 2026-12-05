"""Template: record a flow photooxidation while it runs.

Copy this next to the pump-control script and fill in the numbers it already
has. Run it alongside the experiment, or import LiveRun into the control
script and call the same methods from the pump loop.
"""
from pmcor.live import LiveRun

run = LiveRun(
    "citronellol photooxidation, TPP / ambient air",
    "live_citronellol.json",
    mode="flow",
    boundary=["reaction", "workup", "purification"],
    source="Live record, UConn, December 2026.",
)

# --- charged before the run -------------------------------------------------
run.reactant("citronellol", g=3.13, formula="C10H20O")
run.catalyst("TPP", mg=31)
run.solvent("acetone", mL=40)
run.reactant("O2 (from ambient air)", g=0.77, note="oxygen consumed; N2 not charged")
run.energy("427 nm LED array", W=50)          # duration filled in by stop()

# --- the run ----------------------------------------------------------------
# Either charge the solution you made (above) OR log the pumped stream below
# and let pmcor work the mass out from flow rate x operating time. Doing both
# counts the solvent twice.
#   run.stream("feed A", mL_min=0.5, solvent="acetone")
run.start()
#   ... pumps running; the control script does its work here ...
run.stop(minutes=120)                          # or bare stop() to use the clock

# --- measured during workup -------------------------------------------------
run.material("sodium sulfite", g=5.04, stage="workup")
run.solvent("water", mL=50, stage="workup", is_water=True)
run.solvent("ethyl acetate", mL=90, stage="workup", role="extraction")
run.material("sodium sulfate", g=5.0, stage="workup", role="drying_agent")

# --- measured during purification -------------------------------------------
run.material("silica gel", g=60, stage="purification", role="stationary_phase")
run.solvent("hexane", mL=200, stage="purification", role="eluent")
run.solvent("ethyl acetate", mL=50, stage="purification", role="eluent")

# --- close ------------------------------------------------------------------
run.product("rose oxide", g=1.85, formula="C10H18O", limiting_mmol=20)

print(run.report())
print("reaction step only:", round(run.metrics(["reaction"]).pmi, 1))
