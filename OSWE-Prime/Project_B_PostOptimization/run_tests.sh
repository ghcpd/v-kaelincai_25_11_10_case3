#!/usr/bin/env bash
set -e
# Create dataset if not exist
python data/generate_dataset.py
start=$(date +%s)
python tests/test_post_opt.py
end=$(date +%s)
duration=$((end - start))
echo "Total test duration: ${duration}s" > logs/time_post.txt
cp logs/results_post.json logs/log_post.txt
