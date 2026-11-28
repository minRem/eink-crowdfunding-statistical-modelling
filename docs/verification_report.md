# Verification report

**Date:** 27 November 2026. **Scope:** the primary 10-page paper and its supporting analyses only. The reruns and verification checks were performed with generative AI assistance; this is not an external independent audit.

## Completed checks

| Check | Outcome | Evidence |
|---|---|---|
| Full retained workflow | All nine runner tasks exited successfully; 14 simulation settings × 500 datasets = **7,000 fitted datasets** | `results/reproduced/run_manifest.json` and `logs/` |
| Recorded versus rerun values | **414 numerical values compared**, no differences outside `atol=1e-7, rtol=1e-10`; maximum absolute difference **1.397 × 10⁻⁹** | `results/reproduced/reference_comparison.json` |
| Manuscript correspondence | **58 table/interval checks passed**, including cohort counts/prices, simulation rows, prior quantiles, pointwise scores, price comparisons, unit scenarios, regret and observed intervals | `results/reproduced/manuscript_comparison.json` |
| Independent mathematical calculations | Four tests passed: empirical CRPS versus pairwise definition; PLN likelihood versus adaptive log-rate integration at three count scales; NB integer CDF inversion; discrete inventory optimum and pledge-mix moments | `tests/test_mathematics.py` |
| Original data | CSV SHA-256 matches the supplied input exactly; no count, price, date or source-field correction | `docs/input_manifest.json`, `data/provenance/change_record.md` |
| Raw arithmetic and identities | Eight counts, mean 874.625, median 635, three FX calculations, paired ELPD summaries, simulation probability/RMSE bounds and regret identities pass | `results/reproduced/logs/integrity.txt` |
| Numerical sensitivity | Two grid resolutions rerun for baseline, model validation and price comparison; count-source alternative rerun | Rerun JSON outputs and logs |
| Primary PDF | Rebuilt twice with pdfLaTeX; **10 pages**, no TeX warnings/overfull boxes detected; rendered pages inspected for layout | `papers/research_paper.pdf` |
| Referencing | Harvard author–date bibliography unchanged from the supplied primary LaTeX source | Direct bibliography-block comparison |
| Figures | Generated from actual rerun inputs/results; both PNG and vector PDF inspected | `figures/`, with `figure_data.json` |
| Python and metadata | All Python source parses; citation metadata parses as YAML | Source and `CITATION.cff` |
| Repository links/privacy | Local Markdown link check and text scan for credential patterns, private keys, email addresses and absolute local filesystem paths completed | See limitations below |

The tested numerical environment is Python **3.11.0**, NumPy **1.26.4**, SciPy **1.10.1** and Matplotlib **3.7.1**. The final recorded numerical run took approximately 48 seconds on the preparation machine; runtime is hardware-dependent. Reproduction instructions and dependency pins describe this tested environment, not the earlier environment named in the inherited notes.

## Main numerical interpretation

- Deterministic NB2 predictive 5th/50th/95th percentiles are **53 / 663 / 2,845**. Simulated NB2 median **662** and PLN median **550** reproduce the paper's Monte Carlo convention.
- Total LOO log scores are approximately **−64.172** (NB2) and **−65.537** (PLN). Their paired difference **1.365**, approximate SE **1.800**, is strongly influenced by LINKUADRO's **1.632** contribution.
- The four price comparisons reproduce their reported ELPD and CRPS directions and displayed values. These are comparisons using provisional covariates, not causal estimates.
- The 95% observed profile interval reproduces **[0.605, 1.471]** at displayed precision, and the Bayesian interval **[0.623, 1.357]**.
- At `N=8`, mean `874.625`, dispersion `0.90`, simulated coverage is **92.2% / 94.2% / 88.8%** for profile/Bayesian/Wald intervals. This is a correctly specified NB2 scenario; it does not establish dominance or commercial validity.

## Corrections and resolved preparation failures

No empirical finding or dataset value was altered to manufacture agreement. The original stochastic batches are preserved through recorded PCG64 states so restricting the repository to reported settings does not shift the samples.

A secondary working validation routine was found to include the true dispersion in a fitted likelihood maximum. That routine is outside the primary paper's reported simulation design and was removed from this repository. The retained simulation finds its maximum on a fixed grid plus the exact Poisson point and evaluates truth separately.

During refactoring, a mismatch between a renamed likelihood function and its definition caused a run to fail before simulation results were produced. The runner stopped and recorded the failure. The naming error was corrected, then the complete final workflow was rerun successfully. An earlier verification attempt also encountered an incomplete checkpoint while analysis was running; checks were repeated after completion. These were resolved preparation errors, not discrepancies between final statistical results and the paper.

The original quantile-plot caption overstated the location/sharpness of a crossing. It now states only the observed ordering at displayed percentiles. The original Inkolor cancellation assertion was not re-established from fresh retrieval, so the paper identifies it as a statement from the screening notes rather than newly confirmed evidence. The paper's description of the later JITRAINNO count was aligned with the source register (404–405 rather than a single value of 405). Repository paths and the description of retained simulation settings were updated. Harvard references and numerical findings were preserved.

## Verification limits

The following items remain open limitations of the research record. No corrected inputs or new source records have been added.

| Item | Verification record and continuing limitation |
|---|---|
| Clean dependency installation | Installing `requirements.txt` into a new isolated environment from PyPI was not possible in the preparation environment (no network access). Installed pinned packages were exercised; mathematical tests and the baseline runner also passed in a separate virtual environment using those installed packages |
| Historical environment | The earlier Python 3.13.5/NumPy 2.3.5/SciPy 1.17.0 environment was not reconstructed. Current numerical agreement does not certify every platform/version |
| Exact close-time counts | InkJoy 676 versus tracker 661 remains unresolved. JITRAINNO 396 versus later 404/405 and inconsistently timed retrievals remains unresolved. Original values retained |
| Price and FX provenance | All eight prices remain provisional. Three reward amounts/eligibility and consistent FX quote timing have not been comprehensively verified |
| Screening completeness and Inkolor | No exhaustive dated search log exists. Inkolor cancellation date/reasons were not newly confirmed; an interim live count is excluded |
| Numerical approximations | Finite integration bounds, grid endpoints, local Hermite quadrature, numerical PLN integration and Monte Carlo scoring remain approximate. Refinement is not an error bound |
| Scientific validation | Selection bias, exchangeability, omitted marketing/creator variables, pledge conversion and supplier economics remain unvalidated. No prospective forecast calibration or causal elasticity result is established |
| Scope of automated checks | Table checks do not validate every prose statement, all bibliographic metadata or the truth of web sources. Citation YAML parsing is not full schema/tool compatibility certification |

No credentials, private keys, email addresses, absolute local filesystem paths, customer data, supplier quotations or proprietary product code were found in the inspected files. Text scans cannot establish absence of all confidential information. Company/product context is included with permission and without any endorsement claim. Original working files are not included in this repository.
