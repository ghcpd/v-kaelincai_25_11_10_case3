import json
import uuid
import random

def generate(n):
    notes = []
    for i in range(n):
        notes.append({
            'id': str(uuid.uuid4()),
            'title': f'Note {i}',
            'body': 'x' * random.randint(20, 200),
            'created_at': i
        })
    return notes

if __name__ == '__main__':
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with open('notes_dataset.json', 'w', encoding='utf-8') as f:
        json.dump(generate(n), f)
    print(f'Generated {n} notes to notes_dataset.json')
