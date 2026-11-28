"""Grid refinement, LOO scoring and illustrative unit-demand decisions."""
from .paths import DATA_PATH, OUTPUT_DIR, write_json
from .numerics import empirical_crps, pln_logpmf
import csv
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import logsumexp
from scipy.stats import halfnorm, norm, nbinom
with DATA_PATH.open() as f:
    rows = list(csv.DictReader(f))
y = np.array([int(row['backers']) for row in rows])
disp_prior = halfnorm(scale=1 / halfnorm.ppf(0.9))


def validate(n: int) -> list[dict]:
    """Grid refinement and illustrative 0/1/2-unit pledge scenarios.

    RNG advances through unit scenarios in their recorded order.
    Quantiles here use NumPy default interpolation as in the manuscript table.
    """
    records = []
    alpha = -3 + (np.arange(n) + 0.5) * 17 / n
    delta = (np.arange(n) + 0.5) * 5 / n
    mu = np.exp(alpha[:, None])
    k = delta ** (-2)
    sig = np.sqrt(np.log1p(delta ** 2))
    nodes, weights = leggauss(n // 2)
    prior = norm.logpdf(alpha[:, None], np.log(500), 2) + disp_prior.logpdf(delta)
    for model in ['NB', 'PLN']:
        scenarios = []
        predictive_quantiles = []
        terms = []
        for count in y:
            if model == 'NB':
                term = nbinom.logpmf(count, k, k / (k + mu))
            else:
                term = pln_logpmf(count, alpha[:, None], sig, nodes, weights)
            terms.append(term)
        full = prior + np.sum(terms, axis=0)
        scores = []
        for i in range(len(y) + 1):
            logpost = full if i == len(y) else full - terms[i]
            prob = np.exp(logpost - logsumexp(logpost))
            rng = np.random.default_rng(20261127 + i)
            a, b = np.unravel_index(rng.choice(prob.size, 200000, p=prob.ravel()), prob.shape)
            means = np.exp(alpha[a])
            if model == 'NB':
                draw = rng.negative_binomial(k[b], k[b] / (k[b] + means))
            else:
                draw = rng.poisson(rng.lognormal(alpha[a] - sig[b] ** 2 / 2, sig[b]))
            if i == len(y):
                predictive_quantiles = np.quantile(draw, [0.05, 0.5, 0.95, 0.99]).tolist()
                print(
                    n,
                    model,
                    'backer percentiles 5/50/95/99',
                    np.quantile(draw, [0.05, 0.5, 0.95, 0.99]),
                )
                for mix in [(0, 0), (0.1, 0), (0.05, 0.15)]:
                    zero = rng.binomial(draw, mix[0])
                    double = rng.binomial(draw - zero, mix[1] / (1 - mix[0]))
                    scenarios.append(dict(
                        mix=[mix[0], 1 - mix[0] - mix[1], mix[1]],
                        actions=np.quantile(draw - zero + double, [0.2, 0.5, 0.8], method='inverted_cdf').tolist(),
                    ))
                    print(
                        'unit mix',
                        mix,
                        'batch for cost ratios 4,1,0.25',
                        np.quantile(draw - zero + double, [0.2, 0.5, 0.8], method='inverted_cdf'),
                    )
            else:
                crps = empirical_crps(draw, y[i])
                scores.append([logsumexp(full) - logsumexp(logpost), crps])
        records.append(dict(
            resolution=n,
            model=model,
            quantiles=predictive_quantiles,
            scores=np.asarray(scores).tolist(),
            unit_scenarios=scenarios,
        ))
        print(
            n,
            model,
            'sum elpd, mean CRPS',
            sum((v[0] for v in scores)),
            np.mean(scores, axis=0)[1],
        )
        if n == 220:
            for row, score in zip(rows, scores):
                print(row['campaign'], model, np.round(score, 2))
    return records


if __name__ == '__main__':
    records = []
    for n in (140, 220):
        records.extend(validate(n))
    write_json(OUTPUT_DIR / 'validation.json', records)
