"""Lightweight checks of recorded inputs, result summaries and elementary identities.
Does not replace full reproduction of fitting or simulation.
"""
from .paths import ROOT, DATA_PATH, RESULTS_PATH
import csv, json, math, statistics, ast


def main() -> None:
    p = ROOT
    rows = list(csv.DictReader(DATA_PATH.open()))
    y = [int(r['backers']) for r in rows]
    r = json.loads(RESULTS_PATH.read_text())
    assert len(y) == 8 and statistics.mean(y) == 874.625 and (statistics.median(y) == 635)
    print('Input checks: N=8, mean=874.625, median=635')
    for x in rows:
        if x['fx_rate']:
            amount, rate = (float(x['original_price']), float(x['fx_rate']))
            v = amount / rate if x['fx_convention'] == 'HKD per USD' else amount * rate
            assert abs(v - float(x['reported_entry_usd'])) < 1e-06
            print(x['campaign'], 'recorded-rate arithmetic', round(v, 2))

    def pair(d):
        return [sum(d), math.sqrt(len(d) * statistics.variance(d))]
    for k in ['comparison', 'price']:
        items = [r[k]] if k == 'comparison' else r[k]
        for item in items:
            d = [x[0] for x in item['diff']] if k == 'comparison' else item['diff']
            expected = item['se'] if k == 'comparison' else item['summary']
            assert all((abs(a - b) < 1e-09 for a, b in zip(pair(d), expected)))
            print(k, 'paired score and approximate SE', pair(d))
    assert len(r['simulation']) == 14 and sum((x['reps'] for x in r['simulation'])) == 7000
    for x in r['simulation']:
        for field in ['profile', 'bayes', 'wald', 'avail', 'boundary']:
            assert 0 <= x[field] <= 1
        assert all((x[k] >= 0 for k in ['pwidth', 'bwidth', 'wwidth', 'rmse']))
        assert x['rmse'] + 1e-12 >= abs(x['bias'])
    print('Stored simulation checks: 14 reported settings, 7,000 datasets; bounds and RMSE/bias consistency pass')
    for t in r['comparison']['regret']:
        for m, other in [('NB', 'PLN'), ('PLN', 'NB')]:
            assert abs(t['losses'][m][other] - t['losses'][m][m] - t['regrets'][m]) < 1e-08
            assert t['regrets'][m] >= -1e-08
    print('Decision regret arithmetic passes')
    for file in (ROOT / 'src' / 'eink_crowdfunding').glob('*.py'):
        ast.parse(file.read_text())
    print('Python syntax and stored numerical identities pass; see run manifest for execution status.')


if __name__ == '__main__':
    main()
