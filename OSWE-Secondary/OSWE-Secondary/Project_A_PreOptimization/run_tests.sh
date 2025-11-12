#!/usr/bin/env bash
set -e
echo "Running tests for Project A (Pre-Optimization)"
python -m pytest -q tests/test_pre_opt.py
echo "Done" > logs/log_pre.txt
