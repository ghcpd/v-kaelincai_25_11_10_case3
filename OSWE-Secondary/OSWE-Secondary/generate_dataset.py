import json
import random
import os
import sys

def generate_notes(count, include_corrupted=False):
    notes = []
    for i in range(count):
        if include_corrupted and random.random() < 0.001:
            notes.append({"bad_entry": True})
            continue
        notes.append({
            "id": f"n{i}",
            "title": f"Note {i}",
            "content": "This is a sample note containing some text repeated " + ("x" * (i%50)),
            "created_at": "2025-11-01T12:00:00Z"
        })
    return notes

def write_dataset(count, path, include_corrupted=False):
    notes = generate_notes(count, include_corrupted=include_corrupted)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notes, f)
    print(f"Wrote {len(notes)} notes to {path}")

if __name__ == '__main__':
    # Accept args: count, dest1, dest2
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    dests = sys.argv[2:] or [
        "Project_A_PreOptimization/data/notes_dataset.json",
        "Project_B_PostOptimization/data/notes_dataset.json"
    ]
    include_corrupted = "corrupt" in sys.argv
    for d in dests:
        write_dataset(count, d, include_corrupted=include_corrupted)
