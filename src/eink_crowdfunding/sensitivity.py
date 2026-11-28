"""Comparator sensitivity and matched-moment tail scenarios. NumPy and SciPy."""
from .paths import DATA_PATH
import csv
import numpy as np
from scipy.stats import nbinom, poisson
from scipy.optimize import minimize_scalar


def main() -> None:
    with DATA_PATH.open() as f:
        data = list(csv.DictReader(f))

    def fit(counts: list[int]) -> tuple[float, float]:
        """NB2 profile MLE, explicitly comparing the Poisson boundary."""
        mean = np.mean(counts)

        def loss(delta):
            shape = delta ** (-2)
            return -nbinom.logpmf(counts, shape, shape / (shape + mean)).sum()
        optimum = minimize_scalar(loss, bounds=(0.0005, 8), method='bounded')
        boundary = -poisson.logpmf(counts, mean).sum()
        return (mean, 0 if boundary <= optimum.fun else optimum.x)
    for label, rows in [('All', data), ('Without grayscale', [r for r in data if r['campaign'] != 'LINKUADRO'])]:
        counts = [int(r['backers']) for r in rows]
        mean, delta = fit(counts)
        shape = delta ** (-2)
        quantiles = [0.5, 0.9, 0.95, 0.99]
        nb = nbinom.ppf(quantiles, shape, shape / (shape + mean))
        sigma2 = np.log1p(delta ** 2)
        rng = np.random.default_rng(27111)
        rates = rng.lognormal(np.log(mean) - sigma2 / 2, np.sqrt(sigma2), 500000)
        print(
            label,
            'N',
            len(rows),
            'NB quantiles',
            nb,
            'matched PLN',
            np.quantile(rng.poisson(rates), quantiles),
        )


if __name__ == '__main__':
    main()
