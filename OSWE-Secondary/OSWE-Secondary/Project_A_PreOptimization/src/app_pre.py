import json
import time
import argparse
from flask import Flask, jsonify, request

app = Flask(__name__)

DATA_FILE = "../data/notes_dataset.json"

def load_all_notes(simulate_latency=False):
    # Synchronous load of the whole dataset (intentionally unoptimized)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        notes = json.load(f)
    # simulate additional processing per note
    processed = []
    for n in notes:
        if not isinstance(n, dict) or 'id' not in n or 'title' not in n:
            # skip malformed entries
            continue
        # cheap CPU-bound work (string ops) and optional sleep to simulate network
        title = n.get("title", "")
        n["title_upper"] = title.upper()
        if simulate_latency:
            time.sleep(0.0005)
    processed.append(n)
    return processed

@app.route("/notes", methods=["GET"])
def notes():
    start = time.perf_counter()
    simulate_latency = request.args.get("simulate_latency", "0") == "1"
    data = load_all_notes(simulate_latency=simulate_latency)
    load_time = int((time.perf_counter() - start) * 1000)
    return jsonify({"notes": data, "load_time_ms": load_time})

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=5000)
    args = parser.parse_args()
    app.run(host='127.0.0.1', port=args.port)
