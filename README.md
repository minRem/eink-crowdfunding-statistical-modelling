# Small-Sample Statistical Modelling and Decision-Making in Hardware Crowdfunding

**A Study of E-Paper Art Frames** · Daniel Chen · Independent undergraduate research · November 2026

[Research paper (10 pages)](papers/research_paper.pdf) · [LaTeX source](papers/research_paper.tex) · [Reproduction guide](docs/reproduction.md) · [Verification report](docs/verification_report.md)

This project studies how a small, heterogeneous set of hardware crowdfunding campaigns can inform a conditional predictive distribution and an illustrative inventory decision. It was motivated by a demand forecasting problem encountered during an internship; the statistical work is an independent undergraduate research project. It has not been peer reviewed or formally published, and no institutional or company endorsement of the findings is implied.

## Motivation and research questions

Emerging hardware niches offer few comparable launches, while production commitments can precede observed demand. A point forecast conceals both campaign heterogeneity and uncertainty about model parameters. The paper addresses two research questions:

1. **Applied forecasting:** what backer-count distribution is plausible for a launch comparable to the observed completed, funded campaigns, and does reported entry pledge price improve held-out predictions over an intercept-only model?
2. **Methodological sensitivity:** how do sample size, prior choice and the assumed count distribution affect predictive uncertainty and an inventory action under specified overstock and shortage costs?

## Data and the population being modelled

The [unaltered dataset](data/raw/campaigns.csv) contains **eight completed, funded Kickstarter campaigns**, launched between November 2024 and October 2026. The observation is a campaign, and the response is its recorded public backer count. Counts range from 52 to 2,272; the sample mean is 874.625 and the median is 635. Backers are not necessarily hardware units.

This is a convenience sample with unknown inclusion probabilities. The fitted reference distribution is conditional on **funding, completion and ascertainment**, written $Y\mid S=1,A=1$. It is not an unconditional forecast of market demand or a funding-success model. Selection bias and omitted campaign characteristics limit transfer to a new launch.

Public searches of Kickstarter, BackerKit and Kicktraq sought standalone e-paper art/photo frames and excluded cancelled or incomplete periods and non-comparable products. [Screening records](data/provenance/screening.csv) distinguish reported exclusions from independently corroborated observations. The searches were not prospectively logged and do not constitute an exhaustive census.

All eight prices are **provisional**. They combine reported early-bird/starting prices, different display sizes and technology, and three currency conversions. Exact launch-time reward eligibility has not been established. The retained InkJoy and JITRAINNO inputs differ from some public records; the source history and sensitivity scenario are documented. See the [data dictionary](data/README.md), [source register](data/provenance/source_register.md), [current retrieval notes](data/provenance/retrieval_review.md) and [change record](data/provenance/change_record.md). Source corroboration is not independent verification of the entire dataset.

## Statistical and computational approach

The models are Poisson mixtures with common conditional mean and variance:

$$Y_i\mid\Lambda_i\sim\operatorname{Poisson}(\Lambda_i),\quad E[Y_i]=\mu_i,\quad\operatorname{Var}(Y_i)=\mu_i+\delta^2\mu_i^2.$$

| Method | Role in the research |
|---|---|
| Negative binomial (NB2) | Gamma mixing with shape $\delta^{-2}$; Poisson limit at $\delta=0$ |
| Poisson–lognormal (PLN) | Lognormal mixing with $\sigma^2=\log(1+\delta^2)$ and location $\log\mu-\sigma^2/2$ |
| Moment-matched Poisson mixtures | Compare distributional assumptions at equal conditional moments; separately fitted posterior predictive moments may differ |
| Bayesian inference | Integrate uncertainty in log mean and dispersion into posterior predictive distributions |
| Numerical quadrature | Midpoint parameter grids; a Gamma-kernel identity and Gauss–Legendre integration for PLN; local Gauss–Hermite integration in simulations |
| Maximum likelihood and profile likelihood | Estimate dispersion and assess nominal likelihood-ratio intervals, including the exact Poisson point |
| Monte Carlo simulation | Evaluate finite-sample bias, RMSE, coverage, interval width and Wald availability in 14 reported settings |
| Direct leave-one-out cross-validation | Refit each training cohort on the numerical grid, without PSIS or MCMC |
| ELPD and CRPS | Compare held-out log predictive mass and distributional accuracy in backer units |
| Prior and sample sensitivity | Vary dispersion prior shape/scale, mean prior and campaign inclusion; examine count-source alternatives |
| Decision-theoretic inventory optimisation | Minimise posterior expected linear overstock/shortage loss using predictive quantiles |

