import json
import os

def load_time(path):
    try:
        with open(path, 'r') as f:
            return float(f.read())
    except Exception:
        return None

def main():
    results = {}
    results['pre_time_ms'] = load_time('Project_A_PreOptimization/logs/time_pre.txt')
    results['post_time_ms'] = load_time('Project_B_PostOptimization/logs/time_post.txt')
    # Read JSON results files if present
    try:
        with open('Project_A_PreOptimization/results_pre.json') as fh:
            results['pre_json'] = json.load(fh)
    except Exception:
        results['pre_json'] = None
    try:
        with open('Project_B_PostOptimization/results_post.json') as fh:
            results['post_json'] = json.load(fh)
    except Exception:
        results['post_json'] = None
    # CPU/mem are not measured here; expand if desired.
    os.makedirs('results', exist_ok=True)
    with open('results/aggregated_metrics.json', 'w') as fh:
        json.dump(results, fh, indent=2)
    # write md summary
    with open('compare_report.md', 'w') as fh:
        fh.write('# Compare Report\n\n')
        fh.write('## Summary\n')
        fh.write('\n')
        fh.write(f"Pre-optimization average load time: {results.get('pre_time_ms')} ms\n")
        fh.write(f"Post-optimization first page load time: {results.get('post_time_ms')} ms\n")
        if results.get('pre_time_ms') and results.get('post_time_ms'):
            try:
                improvement = (results['pre_time_ms'] - results['post_time_ms'])/results['pre_time_ms']*100
            except Exception:
                improvement = 0
            fh.write(f"\nEstimated speed improvement: {improvement:.2f}%\n")
        # memory and cpu summary if available
        if results['pre_json'] and results['post_json']:
            fh.write('\n## Resource usage summary\n')
            pre = results['pre_json']
            post = results['post_json']
            fh.write(f"Pre memory (rss): {pre.get('memory_rss')}\n")
            fh.write(f"Post memory (rss): {post.get('memory_rss')}\n")
            fh.write(f"Pre CPU %: {pre.get('cpu_percent')}\n")
            fh.write(f"Post CPU %: {post.get('cpu_percent')}\n")
        fh.write('\n\n## Notes\n')
        fh.write('See results/aggregated_metrics.json for machine-readable output.\n')

if __name__ == '__main__':
    main()
