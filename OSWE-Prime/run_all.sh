#!/usr/bin/env bash
set -e
ROOT_DIR=$(cd $(dirname "$0"); pwd -P)

# Project A
cd "$ROOT_DIR/Project_A_PreOptimization"
python -m venv .venv || true
source .venv/bin/activate
pip install -r requirements.txt
python data/generate_dataset.py
bash run_tests.sh || true

# Project B
cd "$ROOT_DIR/Project_B_PostOptimization"
python -m venv .venv || true
source .venv/bin/activate
pip install -r requirements.txt
python data/generate_dataset.py
bash run_tests.sh || true

# Compare results
cd "$ROOT_DIR"
python compare_results.py

echo "Run complete. See results/aggregated_metrics.json and compare_report.md"