The baseline priors are $\alpha=\log\mu\sim N(\log 500,2^2)$ and a half-normal dispersion prior calibrated to $P(\delta<1)=0.90$. An exponential prior is matched at that quantile. Exploratory price regression uses $\log\mu_i=\alpha+\beta\log(p_i/200)$, with slope prior standard deviation 0.5 or 1.0. Cross-campaign associations cannot establish causal price elasticity.

[Methods and numerical details](docs/methods.md) explain priors, integration domains, seeds, simulation settings, scoring conventions and approximations.

## Main findings

These summaries reproduce the primary manuscript's analysis conventions. Numerical agreement is assessed in the [verification report](docs/verification_report.md); agreement with recorded outputs is not evidence of external forecast validity.

| Quantity | NB2 | PLN |
|---|---:|---:|
| Total LOO log score (higher preferred) | −64.17 | −65.54 |
| Mean LOO CRPS, backers (lower preferred) | 466.8 | 465.1 |
| Simulated predictive median, backers | 662 | 550 |
| Simulated predictive 95th percentile | 2,845 | 2,849 |
| Simulated predictive 99th percentile | approximately 4,900 | approximately 6,000 |

Deterministic integration gives an NB2 median of **663**, compared with **662** from the paper's seeded predictive simulation. These are different numerical estimators. The paired NB2-minus-PLN ELPD difference is **1.365**, with a descriptive approximate SE of **1.800**. LINKUADRO alone contributes **1.632** to that difference. With eight overlapping LOO training sets, the approximate SE is unstable and is not a formal independent-fold test. The scores provide little basis for choosing one likelihood.

| Price model minus baseline | Slope prior SD | ΔELPD | Approx. SE | Mean ΔCRPS |
|---|---:|---:|---:|---:|
| Eight campaigns | 0.5 | −0.067 | 0.449 | +13.2 |
| Eight campaigns | 1.0 | −0.469 | 1.227 | +48.5 |
| Seven, excluding LINKUADRO | 0.5 | −0.468 | 0.165 | +28.3 |
| Seven, excluding LINKUADRO | 1.0 | −1.051 | 0.364 | +66.4 |

Adding the provisional entry prices did not improve observed predictive scores in these comparisons. This does not establish that price is irrelevant or harmful in other markets.

![Selected public campaign counts and pointwise LOO model comparison](figures/cohort_and_scores.png)

The sample and priors matter. Removing LINKUADRO changes the deterministic Bayesian NB2 predictive median from 663 to 837; a plug-in MLE calculation changes it from 655 to 849. These are separate calculations. At $N=8$, $\mu=874.625$, $\delta=0.90$, the simulation gives coverage of 92.2% (profile), 94.2% (Bayesian) and 88.8% (Wald), with median widths 0.802, 0.712 and 0.745. Each row uses 500 paired datasets. Coverage near 95% has a Monte Carlo SE of about one percentage point. These are specified NB2 scenarios, not evidence of universal method superiority.

## Predictive uncertainty and inventory implications

For unit demand $U$, overstock cost $c_o$ and shortage cost $c_u$, the optimal integer action is the smallest $a$ with $F_U(a)\ge c_u/(c_o+c_u)$. With one unit per backer:

