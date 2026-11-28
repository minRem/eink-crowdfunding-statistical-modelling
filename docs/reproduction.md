# Reproducing the primary paper

Run commands from the repository root. Python scripts resolve inputs relative to their own location, and the runner sets the package import path. No external API keys, cloud services, company files or network access are needed once dependencies and TeX are installed.

## Environment

Use Python 3.11 with `requirements.txt`. The numerical workflow was exercised with Python 3.11.0, NumPy 1.26.4, SciPy 1.10.1 and Matplotlib 3.7.1 on macOS. The inherited notes name Python 3.13.5, NumPy 2.3.5 and SciPy 1.17.0 for the original result generation; that earlier environment was not independently reconstructed here. The current requirement pins describe the environment actually tested in this preparation.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py
python scripts/check_results.py
python scripts/check_manuscript.py
python -m unittest discover -s tests -v
python scripts/make_figures.py
python scripts/build_paper.py
```

A dependency download into a wholly clean environment was not possible in the preparation environment (no network access). Installed pinned packages were tested; a separate environment using the installed site packages checked interpreter isolation but is not a fresh dependency installation. Fresh installation from PyPI has therefore not been separately tested.

## Execution and outputs

| Runner task / module | Output | Primary paper connection |
|---|---|---|
| `baseline` | `baseline.json`, log | Sample summaries, NB2 MLE, half-normal/exponential quantiles and grid refinement |
| `price8`, `price7` / `price` | `price_n8.json`, `price_n7.json`, logs | Price comparison, per-campaign scores and CRPS at two resolutions |
| `sensitivity` | Log | Plug-in NB2 vs matched PLN tails and exclusion of LINKUADRO |
| `validation` | `validation.json`, log | NB2/PLN predictive tables and illustrative unit-mix inventory actions at grids 140 and 220 |
| `analysis` | `results.json`, log | Prior scenarios, paired model/price log scores, predictive moments, decision regret and the 14 reported simulation settings |
| `intervals` / `credible_interval` | `dispersion_intervals.json`, log | Observed-data profile and Bayesian intervals |
| `counts` / `count_sensitivity` | `count_sensitivity.json`, log | Joint alternative-count sensitivity in the source appendix |
| `integrity` / `verify` | Log | Input/FX arithmetic, paired score summaries, simulation bounds and regret identities |

`results/reproduced/run_manifest.json` records versions, commands, source hashes, data hash, timings and exit status. A run stops at a failed subprocess and retains its log. A task-subset manifest is not evidence of a full rerun. `results.json` is checkpointed atomically after each successful analysis phase; a partial file must not be treated as a completed experiment.

A fresh independent output directory avoids replacing the supplied rerun outputs:

```sh
python scripts/reproduce.py --output results/my_run
python scripts/check_results.py --results results/my_run
python scripts/check_manuscript.py --results results/my_run
```

The recorded reference is never written by the runner. The two checks generate JSON summaries. Exact comparisons use the stated tolerance; reported differences fail the command and must be investigated, not suppressed or corrected by editing results. Distribution-sampling implementations and floating point libraries can vary by platform/version.

## Mapping and numerical conventions

`results.json` contains four sections: `prior`, `comparison`, `price` and `simulation`. Predictive scores have campaign order from the raw CSV. Comparison rows are `[log_predictive_mass, empirical_CRPS]`; `diff` is NB2 minus PLN. Price `diff` is price-model minus baseline. Simulation probabilities are fractions, while the manuscript displays percentages. `wald`, `wwidth` and `avail` must be read together because Wald summaries condition on availability. Cost ratios normalise shortage cost to one. Full settings and seeds are in `methods.md`.

The reference file is a documented selection of the supplied numerical record containing only primary-paper methods and settings. It is not regenerated from the LaTeX or adjusted to match a new run. Original data bytes and working inputs are hash-recorded; no numerical data correction was made.

## Paper and figure generation

`build_paper.py` calls pdfLaTeX twice, writes temporary build files under ignored `build/latex/`, and copies the successful PDF to `papers/`. It uses the standalone inline bibliography and PGFPlots figures. Harvard author–date citations are preserved; no external bibliography file, BibTeX run or downloaded graphic is required. The supplied and rebuilt primary paper each have 10 pages. Rebuilds on a different TeX distribution may paginate differently; page count and layout need checking.

`make_figures.py` reads the actual rerun outputs and raw dataset, writes publication-oriented PNG and vector PDF figures and a machine-readable figure data record. No reference-data values are hardcoded as new results. PNG files are used in the README and PDF versions allow export.

`check_manuscript.py` verifies the numerical tables and selected dispersion intervals against rerun outputs at displayed rounding. It does not prove every prose claim, source fact, bibliography entry or scientific conclusion. Independent numerical tests check a different PLN integral, empirical CRPS, NB quantile inversion and the discrete inventory optimum.

The verification report preserves the scope of the documented installation and provenance checks, selection bias, finite quadrature and Monte Carlo error.
