"""
Project A - Pre-Optimization Tests

Comprehensive test suite for the unoptimized note-taking application.
Measures performance bottlenecks and verifies functional correctness.
"""

import json
import os
import sys
import time
import logging
import psutil
import threading
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
import random

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'data'))

from app_pre import PreOptimizedNoteApp
from generate_dataset import generate_notes_dataset, save_dataset


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/test_pre.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class PerformanceMetrics:
    """Track performance metrics for a test."""

    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.start_memory = None
        self.peak_memory = None
        self.start_cpu = None

    def start(self):
        """Start measuring."""
        process = psutil.Process()
        self.start_time = time.time()
        self.start_memory = process.memory_info().rss / (1024 * 1024)  # MB
        self.start_cpu = process.cpu_percent()

    def stop(self) -> Dict[str, float]:
        """Stop measuring and return metrics."""
        process = psutil.Process()
        self.end_time = time.time()

        elapsed_ms = (self.end_time - self.start_time) * 1000
        current_memory = process.memory_info().rss / (1024 * 1024)  # MB
        memory_used = current_memory - self.start_memory

        return {
            'elapsed_ms': elapsed_ms,
            'memory_used_mb': memory_used,
            'peak_memory_mb': current_memory,
            'start_memory_mb': self.start_memory
        }


class TestDataManager:
    """Manage test data generation and setup."""

    @staticmethod
    def generate_test_data():
        """Generate required test datasets."""
        logger.info("Generating test datasets...")

        datasets = {
            'data/notes_dataset.json': 1000,
            'data/notes_small.json': 100,
            'data/notes_large.json': 10000,
            'data/notes_empty.json': 0,
        }

        os.makedirs('data', exist_ok=True)

        for filepath, size in datasets.items():
            if os.path.exists(filepath):
                logger.info(f"Dataset {filepath} already exists, skipping generation")
                continue

            logger.info(f"Generating {size} notes for {filepath}...")
            notes = generate_notes_dataset(size, num_users=10, seed=42)
            save_dataset(notes, filepath)

        logger.info("Test data generation complete")


