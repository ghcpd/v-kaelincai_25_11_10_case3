#!/bin/bash
# Project B - Post-Optimization Test Execution Script

echo "=========================================="
echo "PROJECT B - POST-OPTIMIZATION TEST SUITE"
echo "=========================================="
echo ""

# Setup environment
echo "Setting up environment..."
bash setup.sh

# Run tests
echo ""
echo "Running tests..."
cd tests
python test_post_opt.py
cd ..

# Check if results were generated
if [ -f "logs/results_post.json" ]; then
    echo ""
    echo "Test results saved to logs/results_post.json"
    echo ""
    echo "Summary of results:"
    python -m json.tool logs/results_post.json | head -30
fi

echo ""
echo "=========================================="
echo "POST-OPTIMIZATION TESTS COMPLETE"
echo "=========================================="
