#!/usr/bin/env bash
set -e
echo "Generating test datasets (heavy)"
python generate_dataset.py 10000

echo "Generating sample smaller dataset"
python generate_dataset.py 150 Project_A_PreOptimization/data/notes_dataset.json Project_B_PostOptimization/data/notes_dataset.json

echo "Setting up Project A"
sh Project_A_PreOptimization/setup.sh
echo "Running Project A tests"
sh Project_A_PreOptimization/run_tests.sh

echo "Setting up Project B"
sh Project_B_PostOptimization/setup.sh
echo "Running Project B tests"
sh Project_B_PostOptimization/run_tests.sh

echo "Running canonical test vectors"
python verify_cases.py

echo "Aggregating"
python aggregate_results.py
echo "Done. See compare_report.md"
