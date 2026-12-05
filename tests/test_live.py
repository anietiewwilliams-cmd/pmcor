import json
import pmcor
from pmcor.live import LiveRun


def test_live_run_writes_and_computes(tmp_path):
    p = tmp_path / "run.json"
    r = LiveRun("test run", str(p), boundary=["reaction", "workup"])
    r.reactant("citronellol", g=3.13, formula="C10H20O")
    r.solvent("acetone", mL=40)
    r.stop(minutes=60)
    r.solvent("ethyl acetate", mL=30, stage="workup", role="extraction")
    r.product("rose oxide", g=1.85, formula="C10H18O", limiting_mmol=20)
    assert p.exists()
    rec = json.loads(p.read_text())
    assert rec["run_time_min"] == 60
    assert len(rec["materials"]) == 3
    assert r.metrics().pmi > 0
    assert r.metrics(["reaction"]).pmi < r.metrics(["reaction", "workup"]).pmi
    assert "PMI" in r.report()


def test_live_energy_takes_run_time(tmp_path):
    r = LiveRun("e", str(tmp_path / "e.json"))
    r.energy("LED", W=50)
    r.stop(minutes=120)
    assert r.rec["energy"][0]["duration_h"] == 2.0


def test_material_needs_exactly_one_amount(tmp_path):
    r = LiveRun("x", str(tmp_path / "x.json"))
    try:
        r.material("thing", g=1, mL=1)
    except ValueError:
        return
    raise AssertionError("expected ValueError")
