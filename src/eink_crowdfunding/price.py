"""Compare price and baseline models on all available reported hardware prices.

The current dataset has eight prices. --exclude-linkuadro evaluates seven.
See campaigns.csv price_status for source verification and FX provenance.
"""
from .paths import DATA_PATH, OUTPUT_DIR, write_json
from .numerics import midpoints, empirical_crps, paired_score_summary
import csv
import argparse
import numpy as np
from scipy.special import logsumexp
from scipy.stats import halfnorm, nbinom, norm


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--exclude-linkuadro', action='store_true')
    args = parser.parse_args()
    with DATA_PATH.open() as stream:
        rows = [r for r in csv.DictReader(stream) if r['reported_entry_usd']]
    if args.exclude_linkuadro:
        rows = [r for r in rows if r['campaign'] != 'LINKUADRO']
    print('Campaign count', len(rows))
    counts = np.array([int(r['backers']) for r in rows])
    prices = np.array([float(r['reported_entry_usd']) for r in rows])

    def score(use_price: bool, resolution: int, slope_sd: float) -> np.ndarray:
        """Direct fold refits; predictive RNG 2847+i, 100,000 draws per fold."""
        alpha = midpoints(-4, 15, resolution)[:, None, None]
        delta = midpoints(0, 6, resolution)[None, :, None]
        beta = midpoints(-5 * slope_sd, 5 * slope_sd, resolution // 2) if use_price else np.array([0.0])
        prior = norm.logpdf(alpha, np.log(500), 2) + halfnorm.logpdf(delta, scale=1 / halfnorm.ppf(0.9))
        prior = prior + norm.logpdf(beta, scale=slope_sd)
        shape = delta ** (-2)

        def probability(price):
            mu = np.exp(alpha + beta * np.log(price / 200))
            return shape / (shape + mu)
        terms = [nbinom.logpmf(y, shape, probability(p)) for y, p in zip(counts, prices)]
        scores = []
        for i, observed in enumerate(counts):
            training = prior + sum((t for j, t in enumerate(terms) if j != i))
            log_weights = training - logsumexp(training)
            log_score = logsumexp(log_weights + terms[i])
            rng = np.random.default_rng(2847 + i)
            indices = rng.choice(training.size, 100000, p=np.exp(log_weights).ravel())
            grid_indices = np.unravel_index(indices, training.shape)
            sizes = delta.ravel()[grid_indices[1]] ** (-2)
            means = np.exp(alpha.ravel()[grid_indices[0]] + beta[grid_indices[2]] * np.log(prices[i] / 200))
            draws = rng.negative_binomial(sizes, sizes / (sizes + means))
            crps = empirical_crps(draws, observed)
            scores.append((log_score, crps))
        return np.array(scores)
    records = []
    for resolution in (64, 96):
        baseline = score(False, resolution, 1)
        for sd in (0.5, 1):
            priced = score(True, resolution, sd)
            difference = priced - baseline
            records.append(dict(
                n=len(rows),
                resolution=resolution,
                slope_sd=sd,
                names=[row['campaign'] for row in rows],
                baseline=baseline.tolist(),
                price=priced.tolist(),
                difference=difference.tolist(),
                elpd_summary=paired_score_summary(difference[:, 0]),
                mean_crps_difference=float(difference[:, 1].mean()),
            ))
            print(
                resolution,
                sd,
                'price minus baseline: total ELPD, mean CRPS',
                round(difference[:, 0].sum(), 3),
                round(difference[:, 1].mean(), 1),
            )
            if resolution == 96 and sd == 1:
                for row, values in zip(rows, difference):
                    print(row['campaign'], *np.round(values, 2))
    write_json(OUTPUT_DIR / f'price_n{len(rows)}.json', records)


if __name__ == '__main__':
    main()
