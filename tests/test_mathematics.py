"""Independent mathematical checks; no frozen-output comparison is used here."""
from pathlib import Path
import sys
import unittest

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.stats import nbinom, norm, poisson

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from eink_crowdfunding.numerics import empirical_crps, nb_mixture_quantiles, pln_logpmf


class MathematicalChecks(unittest.TestCase):
    def test_empirical_crps_against_pairwise_definition(self):
        values = np.array([0., 2., 2., 17.])
        direct = np.abs(values - 5).mean() - .5 * np.abs(values[:, None] - values).mean()
        self.assertAlmostEqual(empirical_crps(values, 5), direct, places=12)

    def test_gamma_kernel_pln_against_adaptive_log_rate_integral(self):
        # An independent integral in log rate checks the Gamma-quantile kernel,
        # mean correction and Jacobian at both low and high count scales.
        nodes, weights = leggauss(600)
        for count, mean, dispersion in [(3, 5., .7), (100, 120., .9), (1800, 900., .8)]:
            sigma = np.sqrt(np.log1p(dispersion**2))
            location = np.log(mean) - sigma**2 / 2
            def integrand(z):
                return np.exp(poisson.logpmf(count, np.exp(z)) + norm.logpdf(z, location, sigma))
            independent, _ = quad(integrand, location - 12*sigma, location + 12*sigma,
                                  epsabs=1e-12, epsrel=1e-10, points=[np.log(count)])
            actual = np.exp(pln_logpmf(count, np.array(np.log(mean)), np.array(sigma), nodes, weights))
            self.assertLess(abs(actual / independent - 1), 2e-4)

    def test_nb_predictive_integer_inversion(self):
        size, probability = 1.7, .12
        requested = [.05, .5, .95]
        actual = nb_mixture_quantiles(np.array([1.]), size, probability, requested)
        np.testing.assert_array_equal(actual, nbinom.ppf(requested, size, probability))

    def test_discrete_newsvendor_and_compound_variance(self):
        demand = np.array([0, 2, 7, 15])
        probability = np.array([.1, .4, .3, .2])
        for ratio in [.25, 1., 4.]:
            quantile = demand[np.flatnonzero(np.cumsum(probability) >= 1/(1+ratio))[0]]
            losses = [np.dot(probability, ratio*np.maximum(a-demand, 0)+np.maximum(demand-a, 0))
                      for a in range(20)]
            self.assertEqual(quantile, np.argmin(losses))
        unit_values, unit_mass = np.arange(3), np.array([.05, .8, .15])
        unit_mean = np.dot(unit_values, unit_mass)
        unit_variance = np.dot(unit_values**2, unit_mass) - unit_mean**2
        self.assertAlmostEqual(unit_mean, 1.1)
        self.assertAlmostEqual(unit_variance, .19)


if __name__ == '__main__':
    unittest.main()
