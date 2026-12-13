#!/usr/bin/env bash
# One-time setup for macOS (Apple Silicon). Run: bash setup.sh
set -e
command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
brew list --cask temurin@17 >/dev/null 2>&1 || brew install --cask temurin@17
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p data results
[ -f data/web-Google.txt ] || { curl -L -o data/web-Google.txt.gz https://snap.stanford.edu/data/web-Google.txt.gz && gunzip data/web-Google.txt.gz; }
echo "Setup done. Next: export JAVA_HOME=\$(/usr/libexec/java_home -v 17); source .venv/bin/activate; bash run_all.sh quick"
