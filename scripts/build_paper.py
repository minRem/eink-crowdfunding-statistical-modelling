"""Build the standalone primary manuscript twice; keep intermediates out of papers/."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    compiler = shutil.which('pdflatex')
    if compiler is None:
        raise SystemExit('Install a TeX distribution providing pdflatex and the packages in the manuscript.')
    build = ROOT / 'build' / 'latex'
    build.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment.setdefault('SOURCE_DATE_EPOCH', '1795737600')
    command = [compiler, '-interaction=nonstopmode', '-halt-on-error',
               '-output-directory', str(build), str(ROOT / 'papers' / 'research_paper.tex')]
    for pass_number in (1, 2):
        with (build / f'pass_{pass_number}.txt').open('w') as stream:
            subprocess.run(command, cwd=ROOT, env=environment,
                           stdout=stream, stderr=subprocess.STDOUT, check=True)
    shutil.copyfile(build / 'research_paper.pdf', ROOT / 'papers' / 'research_paper.pdf')
    print('Built papers/research_paper.pdf; detailed TeX logs are in build/latex/.')


if __name__ == '__main__':
    main()
