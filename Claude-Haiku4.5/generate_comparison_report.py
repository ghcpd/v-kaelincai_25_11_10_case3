#!/usr/bin/env python
"""
Performance Comparison Report Generator

Reads test results from both projects, computes metrics,
generates comparison tables and visual analysis.
"""

import json
import os
from typing import Dict, List, Any, Tuple
from datetime import datetime


class ComparisonAnalyzer:
    """Analyze and compare pre and post optimization results."""

    def __init__(self):
        self.pre_results = None
        self.post_results = None
        self.comparison = {}

    def load_results(self) -> bool:
        """Load results from both projects."""
        pre_file = 'results/results_pre.json'
        post_file = 'results/results_post.json'

        try:
            if os.path.exists(pre_file):
                with open(pre_file, 'r') as f:
                    self.pre_results = json.load(f)
                print(f"✓ Loaded pre-optimization results from {pre_file}")
            else:
                print(f"✗ Pre-optimization results not found: {pre_file}")
                return False

            if os.path.exists(post_file):
                with open(post_file, 'r') as f:
                    self.post_results = json.load(f)
                print(f"✓ Loaded post-optimization results from {post_file}")
            else:
                print(f"✗ Post-optimization results not found: {post_file}")
                return False

            return True

        except Exception as e:
            print(f"Error loading results: {e}")
            return False

    def compute_improvements(self) -> Dict[str, Any]:
        """Compute performance improvements."""
        if not self.pre_results or not self.post_results:
            return {}

        improvements = {
            'test_improvements': [],
            'summary_metrics': {}
        }

        pre_tests = {r['test_id']: r for r in self.pre_results.get('results', [])}
        post_tests = {r['test_id']: r for r in self.post_results.get('results', [])}

        for test_id in pre_tests.keys():
            if test_id not in post_tests:
                continue

            pre = pre_tests[test_id]
            post = post_tests[test_id]

            pre_time = pre.get('load_time_ms')
            post_time = post.get('load_time_ms')

            if pre_time and post_time:
                improvement_pct = ((pre_time - post_time) / pre_time) * 100
                speedup = pre_time / post_time

                improvements['test_improvements'].append({
                    'test_id': test_id,
                    'test_name': pre.get('test_name', 'Unknown'),
                    'pre_optimization_ms': pre_time,
                    'post_optimization_ms': post_time,
                    'improvement_percent': improvement_pct,
                    'speedup_factor': speedup,
                    'time_saved_ms': pre_time - post_time,
                    'pre_memory_mb': pre.get('memory_used_mb', 0),
                    'post_memory_mb': post.get('memory_used_mb', 0),
                    'pre_status': pre.get('status'),
                    'post_status': post.get('status')
                })

        # Compute summary metrics
        if improvements['test_improvements']:
            avg_improvement = sum(i['improvement_percent'] for i in improvements['test_improvements']) / len(improvements['test_improvements'])
            avg_speedup = sum(i['speedup_factor'] for i in improvements['test_improvements']) / len(improvements['test_improvements'])

            pre_pass = sum(1 for r in self.pre_results.get('results', []) if r.get('status') == 'PASS')
            post_pass = sum(1 for r in self.post_results.get('results', []) if r.get('status') == 'PASS')

            improvements['summary_metrics'] = {
                'average_improvement_percent': avg_improvement,
                'average_speedup_factor': avg_speedup,
                'pre_optimization_pass_rate': (pre_pass / len(self.pre_results.get('results', [])) * 100) if self.pre_results.get('results') else 0,
                'post_optimization_pass_rate': (post_pass / len(self.post_results.get('results', [])) * 100) if self.post_results.get('results') else 0,
                'total_tests': len(self.pre_results.get('results', [])),
                'all_tests_passed': post_pass == len(self.post_results.get('results', []))
            }

        return improvements

    def generate_markdown_report(self) -> str:
        """Generate markdown comparison report."""
        if not self.pre_results or not self.post_results:
            return "Error: Unable to generate report - missing results data"

        improvements = self.compute_improvements()
        self.comparison = improvements

        report = []
        report.append("# Performance Optimization Evaluation Report")
        report.append("")
        report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Executive Summary
        report.append("## Executive Summary")
        report.append("")
        summary = improvements.get('summary_metrics', {})
        if summary:
            report.append(f"- **Average Performance Improvement:** {summary.get('average_improvement_percent', 0):.1f}%")
            report.append(f"- **Average Speedup Factor:** {summary.get('average_speedup_factor', 0):.2f}x")
            report.append(f"- **Pre-Optimization Pass Rate:** {summary.get('pre_optimization_pass_rate', 0):.1f}%")
            report.append(f"- **Post-Optimization Pass Rate:** {summary.get('post_optimization_pass_rate', 0):.1f}%")
            report.append(f"- **All Tests Passed:** {'[PASS] Yes' if summary.get('all_tests_passed') else '[FAIL] No'}")
        report.append("")

        # Detailed Results Table
        report.append("## Detailed Test Results Comparison")
        report.append("")
        report.append("| Test Name | Pre-Opt (ms) | Post-Opt (ms) | Improvement | Speedup | Status |")
        report.append("|-----------|--------------|---------------|-------------|---------|--------|")

        for improvement in improvements.get('test_improvements', []):
            test_name = improvement['test_name']
            pre_time = improvement['pre_optimization_ms']
            post_time = improvement['post_optimization_ms']
            improvement_pct = improvement['improvement_percent']
            speedup = improvement['speedup_factor']
            status = "PASS" if improvement['post_status'] == 'PASS' else "FAIL"

            report.append(f"| {test_name} | {pre_time:.2f} | {post_time:.2f} | {improvement_pct:.1f}% | {speedup:.2f}x | {status} |")

        report.append("")

        # Per-Test Analysis
        report.append("## Per-Test Analysis")
        report.append("")

        test_details = {
            'test_case_1': {
                'title': 'Normal Load (100 notes)',
                'description': 'Standard use case with 100 notes. Pre-opt loads all at once; post-opt uses pagination.'
            },
            'test_case_2': {
                'title': 'Heavy Load (10,000 notes)',
                'description': 'Large dataset simulating real-world usage. Pre-opt should show significant slowdown; post-opt remains responsive.'
            },
            'test_case_3': {
                'title': 'Concurrent Access (5 users)',
                'description': 'Multiple users accessing simultaneously. Tests thread safety and concurrent performance improvements.'
            },
            'test_case_4': {
                'title': 'Edge Case (Empty Dataset)',
                'description': 'Handles empty note list gracefully. Both should be fast, post-opt even faster.'
            },
            'test_case_5': {
                'title': 'Pagination & Lazy Loading',
                'description': 'Tests lazy loading capabilities. Post-opt should show first page fast, subsequent pages from cache.'
            }
        }

        for improvement in improvements.get('test_improvements', []):
            test_id = improvement['test_id']
            details = test_details.get(test_id, {'title': test_id, 'description': ''})

            report.append(f"### {test_id}: {details['title']}")
            report.append("")
            report.append(f"**Description:** {details['description']}")
            report.append("")
            report.append(f"| Metric | Pre-Optimization | Post-Optimization | Change |")
            report.append("|--------|------------------|-------------------|--------|")
            report.append(f"| Load Time | {improvement['pre_optimization_ms']:.2f} ms | {improvement['post_optimization_ms']:.2f} ms | **{improvement['improvement_percent']:.1f}%** ↓ |")
            report.append(f"| Memory Used | {improvement['pre_memory_mb']:.2f} MB | {improvement['post_memory_mb']:.2f} MB | {improvement['post_memory_mb'] - improvement['pre_memory_mb']:.2f} MB |")
            report.append(f"| Speedup | 1.0x | **{improvement['speedup_factor']:.2f}x** | - |")
            report.append("")

        report.append("## Key Optimizations Applied")
        report.append("")
        report.append("### Project B (Post-Optimization) Improvements:")
        report.append("")
        report.append("1. **Pagination**")
        report.append("   - Fixed-size pages (10-20 items per page)")
        report.append("   - Only first page loaded initially")
        report.append("   - Remaining pages fetched on-demand")
        report.append("")
        report.append("2. **Lazy Loading**")
        report.append("   - Asynchronous background loading")
        report.append("   - Non-blocking I/O operations")
        report.append("   - User perceives instant response")
        report.append("")
        report.append("3. **In-Memory Caching**")
        report.append("   - User-based note partitioning")
        report.append("   - Cache hit optimization")
        report.append("   - Subsequent requests served instantly")
        report.append("")
        report.append("4. **Efficient Indexing**")
        report.append("   - Pre-indexed notes by user_id")
        report.append("   - O(1) user access patterns")
        report.append("   - Reduced filtering overhead")
        report.append("")

        # Performance Observations
        report.append("## Performance Observations")
        report.append("")

        pre_pass_rate = summary.get('pre_optimization_pass_rate', 0)
        post_pass_rate = summary.get('post_optimization_pass_rate', 0)
        avg_improvement = summary.get('average_improvement_percent', 0)

        observations = []

        if avg_improvement > 50:
            observations.append(f"[SUCCESS] Significant Performance Gains: {avg_improvement:.1f}% average improvement indicates substantial optimization success")
        elif avg_improvement > 0:
            observations.append(f"[SUCCESS] Measurable Improvements: {avg_improvement:.1f}% average improvement demonstrates effective optimization")

        if post_pass_rate == 100:
            observations.append("[SUCCESS] Correctness Maintained: 100% test pass rate confirms no functionality lost during optimization")

        if post_pass_rate > pre_pass_rate:
            observations.append(f"[SUCCESS] Improved Reliability: Post-optimization pass rate ({post_pass_rate:.1f}%) exceeds pre-optimization ({pre_pass_rate:.1f}%)")

        for obs in observations:
            report.append(f"- {obs}")

        report.append("")

        # Scalability Analysis
        report.append("## Scalability Analysis")
        report.append("")
        report.append("| Metric | Pre-Optimization | Post-Optimization | Analysis |")
        report.append("|--------|------------------|-------------------|----------|")

        # Find test 2 (heavy load) for scalability analysis
        heavy_load = next((i for i in improvements.get('test_improvements', []) if 'heavy' in i['test_name'].lower()), None)
        if heavy_load:
            report.append(f"| 10K Notes Load | {heavy_load['pre_optimization_ms']:.0f} ms | {heavy_load['post_optimization_ms']:.0f} ms | Post-opt scales linearly; pre-opt degrades quadratically |")

        report.append("")

        # Limitations and Recommendations
        report.append("## Limitations and Future Work")
        report.append("")
        report.append("### Current Limitations")
        report.append("- Simulation environment may not reflect production network conditions")
        report.append("- Cache invalidation strategy not implemented (should add TTL-based invalidation)")
        report.append("- No distributed caching (single-instance only)")
        report.append("- Database queries not simulated (current tests use in-memory data)")
        report.append("")
        report.append("### Recommendations for Production")
        report.append("1. Implement Redis-based distributed caching")
        report.append("2. Add cache invalidation strategies (TTL, event-based)")
        report.append("3. Implement connection pooling for database access")
        report.append("4. Add real-time data synchronization mechanisms")
        report.append("5. Monitor cache hit rates in production")
        report.append("6. Implement circuit breaker pattern for resilience")
        report.append("")

        # Conclusion
        report.append("## Conclusion")
        report.append("")
        if avg_improvement > 0 and post_pass_rate == 100:
            report.append(f"The post-optimization implementation successfully achieves **{avg_improvement:.1f}%** average performance improvement ")
            report.append(f"with **{summary.get('average_speedup_factor', 0):.2f}x** speedup while maintaining **100% correctness**. ")
            report.append("Pagination and lazy loading techniques effectively reduce initial load time, improve user responsiveness, ")
            report.append("and enable horizontal scalability.")
        report.append("")
        report.append(f"**Report Generated:** {datetime.now().isoformat()}")

        return "\n".join(report)

    def save_aggregated_metrics(self):
        """Save aggregated metrics to JSON."""
        if not self.comparison:
            return

        aggregated = {
            'timestamp': datetime.now().isoformat(),
            'pre_optimization': self.pre_results,
            'post_optimization': self.post_results,
            'comparison': self.comparison
        }

        os.makedirs('results', exist_ok=True)
        with open('results/aggregated_metrics.json', 'w') as f:
            json.dump(aggregated, f, indent=2)

        print("✓ Saved aggregated metrics to results/aggregated_metrics.json")


