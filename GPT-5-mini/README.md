# Evaluation of Optimizations

This workspace contains two projects demonstrating pre- and post-optimization implementations for a notes-loading API.

Run the pipeline:

On Unix-like shells:

    ./run_all.sh

On Windows PowerShell:

    .\run_all.ps1

This will generate datasets, run pre- and post- tests, and aggregate results.

See compare_report.md and results/aggregated_metrics.json for outputs.

Experiment summary:

Project A implements a synchronous full-data load endpoint that reads and processes all notes on every request. Project B implements a paginated async-first approach that returns a small page quickly and prefetches additional data in the background. Tests assert functional correctness and measure response time improvements.
