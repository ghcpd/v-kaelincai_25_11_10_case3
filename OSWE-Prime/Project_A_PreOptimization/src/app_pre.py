import json
import time
import logging
import os
from flask import Flask, request, jsonify

app = Flask(__name__)
LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(filename=os.path.join(LOG_DIR, 'log_pre.txt'), level=logging.INFO,
                    format='%(asctime)s %(levelname)s %(message)s')
DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'notes_dataset.json')

# Simulate a CPU-heavy transformation for each note (unoptimized)

def heavy_transform(note):
    # Convert strings, compute simple checksum
    s = f"{note.get('id')}|{note.get('title')}|{note.get('content')}"
    # simple checksum simulation
    csum = 0
    for ch in s:
        csum = (csum + ord(ch)) % 100000
    # do some more looping to simulate expensive op
    x = 0
    for i in range(2500):
        # heavy loop to simulate expensive processing per note
        x = (x + csum * (i + 1)) % 100000
    note['checksum'] = x
    return note


@app.route('/notes', methods=['GET'])
def get_notes():
    """Unoptimized: read entire dataset from disk synchronously and perform heavy processing for every request."""
    start = time.perf_counter()
    user_id = request.args.get('user_id', 'default')
    page = int(request.args.get('page', '1'))
    page_size = int(request.args.get('page_size', '10'))
    latency_ms = int(request.args.get('latency_ms', '0'))
    if latency_ms > 0:
        time.sleep(latency_ms / 1000.0)

    # read file every request - inefficient
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        notes = json.load(f)

    # filter by user
    notes = [n for n in notes if n.get('user_id') == user_id]

    # apply heavy transform to every note - not needed if we're just serving a page
    transformed = [heavy_transform(n) for n in notes]

    # sort (simulate more work)
    transformed.sort(key=lambda n: n.get('updated_at', 0), reverse=True)

    # paginate
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_notes = transformed[start_idx:end_idx]
    elapsed = (time.perf_counter() - start) * 1000
    logging.info(f"user_id={user_id} page={page} page_size={page_size} load_time_ms={int(elapsed)} notes_count={len(transformed)}")

    return jsonify({
        'notes': page_notes,
        'count': len(transformed),
        'page': page,
        'page_size': page_size,
        'load_time_ms': int(elapsed)
    })


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=False)  
