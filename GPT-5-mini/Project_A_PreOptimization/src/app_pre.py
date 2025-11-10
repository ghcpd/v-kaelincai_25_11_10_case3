import json
import time
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load full dataset into memory at startup (inefficient for large datasets)
import os

def ensure_notes(path, n=10000):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        notes = []
        for i in range(n):
            notes.append({'id': f'n{i}', 'title': f'Note {i}', 'body': 'x'*50, 'created_at': i})
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(notes, f)
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


NOTES = ensure_notes(os.path.join(os.path.dirname(__file__), '..', 'data', 'notes_dataset.json'))

@app.route('/notes', methods=['GET'])
def get_notes():
    """Synchronous endpoint that returns all notes (pre-optimization).
    Query params: user_id (str), page, page_size ignored - always returns full list
    """
    start = time.time()
    user_id = request.args.get('user_id', 'unknown')

    # Simulate processing time per note to magnify the bottleneck
    processed = []
    for n in NOTES:
        # expensive synchronous processing
        _ = n.get('title', '').upper()
        processed.append(n)
        # small CPU work
        for _ in range(100):
            pass

    load_time_ms = int((time.time() - start) * 1000)
    return jsonify({'user_id': user_id, 'notes': processed, 'load_time_ms': load_time_ms})

if __name__ == '__main__':
    app.run(port=5001)
