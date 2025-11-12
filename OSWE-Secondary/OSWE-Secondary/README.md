# Evaluation of Prime, Secondary, Haiku, and GPT-5-mini on Feature & Improvement – Performance Optimization

This workspace contains two projects showing performance optimization improvements in a simple notes API.

Usage:
1. On Windows PowerShell, run the Python generator and tests, or use bash:

   - Powershell:
	   python .\generate_dataset.py 10000; sh .\run_all.sh
   - Bash (Linux/macOS):
	   sh run_all.sh

2. The script will generate datasets, set up and run tests for both projects, and aggregate results.
3. Results will be saved to `results/aggregated_metrics.json` and `compare_report.md`.

Acceptance criteria:
- Post-optimization should return first page in <= 500 ms for 10,000 notes.
- Pre-optimization full load should be slower (> 500 ms) for 10,000 notes.
- Correctness: no corrupted entries returned; empty dataset handled.

Example API inputs/outputs:

- Input (GET): /notes?page=1&page_size=10
- Example Output (JSON):

	{"notes": [{"id":"n1","title":"Note 1", "content":"..."}, ...], "page":1, "page_size": 10, "total": 10000, "load_time_ms": 20}


