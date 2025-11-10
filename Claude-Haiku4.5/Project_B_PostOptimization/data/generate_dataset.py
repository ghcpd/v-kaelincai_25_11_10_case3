"""
Dataset generator for test data (shared with Project A).
Creates reproducible note datasets of various sizes.
"""

import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any


def generate_notes_dataset(num_notes: int, num_users: int = 10, seed: int = 42) -> List[Dict[str, Any]]:
    """
    Generate a reproducible dataset of notes.
    
    Args:
        num_notes: Total number of notes to generate
        num_users: Number of users to distribute notes across
        seed: Random seed for reproducibility
        
    Returns:
        List of note dictionaries
    """
    random.seed(seed)
    notes = []

    base_date = datetime.now() - timedelta(days=365)

    # Sample titles and content for realistic data
    titles = [
        "Meeting notes", "Project plan", "Daily standup", "Bug report",
        "Feature idea", "Research findings", "Customer feedback", "Design spec",
        "Code review", "Performance analysis", "Deployment checklist", "Architecture decision",
        "Testing strategy", "Team retrospective", "Next sprint planning"
    ]

    content_templates = [
        "Discussed {topic} with the team. Key points: improved efficiency.",
        "Analyzed {topic}. Results show significant improvement in {metric}.",
        "Action items from {topic}: 1) Follow up, 2) Document, 3) Review.",
        "Notes on {topic}: Implementation should focus on scalability.",
        "Summary of {topic}: Team aligned on next steps for {milestone}."
    ]

    topics = ["performance", "user experience", "security", "infrastructure", "testing",
              "documentation", "deployment", "scalability", "reliability", "monitoring"]

    for i in range(num_notes):
        user_id = f"user_{(i % num_users) + 1:03d}"
        timestamp = base_date + timedelta(minutes=random.randint(0, 365 * 24 * 60))

        title = random.choice(titles)
        topic = random.choice(topics)
        content = random.choice(content_templates).format(topic=topic, metric=random.choice(["latency", "throughput", "memory"]), milestone=random.choice(["Q1", "Q2", "Q3"]))

        note = {
            'id': f'note_{i:06d}',
            'user_id': user_id,
            'title': f'{title} #{i}',
            'content': content,
            'created_at': timestamp.isoformat(),
            'updated_at': timestamp.isoformat(),
            'tags': random.sample(topics, k=random.randint(1, 3))
        }
        notes.append(note)

    # Sort by created_at for consistency
    notes.sort(key=lambda x: x['created_at'], reverse=True)
    return notes


def save_dataset(notes: List[Dict[str, Any]], filepath: str):
    """Save dataset to a JSON file."""
    data = {'notes': notes}
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(notes)} notes to {filepath}")


if __name__ == '__main__':
    # Generate test datasets
    datasets = {
        'notes_dataset.json': 1000,  # Standard dataset
        'notes_small.json': 100,      # Small dataset
        'notes_large.json': 10000,    # Large dataset
    }

    for filepath, size in datasets.items():
        notes = generate_notes_dataset(size)
        save_dataset(notes, filepath)
