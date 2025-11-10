import os
import subprocess
import time
import json
import requests
import signal
import psutil
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR = os.path.join(ROOT, 'data')
APP = os.path.join(ROOT, 'src', 'app_pre.py')
PORT = 5001
BASE_URL = f'http://127.0.0.1:{PORT}'
RESULTS_FILE = os.path.join(ROOT, 'logs', 'results_pre.json')


def start_server():
    env = os.environ.copy()
    p = subprocess.Popen([env.get('PYTHON', 'python'), APP], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # wait for server to start
    started = False
    for i in range(40):
        try:
            r = requests.get(BASE_URL + '/notes', params={'user_id': 'user_1', 'page': 1, 'page_size': 1})
            started = True
            break
        except Exception:
            time.sleep(0.1)
    if not started:
        raise RuntimeError('Server failed to start')
    return p


def stop_server(proc):
    try:
        proc.terminate()
        proc.wait(timeout=5)
    except Exception:
        proc.kill()


def run_single_request(payload):
    url = BASE_URL + '/notes'
    start = time.perf_counter()
    r = requests.get(url, params=payload)
    elapsed = (time.perf_counter() - start) * 1000
    return {'status_code': r.status_code, 'elapsed_ms': elapsed, 'response': r.json()}


def measure_process(proc):
    p = psutil.Process(proc.pid)
    mem = p.memory_info().rss
    cpu = p.cpu_percent(interval=0.1)
    return mem, cpu


if __name__ == '__main__':
    # prepare dataset if not present
    ds_file = os.path.join(DATA_DIR, 'notes_dataset.json')
    if not os.path.exists(ds_file) or os.path.getsize(ds_file) < 1000:
        gen = os.path.join(DATA_DIR, 'generate_dataset.py')
        subprocess.check_call([os.environ.get('PYTHON', 'python'), gen])

    # read tests payload
    top_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    with open(os.path.join(top_root, 'test_data.json'), 'r', encoding='utf-8') as f:
        tests = json.load(f)

    server = start_server()
    try:
        pstats = []
        results = []
        for t in tests:
            # for concurrency, use multiple requests
            if t.get('concurrency', 1) > 1:
                payloads = [t['input'] for _ in range(t.get('concurrency'))]
                elapsed_list = []
                with ThreadPoolExecutor(max_workers=t.get('concurrency', 5)) as ex:
                    futures = [ex.submit(run_single_request, pld) for pld in payloads]
                    for fut in as_completed(futures):
                        r = fut.result()
                        elapsed_list.append(r['elapsed_ms'])
                avg = sum(elapsed_list) / len(elapsed_list)
                mem, cpu = measure_process(server)
                passed = avg <= t.get('expected_threshold_ms', 1000)
                # compute throughput (requests per second)
                throughput = t.get('concurrency') / (avg / 1000.0) if avg > 0 else 0
                results.append({'name': t['name'], 'avg_ms': avg, 'throughput_rps': throughput, 'mem_rss': mem, 'cpu_percent': cpu, 'passed': passed})
            else:
                out = run_single_request(t['input'])
                mem, cpu = measure_process(server)
                passed_correct = out['status_code'] == 200 and 'notes' in out['response']
                # check correctness: count and order
                notes = out['response'].get('notes', [])
                if notes:
                    try:
                        times = [n.get('updated_at', 0) for n in notes]
                        ordered = all(times[i] >= times[i+1] for i in range(len(times)-1))
                    except Exception:
                        ordered = False
                else:
                    ordered = True
                passed_correct = passed_correct and ordered
                passed_time = out['elapsed_ms'] <= t.get('expected_threshold_ms', 1000)
                passed = passed_correct and passed_time
                throughput = 1.0 / (out['elapsed_ms'] / 1000.0) if out['elapsed_ms'] > 0 else 0
                results.append({'name': t['name'], 'avg_ms': out['elapsed_ms'], 'throughput_rps': throughput, 'mem_rss': mem, 'cpu_percent': cpu, 'passed': passed})

        # save results
        with open(RESULTS_FILE, 'w', encoding='utf-8') as fo:
            json.dump(results, fo, indent=2)

        # also save to stdout
        print(json.dumps(results, indent=2))
    finally:
        stop_server(server)
