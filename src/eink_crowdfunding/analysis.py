"""Prior sensitivity, predictive evaluation, decision regret and finite-sample simulation. Python 3, NumPy, SciPy.
Inputs are resolved relative to the repository; no working-directory dependency.
All RNG seeds fixed. Outputs results.json and tabular data for reproducibility.
"""
from .paths import ROOT, DATA_PATH, RESULTS_PATH, write_json
from .numerics import midpoints as mid, empirical_crps as crps
from .numerics import nb_mixture_quantiles as quantiles, paired_score_summary as score_diff
from .numerics import pln_logpmf
import csv, json
import numpy as np
from scipy.special import gammaln, logsumexp, roots_hermite
from scipy.stats import nbinom, poisson, norm, halfnorm, expon, chi2
from numpy.polynomial.legendre import leggauss
rows = list(csv.DictReader(DATA_PATH.open()))
y = np.array([int(r['backers']) for r in rows])
prices = np.array([float(r['reported_entry_usd']) for r in rows])
names = [r['campaign'] for r in rows]
R = {}


def prior_analysis() -> list[dict]:
    """Ten fixed prior/cohort scenarios; 480x480 grids and seed 4562."""
    rng = np.random.default_rng(4562)
    out = []
    for label, center, sd, q, kind, subset in [
        ('HN base', 500, 2, 0.9, 'hn', y),
        ('Exp base', 500, 2, 0.9, 'exp', y),
        ('HN weak', 500, 2, 0.5, 'hn', y),
        ('HN intermediate', 500, 2, 0.75, 'hn', y),
        ('HN strong', 500, 2, 0.95, 'hn', y),
        ('Mean narrower', 500, 1, 0.9, 'hn', y),
        ('Mean lower', 250, 2, 0.9, 'hn', y),
        ('Mean higher', 1000, 2, 0.9, 'hn', y),
        ('First five', 500, 2, 0.9, 'hn', y[:5]),
        ('Without LINKUADRO', 500, 2, 0.9, 'hn', y[np.array(names) != 'LINKUADRO']),
    ]:
        prior = halfnorm(scale=1 / halfnorm.ppf(q)) if kind == 'hn' else expon(scale=1 / expon.ppf(q))
        a = mid(-6, 18, 480)[:, None]
        d = mid(0, 12, 480)
        k = d ** (-2)
        p = k / (k + np.exp(a))
        terms = np.array([nbinom.logpmf(t, k, p) for t in subset])
        lp = norm.logpdf(a, np.log(center), sd) + prior.logpdf(d)
        full = lp + terms.sum(0)
        w = np.exp(full - logsumexp(full))
        post = quantiles(w, k, p, [0.05, 0.5, 0.95, 0.99])
        elpd = sum((logsumexp(full) - logsumexp(full - t) for t in terms))
        mu = np.exp(rng.normal(np.log(center), sd, 200000))
        ds = prior.rvs(size=len(mu), random_state=rng)
        ks = ds ** (-2)
        pp = rng.negative_binomial(ks, ks / (ks + mu))
        pre = np.quantile(pp, [0.05, 0.5, 0.95, 0.99], method='inverted_cdf').astype(int).tolist()
        out.append(dict(label=label, prior=pre, post=post, elpd=float(elpd)))
    return out


