import requests
import time
import json
import os
import threading
import psutil

BASE_URL = os.environ.get('PRE_URL', 'http://127.0.0.1:5001')

with open('../data/notes_dataset.json', 'r', encoding='utf-8') as f:
    NOTES = json.load(f)


def run_test_case(input_payload, expected_max_ms, case_name):
    params = input_payload.copy()
    start = time.time()
    resp = requests.get(f"{BASE_URL}/notes", params=params)
    elapsed = (time.time() - start) * 1000
    data = resp.json()
    ok = (elapsed <= expected_max_ms) and (len(data.get('notes', [])) == len(NOTES))
    # collect basic resource stats
    proc = psutil.Process()
    mem = proc.memory_info().rss
    cpu = proc.cpu_percent(interval=0.1)
    print(f"{case_name}: elapsed={int(elapsed)}ms, expected<= {expected_max_ms}ms, ok={ok}, mem={mem}, cpu={cpu}")
    return dict(case=case_name, elapsed_ms=int(elapsed), ok=ok, returned=len(data.get('notes', [])), mem_rss=mem, cpu_percent=cpu)


def main():
    test_cases = json.load(open('../../test_data.json'))
    results = []
    for tc in test_cases:
        if tc['name'].startswith('concurrency'):
            # run 5 concurrent requests
            threads = []
            out = []
            def worker():
                out.append(run_test_case(tc['input'], tc['expected_max_ms'], tc['name']))
            for _ in range(5):
                t = threading.Thread(target=worker)
                threads.append(t)
                t.start()
            for t in threads:
                t.join()
            results.extend(out)
        else:
            res = run_test_case(tc['input'], tc['expected_max_ms'], tc['name'])
            results.append(res)
    os.makedirs('../logs', exist_ok=True)
    with open('../logs/results_pre.json', 'w') as f:
        json.dump(results, f, indent=2)


if __name__ == '__main__':
    main()
