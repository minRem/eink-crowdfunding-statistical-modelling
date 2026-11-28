"""Count-source sensitivity, using deterministic NB2 integration."""
from .paths import DATA_PATH, OUTPUT_DIR, write_json
from .numerics import nb_mixture_quantiles
import csv
import numpy as np
from scipy.special import logsumexp
from scipy.stats import nbinom, halfnorm, norm


def main() -> None:
    rows = list(csv.DictReader(DATA_PATH.open()))
    names = [r['campaign'] for r in rows]
    y = np.array([int(r['backers']) for r in rows])
    a = -4 + (np.arange(160) + 0.5) * 19 / 160
    d = (np.arange(160) + 0.5) * 6 / 160
    k = d ** (-2)
    p = k / (k + np.exp(a[:, None]))
    lp = norm.logpdf(a[:, None], np.log(500), 2) + halfnorm.logpdf(d, scale=1 / halfnorm.ppf(0.9))
    records = []
    for label, z in [('recorded', y.copy()), ('alternative records', y.copy())]:
        if label.startswith('alternative'):
            z[names.index('InkJoy')] = 661
            z[names.index('JITRAINNO')] = 405
        f = lp + sum((nbinom.logpmf(t, k, p) for t in z))
        w = np.exp(f - logsumexp(f))
        vals = nb_mixture_quantiles(w, k, p, [0.05, 0.5, 0.95])
        records.append(dict(label=label, counts=z.tolist(), quantiles=vals))
        print(label, vals)
    write_json(OUTPUT_DIR / 'count_sensitivity.json', records)


if __name__ == '__main__':
    main()
