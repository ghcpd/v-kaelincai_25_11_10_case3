import asyncio
import aiohttp
import time
import json
import os
import psutil

BASE_URL = os.environ.get('POST_URL', 'http://127.0.0.1:5002')

with open('../data/notes_dataset.json', 'r', encoding='utf-8') as f:
    NOTES = json.load(f)


async def run_test_case(session, input_payload, expected_max_ms, case_name):
    params = input_payload.copy()
    start = time.time()
    async with session.get(f"{BASE_URL}/notes", params=params) as resp:
        data = await resp.json()
    elapsed = (time.time() - start) * 1000
    ok = (elapsed <= expected_max_ms) and (len(data.get('notes', [])) == min(input_payload.get('page_size', 10), len(NOTES)))
    proc = psutil.Process()
    mem = proc.memory_info().rss
    cpu = proc.cpu_percent(interval=0.1)
    print(f"{case_name}: elapsed={int(elapsed)}ms, expected<= {expected_max_ms}ms, ok={ok}, mem={mem}, cpu={cpu}")
    return dict(case=case_name, elapsed_ms=int(elapsed), ok=ok, returned=len(data.get('notes', [])), mem_rss=mem, cpu_percent=cpu)


async def main():
    test_cases = json.load(open('../../test_data.json'))
    results = []
    async with aiohttp.ClientSession() as session:
        for tc in test_cases:
            if tc['name'].startswith('concurrency'):
                # fire 5 concurrent requests
                tasks = [run_test_case(session, tc['input'], tc['expected_max_ms'], tc['name']) for _ in range(5)]
                res = await asyncio.gather(*tasks)
                results.extend(res)
            else:
                r = await run_test_case(session, tc['input'], tc['expected_max_ms'], tc['name'])
                results.append(r)
    os.makedirs('../logs', exist_ok=True)
    with open('../logs/results_post.json', 'w') as f:
        json.dump(results, f, indent=2)


if __name__ == '__main__':
    asyncio.run(main())
