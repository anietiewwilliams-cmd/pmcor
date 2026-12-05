# Pushing v0.2.1 to GitHub

The public repository is still at **v0.1.1**, the Perspective version. Its README names the
old title, points at `ch3_srn1_flow.json` (the thesis record we removed) and frames the
artemisinin work around Triemer. GitHub Pages has never been enabled, so
`anietiewwilliams-cmd.github.io/pmcor` returns 404. Nothing a referee clicks works today.

This tree replaces all of that. Work through it in order.

## 1. Push the code

```bash
cd <this folder>
git init                                     # only if this is a fresh clone
git remote add origin https://github.com/anietiewwilliams-cmd/pmcor.git   # if not already set
git fetch origin && git checkout -B main
git add -A
git commit -m "v0.2.1: boundary scenarios, packaged examples, live recording, browser build"
git push -u origin main --force-with-lease
```

`--force-with-lease` is deliberate: the remote holds the v0.1.1 tree and this replaces it.
The v0.1.1 tag and its Zenodo DOI (10.5281/zenodo.23061830) stay intact, so nothing already
cited is lost.

## 2. Turn on Pages

Repository → **Settings** → **Pages** → Source: **GitHub Actions**. Nothing else to set.
The push in step 1 starts the `browser-version` workflow; it takes about four minutes.

## 3. Check both no-install routes actually work

- Browser: https://anietiewwilliams-cmd.github.io/pmcor/lab/index.html?path=pmcor_demo.ipynb
  Open it, run every cell, confirm `pmcor.example(...)` loads and `boundary_scenarios`
  returns the four ratios. The Pyodide kernel takes 20–30 s to start on a cold load.
- Colab: the badge in the README.

Do not put either link in the manuscript until you have clicked it yourself. This is the
one thing referee 1.6 asked for.

## 4. Check the two batch records against the published papers

Confirm every quantity in `src/pmcor/examples/ch3_srn1_batch.json` and
`ch4_hydroamination.json` appears in the experimental section or SI of
*Chem. Eur. J.* 2024, **30**, e202403410 and *Org. Biomol. Chem.* 2026 (D5OB01936B).
Anything that came only from the thesis has to go, or be marked `"assumed": true`.

## 5. Fill in the live runs

Replace `src/pmcor/examples/live_citronellol.json` and `live_artemisinin.json` with the
measured inventories. Every quantity in them is currently a standard amount carrying
`"assumed": true`, and `pmcor.summary()` prints an audit flag listing them, so a reader can
see at a glance that they are provisional. Clear the flags as the real numbers go in.

## 6. Update the survey counts

`literature_analysis/06_fig3.py` and the manuscript's `figures/study_numbers.py` hold the
full-text counts. Update both when retrieval closes on 15 December.

## 7. Tag and release

```bash
git tag -a v0.2.1 -m "pmcor v0.2.1"
git push origin v0.2.1
```

Then create a GitHub release from the tag. Zenodo mints a new DOI; put it in the manuscript's
Data availability section and in `CITATION.cff`. `date-released` is set to 2026-12-30 —
change it if the date moves.

## Checks that should pass before any of this

```bash
python -m pytest -q          # 21 tests
python scripts/independent_casestudies.py
python scripts/live_run_template.py
```
