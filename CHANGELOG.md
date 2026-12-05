# Changelog

## 0.2.1

### Added
- `pmcor.LiveRun`: records a process while it runs, for a pump-control script to call. Materials are logged as they are used, the operating clock sets the energy duration, and the record is written to disk after every call.
- `scripts/live_run_template.py`: a template for recording a flow photooxidation as it proceeds.
- Example records for two live photooxidations (citronellol, dihydroartemisinic acid).

## 0.2.0 (for the resubmitted article)

### Added
- `boundary_scenarios()` and `pmcor scenarios`: evaluates a batch/flow pair under four boundaries (A and C symmetric; B1 and B2 asymmetric) and reports whether the favoured route reverses.
- `pmcor.example()`, `pmcor.list_examples()` and `pmcor examples`: example records now ship inside the package, so they work after `pip install`, in Colab and in the browser version.
- Solvent abbreviations (MeOH, EtOAc, DCM, MeCN, Et2O and others) map to the existing density and CHEM21 entries.
- `notebooks/pmcor_demo.ipynb`, runnable in Colab, Jupyter and the browser.
- GitHub Actions: tests on Python 3.9–3.13 on Linux, macOS and Windows (monthly as well as on push), and a JupyterLite build published to GitHub Pages.
- `scripts/independent_casestudies.py`: reproduces the validation table and the boundary-scenario figure from published inventories.

### Changed
- Example records live in `src/pmcor/examples/`. Records for the authors' own batch processes cite the peer-reviewed publications.

### Removed
- The first-generation S_RN1 flow record and the thesis case-study script, which relied on unpublished data.
