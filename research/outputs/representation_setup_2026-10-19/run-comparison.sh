#!/bin/bash
set -eu
bundle_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$bundle_dir"
comparison_python=""
for candidate in "$HOME/Documents/venture-sourcing-lab/.venv/bin/python" "$HOME/Documents/GitHub/venture-sourcing-lab/.venv/bin/python" "$HOME"/Desktop/venture-sourcing-lab*/.venv/bin/python "$HOME"/Desktop/venture-sourcing-lab*/*/.venv/bin/python; do
  if [ -x "$candidate" ] && "$candidate" -c 'import numpy, sklearn, sentence_transformers' >/dev/null 2>&1; then
    comparison_python="$candidate"
    break
  fi
done
if [ -z "$comparison_python" ]; then
  if command -v python3 >/dev/null && python3 -c 'import numpy, sklearn, sentence_transformers' >/dev/null 2>&1; then comparison_python="$(command -v python3)"; fi
fi
if [ -z "$comparison_python" ]; then
  echo 'No existing Python environment with numpy, scikit-learn and sentence-transformers was found. Paste this message into our conversation; no files were changed.'
  exit 1
fi
echo "Using existing environment: $comparison_python"
"$comparison_python" research/scripts/compare_representations.py
