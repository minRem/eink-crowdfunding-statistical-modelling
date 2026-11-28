"""Compare new computations to the recorded primary-paper numerical reference."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from eink_crowdfunding.paths import write_json


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT / 'results/reproduced')
    args = parser.parse_args()
    reference = json.loads((ROOT / 'results/reference/results.json').read_text())
    reproduced = json.loads((args.results / 'results.json').read_text())
    differences, compared = [], []

    def compare(expected, actual, path=''):
        if isinstance(expected, dict):
            if set(expected) != set(actual):
                differences.append(dict(path=path, issue='dictionary keys differ'))
            for key in expected.keys() & actual.keys():
                compare(expected[key], actual[key], path + '/' + key)
        elif isinstance(expected, list):
            if len(expected) != len(actual):
                differences.append(dict(path=path, issue='list lengths differ'))
            for index, (left, right) in enumerate(zip(expected, actual)):
                compare(left, right, path + '/' + str(index))
        elif isinstance(expected, (float, int)) and not isinstance(expected, bool):
            absolute = abs(expected - actual)
            compared.append(absolute)
            if not np.isclose(expected, actual, atol=1e-7, rtol=1e-10):
                differences.append(dict(path=path, recorded=expected, reproduced=actual, absolute=absolute))
        elif expected != actual:
            differences.append(dict(path=path, recorded=expected, reproduced=actual))

    compare(reference, reproduced)
    input_manifest = json.loads((ROOT / 'docs/input_manifest.json').read_text())
    data_hash = hashlib.sha256((ROOT / 'data/raw/campaigns.csv').read_bytes()).hexdigest()
    original_hash = next(row['sha256'] for row in input_manifest if row['original_path'] == 'campaigns.csv')
    assert data_hash == original_hash, 'Raw dataset bytes changed'
    assert len(reproduced['simulation']) == 14
    assert sum(row['reps'] for row in reproduced['simulation']) == 7000
    execution = json.loads((args.results / 'run_manifest.json').read_text())
    execution_complete = execution['complete'] and all(row['exit_code'] == 0 for row in execution['tasks'])
    full_tasks = {'baseline', 'price8', 'price7', 'sensitivity', 'validation', 'analysis', 'intervals', 'counts', 'integrity'}
    executed_tasks = {row['task'] for row in execution['tasks']}
    execution_complete = execution_complete and executed_tasks == full_tasks
    source_matches = all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
                         for name, digest in execution['source_sha256'].items())
    report = dict(numerical_values_compared=len(compared), maximum_absolute_difference=max(compared),
                  tolerance='atol=1e-7, rtol=1e-10', differences=differences,
                  raw_data_sha256=data_hash, data_unchanged=True,
                  complete_execution=execution_complete, source_matches_run_manifest=source_matches)
    write_json(args.results / 'reference_comparison.json', report)
    print(json.dumps(report, indent=2))
    if differences or not execution_complete or not source_matches:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