class PreOptimizationTests:
    """Test suite for pre-optimized application."""

    def __init__(self):
        self.app = PreOptimizedNoteApp()
        self.results = []
        self.test_data = None

    def setup(self):
        """Setup test environment."""
        os.makedirs('logs', exist_ok=True)
        TestDataManager.generate_test_data()
        logger.info("Test environment setup complete")

    def test_case_1_normal_load(self) -> Dict[str, Any]:
        """Test Case 1: Normal Load (100 notes)"""
        logger.info("\n" + "="*60)
        logger.info("TEST CASE 1: Normal Load (100 notes)")
        logger.info("="*60)

        test_name = "normal_load_100_notes"
        metrics = PerformanceMetrics()

        try:
            # Setup
            app = PreOptimizedNoteApp('data/notes_small.json')

            # Execute
            metrics.start()
            result = app.get_homepage_data(user_id='user_001', network_delay_ms=0)
            perf = metrics.stop()

            # Validate
            assert result['total_notes'] == 10, f"Expected 10 notes for user_001, got {result['total_notes']}"
            assert len(result['notes']) == 10, f"Expected 10 notes in list, got {len(result['notes'])}"

            load_time_ms = perf['elapsed_ms']
            success = load_time_ms <= 5000  # Threshold from test_data.json

            logger.info(f"RESULT: Load time = {load_time_ms:.2f}ms (threshold: 5000ms)")
            logger.info(f"RESULT: Memory used = {perf['memory_used_mb']:.2f}MB")
            logger.info(f"STATUS: {'PASS' if success else 'FAIL'}")

            return {
                'test_id': 'test_case_1',
                'test_name': test_name,
                'status': 'PASS' if success else 'FAIL',
                'load_time_ms': load_time_ms,
                'total_notes': result['total_notes'],
                'correctness': 100,
                'memory_used_mb': perf['memory_used_mb'],
                'threshold_ms': 5000
            }

        except Exception as e:
            logger.error(f"Test failed: {str(e)}")
            return {
                'test_id': 'test_case_1',
                'test_name': test_name,
                'status': 'FAIL',
                'error': str(e),
                'load_time_ms': None,
                'correctness': 0
            }

    def test_case_2_heavy_load(self) -> Dict[str, Any]:
        """Test Case 2: Heavy Load (10,000 notes)"""
        logger.info("\n" + "="*60)
        logger.info("TEST CASE 2: Heavy Load (10,000 notes)")
        logger.info("="*60)

        test_name = "heavy_load_10k_notes"
        metrics = PerformanceMetrics()

        try:
            # Setup
            app = PreOptimizedNoteApp('data/notes_large.json')

            # Execute
            metrics.start()
            result = app.get_homepage_data(user_id='user_001', network_delay_ms=0)
            perf = metrics.stop()

            # Validate - with 10000 notes spread across 10 users, user_001 should have ~1000
            expected_count = 1000
            actual_count = result['total_notes']
            assert actual_count == expected_count, f"Expected ~{expected_count} notes, got {actual_count}"

            load_time_ms = perf['elapsed_ms']
            success = load_time_ms <= 30000  # Threshold from test_data.json

            logger.info(f"RESULT: Load time = {load_time_ms:.2f}ms (threshold: 30000ms)")
            logger.info(f"RESULT: Memory used = {perf['memory_used_mb']:.2f}MB")
            logger.info(f"STATUS: {'PASS' if success else 'FAIL'}")

            return {
                'test_id': 'test_case_2',
                'test_name': test_name,
                'status': 'PASS' if success else 'FAIL',
                'load_time_ms': load_time_ms,
                'total_notes': actual_count,
                'correctness': 100,
                'memory_used_mb': perf['memory_used_mb'],
                'threshold_ms': 30000
            }

        except Exception as e:
            logger.error(f"Test failed: {str(e)}")
            return {
                'test_id': 'test_case_2',
                'test_name': test_name,
                'status': 'FAIL',
                'error': str(e),
                'load_time_ms': None,
                'correctness': 0
            }

    def test_case_3_concurrency(self) -> Dict[str, Any]:
        """Test Case 3: Concurrent Access (5 users, 3 requests each)"""
        logger.info("\n" + "="*60)
        logger.info("TEST CASE 3: Concurrent Access (5 users)")
        logger.info("="*60)

        test_name = "concurrent_5_users_1000_notes"
        concurrent_users = 5
        requests_per_user = 3
        total_requests = concurrent_users * requests_per_user

        app = PreOptimizedNoteApp('data/notes_dataset.json')
        results_list = []
        errors_list = []
        lock = threading.Lock()

        def worker(user_id: str, request_num: int):
            """Worker thread to make requests."""
            try:
                result = app.get_homepage_data(user_id=user_id, network_delay_ms=0)
                with lock:
                    results_list.append(result)
            except Exception as e:
                with lock:
                    errors_list.append((user_id, request_num, str(e)))

        logger.info(f"Starting {concurrent_users} concurrent users, {requests_per_user} requests each...")
        metrics = PerformanceMetrics()

        try:
            metrics.start()
            threads = []

            for u in range(concurrent_users):
                user_id = f"user_{(u % 10) + 1:03d}"
                for r in range(requests_per_user):
                    thread = threading.Thread(target=worker, args=(user_id, r))
                    thread.start()
                    threads.append(thread)

            # Wait for all threads
            for thread in threads:
                thread.join()

            perf = metrics.stop()

            # Calculate success rate
            success_rate = len(results_list) / total_requests * 100 if total_requests > 0 else 0
            avg_load_time = sum(r['load_time_ms'] for r in results_list) / len(results_list) if results_list else 0
            throughput = total_requests / (perf['elapsed_ms'] / 1000) if perf['elapsed_ms'] > 0 else 0

            success = success_rate == 100 and len(errors_list) == 0

            logger.info(f"RESULT: {len(results_list)}/{total_requests} requests succeeded")
            logger.info(f"RESULT: Success rate = {success_rate:.1f}%")
            logger.info(f"RESULT: Avg load time = {avg_load_time:.2f}ms")
            logger.info(f"RESULT: Throughput = {throughput:.2f} req/s")
            logger.info(f"RESULT: Total time = {perf['elapsed_ms']:.2f}ms")
            logger.info(f"STATUS: {'PASS' if success else 'FAIL'}")

            if errors_list:
                logger.error(f"Errors: {errors_list}")

            return {
                'test_id': 'test_case_3',
                'test_name': test_name,
                'status': 'PASS' if success else 'FAIL',
                'concurrent_users': concurrent_users,
                'total_requests': total_requests,
                'successful_requests': len(results_list),
                'success_rate': success_rate,
                'avg_load_time_ms': avg_load_time,
                'throughput_req_per_s': throughput,
                'total_time_ms': perf['elapsed_ms'],
                'memory_used_mb': perf['memory_used_mb'],
                'errors': len(errors_list)
            }

        except Exception as e:
            logger.error(f"Test failed: {str(e)}")
            return {
                'test_id': 'test_case_3',
                'test_name': test_name,
                'status': 'FAIL',
                'error': str(e),
                'concurrent_users': concurrent_users,
                'successful_requests': 0
            }

    def test_case_4_edge_case_empty(self) -> Dict[str, Any]:
        """Test Case 4: Edge Case - Empty Dataset"""
        logger.info("\n" + "="*60)
        logger.info("TEST CASE 4: Edge Case - Empty Dataset")
        logger.info("="*60)

        test_name = "edge_case_empty_dataset"
        metrics = PerformanceMetrics()

        try:
            # Setup
            app = PreOptimizedNoteApp('data/notes_empty.json')

            # Execute
            metrics.start()
            result = app.get_homepage_data(user_id='user_001', network_delay_ms=0)
            perf = metrics.stop()

            # Validate
            assert result['total_notes'] == 0, f"Expected 0 notes, got {result['total_notes']}"
            assert len(result['notes']) == 0, f"Expected empty list, got {len(result['notes'])}"

            load_time_ms = perf['elapsed_ms']
            success = load_time_ms <= 1000 and len(errors_list := []) == 0

            logger.info(f"RESULT: Load time = {load_time_ms:.2f}ms (threshold: 1000ms)")
            logger.info(f"RESULT: Notes returned = {result['total_notes']}")
            logger.info(f"STATUS: {'PASS' if success else 'FAIL'}")

            return {
                'test_id': 'test_case_4',
                'test_name': test_name,
                'status': 'PASS' if success else 'FAIL',
                'load_time_ms': load_time_ms,
                'total_notes': result['total_notes'],
                'correctness': 100 if result['total_notes'] == 0 else 0,
                'memory_used_mb': perf['memory_used_mb'],
                'threshold_ms': 1000
            }

        except Exception as e:
            logger.error(f"Test failed: {str(e)}")
            return {
                'test_id': 'test_case_4',
                'test_name': test_name,
                'status': 'FAIL',
                'error': str(e),
                'load_time_ms': None,
                'correctness': 0
            }

    def test_case_5_latency_injection(self) -> Dict[str, Any]:
        """Test Case 5: Network Latency Simulation (5000 notes with 100ms delay)"""
        logger.info("\n" + "="*60)
        logger.info("TEST CASE 5: Network Latency Simulation")
        logger.info("="*60)

        test_name = "latency_injection_5k_notes_100ms_delay"
        metrics = PerformanceMetrics()

        try:
            # Setup
            app = PreOptimizedNoteApp('data/notes_large.json')
            network_delay_ms = 100

            # Execute
            metrics.start()
            result = app.get_homepage_data(user_id='user_001', network_delay_ms=network_delay_ms)
            perf = metrics.stop()

            # Validate
            assert result['total_notes'] > 0, "Expected notes in result"

            load_time_ms = perf['elapsed_ms']
            success = load_time_ms <= 15000  # Threshold from test_data.json

            logger.info(f"RESULT: Load time = {load_time_ms:.2f}ms (threshold: 15000ms)")
            logger.info(f"RESULT: Network delay injected = {network_delay_ms}ms")
            logger.info(f"RESULT: Memory used = {perf['memory_used_mb']:.2f}MB")
            logger.info(f"STATUS: {'PASS' if success else 'FAIL'}")

            return {
                'test_id': 'test_case_5',
                'test_name': test_name,
                'status': 'PASS' if success else 'FAIL',
                'load_time_ms': load_time_ms,
                'network_delay_injected_ms': network_delay_ms,
                'total_notes': result['total_notes'],
                'correctness': 100,
                'memory_used_mb': perf['memory_used_mb'],
                'threshold_ms': 15000
            }

        except Exception as e:
            logger.error(f"Test failed: {str(e)}")
            return {
                'test_id': 'test_case_5',
                'test_name': test_name,
                'status': 'FAIL',
                'error': str(e),
                'load_time_ms': None,
                'correctness': 0
            }

    def run_all_tests(self) -> List[Dict[str, Any]]:
        """Run all tests and collect results."""
        logger.info("\n" + "="*80)
        logger.info("PRE-OPTIMIZATION TEST SUITE - STARTING")
        logger.info("="*80)

        self.setup()

        self.results = [
            self.test_case_1_normal_load(),
            self.test_case_2_heavy_load(),
            self.test_case_3_concurrency(),
            self.test_case_4_edge_case_empty(),
            self.test_case_5_latency_injection(),
        ]

        return self.results

    def save_results(self, output_file: str = 'logs/results_pre.json'):
        """Save test results to file."""
        os.makedirs(os.path.dirname(output_file), exist_ok=True)

        output_data = {
            'test_suite': 'Pre-Optimization Tests',
            'timestamp': datetime.now().isoformat(),
            'total_tests': len(self.results),
            'passed': sum(1 for r in self.results if r.get('status') == 'PASS'),
            'failed': sum(1 for r in self.results if r.get('status') == 'FAIL'),
            'results': self.results
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2)

        logger.info(f"\nResults saved to {output_file}")

    def print_summary(self):
        """Print test summary."""
        logger.info("\n" + "="*80)
        logger.info("PRE-OPTIMIZATION TEST SUMMARY")
        logger.info("="*80)

        passed = sum(1 for r in self.results if r.get('status') == 'PASS')
        failed = sum(1 for r in self.results if r.get('status') == 'FAIL')

        logger.info(f"Total Tests: {len(self.results)}")
        logger.info(f"Passed: {passed}")
        logger.info(f"Failed: {failed}")
        logger.info(f"Success Rate: {passed/len(self.results)*100:.1f}%")

        logger.info("\nDetailed Results:")
        for result in self.results:
            test_name = result.get('test_name', 'Unknown')
            status = result.get('status', 'UNKNOWN')
            load_time = result.get('load_time_ms', 'N/A')
            logger.info(f"  - {test_name}: {status} (Load time: {load_time}ms)")


def main():
    """Run the test suite."""
    tester = PreOptimizationTests()
    tester.run_all_tests()
    tester.save_results()
    tester.print_summary()


if __name__ == '__main__':
    main()
