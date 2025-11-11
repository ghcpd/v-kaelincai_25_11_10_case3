#!/usr/bin/env bash
set -e
echo "Running tests for Project B (Post-Optimization)"
python -m pytest -q tests/test_post_opt.py
echo "Done" > logs/log_post.txt
