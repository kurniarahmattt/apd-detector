#!/usr/bin/env bash
# Create a new .venv using Python 3.12 and install dependencies.
# Run this after installing Python 3.12 (see EXECUTION.md). Prefer pyenv.

set -e
cd "$(dirname "$0")"

# Prefer pyenv-managed Python (respects .python-version), then python3.12, then python3 >= 3.12
PYTHON=
if command -v python &>/dev/null; then
  minor=$(python -c "import sys; print(sys.version_info.minor)" 2>/dev/null || true)
  if [[ -n "$minor" ]] && [[ "$minor" -ge 12 ]]; then
    PYTHON=python
  fi
fi
if [[ -z "$PYTHON" ]] && command -v python3.12 &>/dev/null; then
  PYTHON=python3.12
fi
if [[ -z "$PYTHON" ]] && command -v python3 &>/dev/null; then
  minor=$(python3 -c "import sys; print(sys.version_info.minor)" 2>/dev/null || true)
  if [[ -n "$minor" ]] && [[ "$minor" -ge 12 ]]; then
    PYTHON=python3
  fi
fi

if [[ -z "$PYTHON" ]]; then
  echo "Python 3.12 not found."
  echo ""
  echo "Recommended: install with pyenv (no sudo, per-project version):"
  echo "  brew install pyenv"
  echo "  # Add pyenv to your shell (see https://github.com/pyenv/pyenv#installation)"
  echo "  pyenv install 3.12"
  echo "  pyenv local 3.12    # in this project folder"
  echo "  ./setup_venv_312.sh"
  echo ""
  echo "Alternative (Homebrew):"
  echo "  brew install python@3.12"
  echo "  export PATH=\"/opt/homebrew/opt/python@3.12/bin:\$PATH\""
  echo "  ./setup_venv_312.sh"
  exit 1
fi

echo "Using: $PYTHON ($($PYTHON --version))"
echo "Removing old .venv (if any)..."
rm -rf .venv
echo "Creating new .venv..."
"$PYTHON" -m venv .venv
echo "Activating and installing dependencies..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo ""
echo "Done. Activate the venv with:"
echo "  source .venv/bin/activate"
echo "Then run:  streamlit run boilerplate.py"
