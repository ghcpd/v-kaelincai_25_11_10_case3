# Evaluation of Performance Optimization: Project A (Pre-Optimization) and Project B (Post-Optimization)

This repository implements a simulated note-taking app with two versions: an unoptimized server (Project A) and an optimized server (Project B). Each project includes a dataset, test harness, and scripts to reproduce the performance measurements and compare the results.

## Goals
- Demonstrate a clear, measurable performance improvement by moving from a synchronous full-data load pattern to a paginated, cached, and async pre-computation approach.
- Provide reproducible test data, scripts, and quantitative reports.

## How to run
Prerequisites: Python 3.8+, virtualenv, Git/Bash

From the repository root, run the master script (Bash):

```bash
bash run_all.sh
```

This will:
- Create virtual environments and install dependencies for both projects
- Generate datasets
- Run tests for both projects
- Generate aggregated results and a Markdown report

## Files
- `Project_A_PreOptimization/`: Unoptimized Flask app, dataset generator, tests, scripts and logs
- `Project_B_PostOptimization/`: Optimized version with caching and pagination
- `test_data.json`: Shared test vectors used by both projects
- `results/`: Output metrics and aggregated results
- `compare_report.md`: Human-readable comparison

## Test data
Each test case in `test_data.json` has these fields:
- name: test identifier
- input: query parameters for the `/notes` endpoint
- expected_threshold_ms: time threshold to be used for pass/fail
- concurrency: number of concurrent requests to simulate

## Acceptance Criteria
- For large datasets (10k notes), the optimized server should achieve average page load time ≤ 500ms and correctness should be 100%.
- Tests report metrics including average response time, memory (RSS), CPU, and pass/fail conditions.

## Notes and Limitations
- This is a reproducible, local simulation. Real network overhead, storage I/O, and server concurrency behave differently in production.
- Measurements are approximate: CPU and memory can vary. The scripts sample CPU using psutil; use a profiler for more precise metrics.
- For Windows users, use Git Bash or WSL to run shell scripts. Also PowerShell-compatible scripts can be added if needed.

## Next steps
- Add a JavaScript frontend to visualize initial paint time vs background load.
- Add stress tests using locust or k6.
- Add CI integration for automatic regression detection.
