import json
import random
import time
import uuid
import os


def generate_notes(count=10000, users=10, filename=None):
    if not filename:
        filename = os.path.join(os.path.dirname(__file__), 'notes_dataset.json')
    notes = []
    for i in range(count):
        uid = f'user_{random.randint(1, users)}'
        note = {
            'id': str(uuid.uuid4()),
            'user_id': uid,
            'title': f'Note {i}',
            'content': 'Lorem ipsum ' * random.randint(1, 20),
            'updated_at': int(time.time()) - random.randint(0, 1000000),
            'deleted': False
        }
        # occasionally add a malformed entry
        if random.random() < 0.0005:
            note.pop('title', None)
        notes.append(note)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(notes, f)


if __name__ == '__main__':
    generate_notes()
