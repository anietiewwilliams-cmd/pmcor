from pathlib import Path

import pytest

import pmcor
from pmcor import compare, compute, load, molar_mass

EX = Path(pmcor.__file__).resolve().parent / "examples"


def test_molar_mass():
    assert molar_mass("C16H17N") == pytest.approx(223.32, abs=0.02)
    assert molar_mass("Ca(OH)2") == pytest.approx(74.09, abs=0.02)
    with pytest.raises(KeyError):
        molar_mass("Xx2")


def test_ch3_batch_reproduces_hand_calculation():
    # Optimised batch S_RN1 amination (Williams & Gilmore 2024); values computed by hand
    r = compute(load(EX / "ch3_srn1_batch.json"))
    assert r.pmi == pytest.approx(52.2, abs=0.1)
    assert r.e_factor == pytest.approx(51.2, abs=0.1)
    assert r.solvent_intensity == pytest.approx(49.8, abs=0.1)
    assert r.atom_economy == pytest.approx(91.8, abs=0.1)
    assert r.energy_intensity == pytest.approx(1791, rel=0.002)
    assert 100 * r.solvent_share == pytest.approx(95.3, abs=0.1)


def test_flow_stream_mass_from_rate_and_time():
    # Two pumped THF streams; operating time set by delivering 1 mmol of the limiting solute
    d = {"name": "f", "mode": "flow", "run_basis": {"solute": "A", "mmol": 1.0},
         "flow_streams": [
             {"name": "feed 1", "flow_rate_mL_min": 0.12, "solvent": "THF",
              "solutes": [{"name": "A", "mw": 172.2, "conc_M": 0.050, "role": "reactant"}]},
             {"name": "feed 2", "flow_rate_mL_min": 0.18, "solvent": "THF", "solutes": []}],
         "product": {"mw": 223.3, "yield_pct": 44, "limiting_mmol": 1.0, "yield_type": "assay"}}
    p = pmcor.Process.from_dict(d)
    assert p.run_time_min == pytest.approx(166.67, abs=0.01)
    thf = sum(m.mass_g for m in p.materials if m.role == "solvent")
    assert thf == pytest.approx(50.0 * 0.889, rel=1e-6)  # 20 + 30 mL


def test_boundary_changes_ratio_and_asymmetry_warns():
    b, f = load(EX / "lit_prieschl_LAH_esi.json"), load(EX / "lit_prieschl_flow_esi.json")
    b_rxn = b.with_extra("LAH reaction only", [], ["reaction"])
    cmp = compare(b_rxn, f)  # declared boundaries differ
    assert not cmp.symmetric and any("Asymmetric" in w for w in cmp.warnings)
    cmp2 = compare(b, f, ["reaction", "workup"])
    assert cmp2.symmetric
    assert cmp2.ratios["pmi"] > 1  # flow lower under the symmetric full boundary


def test_boundary_scenarios_reverse_prieschl_lah():
    ss = pmcor.boundary_scenarios(pmcor.example("lit_prieschl_LAH_esi"), pmcor.example("lit_prieschl_flow_esi"))
    r = {k: s.ratio for k, s in ss.scenarios.items()}
    assert r["A"] == pytest.approx(1.59, abs=0.02) and r["C"] == pytest.approx(3.35, abs=0.02)
    assert r["B1"] == pytest.approx(7.60, abs=0.05) and r["B2"] == pytest.approx(0.70, abs=0.02)
    assert ss.reverses and ss.scenarios["B2"].favoured == "batch"


def test_boundary_scenarios_robust_zielke():
    ss = pmcor.boundary_scenarios(pmcor.example("lit_zielke_hu331_batch"), pmcor.example("lit_zielke_hu331_flow_esi"))
    assert not ss.reverses
    assert all(s.favoured == "flow" for s in ss.scenarios.values())
    assert ss.max_shift == pytest.approx(3.5, abs=0.1)


