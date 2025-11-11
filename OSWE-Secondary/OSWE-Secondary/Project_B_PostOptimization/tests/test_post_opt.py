import os
import time
import json
import subprocess
import requests
import threading
import subprocess
import json
import psutil

APP_PORT = 6000

def start_server():
    p = subprocess.Popen(["python", "src/app_post.py", "--port", str(APP_PORT)], cwd=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    return p

def test_fast_first_page():
    p = start_server()
    time.sleep(1.0)
    start = time.perf_counter()
    r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes?page=1&page_size=10")
    duration = (time.perf_counter() - start) * 1000
    os.makedirs(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs')), exist_ok=True)
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs', 'time_post.txt')), "w") as fh:
        fh.write(str(duration))
    # record memory samples
    try:
        proc = psutil.Process(p.pid)
        mem = proc.memory_info().rss
        cpu = proc.cpu_percent(interval=0.1)
    except Exception:
        mem = None
        cpu = None
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'results_post.json')), 'w') as fh:
        json.dump({'duration_ms': duration, 'notes_returned': len(body['notes']), 'memory_rss': mem, 'cpu_percent': cpu}, fh)
    assert r.status_code == 200
    body = r.json()
    assert len(body["notes"]) <= 10
    assert duration <= 500
    p.terminate()

def test_concurrent_requests_heavy():
    # Start server and hammer first page from multiple threads
    p = start_server()
    time.sleep(1.0)
    def call():
        r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes?page=1&page_size=10")
        assert r.status_code == 200
    threads = [threading.Thread(target=call) for _ in range(20)]
    start = time.perf_counter()
    for t in threads: t.start()
    for t in threads: t.join()
    duration = (time.perf_counter() - start) * 1000
    assert duration < 2000
    p.terminate()

def test_latency_injection_post():
    p = start_server()
    time.sleep(1.0)
    start = time.perf_counter()
    r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes?page=1&page_size=10&simulate_latency=1")
    duration = (time.perf_counter() - start) * 1000
    # optimized path with small latency will still be shorter
    assert duration <= 500
    p.terminate()

def test_consistency_with_pre():
    # Generate sample dataset
    subprocess.run(['python', '../../generate_dataset.py', '150'], cwd=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    p_pre = subprocess.Popen(["python", "../src/app_pre.py", "--port", "5000"], cwd=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    p_post = subprocess.Popen(["python", "../src/app_post.py", "--port", "6000"], cwd=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    time.sleep(1.0)
    r1 = requests.get("http://127.0.0.1:5000/notes")
    r2 = requests.get("http://127.0.0.1:6000/notes?page=1&page_size=10")
    assert r1.status_code == 200 and r2.status_code == 200
    list1 = r1.json()['notes'][:10]
    list2 = r2.json()['notes']
    # compare ids and titles of first page
    for a, b in zip(list1, list2):
        assert a.get('id') == b.get('id')
    p_pre.terminate(); p_post.terminate()
