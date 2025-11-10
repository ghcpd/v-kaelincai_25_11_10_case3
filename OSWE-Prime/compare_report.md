# Performance Comparison Report

| Test | Pre Avg ms | Post Avg ms | Improvement | Pre Mem (RSS) | Post Mem (RSS) | Pre Passed | Post Passed |
|---|---:|---:|---:|---:|---:|---:|---:|
| normal_load | 207.5137000065297 | 3.6823998671025038 | 98.23% | 44511232 | 59072512 | True | True |
| heavy_load | 208.6557000875473 | 9.134800173342228 | 95.62% | 41848832 | 56979456 | True | True |
| concurrency_load | 2933.3183400332928 | 19.235999998636544 | 99.34% | 56635392 | 66646016 | False | True |
| edge_empty | 28.386899968609214 | 7.122499868273735 | 74.91% | 56754176 | 54968320 | True | True |
| latency_injection | 308.9404001366347 | 105.9920999687165 | 65.69% | 60579840 | 53166080 | True | True |