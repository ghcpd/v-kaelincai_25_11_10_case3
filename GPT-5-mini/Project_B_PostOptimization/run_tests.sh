#!/bin/bash
set -e
# Start the quart app in background
python -u src/app_post.py &
APP_PID=$!
sleep 1
# Run async tests
python tests/test_post_opt.py
# Kill app
kill $APP_PID || true
