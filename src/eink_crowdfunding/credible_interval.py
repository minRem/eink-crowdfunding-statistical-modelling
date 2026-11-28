"""Deterministic observed-data dispersion interval reported in the primary paper."""
import csv
import numpy as np
from scipy.special import logsumexp
from scipy.stats import halfnorm, nbinom, norm
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import chi2
from .paths import DATA_PATH, OUTPUT_DIR, write_json


def main() -> None:
    """640x640 midpoint integration and a continuous profile-likelihood fit."""
    with DATA_PATH.open() as stream:
        counts = np.array([int(row['backers']) for row in csv.DictReader(stream)])
    alpha = -6 + (np.arange(640) + .5) * 24 / 640
    delta = (np.arange(640) + .5) * 8 / 640
    shape = delta**-2
    probability = shape / (shape + np.exp(alpha[:, None]))
    log_mass = (
        norm.logpdf(alpha[:, None], np.log(500), 2)
        + halfnorm.logpdf(delta, scale=1 / halfnorm.ppf(.9))
        + sum(nbinom.logpmf(count, shape, probability) for count in counts)
    )
    marginal = np.exp(log_mass - logsumexp(log_mass)).sum(axis=0)
    credible = np.interp([.025, .975], np.cumsum(marginal) - marginal / 2, delta)

    def log_likelihood(dispersion: float) -> float:
        size = dispersion**-2
        return float(nbinom.logpmf(counts, size, size / (size + counts.mean())).sum())

    fit = minimize_scalar(lambda d: -log_likelihood(d), bounds=(.01, 5), method='bounded')
    def crossing(dispersion: float) -> float:
        return 2 * (-fit.fun - log_likelihood(dispersion)) - chi2.ppf(.95, 1)
    profile = [brentq(crossing, .01, fit.x), brentq(crossing, fit.x, 5)]
    result = dict(delta_mle=float(fit.x), credible=credible.tolist(), profile=profile)
    write_json(OUTPUT_DIR / 'dispersion_intervals.json', result)
    print(result)


if __name__ == '__main__':
    main()
