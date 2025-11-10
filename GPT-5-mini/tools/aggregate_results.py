import json
import os

pre = 'Project_A_PreOptimization/logs/results_pre.json'
post = 'Project_B_PostOptimization/logs/results_post.json'
out = 'results/aggregated_metrics.json'

r = {}
if os.path.exists(pre):
    r['pre'] = json.load(open(pre))
if os.path.exists(post):
    r['post'] = json.load(open(post))
open(out, 'w').write(json.dumps(r, indent=2))
print('Wrote', out)

def summarize(entries):
    if not entries:
        return {}
    avg_time = sum(e['elapsed_ms'] for e in entries) / len(entries)
    avg_mem = sum(e.get('mem_rss', 0) for e in entries) / len(entries)
    success = sum(1 for e in entries if e.get('ok'))
    return {'avg_time_ms': avg_time, 'avg_mem_rss': avg_mem, 'success_rate': success / len(entries)}

pre_sum = summarize(r.get('pre', []))
post_sum = summarize(r.get('post', []))

report = {
    'pre_summary': pre_sum,
    'post_summary': post_sum
}
with open('../compare_report.md', 'w') as f:
    f.write('# Performance Comparison\n\n')
    f.write('## Pre-optimization summary\n')
    f.write(str(pre_sum) + '\n\n')
    f.write('## Post-optimization summary\n')
    f.write(str(post_sum) + '\n')

print('Wrote compare_report.md')