| Overstock/shortage cost ratio | Predictive quantile | NB2 action | PLN action |
|---|---:|---:|---:|
| 4 | 20th percentile | 235 | 241 |
| 1 | Median | 662 | 550 |
| 0.25 | 80th percentile | 1,463 | 1,260 |

![Conditional inventory decisions under the fitted models](figures/inventory_actions.png)

The paper also examines illustrative 0/1/2-unit pledge mixes and conditional expected regret from using the other model's preferred action. Costs and pledge mixes are assumed, not validated supplier economics or observed business performance. A decision made before funding would need a funding-failure model, salvage assumptions and contractual constraints; the study does not estimate those quantities.

## Limitations

- Eight selected funded campaigns cannot establish market representativeness, forecast calibration or transferability.
- Public counts can include different reporting times; exact closing-time reconciliation remains incomplete.
- Price tiers and currency quotations remain provisional; product size, duration, marketing and creator reach are confounded.
- Exchangeability, the likelihood family, priors and illustrative pledge conversion may be misspecified.
- Finite integration domains, grid spacing, local quadrature and Monte Carlo draws introduce numerical approximations.
- LOO uncertainty estimates are descriptive at this sample size. Simulated coverage is restricted to the stated NB2 laws.
- No causal elasticity, validated commercial performance, new estimator or universally superior method is claimed.

## Repository structure

| Path | Contents |
|---|---|
| `papers/` | Primary 10-page PDF and standalone LaTeX source, with Harvard author–date references |
| `src/eink_crowdfunding/` | Documented model fitting, scoring, sensitivity and simulation modules |
| `scripts/` | Analysis runner, numerical/manuscript verification, figures and paper build |
| `data/raw/` | Byte-preserved campaign CSV |
| `data/provenance/` | Source and screening records, changes and reproducible RNG states |
| `results/reference/` | Recorded primary-paper results, clearly distinguished from reruns |
| `results/reproduced/` | Rerun numerical results, execution manifest and logs |
| `figures/` | Reproducible PNG and vector PDF figures |
| `docs/` | Methods, reproduction, verification and AI disclosure |
| `tests/` | Mathematical checks of likelihood integration, scoring and decision identities |

Only the primary paper and supporting analyses are included. Original working files remain outside this repository.

## Installation and reproduction

Tested with **Python 3.11.0**, **NumPy 1.26.4**, **SciPy 1.10.1** and **Matplotlib 3.7.1**. Use Python 3.11 for these pins.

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

The numerical runner executes the full primary-paper workflow (7,000 simulation datasets), records commands, software versions, source/data hashes and per-task exit status, and stops on failure. It writes to `results/reproduced/`, preserving `results/reference/`. For a fresh independent run use `python scripts/reproduce.py --output results/my_run`, then point the checks to that directory. Individual tasks are available with `--tasks`; a task subset is not a complete reproduction.

Building the PDF additionally requires pdfLaTeX with PGFPlots, natbib and the other packages listed in its source. Two passes resolve cross-references; no BibTeX run or external graphics are required. The pinned packages were exercised in an existing Python 3.11.0 environment; installation into a fresh environment from PyPI has not been separately tested. See [reproduction notes](docs/reproduction.md) for exact checks, expected files and limitations.

## Generative AI assistance

> Generative AI was used to assist with methodological exploration and computational checks during the research process.

In preparing this repository, generative AI was used to review the repository structure, rerun the analyses, verify the results and help draft the repository wording. These checks are not an external independent audit. See [AI assistance](docs/ai_assistance.md).

## Citation and permissions

Chen, D. (2026) *Small-Sample Statistical Modelling and Decision-Making in Hardware Crowdfunding: A Study of E-Paper Art Frames*. Independent undergraduate research manuscript, unpublished.

Machine-readable metadata are provided in [CITATION.cff](CITATION.cff). No DOI or institutional publisher is asserted.

**No licence is granted.** The materials are shared for reading and citation; all rights are reserved by the author. Linked third-party campaign content remains the property of its owners.
