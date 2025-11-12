import json
import os
import subprocess
import time
import requests
from threading import Thread
import psutil

ROOT = os.path.dirname(__file__)

def start_server(cmd, cwd):
    p = subprocess.Popen(cmd, cwd=cwd)
    time.sleep(1)
    return p

def measure_request(url):
    start = time.perf_counter()
    r = requests.get(url)
    elapsed = (time.perf_counter() - start) * 1000
    return elapsed, r

def run_case(case):
    # regenerate dataset
    count = case.get('notes_count', 100)
    include_corrupted = (case['id'] == 'corrupted_entry')
    subprocess.run(['python', 'generate_dataset.py', str(count), 'Project_A_PreOptimization/data/notes_dataset.json', 'Project_B_PostOptimization/data/notes_dataset.json'] + (['corrupt'] if include_corrupted else []))

    # Pre-opt: full load
    p1 = start_server(['python', 'src/app_pre.py', '--port', '5000'], cwd=os.path.join(ROOT, 'Project_A_PreOptimization'))
    elapsed_pre, r_pre = measure_request('http://127.0.0.1:5000/notes')
    mem_pre = None
    try:
        mem_pre = psutil.Process(p1.pid).memory_info().rss
    except Exception:
        pass
    p1.terminate()

    # Post-opt: first page only
    p2 = start_server(['python', 'src/app_post.py', '--port', '6000'], cwd=os.path.join(ROOT, 'Project_B_PostOptimization'))
    page = case.get('input', {}).get('page', 1)
    page_size = case.get('input', {}).get('page_size', 10)
    elapsed_post, r_post = measure_request(f'http://127.0.0.1:6000/notes?page={page}&page_size={page_size}')
    mem_post = None
    try:
        mem_post = psutil.Process(p2.pid).memory_info().rss
    except Exception:
        pass
    p2.terminate()

    return {
        'case_id': case['id'],
        'pre_ms': elapsed_pre,
        'post_ms': elapsed_post,
        'pre_mem': mem_pre,
        'post_mem': mem_post,
        'pre_status': r_pre.status_code,
        'post_status': r_post.status_code
    }

def main():
    with open('test_data.json') as fh:
        test_data = json.load(fh)
    results = []
    for case in test_data['test_cases']:
        print('Running case', case['id'])
        res = run_case(case)
        results.append(res)
        with open('results/case_{}.json'.format(case['id']), 'w') as fh:
            json.dump(res, fh)
    with open('results/aggregated_metrics.json', 'w') as fh:
        json.dump(results, fh, indent=2)

if __name__ == '__main__':
    main()
