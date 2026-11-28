"""NB2 MLE and deterministic half-normal/exponential predictive checks."""
from .paths import DATA_PATH, OUTPUT_DIR, write_json
from .numerics import nb_mixture_quantiles
import csv
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp
from scipy.stats import expon, halfnorm, nbinom, norm, poisson


def main() -> None:
    with DATA_PATH.open() as stream:
        counts = np.array([int(row['backers']) for row in csv.DictReader(stream)])
    mean = counts.mean()
    records = []

    def log_likelihood(delta: float) -> float:
        """Profile mean is the sample mean for each fixed dispersion."""
        if delta == 0:
            return poisson.logpmf(counts, mean).sum()
        shape = delta ** (-2)
        return nbinom.logpmf(counts, shape, shape / (shape + mean)).sum()
    fit = minimize_scalar(lambda d: -log_likelihood(d), bounds=(0.0001, 10), method='bounded')
    delta_hat = max([0, fit.x], key=log_likelihood)
    print(f'Selected campaigns: {len(counts)}, median {np.median(counts):g}')
    print(f'NB MLE mean {mean:.1f}, delta {delta_hat:.3f}')

    def evaluate(size: int) -> None:
        """Refine midpoint-grid integration without posterior simulation."""
        edges = np.linspace(-4, 15, size + 1)
        intercept = ((edges[:-1] + edges[1:]) / 2)[:, None]
        delta = (np.arange(size) + 0.5) * 10 / size
        shape = delta ** (-2)
        probability = shape / (shape + np.exp(intercept))
        terms = np.array([nbinom.logpmf(y, shape, probability) for y in counts])
        for prior in [halfnorm(scale=1 / halfnorm.ppf(0.9)), expon(scale=1 / expon.ppf(0.9))]:
            weights = norm.logpdf(intercept, np.log(500), 2) + prior.logpdf(delta)
            full = weights + terms.sum(axis=0)
            posterior = np.exp(full - logsumexp(full))
            elpd = sum((logsumexp(full) - logsumexp(full - term) for term in terms))
            records.append(dict(
                resolution=size,
                prior=prior.dist.name,
                quantiles=nb_mixture_quantiles(posterior, shape, probability, [0.05, 0.5, 0.95]),
                elpd=float(elpd),
            ))
            print(
                size,
                prior.dist.name,
                'predictive q05/50/95',
                nb_mixture_quantiles(posterior, shape, probability, [0.05, 0.5, 0.95]),
                'LOO ELPD',
                round(elpd, 3),
            )
    for resolution in (160, 320):
        evaluate(resolution)
    write_json(
        OUTPUT_DIR / 'baseline.json',
        dict(
            n=len(counts),
            mean=float(mean),
            median=float(np.median(counts)),
            delta_mle=float(delta_hat),
            grids=records,
        ),
    )


if __name__ == '__main__':
    main()
