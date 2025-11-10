"""
Project A - Pre-Optimization: Unoptimized Mobile Note-Taking Application

This module implements a synchronous, full-data loading approach where all notes
are retrieved and returned at once, causing performance bottlenecks with large datasets.

Key characteristics:
- Synchronous data loading (blocking I/O)
- Returns all notes at once (no pagination)
- No caching or lazy loading
- Simple, straightforward implementation
"""

import json
import time
import logging
from typing import List, Dict, Any
from datetime import datetime
import os
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app_pre.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class PreOptimizedNoteApp:
    """
    Unoptimized note-taking application that loads all notes synchronously.
    Simulates a real-world mobile app with performance issues.
    """

    def __init__(self, data_file: str = None):
        """
        Initialize the application.
        
        Args:
            data_file: Path to the notes dataset JSON file
        """
        self.data_file = data_file or 'data/notes_dataset.json'
        self.notes_cache = None
        logger.info(f"Initializing PreOptimizedNoteApp with data file: {self.data_file}")

    def _simulate_network_delay(self, delay_ms: float = 0):
        """Simulate network latency by sleeping."""
        if delay_ms > 0:
            time.sleep(delay_ms / 1000.0)

    def load_all_notes(self, network_delay_ms: float = 0) -> List[Dict[str, Any]]:
        """
        Load ALL notes from disk synchronously.
        This is the performance bottleneck: entire dataset is loaded at once.
        
        Args:
            network_delay_ms: Simulated network latency in milliseconds
            
        Returns:
            List of all notes from the dataset
        """
        start_time = time.time()
        logger.info(f"[PRE-OPT] Loading all notes from {self.data_file}")

        try:
            # Simulate network latency
            self._simulate_network_delay(network_delay_ms)

            # Read entire file synchronously
            if not os.path.exists(self.data_file):
                logger.error(f"Data file not found: {self.data_file}")
                return []

            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            notes = data.get('notes', [])
            elapsed_ms = (time.time() - start_time) * 1000

            logger.info(f"[PRE-OPT] Loaded {len(notes)} notes in {elapsed_ms:.2f}ms")
            return notes

        except Exception as e:
            logger.error(f"Error loading notes: {str(e)}")
            return []

    def get_homepage_data(self, user_id: str, network_delay_ms: float = 0) -> Dict[str, Any]:
        """
        Get homepage data by loading ALL notes synchronously.
        This simulates the unoptimized mobile app homepage.
        
        Args:
            user_id: The user requesting data
            network_delay_ms: Simulated network latency
            
        Returns:
            Dictionary containing all notes and metadata
        """
        start_time = time.time()
        logger.info(f"[PRE-OPT] Fetching homepage for user {user_id}")

        notes = self.load_all_notes(network_delay_ms=network_delay_ms)

        # Filter notes for this user
        user_notes = [note for note in notes if note.get('user_id') == user_id]

        elapsed_ms = (time.time() - start_time) * 1000

        result = {
            'user_id': user_id,
            'total_notes': len(user_notes),
            'notes': user_notes,  # ALL notes returned at once
            'load_time_ms': elapsed_ms,
            'timestamp': datetime.now().isoformat(),
            'optimization_level': 'pre-optimized'
        }

        logger.info(f"[PRE-OPT] Homepage ready for {user_id}: {len(user_notes)} notes in {elapsed_ms:.2f}ms")
        return result

    def search_notes(self, user_id: str, query: str, network_delay_ms: float = 0) -> Dict[str, Any]:
        """
        Search notes by loading ALL notes first, then filtering.
        
        Args:
            user_id: The user searching
            query: Search query string
            network_delay_ms: Simulated network latency
            
        Returns:
            Dictionary with search results
        """
        start_time = time.time()
        logger.info(f"[PRE-OPT] Searching notes for user {user_id} with query: {query}")

        all_notes = self.load_all_notes(network_delay_ms=network_delay_ms)
        user_notes = [note for note in all_notes if note.get('user_id') == user_id]

        # Search by title and content
        query_lower = query.lower()
        results = [
            note for note in user_notes
            if query_lower in note.get('title', '').lower() or
               query_lower in note.get('content', '').lower()
        ]

        elapsed_ms = (time.time() - start_time) * 1000

        result = {
            'user_id': user_id,
            'query': query,
            'total_results': len(results),
            'results': results,
            'load_time_ms': elapsed_ms,
            'timestamp': datetime.now().isoformat(),
            'optimization_level': 'pre-optimized'
        }

        logger.info(f"[PRE-OPT] Search completed: {len(results)} results in {elapsed_ms:.2f}ms")
        return result


def main():
    """Main entry point for testing."""
    app = PreOptimizedNoteApp()

    # Test with a simple user
    print("\n=== Pre-Optimized App Test ===")
    homepage = app.get_homepage_data(user_id='user_001', network_delay_ms=50)
    print(f"Homepage loaded {homepage['total_notes']} notes in {homepage['load_time_ms']:.2f}ms")

    search_result = app.search_notes(user_id='user_001', query='meeting', network_delay_ms=50)
    print(f"Search found {search_result['total_results']} results in {search_result['load_time_ms']:.2f}ms")


if __name__ == '__main__':
    main()
