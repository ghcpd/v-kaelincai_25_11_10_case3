#!/bin/bash
set -e
# Generate datasets
python Project_A_PreOptimization/data/generate_notes.py 10000
cp Project_A_PreOptimization/data/notes_dataset.json Project_B_PostOptimization/data/notes_dataset.json

# Run Project A
pushd Project_A_PreOptimization
./run_tests.sh
popd

# Run Project B
pushd Project_B_PostOptimization
./run_tests.sh
popd

# Aggregate results
python tools/aggregate_results.py
