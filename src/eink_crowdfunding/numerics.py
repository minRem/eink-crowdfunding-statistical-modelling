"""Shared quadrature, predictive scoring and Poisson-mixture calculations.

Grids integrate in the displayed parameter, not a transformed parameter.
Constant cell volumes cancel in normalized posteriors and LOO ratios.
Evidence comparisons across model dimensions would require those volumes.
"""
from collections.abc import Sequence
import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import betainc
from scipy.stats import gamma, norm


def midpoints(lower: float, upper: float, size: int) -> NDArray[np.float64]:
    """Uniform midpoint nodes on a bounded interval."""
    if not lower < upper or size < 1:
        raise ValueError("Require lower < upper and a positive grid size")
    return lower + (np.arange(size) + 0.5) * (upper - lower) / size


def empirical_crps(draws: ArrayLike, observed: float) -> float:
    """CRPS of the empirical predictive distribution, in outcome units.

    Sorting reduces the pairwise absolute-difference calculation to O(M log M).
    This is a V-statistic: it is exact for the empirical CDF and has finite-M
    Monte Carlo bias as an estimator of the underlying distribution's CRPS.
    """
    values = np.sort(np.asarray(draws, dtype=float))
    if values.ndim != 1 or values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("Predictive draws must be a finite nonempty vector")
    size = len(values)
    ranks = 2 * np.arange(size, dtype=float) + 1 - size
    return float(np.abs(values - observed).mean() - np.dot(ranks, values) / size**2)


def paired_score_summary(differences: ArrayLike) -> list[float]:
    """Sum and descriptive sqrt(N sample variance) SE; folds overlap."""
    values = np.asarray(differences, dtype=float)
    return [float(values.sum()), float(np.sqrt(len(values) * values.var(ddof=1)))]


def nb_mixture_quantiles(
    weights: ArrayLike, shape: ArrayLike, probability: ArrayLike,
    quantiles: Sequence[float],
) -> list[int]:
    """Invert a normalized NB-mixture CDF at integer counts.

    I_p(k, y+1) is the NB CDF for the number of failures before k successes.
    Binary search returns the smallest integer attaining the requested CDF.
    """
    mass = np.asarray(weights)
    if not np.isclose(mass.sum(), 1.0) or np.any(mass < 0):
        raise ValueError("Mixture weights must be nonnegative and sum to one")
    result = []
    for quantile in quantiles:
        if not 0 < quantile < 1:
            raise ValueError("Quantiles must lie strictly between zero and one")
        def cdf(value: int) -> float:
            return float(np.sum(mass * betainc(shape, value + 1, probability)))
        lower, upper = -1, 1
        for _ in range(63):
            if cdf(upper) >= quantile:
                break
            upper *= 2
        else:
            raise ArithmeticError("Failed to bracket predictive quantile")
        while upper - lower > 1:
            middle = (upper + lower) // 2
            if cdf(middle) >= quantile:
                upper = middle
            else:
                lower = middle
        result.append(int(upper))
    return result


def pln_logpmf(
    count: int, log_mean: NDArray, sigma: NDArray,
    nodes: NDArray, weights: NDArray,
) -> NDArray:
    """PLN mass using a Gamma(count+1,1) expectation and Legendre nodes.

    log_mean is log E[Lambda]. The lognormal location is therefore
    log_mean - sigma**2/2. The -log(rate) term is the lognormal Jacobian.
    Accumulation in log space avoids underflow at large counts.
    """
    total = np.full(np.broadcast_shapes(log_mean.shape, sigma.shape), -np.inf)
    rates = gamma.ppf((nodes + 1) / 2, count + 1)
    for rate, weight in zip(rates, weights / 2):
        log_density = norm.logpdf(np.log(rate), log_mean - sigma**2 / 2, sigma)
        total = np.logaddexp(total, np.log(weight) + log_density - np.log(rate))
    return total