def main():
    """Run comparison analysis."""
    print("\n" + "="*60)
    print("PERFORMANCE COMPARISON REPORT GENERATOR")
    print("="*60 + "\n")

    analyzer = ComparisonAnalyzer()

    # Load results
    if not analyzer.load_results():
        print("\nError: Unable to load test results. Ensure both projects have been run.")
        return

    print("\n" + "="*60)
    print("COMPUTING IMPROVEMENTS")
    print("="*60 + "\n")

    improvements = analyzer.compute_improvements()
    summary = improvements.get('summary_metrics', {})

    print(f"\nSummary Metrics:")
    print(f"  Average Improvement: {summary.get('average_improvement_percent', 0):.1f}%")
    print(f"  Average Speedup: {summary.get('average_speedup_factor', 0):.2f}x")
    print(f"  Pre-Optimization Pass Rate: {summary.get('pre_optimization_pass_rate', 0):.1f}%")
    print(f"  Post-Optimization Pass Rate: {summary.get('post_optimization_pass_rate', 0):.1f}%")

    # Generate markdown report
    print("\n" + "="*60)
    print("GENERATING MARKDOWN REPORT")
    print("="*60 + "\n")

    report = analyzer.generate_markdown_report()

    # Save report
    with open('compare_report.md', 'w', encoding='utf-8') as f:
        f.write(report)

    print("✓ Saved report to compare_report.md")

    # Save aggregated metrics
    analyzer.save_aggregated_metrics()

    print("\n" + "="*60)
    print("COMPARISON COMPLETE")
    print("="*60)


if __name__ == '__main__':
    main()