def comparison() -> dict:
    """Direct LOO, CRPS, predictive moments and paired newsvendor regret.

    Shared moment priors do not force equal fitted predictive moments.
    Seed 20261127+i is restarted for each model and fold, as in the paper.
    """
    results = {}
    draws = {}
    moments = {}
    n = 220
    a = mid(-3, 14, n)
    d = mid(0, 5, n)
    k = d ** (-2)
    mu = np.exp(a[:, None])
    sig = np.sqrt(np.log1p(d * d))
    nodes, ww = leggauss(n // 2)
    lp = norm.logpdf(a[:, None], np.log(500), 2) + halfnorm.logpdf(d, scale=1 / halfnorm.ppf(0.9))
    for model in ['NB', 'PLN']:
        terms = []
        for t in y:
            if model == 'NB':
                ll = nbinom.logpmf(t, k, k / (k + mu))
            else:
                ll = pln_logpmf(t, a[:, None], sig, nodes, ww)
            terms.append(ll)
        full = lp + np.sum(terms, axis=0)
        sc = []
        for i in range(len(y) + 1):
            logp = full if i == len(y) else full - terms[i]
            prob = np.exp(logp - logsumexp(logp))
            rng = np.random.default_rng(20261127 + i)
            ia, ib = np.unravel_index(rng.choice(prob.size, 200000, p=prob.ravel()), prob.shape)
            means = np.exp(a[ia])
            kk = k[ib]
            draw = rng.negative_binomial(kk, kk / (kk + means)) if model == 'NB' else rng.poisson(rng.lognormal(a[ia] - sig[ib] ** 2 / 2, sig[ib]))
            if i == len(y):
                draws[model] = draw
                em = float(np.sum(prob * mu))
                v = float(np.sum(prob * (mu + d * d * mu ** 2 + (mu - em) ** 2)))
                moments[model] = [em, v]
            else:
                sc.append([float(logsumexp(full) - logsumexp(logp)), crps(draw, y[i])])
        results[model] = sc
    nb, pln = (np.array(results['NB']), np.array(results['PLN']))
    diff = nb - pln
    emp = [crps(np.delete(y, i), y[i]) for i in range(len(y))]
    regrets = []
    for r in [4, 1, 0.25]:
        actions = {m: int(np.quantile(x, 1 / (1 + r), method='inverted_cdf')) for m, x in draws.items()}

        def loss(x, a):
            return float(np.mean(r * np.maximum(a - x, 0) + np.maximum(x - a, 0)))
        losses = {m: {a: loss(x, q) for a, q in actions.items()} for m, x in draws.items()}
        regrets.append(dict(
            r=r,
            actions=actions,
            losses=losses,
            regrets={m: losses[m][other] - losses[m][m] for m, other in [('NB', 'PLN'), ('PLN', 'NB')]},
        ))
    return dict(
        scores=results,
        diff=diff.tolist(),
        se=score_diff(diff[:, 0]),
        emp_crps=float(np.mean(emp)),
        moments=moments,
        regret=regrets,
    )


def price_analysis() -> list[dict]:
    """Log-score price sensitivity on eight and seven campaigns; no RNG."""
    out = []
    n = 96
    a = mid(-4, 15, n)[:, None, None]
    d = mid(0, 6, n)[None, :, None]
    k = d ** (-2)
    for mask in [np.ones(len(y), bool), np.array(names) != 'LINKUADRO']:
        yy = y[mask]
        pp = prices[mask]
        nn = np.array(names)[mask].tolist()

        def fit(s):
            beta = np.array([0.0]) if s == 0 else mid(-5 * s, 5 * s, n // 2)
            prior = norm.logpdf(a, np.log(500), 2) + halfnorm.logpdf(d, scale=1 / halfnorm.ppf(0.9)) + (0 if s == 0 else norm.logpdf(beta, scale=s))
            terms = [nbinom.logpmf(t, k, k / (k + np.exp(a + beta * np.log(p / 200)))) for t, p in zip(yy, pp)]
            full = prior + sum(terms)
            return np.array([logsumexp(full) - logsumexp(full - t) for t in terms])
        b = fit(0)
        for s in [0.5, 1.0]:
            diff = fit(s) - b
            out.append(dict(n=len(yy), s=s, names=nn, diff=diff.tolist(), summary=score_diff(diff)))
    return out


def simulation() -> list[dict]:
    """Paired NB2 simulations for the 14 settings in the primary paper.

    Each 500-cohort batch restores its recorded PCG64 state derived from seed
    4491. Profile maximum excludes truth; Bayesian integration uses a log-grid
    Jacobian and 32-node local Hermite quadrature. Wald summaries are conditional
    on availability. Only the three interval procedures reported in the paper are fitted."""
    summaries = []
    reps = 500
    dispersion_grid = np.geomspace(0.0003, 8, 240)
    shape = dispersion_grid ** (-2)
    log_shape = np.log(shape)
    nodes, weights = roots_hermite(32)
    log_grid_step = np.log(dispersion_grid[1] / dispersion_grid[0])
    lr_cutoff = chi2.ppf(0.95, 1)
    for setting in json.loads((ROOT / 'data/provenance/simulation_rng_states.json').read_text())['settings']:
        sample_size, true_mean, true_dispersion = (setting['n'], setting['mu'], setting['truth'])
        rng = np.random.default_rng(4491)
        rng.bit_generator.state = setting['state']
        samples = rng.poisson(true_mean, (reps, sample_size)) if true_dispersion == 0 else rng.negative_binomial(
            true_dispersion ** (-2),
            1 / (1 + true_mean * true_dispersion ** 2),
            (reps, sample_size),
        )
        replicate_results = []
        for sample in samples:
            sample_mean = sample.mean()
            if sample_mean <= 0:
                raise ArithmeticError('All-zero cohort requires separate mean-boundary treatment')
            total_count = sample.sum()
            log_coefficient = (gammaln(sample[:, None] + shape) - gammaln(shape) - gammaln(sample[:, None] + 1)).sum(0)

            def log_likelihood(log_mean_nodes: np.ndarray | float) -> np.ndarray:
                den = np.logaddexp(log_shape, log_mean_nodes)
                return log_coefficient + sample_size * shape * (log_shape - den) + total_count * (log_mean_nodes - den)
            profile = log_likelihood(np.log(sample_mean))
            poisson_log_likelihood = poisson.logpmf(sample, sample_mean).sum()
            mode_index = int(np.argmax(profile))
            maximum_log_likelihood = max(poisson_log_likelihood, profile[mode_index])
            at_boundary = poisson_log_likelihood >= profile[mode_index]
            dispersion_mle = 0.0 if at_boundary else dispersion_grid[mode_index]
            grid_with_zero = np.r_[0, dispersion_grid]
            lr_values = 2 * (maximum_log_likelihood - np.r_[poisson_log_likelihood, profile])
            accepted_indices = np.flatnonzero(lr_values <= lr_cutoff)
            lower_index, upper_index = (accepted_indices[0], accepted_indices[-1])

            def cross(i, mode_index):
                return float(grid_with_zero[i] + (grid_with_zero[mode_index] - grid_with_zero[i]) * (lr_cutoff - lr_values[i]) / (lr_values[mode_index] - lr_values[i]))
            profile_lower = 0.0 if lower_index == 0 else cross(lower_index - 1, lower_index)
            profile_upper = grid_with_zero[-1] if upper_index == len(grid_with_zero) - 1 else cross(upper_index, upper_index + 1)
            null_log_likelihood = poisson_log_likelihood if true_dispersion == 0 else nbinom.logpmf(
                sample,
                true_dispersion ** (-2),
                1 / (1 + sample_mean * true_dispersion ** 2),
            ).sum()
            lr_at_truth = 2 * (maximum_log_likelihood - null_log_likelihood)
            log_mean_scale = np.sqrt((1 / sample_mean + dispersion_grid * dispersion_grid) / sample_size)
            log_mean_nodes = np.log(sample_mean) + np.sqrt(2) * nodes[:, None] * log_mean_scale
            log_marginal = logsumexp(
                log_likelihood(log_mean_nodes) + norm.logpdf(log_mean_nodes, np.log(500), 2) + np.log(weights[:, None]) + nodes[:, None] ** 2,
                axis=0,
            ) + np.log(np.sqrt(2) * log_mean_scale)
            log_mass = log_marginal + halfnorm.logpdf(dispersion_grid, scale=1 / halfnorm.ppf(0.9)) + np.log(dispersion_grid * log_grid_step)
            log_normalizer = logsumexp(log_mass)
            posterior_mass = np.exp(log_mass - log_normalizer)
            posterior_mid_cdf = np.cumsum(posterior_mass) - posterior_mass / 2
            bayes_lower, bayes_upper = np.interp([0.025, 0.975], posterior_mid_cdf, dispersion_grid)
            wald_lower = wald_upper = np.nan
            if not at_boundary and 0 < mode_index < len(dispersion_grid) - 1:
                curvature = (2 * profile[mode_index] - profile[mode_index - 1] - profile[mode_index + 1]) / log_grid_step ** 2
                if curvature > 0:
                    log_mode = np.log(dispersion_grid[mode_index]) + (profile[mode_index + 1] - profile[mode_index - 1]) / (2 * log_grid_step * curvature)
                    wald_lower, wald_upper = np.exp(np.clip(
                        [log_mode - 1.96 / np.sqrt(curvature), log_mode + 1.96 / np.sqrt(curvature)],
                        -700,
                        700,
                    ))
            replicate_results.append([
                at_boundary,
                dispersion_mle,
                lr_at_truth <= lr_cutoff,
                profile_upper - profile_lower,
                bayes_lower <= true_dispersion <= bayes_upper,
                bayes_upper - bayes_lower,
                float(wald_lower <= true_dispersion <= wald_upper) if np.isfinite(wald_lower) else np.nan,
                wald_upper - wald_lower,
            ])
        records = np.array(replicate_results)
        summaries.append(dict(
            n=sample_size,
            mu=float(true_mean),
            truth=float(true_dispersion),
            reps=reps,
            boundary=float(records[:, 0].mean()),
            bias=float(records[:, 1].mean() - true_dispersion),
            rmse=float(np.sqrt(np.mean((records[:, 1] - true_dispersion) ** 2))),
            profile=float(records[:, 2].mean()),
            pwidth=float(np.median(records[:, 3])),
            bayes=float(records[:, 4].mean()),
            bwidth=float(np.median(records[:, 5])),
            wald=float(np.nanmean(records[:, 6])),
            wwidth=float(np.nanmedian(records[:, 7])),
            avail=float(np.isfinite(records[:, 6]).mean()),
        ))
    return summaries


if __name__ == '__main__':
    for name, fun in [
        ('prior', prior_analysis),
        ('comparison', comparison),
        ('price', price_analysis),
        ('simulation', simulation),
    ]:
        R[name] = fun()
        write_json(RESULTS_PATH, R)
        print(name, 'done', flush=True)
