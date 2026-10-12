"""Run the pinned 50-company evaluation using an existing compatible environment.

Standard-library launcher: no installation, training, model downloads or original
workbook edits. The separately documented runtime amendment uses Ollama 0.40.2.
"""
import argparse
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / 'research'
BUNDLE = RESEARCH / 'outputs/final_test_runtime_2026-10-11'


def select_python(explicit, expected):
    old = Path.home() / 'Desktop/venture-sourcing-lab-research-r1-single-reviewer-calibration-2026-10-04'
    candidates = [explicit] if explicit else [
        ROOT / '.venv/bin/python',
        old / '.venv/bin/python',
        old / 'venture-sourcing-lab-research-r1-single-reviewer-calibration-2026-10-04/.venv/bin/python',
        old / 'venture-sourcing-lab-research-r1-single-reviewer-calibration/.venv/bin/python',
        Path(sys.executable),
    ]
    probe = "import importlib.metadata as m,json; names=" + repr(list(expected)) + "; print(json.dumps({n:m.version(n) for n in names}))"
    failures = []
    for candidate in candidates:
        if not candidate or not candidate.is_file():
            continue
        result = subprocess.run([str(candidate), '-c', probe], text=True, capture_output=True)
        if result.returncode:
            failures.append(f'{candidate}: {result.stderr.strip().splitlines()[-1]}')
            continue
        actual = json.loads(result.stdout)
        if actual == expected:
            return candidate
        failures.append(f'{candidate}: installed versions {actual}')
    raise RuntimeError('No existing environment matches the experiment. Nothing was installed.\nExpected: '
                       + json.dumps(expected) + '\n' + '\n'.join(failures)
                       + '\nPaste this output into the project conversation.')


def run(argv):
    subprocess.run([str(v) for v in argv], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python', type=Path, help='Optional existing virtual-environment Python')
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    protocol = json.loads((BUNDLE / 'protocol.json').read_text())
    executable = select_python(args.python, protocol['encoder_runtime']['packages'])
    print(f'Using existing environment: {executable}', flush=True)
    # Verify the frozen source/model files before the model run or any output reuse.
    check = "import sys;sys.path.insert(0,'research/scripts');import fresh_test_ollama_0402 as f;f.load_setup();print('Frozen study files verified.')"
    run([executable, '-c', check])
    if args.check_only:
        print('Environment and study files verified; no inference performed.')
        return
    packet = RESEARCH / 'outputs/final_review_2026-10-09/review-packet.json'
    labels = RESEARCH / 'outputs/final_review_labels_2026-10-11/labels.json'
    scoring = RESEARCH / 'outputs/fresh_scoring_2026-10-11_ollama0402'
    evaluation = RESEARCH / 'outputs/fresh_evaluation_2026-10-11_ollama0402'
    adapter = RESEARCH / 'scripts/fresh_test_ollama_0402.py'
    if not (scoring / 'predictions.json').exists():
        print('Scoring 50 companies. Reviewer labels and notes are excluded from model input.', flush=True)
        run([executable, adapter, 'score', '--packet', packet, '--output', scoring,
             '--model', Path.home() / '.cache/venture-sourcing-models/minilm'])
    else:
        print('Reusing completed predictions; no repeat model run.', flush=True)
    if not evaluation.exists():
        print('Evaluating against the saved human labels.', flush=True)
        run([executable, adapter, 'evaluate', '--packet', packet,
             '--predictions', scoring / 'predictions.json', '--labels', labels,
             '--output', evaluation])
    elif not (evaluation / 'metrics.json').is_file():
        raise RuntimeError('Incomplete evaluation directory exists. Preserve it and share the error; it was not overwritten.')
    else:
        print('Preserving the first completed evaluation.', flush=True)
    archive = ROOT / 'fresh-review-results-2026-10-11.zip'
    if archive.exists():
        raise RuntimeError(f'Results ZIP already exists and was not overwritten: {archive}')
    # This archive contains results and provenance, not the local model checkpoint.
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for directory in [scoring, evaluation, BUNDLE]:
            for path in sorted(directory.rglob('*')):
                if path.is_file():
                    z.write(path, path.relative_to(ROOT))
        for path in [packet, labels]:
            z.write(path, path.relative_to(ROOT))
    print(f'Finished. Upload this file to the project conversation:\n{archive}', flush=True)
    if platform.system() == 'Darwin':
        subprocess.run(['open', '-R', str(archive)], check=False)


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f'Cannot finish: {exc}', file=sys.stderr)
        sys.exit(1)
