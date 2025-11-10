# Windows PowerShell script to run both projects' tests and produce a comparison report
Set-StrictMode -Version Latest
$root = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Project A
Push-Location "$root\Project_A_PreOptimization"
if (-Not (Test-Path ".venv")) { python -m venv .venv }
# Activate venv (PowerShell) - skip activation; use pip directly
python -m pip install -r requirements.txt
python data/generate_dataset.py
python tests/test_pre_opt.py
Pop-Location

# Project B
Push-Location "$root\Project_B_PostOptimization"
if (-Not (Test-Path ".venv")) { python -m venv .venv }
python -m pip install -r requirements.txt
python data/generate_dataset.py
python tests/test_post_opt.py
Pop-Location

# Compare results
python compare_results.py
Write-Output "Completed. See results/aggregated_metrics.json and compare_report.md"
