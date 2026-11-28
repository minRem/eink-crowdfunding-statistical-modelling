# Mathematical and numerical methods

This document maps the primary manuscript's methods to the implementation. It does not introduce additional empirical claims.

## Likelihoods and target population

The outcome is a recorded campaign backer count, conditional on a campaign being completed, funded and found by the screening process. Given common parameters, campaigns are treated as independent and exchangeable; price regression additionally conditions on the recorded price. These assumptions are not established by the sample.

For NB2, the mixing rate has Gamma shape $k=\delta^{-2}$ and rate $k/\mu$. SciPy's `nbinom(k,p)` uses $p=k/(k+\mu)$, so $E[Y]=\mu$ and $\operatorname{Var}(Y)=\mu+\delta^2\mu^2$. The exact Poisson likelihood is used at $\delta=0$ in profile calculations, avoiding an infinite shape at the boundary.

For PLN, let $\sigma^2=\log(1+\delta^2)$ and $\log\Lambda\sim N(\alpha-\sigma^2/2,\sigma^2)$, where $\alpha=\log\mu$. Gamma and lognormal mixtures thus match **conditional** moments at every fixed $(\mu,\delta)$, but their fitted posteriors and posterior predictive moments need not match. They can differ across the bulk and tails without a universal quantile ordering.

## Priors and parameter measure

The baseline is $\alpha\sim N(\log500,2^2)$ and $\delta\sim\operatorname{HalfNormal}(1/\operatorname{HalfNormalPPF}(0.9))$. The scale is about 0.608. The matched exponential has scale $1/\operatorname{ExponentialPPF}(0.9)$, about 0.434. These are choices assessed through sensitivity analysis, not independently measured launch information.

The midpoint grids are uniform in **log mean and dispersion**, not mean and log dispersion. Constant cell volumes cancel in normalized posterior probabilities and LOO evidence ratios within a model. They would have to be retained for evidence comparisons between grids or parameter dimensions. The simulation uses a uniform **log-dispersion** grid and therefore includes the dispersion Jacobian and grid step.

Price regression uses $\alpha+\beta\log(p/200)$ and independent $\beta\sim N(0,s^2)$, with $s=0.5,1$. The baseline sets $\beta=0$. The mean prior and dispersion prior stay fixed across these comparisons. No causal interpretation is assigned to the coefficient.

## Quadrature settings

| Computation | Domain and resolution |
|---|---|
| Baseline predictive check | $\alpha\in[-4,15]$, $\delta\in[0,10]$; 160 and 320 midpoints per axis |
| Prior/cohort sensitivity | $\alpha\in[-6,18]$, $\delta\in[0,12]$; 480 per axis |
| NB2/PLN comparison | $\alpha\in[-3,14]$, $\delta\in[0,5]$; 220 per axis; validation also uses 140 |
| PLN inner likelihood | Gauss–Legendre nodes mapped through the Gamma$(y+1,1)$ quantile; 110 nodes at resolution 220, 70 at 140 |
| Price regression | $\alpha\in[-4,15]$, $\delta\in[0,6]$, $\beta\in[-5s,5s]$; 64 or 96 for first two axes, half that resolution for slope |
| Observed credible interval | $\alpha\in[-6,18]$, $\delta\in[0,8]$; 640 per axis |
| Count-source sensitivity | $\alpha\in[-4,15]$, $\delta\in[0,6]$; 160 per axis |
| Simulated profile | Exact Poisson point plus 240 logarithmically spaced $\delta$ values in $[0.0003,8]$ |
| Simulated Bayesian interval | Same log-dispersion grid with Jacobian; 32-node local Gauss–Hermite integration over log mean |

The PLN identity is

$$p(y\mid\alpha,\sigma)=E_{G\sim\operatorname{Gamma}(y+1,1)}[f_{LN}(G\mid\alpha-\sigma^2/2,\sigma)].$$

The lognormal density includes the $1/G$ Jacobian. The common implementation in `numerics.pln_logpmf` accumulates weighted densities in log space. Numerical tests compare it with independent adaptive integration over log rate. Grid refinement checks resolution at specified domains; it does not bound truncation error, especially in extreme tails. Local Hermite quadrature is an approximation and its 32-node choice is not an independently proved error bound.

## Predictive scoring and decisions

Direct LOO log scores are the log evidence difference between the full cohort and each held-out training cohort on the same parameter grid. This is a numerical refit, not PSIS. ELPD denotes the sum of observed held-out log predictive masses; it is an estimate of predictive utility, not a known population expectation.

