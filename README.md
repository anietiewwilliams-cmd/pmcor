# pmcor

[![tests](https://github.com/anietiewwilliams-cmd/pmcor/actions/workflows/tests.yml/badge.svg)](https://github.com/anietiewwilliams-cmd/pmcor/actions/workflows/tests.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/anietiewwilliams-cmd/pmcor/blob/main/notebooks/pmcor_demo.ipynb)

**Plan → Measure → Compute → Optimize & Report.** Boundary-aware green metrics for flow (and batch) chemistry records.

`pmcor` turns a plain JSON record of a process (inputs by stage, pumped streams, product, energy) into PMI, E-factor (by waste class), solvent intensity with CHEM21 class, energy intensity, atom economy and RME. It also flags the accounting choices that most often decide a batch-versus-flow verdict by accident:

- **Asymmetric boundaries.** One route includes workup and the other does not.
- **Stages declared but empty.** "No workup required" is asserted, not shown.
- **Assay yields used as isolated mass.** This gives a lower-bound PMI.
- **Energy from residence time instead of operating time.** Common in flow.
- **Assumed quantities and nameplate power.** These are surfaced, not hidden.

## Three ways to run it

| Option | What you need | How |
|---|---|---|
| In the browser | Nothing installed; Python runs locally in the browser (WebAssembly) | Open the **[pmcor browser version](https://anietiewwilliams-cmd.github.io/pmcor/lab/index.html?path=pmcor_demo.ipynb)** |
| Google Colab | A Google account | Click the Colab badge above |
| Locally | Python 3.9 or newer | `pip install "pmcor @ git+https://github.com/anietiewwilliams-cmd/pmcor@v0.2.1"` |

pmcor uses only the Python standard library. It has **no third-party runtime dependencies**, so updates to other packages cannot break it. Tests run monthly on Python 3.9–3.13 on Linux, macOS and Windows. Plotting in the example script is optional and uses matplotlib if present.

## Use

```bash
pmcor examples                                   # list the records shipped with pmcor
pmcor compute record.json --boundary reaction,workup
pmcor compare batch.json flow.json --boundary reaction,workup
pmcor scenarios batch.json flow.json             # the same pair under four boundaries
```

```python
import pmcor
flow  = pmcor.example("lit_prieschl_flow_esi")    # Prieschl et al., Green Chem. 2020
batch = pmcor.example("lit_prieschl_LAH_esi")
print(pmcor.summary(pmcor.compute(flow, ["reaction", "workup"]), flow))

ss = pmcor.boundary_scenarios(batch, flow)        # A, C (symmetric); B1, B2 (asymmetric)
for key, s in ss.scenarios.items():
    print(key, round(s.ratio, 2), s.favoured)     # ratio = batch PMI / flow PMI
print("reverses:", ss.reverses)                   # True: the boundary decides this comparison
```

## Record format

```json
{
  "name": "...", "mode": "batch | flow",
  "declared_boundary": ["reaction", "workup", "purification", "cleaning"],
  "materials": [
    {"name": "THF", "volume_mL": 10, "stage": "reaction", "role": "solvent"},
    {"name": "substrate", "formula": "C12H9F", "mmol": 1.0, "role": "reactant"},
    {"name": "silica gel", "mass_g": 10, "stage": "purification", "role": "stationary_phase"}
  ],
  "flow_streams": [
    {"name": "feed A", "flow_rate_mL_min": 0.12, "solvent": "THF",
     "solutes": [{"name": "substrate", "formula": "C12H9F", "conc_M": 0.05, "role": "reactant"}]}
  ],
  "run_basis": {"solute": "substrate", "mmol": 1.0},
  "product": {"formula": "C16H17N", "yield_pct": 80, "limiting_mmol": 1.0, "yield_type": "isolated | assay"},
  "ae_reactants": [{"formula": "C12H9F"}, {"formula": "C4H9N"}],
  "energy": [{"device": "sonicator", "power_W": 80, "duration_h": 4, "source": "metered | nameplate | assumed"}]
}
```

- **Amounts.** Each material can be given as `mass_g`, `mass_mg`, `volume_mL` (density looked up for common solvents and their abbreviations, e.g. MeOH, EtOAc, DCM), or `mmol` with `formula`/`mw`.
- **Flow streams.** Converted to masses as flow rate × operating time. The operating time comes from `run_time_min`, or from `run_basis`, the time needed to deliver *n* mmol of a named solute.
- **Literature values.** Values that cannot be recomputed can be entered under `"reported"` (optionally with `"pmi_by_stage"`) and are flagged as such.

## Reproducing the article

This repository accompanies A. W. Williams, F. M. Wariri and K. M. Gilmore, "Measuring the sustainability of flow chemistry: green metrics, system boundaries and a reporting standard" (*Green Chem.*, submitted).

```bash
python scripts/independent_casestudies.py   # Table 2 (validation) and Fig. 6 (boundary scenarios)
python -m pytest -q
```

## Recording a process as it runs

`LiveRun` is meant to be called from the script that drives the pumps, so that the
record is written while the experiment happens rather than reassembled from a notebook
afterwards. It writes to disk after every call, so an interrupted run loses nothing.

```python
from pmcor.live import LiveRun

run = LiveRun("citronellol photooxidation", "live_citronellol.json",
              boundary=["reaction", "workup", "purification"])
run.reactant("citronellol", g=3.13, formula="C10H20O")
run.catalyst("TPP", mg=31)
run.solvent("acetone", mL=40)
run.energy("427 nm LED", W=50)

run.start()                      # when the pumps reach steady state
...
run.stop()                       # fixes the operating time, and the lamp duration with it

run.solvent("ethyl acetate", mL=90, stage="workup", role="extraction")
run.product("rose oxide", g=1.85, formula="C10H18O", limiting_mmol=20)
print(run.report())
```

Charge the solution you prepared **or** log the pumped stream, not both; doing both
counts the solvent twice. See `scripts/live_run_template.py`.

Every worked example uses inventories transcribed from the ESI of the cited peer-reviewed studies. The literature analysis (the metrics-gap survey) is in [`literature_analysis/`](literature_analysis/README.md).

## Scope and limits

- Mass-based metrics are gate-to-gate within the declared stages. `pmcor` is not an LCA tool. Its records are meant to serve as the inventory for one.
- Convergent routes and recycle loops are not modelled explicitly; multistep processes are entered as stages. Start-up, shutdown and cleaning are counted only when entered as stages.
- Energy intensity at laboratory scale reflects the equipment, not the chemistry. Compare within one platform, and report the source (metered or nameplate).
- CHEM21 rankings are the final categories from Prat et al., *Green Chem.*, 2016, **18**, 288. Override `chem21` for anything not listed.

## Licence and citation

Code: MIT licence (see `LICENSE`). Data files in `literature_analysis/data/`: CC BY 4.0.
If you use pmcor, please cite the article above and the archived software (see `CITATION.cff`).
