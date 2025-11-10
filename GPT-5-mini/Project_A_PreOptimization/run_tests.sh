#!/bin/bash
set -e
# Start the app in background
python -u src/app_pre.py &
APP_PID=$!
sleep 1
# Run tests
python tests/test_pre_opt.py
# Kill app
kill $APP_PID || true
