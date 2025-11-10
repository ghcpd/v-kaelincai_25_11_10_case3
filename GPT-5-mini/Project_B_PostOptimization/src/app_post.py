import json
import time
import asyncio
from quart import Quart, request, jsonify

app = Quart(__name__)

# Load dataset metadata but not full payloads to emulate lazy loading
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

# For optimization, we serve pages and perform background prefetch for remaining pages
PAGE_SIZE_DEFAULT = 10

async def simulate_processing(note):
    # lightweight async processing
    await asyncio.sleep(0)
    return note

@app.route('/notes', methods=['GET'])
async def get_notes():
    start = time.time()
    user_id = request.args.get('user_id', 'unknown')
    page = int(request.args.get('page', '1'))
    page_size = int(request.args.get('page_size', str(PAGE_SIZE_DEFAULT)))

    # compute slice
    total = len(NOTES)
    start_idx = (page - 1) * page_size
    end_idx = min(start_idx + page_size, total)
    page_notes = NOTES[start_idx:end_idx]

    # process only current page synchronously (fast)
    processed = [await simulate_processing(n) for n in page_notes]

    # schedule background prefetch for next pages (fire-and-forget)
    async def prefetch():
        await asyncio.sleep(0)  # yield
        # simulate background load of remaining notes
        for i in range(end_idx, min(total, end_idx + 1000)):
            await asyncio.sleep(0)
            _ = NOTES[i]

    asyncio.create_task(prefetch())

    load_time_ms = int((time.time() - start) * 1000)
    return jsonify({'user_id': user_id, 'notes': processed, 'total': total, 'page': page, 'page_size': page_size, 'load_time_ms': load_time_ms})

if __name__ == '__main__':
    app.run(port=5002)
