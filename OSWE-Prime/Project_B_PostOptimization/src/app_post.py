import json
import time
from flask import Flask, request, jsonify
import threading
import os
import logging

app = Flask(__name__)
LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(filename=os.path.join(LOG_DIR, 'log_post.txt'), level=logging.INFO,
                    format='%(asctime)s %(levelname)s %(message)s')
DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'notes_dataset.json')

# in-memory cache index
CACHE = {
    'ready': False,
    'by_user': {},  # user_id -> sorted list of notes
}


def compute_snippet(note):
    content = note.get('content', '')
    snippet = content[:120]
    return snippet


def load_dataset():
    # load once and index by user
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        notes = json.load(f)
    by_user = {}
    for n in notes:
        uid = n.get('user_id', 'default')
        by_user.setdefault(uid, []).append(n)
    # sort by updated_at descending
    for uid, arr in by_user.items():
        arr.sort(key=lambda x: x.get('updated_at', 0), reverse=True)
    CACHE['by_user'] = by_user
    CACHE['ready'] = True


def background_precompute():
    # compute snippet fields in background for all notes; inexpensive but done asynchronously
    for uid, arr in CACHE['by_user'].items():
        for note in arr:
            if 'snippet' not in note:
                note['snippet'] = compute_snippet(note)


# start background loader
threading.Thread(target=load_dataset, daemon=True).start()


@app.route('/notes', methods=['GET'])
def get_notes():
    """Optimized: use in-memory cache, pagination, quick first-page return, and background precomputation."""
    start = time.perf_counter()
    user_id = request.args.get('user_id', 'default')
    page = int(request.args.get('page', '1'))
    page_size = int(request.args.get('page_size', '10'))
    latency_ms = int(request.args.get('latency_ms', '0'))
    if latency_ms > 0:
        time.sleep(latency_ms / 1000.0)

    if not CACHE['ready']:
        # load synchronously if not ready - for demo only
        load_dataset()

    arr = CACHE['by_user'].get(user_id, [])
    total = len(arr)

    # quick response: only required fields for page
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_notes = arr[start_idx:end_idx]
    response_notes = []
    for n in page_notes:
        response_notes.append({
            'id': n.get('id'),
            'title': n.get('title'),
            'snippet': n.get('snippet', compute_snippet(n)),
            'updated_at': n.get('updated_at'),
        })

    # trigger background precompute for the whole user in a separate thread
    threading.Thread(target=background_precompute, daemon=True).start()

    elapsed = (time.perf_counter() - start) * 1000
    logging.info(f"user_id={user_id} page={page} page_size={page_size} load_time_ms={int(elapsed)} notes_count={total}")
    return jsonify({
        'notes': response_notes,
        'count': total,
        'page': page,
        'page_size': page_size,
        'load_time_ms': int(elapsed)
    })


if __name__ == '__main__':
    # ensure dataset exists
    if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) < 10:
        g = os.path.join(os.path.dirname(__file__), '..', 'data', 'generate_dataset.py')
        os.system(f"python {g}")
    load_dataset()
    app.run(host='127.0.0.1', port=5002, debug=False)