def test_examples_ship_with_package():
    names = pmcor.list_examples()
    assert "lit_prieschl_flow_esi" in names and "ch3_srn1_flow" not in names


def test_residence_time_flag():
    d = {"name": "x", "mode": "flow", "run_time_min": 100,
         "flow_streams": [{"name": "s", "flow_rate_mL_min": 1, "solvent": "THF",
                           "solutes": [{"name": "A", "mw": 100, "conc_M": 0.1, "role": "reactant"}]}],
         "product": {"mass_g": 0.5, "mw": 100},
         "energy": [{"device": "lamp", "power_W": 50, "duration_min": 20}]}
    r = compute(pmcor.Process.from_dict(d))
    assert any("residence time is not run time" in f for f in r.flags)


def test_recycle_credit_reported_separately():
    d = {"name": "x", "materials": [{"name": "toluene", "volume_mL": 10, "recovered_fraction": 0.9},
                                     {"name": "A", "mass_g": 1, "role": "reactant"}],
         "product": {"mass_g": 0.5}}
    r = compute(pmcor.Process.from_dict(d))
    assert r.pmi == pytest.approx((8.67 + 1) / 0.5, rel=1e-3)
    assert r.pmi_recycle_credit == pytest.approx((0.867 + 1) / 0.5, rel=1e-3)


def test_pareto():
    pts = [{"a": 1, "b": 3}, {"a": 2, "b": 2}, {"a": 3, "b": 3}]
    assert pmcor.pareto(pts, ["a", "b"]) == pts[:2]


def test_reported_record():
    r = compute(load(EX / "lit_zielke_hu331_batch.json"))
    assert r.pmi == 787 and r.reported


def test_independent_literature_validation():
    # Prieschl et al. 2020 report reaction PMI 6, AE 78%, RME 75% (Table 3)
    r = compute(load(EX / "lit_prieschl_flow.json"))
    assert 5.5 <= r.pmi <= 6.6
    assert r.atom_economy == pytest.approx(78, abs=1)
    assert r.rme == pytest.approx(75, abs=1)


def test_pieber_gram_scale_from_esi():
    # Pieber et al. 2018 ESI section 7.5: 16 mmol, 1.637 g isolated
    r = compute(load(EX / "lit_pieber_smbr.json"))
    assert r.pmi == pytest.approx(74.6, abs=0.1)
    assert r.pmi_recycle_credit == pytest.approx(56.8, abs=0.1)


@pytest.mark.parametrize("rec,reported,tol", [
    ("lit_prieschl_flow_esi", (6, 8, 14), 0.06),
    ("lit_prieschl_LAH_esi", (10, 41, 52), 0.06),
    ("lit_prieschl_NaBH4_esi", (23, 110, 133), 0.06),
])
def test_prieschl_full_process_from_esi(rec, reported, tol):
    # Prieschl et al. 2020, Table 3 vs ESI Tables S5-S7 (reaction, work-up, total)
    r = compute(load(EX / f"{rec}.json"), ["reaction", "workup"])
    got = (r.pmi_by_stage["reaction"], r.pmi_by_stage["workup"], r.pmi)
    for g, rep in zip(got, reported):
        assert abs(g - rep) / rep <= tol + 0.5 / rep  # within 6% or reported rounding


def test_zielke_hu331_flow_from_esi():
    # Zielke et al. 2025, Table 5 entry 3: 10.1 / 27.9 / 37.9
    r = compute(load(EX / "lit_zielke_hu331_flow_esi.json"), ["reaction", "workup"])
    assert r.pmi_by_stage["reaction"] == pytest.approx(10.1, rel=0.05)
    assert r.pmi == pytest.approx(37.9, rel=0.10)


def test_solvent_aliases():
    assert pmcor.solvent("EtOAc").density == pytest.approx(0.902)
    assert pmcor.solvent("MeOH").chem21 == "Recommended"
    assert pmcor.solvent("DCM").chem21 == "Hazardous"
    assert pmcor.solvent("unknown solvent") is None
