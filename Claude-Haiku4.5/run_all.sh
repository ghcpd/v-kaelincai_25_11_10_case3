#!/bin/bash
# Master Script: Run both Project A and Project B, generate comparison report

echo "==============================================="
echo "PERFORMANCE OPTIMIZATION EVALUATION - MASTER"
echo "==============================================="
echo ""
echo "This script runs both pre-optimization and post-optimization projects,"
echo "collects metrics, and generates a comprehensive comparison report."
echo ""

# Create results directory
mkdir -p results

# Run Project A (Pre-Optimization)
echo "=========================================="
echo "RUNNING PROJECT A: PRE-OPTIMIZATION"
echo "=========================================="
echo ""
cd Project_A_PreOptimization
bash run_tests.sh
cd ..

# Copy results
cp Project_A_PreOptimization/logs/results_pre.json results/ 2>/dev/null || echo "Note: Pre-optimization results not found"

echo ""
echo ""

# Run Project B (Post-Optimization)
echo "=========================================="
echo "RUNNING PROJECT B: POST-OPTIMIZATION"
echo "=========================================="
echo ""
cd Project_B_PostOptimization
bash run_tests.sh
cd ..

# Copy results
cp Project_B_PostOptimization/logs/results_post.json results/ 2>/dev/null || echo "Note: Post-optimization results not found"

echo ""
echo ""

# Generate comparison report
echo "=========================================="
echo "GENERATING COMPARISON REPORT"
echo "=========================================="
echo ""
python generate_comparison_report.py

echo ""
echo "==============================================="
echo "PERFORMANCE EVALUATION COMPLETE"
echo "==============================================="
echo ""
echo "Results saved to:"
echo "  - results/results_pre.json (Pre-optimization metrics)"
echo "  - results/results_post.json (Post-optimization metrics)"
echo "  - results/aggregated_metrics.json (Aggregated results)"
echo "  - compare_report.md (Detailed comparison report)"
echo ""
