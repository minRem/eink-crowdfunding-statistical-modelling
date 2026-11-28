"""Check numerical LaTeX tables against the primary-paper computations.

These checks validate rounding and correspondence, not the scientific truth
of the source records or every qualitative statement in the manuscript.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from eink_crowdfunding.paths import write_json


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT / 'results/reproduced')
    args = parser.parse_args()
    text = (ROOT / 'papers/research_paper.tex').read_text()
    results = json.loads((args.results / 'results.json').read_text())
    validation = json.loads((args.results / 'validation.json').read_text())
    intervals = json.loads((args.results / 'dispersion_intervals.json').read_text())
    with (ROOT / 'data/raw/campaigns.csv').open() as stream:
        campaigns = list(csv.DictReader(stream))
    checks = []

    def table(label):
        position = text.index('\\label{' + label + '}')
        start = text.rfind('\\begin{table}', 0, position)
        end = text.index('\\end{table}', position)
        block = text[start:end]
        body = block.split('\\midrule', 1)[1].split('\\bottomrule', 1)[0]
        return [row.strip() for row in body.split('\\\\') if '&' in row]

    def numbers(value):
        return [float(item.replace(',', '')) for item in re.findall(r'[-+]?\d[\d,]*(?:\.\d+)?', value)]

    def close(label, displayed, computed, decimals):
        displayed, computed = np.asarray(displayed), np.asarray(computed)
        tolerance = .5 * 10.**(-np.asarray(decimals)) + 1e-8
        if displayed.shape != computed.shape or np.any(np.abs(displayed-computed) > tolerance):
            raise AssertionError(f'{label}: displayed {displayed}, computed {computed}')
        checks.append(label)

    # Primary interior and supplementary simulation tables.
    for row in table('tab:coverage'):
        values = numbers(row)
        n, truth = values[:2]
        record = next(v for v in results['simulation'] if v['n'] == n and v['mu'] > 800 and abs(v['truth']-truth) < .0005)
        expected = [n, truth, record['bias'], record['rmse'], 100*record['profile'], 100*record['bayes'],
                    100*record['wald'], record['pwidth'], record['bwidth'], record['wwidth']]
        close(f'coverage n={n}, delta={truth}', values, expected, [0,3,3,3,1,1,1,3,3,3])
    for row in table('tab:suppcoverage'):
        values = numbers(row)
        mu, truth = values[:2]
        record = next(v for v in results['simulation'] if v['n'] == 8 and round(v['mu']) == mu and abs(v['truth']-truth) < .0005)
        expected = [round(record['mu']), record['truth'], 100*record['boundary'], record['bias'], record['rmse'],
                    100*record['profile'], 100*record['bayes'], 100*record['wald'], 100*record['avail'],
                    record['pwidth'], record['bwidth'], record['wwidth']]
        close(f'supplement mu={mu}, delta={truth}', values, expected, [0,3,1,3,3,1,1,1,1,3,3,3])
    for row, record in zip(table('tab:prior'), results['prior']):
        cells = row.split('&')
        assert cells[0].strip() == record['label']
        close('prior '+record['label'], numbers('&'.join(cells[1:])), record['prior']+record['post'], 0)
    for index, row in enumerate(table('tab:point')):
        cells = row.split('&')
        assert cells[0].strip() == campaigns[index]['campaign']
        expected = [results['comparison']['diff'][index][0], results['price'][0]['diff'][index], results['price'][1]['diff'][index]]
        close('pointwise '+cells[0].strip(), numbers('&'.join(cells[1:])), expected, 3)
    for row, record in zip(table('tab:price'), results['price']):
        price_records = json.loads((args.results / f'price_n{record["n"]}.json').read_text())
        price = next(v for v in price_records if v['resolution'] == 96 and v['slope_sd'] == record['s'])
        expected = [record['n'], record['s'], *record['summary'], price['mean_crps_difference']]
        close(f'price n={record["n"]}, sd={record["s"]}', numbers(row), expected, [0,1,3,3,1])
    for row, record in zip(table('tab:regret'), results['comparison']['regret']):
        expected = [record['r'], record['actions']['NB'], record['actions']['PLN'], record['losses']['NB']['NB'],
                    record['losses']['PLN']['PLN'], record['regrets']['NB'], record['regrets']['PLN']]
        close('regret '+str(record['r']), numbers(row), expected, [2,0,0,1,1,1,1])
    fitted = {row['model']: row for row in validation if row['resolution'] == 220}
    for index, row in enumerate(table('tab:batch')):
        displayed = numbers('&'.join(row.split('&')[2:]))
        expected = [fitted[model]['unit_scenarios'][index]['actions'][j] for j in range(3) for model in ['NB','PLN']]
        close('unit mix '+str(index), displayed, expected, 0)
    model_rows = table('tab:models')
    expected_rows = [
        [sum(v[0] for v in fitted[m]['scores']) for m in ['NB','PLN']],
        [np.mean([v[1] for v in fitted[m]['scores']]) for m in ['NB','PLN']],
        *[[fitted[m]['quantiles'][q] for m in ['NB','PLN']] for q in range(4)],
    ]
    for index, (row, expected) in enumerate(zip(model_rows, expected_rows)):
        displayed = numbers('&'.join(row.split('&')[1:]).replace('$-$','-'))
        close('model summary '+str(index), displayed, expected, [2,1,0,0,0,-2][index])
    for row in table('tab:cohort'):
        cells = row.split('&')
        name = cells[0].split('\\textit')[0].strip()
        record = next(v for v in campaigns if v['campaign'] == name)
        close('cohort '+name, [numbers(cells[3])[0], numbers(cells[4])[0]],
              [int(record['backers']),float(record['reported_entry_usd'])], [0,2])
    close('observed credible interval', [.623,1.357], intervals['credible'], 3)
    close('observed profile interval', [.605,1.471], intervals['profile'], 3)
    assert 'Generative AI was used to assist with methodological exploration and computational checks during the research process.' in text
    assert not re.search(r'technical.archive|bootstrap|spike.and.slab', text, re.I)
    report = dict(status='pass', checks=len(checks), checked_items=checks,
                  limitation='Numeric table correspondence and selected intervals; not every prose claim or source fact.')
    write_json(args.results / 'manuscript_comparison.json', report)
    print(f'Passed {len(checks)} manuscript table/interval checks.')


if __name__ == '__main__':
    main()
