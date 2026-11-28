"""Run the primary-paper analyses, retaining logs and honest execution status."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from eink_crowdfunding.paths import write_json

TASKS = {
    'baseline': ['baseline'],
    'price8': ['price'],
    'price7': ['price', '--exclude-linkuadro'],
    'sensitivity': ['sensitivity'],
    'validation': ['validation'],
    'analysis': ['analysis'],
    'intervals': ['credible_interval'],
    'counts': ['count_sensitivity'],
    'integrity': ['verify'],
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tasks', nargs='+', choices=list(TASKS), default=list(TASKS))
    parser.add_argument('--output', type=Path, default=ROOT / 'results' / 'reproduced')
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT / 'results' / 'reference' or (ROOT / 'results' / 'reference') in output.parents:
        parser.error('The reference results are immutable; choose another output directory')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'logs').mkdir(exist_ok=True)
    environment = os.environ.copy()
    environment.update(PYTHONPATH=str(ROOT / 'src'), EINK_RESULTS_DIR=str(output), PYTHONUNBUFFERED='1')
    manifest = {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'python': platform.python_version(), 'platform': platform.platform(),
        'dependencies': {name: importlib.metadata.version(name) for name in ['numpy', 'scipy', 'matplotlib']},
        'data_sha256': hashlib.sha256((ROOT / 'data/raw/campaigns.csv').read_bytes()).hexdigest(),
        'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sorted((ROOT / 'src').rglob('*.py'))},
        'tasks': [], 'complete': False,
    }
    manifest_path = output / 'run_manifest.json'
    write_json(manifest_path, manifest)
    for name in args.tasks:
        command = [sys.executable, '-m', 'eink_crowdfunding.' + TASKS[name][0], *TASKS[name][1:]]
        started = time.monotonic()
        print(f'Running {name}', flush=True)
        with (output / 'logs' / f'{name}.txt').open('w') as stream:
            completed = subprocess.run(command, cwd=ROOT, env=environment, stdout=stream, stderr=subprocess.STDOUT)
        record = dict(task=name, command=['python', *command[1:]], exit_code=completed.returncode,
                      seconds=round(time.monotonic() - started, 3), log=f'logs/{name}.txt')
        manifest['tasks'].append(record)
        write_json(manifest_path, manifest)
        print(f'{name}: exit {completed.returncode} ({record["seconds"]:.1f}s)', flush=True)
        if completed.returncode:
            raise SystemExit(f'Failed {name}; inspect {output / record["log"]}')
    manifest['complete'] = True
    manifest['completed_utc'] = datetime.now(timezone.utc).isoformat()
    write_json(manifest_path, manifest)


if __name__ == '__main__':
    main()
