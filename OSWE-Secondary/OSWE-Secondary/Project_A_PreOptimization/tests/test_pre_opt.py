import os
import time
import json
import subprocess
import requests
import psutil
import threading

APP_PORT = 5000

def start_server():
    env = os.environ.copy()
    p = subprocess.Popen(["python", "src/app_pre.py", "--port", str(APP_PORT)], cwd=os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    return p

def test_load_all_notes():
    # Start server
    p = start_server()
    # wait for server to start
    time.sleep(1.0)
    start = time.perf_counter()
    r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes")
    duration = (time.perf_counter() - start) * 1000
    try:
        proc = psutil.Process(p.pid)
        mem = proc.memory_info().rss
        cpu = proc.cpu_percent(interval=0.1)
    except Exception:
        mem = None
        cpu = None
    os.makedirs(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs')), exist_ok=True)
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'logs', 'time_pre.txt')), "w") as fh:
        fh.write(str(duration))
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'results_pre.json')), 'w') as fh:
        json.dump({'duration_ms': duration, 'notes': len(body['notes']), 'memory_rss': mem, 'cpu_percent': cpu}, fh)
    assert r.status_code == 200
    body = r.json()
    assert "notes" in body
    # If there are >1000 notes, expect long load
    if len(body["notes"]) >= 10000:
        # Pre-optimization must be slower for full dataset loads
        assert duration > 500
    p.terminate()

def test_concurrent_loads():
    p = start_server()
    time.sleep(1.0)
    def call_all():
        r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes")
        assert r.status_code == 200
    threads = [threading.Thread(target=call_all) for _ in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    p.terminate()

def test_latency_injection():
    p = start_server()
    time.sleep(1.0)
    start = time.perf_counter()
    r = requests.get(f"http://127.0.0.1:{APP_PORT}/notes?simulate_latency=1")
    duration = (time.perf_counter() - start) * 1000
    # With forced latency, ensure it's slower
    assert duration > 100
    p.terminate()
    p.terminate()
