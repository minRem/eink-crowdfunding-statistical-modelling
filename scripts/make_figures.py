"""Create reviewer-facing figures from actual rerun results, never typed summaries."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cache = ROOT / 'build' / 'matplotlib'
cache.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR', str(cache))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

NAVY, CORAL, MUTED = '#1b365d', '#b84a27', '#526371'


def save(figure, destination: Path) -> None:
    for extension in ['png', 'pdf']:
        figure.savefig(destination.with_suffix('.' + extension), dpi=300,
                       bbox_inches='tight', facecolor='white')
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=ROOT / 'results/reproduced')
    args = parser.parse_args()
    result_file = args.results / 'results.json'
    results = json.loads(result_file.read_text())
    with (ROOT / 'data/raw/campaigns.csv').open() as stream:
        campaigns = list(csv.DictReader(stream))
    output = ROOT / 'figures'
    output.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.labelcolor': MUTED, 'text.color': NAVY,
                         'xtick.color': MUTED, 'ytick.color': MUTED,
                         'pdf.fonttype': 42, 'ps.fonttype': 42})
    counts = np.array([int(row['backers']) for row in campaigns])
    differences = np.array([row[0] for row in results['comparison']['diff']])
    order = np.argsort(counts)
    names = [campaigns[index]['campaign'] for index in order]
    colors = [CORAL if name == 'LINKUADRO' else NAVY for name in names]
    positions = np.arange(len(order))
    figure, axes = plt.subplots(1, 2, figsize=(10.5, 4.7), sharey=True,
                               gridspec_kw={'width_ratios': [1.15, 1]})
    axes[0].barh(positions, counts[order], color=colors, height=.58)
    axes[0].set(yticks=positions, yticklabels=names, xlabel='Recorded public backers', xlim=(0, 2650))
    axes[0].set_title('A   Selected funded campaigns', loc='left', fontsize=12, pad=16)
    for index, count in enumerate(counts[order]):
        axes[0].text(count + 35, index, f'{count:,}', va='center', fontsize=9)
    axes[1].barh(positions, differences[order], color=colors, height=.58)
    axes[1].axvline(0, color=MUTED, linewidth=.8)
    axes[1].set(xlabel='Pointwise ΔELPD (NB2 − PLN)', xlim=(-.65, 2.0))
    axes[1].set_title('B   One campaign influences the margin', loc='left', fontsize=12, pad=16)
    for index, value in enumerate(differences[order]):
        axes[1].text(value + (.035 if value >= 0 else -.035), index, f'{value:+.3f}',
                     va='center', ha='left' if value >= 0 else 'right', fontsize=9)
    for axis in axes:
        axis.set_axisbelow(True)
        axis.grid(axis='x', color='#e2e8ee', linewidth=.6)
        axis.spines['left'].set_visible(False)
        axis.tick_params(axis='y', length=0)
    figure.text(.02, .015, 'Convenience sample, N = 8. Predictions condition on funding and ascertainment; counts retain source uncertainty.',
                fontsize=8, color=MUTED)
    figure.subplots_adjust(left=.15, right=.98, bottom=.16, top=.87, wspace=.22)
    save(figure, output / 'cohort_and_scores')

    rows = results['comparison']['regret']
    figure, axis = plt.subplots(figsize=(8.5, 3.7))
    for index, row in enumerate(rows):
        nb, pln = row['actions']['NB'], row['actions']['PLN']
        axis.plot([nb, pln], [index, index], color='#cbd5df', linewidth=3, zorder=1)
        axis.scatter(nb, index+.055, color=NAVY, s=60, label='NB2' if index == 0 else None, zorder=3)
        axis.scatter(pln, index-.055, color=CORAL, marker='s', s=48,
                     label='PLN' if index == 0 else None, zorder=3)
        axis.annotate(f'{nb:,}', (nb,index+.055), xytext=(0,9), textcoords='offset points',
                      ha='center', fontsize=9, color=NAVY)
        axis.annotate(f'{pln:,}', (pln,index-.055), xytext=(0,-15), textcoords='offset points',
                      ha='center', fontsize=9, color=CORAL)
    axis.set(yticks=range(3), yticklabels=['4   (20th percentile)', '1   (median)', '0.25   (80th percentile)'],
             xlabel='Preferred batch size, frames', ylabel='Overstock / shortage cost',
             xlim=(0,1650), ylim=(-.6,2.65))
    axis.set_title('Conditional inventory actions: one frame per backer', loc='left', pad=16, fontsize=13)
    axis.legend(frameon=False, loc='upper left', ncol=2)
    axis.spines['left'].set_visible(False)
    axis.tick_params(axis='y', length=0)
    axis.set_axisbelow(True)
    axis.grid(axis='x', color='#e2e8ee', linewidth=.6)
    figure.text(.02,.012,'Funded, ascertained reference launches only. Cost ratios are illustrative, not verified supplier economics.',
                fontsize=8, color=MUTED)
    figure.subplots_adjust(left=.25, right=.98, bottom=.18, top=.83)
    save(figure, output / 'inventory_actions')
    data = dict(results_sha256=hashlib.sha256(result_file.read_bytes()).hexdigest(),
                campaign_names=[row['campaign'] for row in campaigns], counts=counts.tolist(),
                pointwise_nb_minus_pln=differences.tolist(),
                inventory=[dict(r=row['r'], actions=row['actions']) for row in rows])
    (output / 'figure_data.json').write_text(json.dumps(data, indent=2)+'\n')
    print('Generated two figures in PNG and vector PDF formats from rerun results.')


if __name__ == '__main__':
    main()
