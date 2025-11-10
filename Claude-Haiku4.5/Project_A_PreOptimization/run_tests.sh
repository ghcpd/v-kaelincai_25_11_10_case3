#!/bin/bash
# Project A - Pre-Optimization Test Execution Script

echo "=========================================="
echo "PROJECT A - PRE-OPTIMIZATION TEST SUITE"
echo "=========================================="
echo ""

# Setup environment
echo "Setting up environment..."
bash setup.sh

# Run tests
echo ""
echo "Running tests..."
cd tests
python test_pre_opt.py
cd ..

# Check if results were generated
if [ -f "logs/results_pre.json" ]; then
    echo ""
    echo "Test results saved to logs/results_pre.json"
    echo ""
    echo "Summary of results:"
    python -m json.tool logs/results_pre.json | head -30
fi

echo ""
echo "=========================================="
echo "PRE-OPTIMIZATION TESTS COMPLETE"
echo "=========================================="
