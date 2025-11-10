#!/usr/bin/env bash
set -e
# Create dataset if not exist
python data/generate_dataset.py
start=$(date +%s)
python tests/test_pre_opt.py
end=$(date +%s)
duration=$((end - start))
echo "Total test duration: ${duration}s" > logs/time_pre.txt
cp logs/results_pre.json logs/log_pre.txt
