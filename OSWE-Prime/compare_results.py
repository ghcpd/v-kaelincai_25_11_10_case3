import json
import os

ROOT = os.path.abspath(os.path.dirname(__file__))
PRE = os.path.join(ROOT, 'Project_A_PreOptimization', 'logs', 'results_pre.json')
POST = os.path.join(ROOT, 'Project_B_PostOptimization', 'logs', 'results_post.json')
OUT = os.path.join(ROOT, 'results', 'aggregated_metrics.json')
MD = os.path.join(ROOT, 'compare_report.md')


def load(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


if __name__ == '__main__':
    pre = load(PRE)
    post = load(POST)

    aggregated = []
    for p, q in zip(pre, post):
        name = p.get('name')
        pre_ms = p.get('avg_ms')
        post_ms = q.get('avg_ms')
        pre_mem = p.get('mem_rss')
        post_mem = q.get('mem_rss')
        improvement = ((pre_ms - post_ms) / pre_ms * 100) if pre_ms else 0
        aggregated.append({
            'name': name,
            'pre_ms': pre_ms,
            'post_ms': post_ms,
            'pre_mem': pre_mem,
            'post_mem': post_mem,
            'improvement_percent': round(improvement, 2),
            'pre_passed': p.get('passed'),
            'post_passed': q.get('passed')
        })

    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(aggregated, f, indent=2)

    md_lines = [
        '# Performance Comparison Report',
        '',
        '| Test | Pre Avg ms | Post Avg ms | Improvement | Pre Mem (RSS) | Post Mem (RSS) | Pre Passed | Post Passed |',
        '|---|---:|---:|---:|---:|---:|---:|---:|'
    ]
    for row in aggregated:
        md_lines.append(f"| {row['name']} | {row['pre_ms']} | {row['post_ms']} | {row['improvement_percent']}% | {row['pre_mem']} | {row['post_mem']} | {row['pre_passed']} | {row['post_passed']} |")

    with open(MD, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md_lines))
    print('Aggregated results saved to', OUT)