For empirical predictive draws, CRPS is computed from sorted draws using

$$\widehat{\mathrm{CRPS}}=M^{-1}\sum_m|x_{(m)}-y|-M^{-2}\sum_m(2m-1-M)x_{(m)}.$$

This is exact for the empirical distribution. As an estimator of the underlying model CRPS it retains finite-simulation error/bias. The pointwise paired log-score SE is $\sqrt{N s_d^2}$; overlapping training sets and $N=8$ make it descriptive and unstable.

Deterministic NB predictive quantiles invert the mixture CDF $\sum_gw_g I_{p_g}(k_g,y+1)$ over integer counts. Simulation tables use NumPy's default percentile interpolation for the displayed predictive distribution, while inventory actions use the smallest attaining integer (`method='inverted_cdf'`). Thus the deterministic median 663 and simulated median 662 are not contradictory outputs.

For unit demand $U=\sum_{j=1}^{\widetilde Y}M_j$, the illustrative independent pledge mix has $M_j\in\{0,1,2\}$. Sequential binomial draws produce the stated multinomial mixture. The model assumes the units per backer are independent of campaign size. Under linear shortage/overstock loss, choose the smallest integer attaining $c_u/(c_o+c_u)$. Conditional regret compares model-based expected losses using the same predictive samples for both actions; it is not observed financial loss.

## Monte Carlo design in this repository

Each setting uses 500 paired NB2 cohorts, with unknown mean fitted at the sample mean. The retained settings are exactly those tabulated in the primary paper:

| Mean | Sample sizes | True dispersion |
|---|---|---|
| 874.625 | 5, 8, 15, 30 | 0.30 and 0.90 (eight settings) |
| 874.625 | 8 | 0 and $\sqrt{0.79/874.625}$ (two settings) |
| 50 | 8 | 0, $\sqrt{0.79/50}$, 0.30 and 0.90 (four settings) |

There are **14 settings and 7,000 fitted datasets**. The paper's weak-regime dispersion is displayed as 0.030 or 0.126 after rounding. The code uses the square-root value, not its displayed rounding.

Profile coverage uses the nominal $\chi^2_{1,0.95}$ cutoff. Truth is evaluated only after finding the maximum over the fixed grid and exact Poisson point. Grid crossings are linearly interpolated in dispersion; the upper grid endpoint caps an interval if reached. Bayesian equal-tailed bounds interpolate the midpoint cumulative marginal mass. Wald intervals use profile curvature on log dispersion and are only reported when an interior positive-curvature solution exists. Their coverage/width summaries are conditional on availability; availability is reported separately. A continuous equal-tailed prior interval cannot cover exact zero.

An all-zero simulated cohort would require separate mean-boundary treatment. The main simulation raises an explicit error for that case rather than using invalid log means; none occurred in the tested 7,000 datasets. The profile maximum and interval endpoints remain finite-grid approximations. Simulations under these correctly specified NB2 laws do not validate performance under selection, dependence or PLN misspecification.

## Randomness and exact stream preservation

| Purpose | Seed / generator | Draw count / convention |
|---|---|---|
| Prior predictive checks | PCG64, seed 4562 | 200,000 per scenario; one sequential stream across ten scenarios |
| NB2/PLN predictive comparison and unit mixes | PCG64, `20261127+i` | 200,000 per fold; full-cohort index $i=8$; restart per model and grid |
| Price predictive CRPS | PCG64, `2847+i` | 100,000 per held-out campaign; restart per model/grid/subset |
| Plug-in matched PLN tail comparison | PCG64, 27111 | 500,000 rates and Poisson draws; restart per cohort |
| Main finite-sample study | PCG64 states originating from seed 4491 | 500 cohorts per retained setting |

The original simulation used one sequential random stream across a broader working design. Simply deleting unreported settings would shift later samples and alter the primary-paper results. `data/provenance/simulation_rng_states.json` therefore stores the generator state immediately before each of the 14 retained batches, derived from seed 4491. Restoring those states preserves each reported batch without fitting or distributing unreported outcomes. This records numerical provenance, not additional research data. Different NumPy versions may still change distribution-sampling implementations.

No stochastic fitting (MCMC) is used. Other modules are deterministic. Runs record package versions, inputs and source hashes. Seeded execution does not make numerical approximations exact or certify statistical validity.
