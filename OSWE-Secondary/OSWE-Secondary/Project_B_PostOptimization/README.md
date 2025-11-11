Project B — Post-Optimization (Optimized Implementation)

This project contains an optimized notes API.

Key optimizations:
- Pagination: `/notes?page=X&page_size=Y` returns only the necessary subset.
- Background prefetch: the first-page call triggers a background thread to prefetch the remaining notes.
- Lazy processing: expensive per-note processing is done only for background fetch or explicit requests.

The test `test_post_opt.py` checks that the first page loads fast (< 500ms even with 10,000 notes) and that concurrency is stable.

Run tests with:
1. Setup environment: sh setup.sh
2. Run tests: sh run_tests.sh
