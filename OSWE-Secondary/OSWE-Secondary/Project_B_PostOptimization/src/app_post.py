import json
import time
import argparse
from flask import Flask, jsonify, request
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

DATA_FILE = "../data/notes_dataset.json"
_notes_cache = None
_background_future = None

def _load_and_process_all(simulate_latency=False):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        notes = json.load(f)
    processed = []
    for n in notes:
        n["title_summary"] = n.get("title", "")[:50]
        if simulate_latency:
            time.sleep(0.0002)
        processed.append(n)
    return processed

def _start_background_prefetch():
    global _background_future, _notes_cache
    if _background_future is None:
        executor = ThreadPoolExecutor(max_workers=1)
        _background_future = executor.submit(_load_and_process_all)

@app.route("/notes", methods=["GET"])
def notes():
    # Return only first page immediately; optionally start a background prefetch
    start = time.perf_counter()
    page = int(request.args.get("page", "1"))
    page_size = int(request.args.get("page_size", "10"))
    simulate_latency = request.args.get("simulate_latency", "0") == "1"

    # quick path: read just enough rows
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        all_notes = [n for n in json.load(f) if isinstance(n, dict) and 'id' in n and 'title' in n]
    total = len(all_notes)
    offset = (page - 1) * page_size
    page_notes = all_notes[offset:offset+page_size]

    # start background prefetch to populate cache (lazy load rest)
    if page == 1:
        _start_background_prefetch()

    if simulate_latency:
        time.sleep(0.05)  # simulate heavier processing on request

    load_time = int((time.perf_counter() - start) * 1000)
    return jsonify({"notes": page_notes, "page": page, "page_size": page_size, "total": total, "load_time_ms": load_time})

@app.route("/notes/remaining", methods=["GET"])
def notes_remaining():
    # Return remaining notes; wait for background prefetch if needed
    global _background_future
    if _background_future is not None:
        notes = _background_future.result()
    else:
        notes = _load_and_process_all()
    return jsonify({"remaining": notes})

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=6000)
    args = parser.parse_args()
    app.run(host='127.0.0.1', port=args.port)
