**real** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native | 117.3 ± 3.4 | 554.1 ± 16.0 | 842.4 ± 33.1 | 221.8 ± 4.2 | 62.4 ± 1.8 | 1827 ± 5 | **0 ± 0** |
| native+shield | 128.8 ± 6.3 | 485.1 ± 19.0 | 773.4 ± 55.9 | 237.1 ± 8.1 | 69.1 ± 3.2 | 1846 ± 8 | **0 ± 0** |
| actuated+shield | 137.5 ± 3.6 | 501.2 ± 22.1 | 1501.1 ± 302.8 | 247.1 ± 5.1 | 71.6 ± 1.7 | 1854 ± 4 | 10 ± 1 |
| max_pressure+shield | 173.9 ± 8.7 | 578.4 ± 32.2 | 1894.9 ± 321.3 | 286.9 ± 11.2 | 73.4 ± 4.3 | 1824 ± 19 | 5 ± 2 |
| in_domain+shield | **81.9 ± 2.8** | **362.2 ± 18.6** | **615.8 ± 100.3** | **189.2 ± 3.2** | **44.8 ± 1.5** | **1894 ± 7** | 2 ± 1 |

**real_heavy** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native | 118.5 ± 3.0 | 515.4 ± 11.7 | 765.1 ± 49.5 | 226.7 ± 4.5 | 79.1 ± 1.8 | 2335 ± 5 | **0 ± 0** |
| native+shield | 131.4 ± 5.8 | 442.1 ± 15.0 | **685.2 ± 72.0** | 246.9 ± 8.1 | 86.5 ± 3.9 | 2355 ± 11 | **0 ± 0** |
| actuated+shield | 175.1 ± 15.5 | 540.5 ± 33.6 | 1663.5 ± 265.3 | 297.6 ± 18.1 | 105.3 ± 7.7 | 2324 ± 21 | 13 ± 2 |
| max_pressure+shield | 210.1 ± 12.6 | 660.8 ± 63.9 | 2431.8 ± 15.9 | 334.0 ± 15.8 | 106.9 ± 6.9 | 2278 ± 32 | 8 ± 2 |
| in_domain+shield | **99.0 ± 7.5** | **376.2 ± 27.4** | 707.1 ± 79.1 | **212.7 ± 10.9** | **67.4 ± 4.8** | **2402 ± 14** | 2 ± 2 |


## Paired comparison (same seeds)

**real** - reference: best baseline `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| native+shield | +11.5 [+6.4, +16.7] | -69.0 [-85.5, -52.5] | avg_wait: worse, p95_wait: better |
| actuated+shield | +20.2 [+17.3, +23.1] | -52.9 [-72.4, -33.4] | avg_wait: worse, p95_wait: better |
| max_pressure+shield | +56.6 [+51.0, +62.2] | +24.3 [-1.9, +50.5] | avg_wait: worse, p95_wait: tie |
| in_domain+shield | -35.4 [-38.7, -32.1] | -192.0 [-206.7, -177.2] | avg_wait: better, p95_wait: better |

**real_heavy** - reference: best baseline `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| native+shield | +12.9 [+8.6, +17.2] | -73.2 [-86.9, -59.6] | avg_wait: worse, p95_wait: better |
| actuated+shield | +56.6 [+45.5, +67.8] | +25.2 [+4.1, +46.2] | avg_wait: worse, p95_wait: worse |
| max_pressure+shield | +91.6 [+80.9, +102.4] | +145.5 [+98.4, +192.5] | avg_wait: worse, p95_wait: worse |
| in_domain+shield | -19.5 [-25.1, -13.9] | -139.1 [-163.5, -114.8] | avg_wait: better, p95_wait: better |


## Safety

**real** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native | 117.3 | 1081 | 0 | 0 | 0.00 | 0.0 | 28.3 | 0.0 | 0 |
| native+shield | 128.8 | 0 | 0 | 5 | 0.00 | 0.0 | 34.9 | 0.0 | 98 |
| actuated+shield | 137.5 | 0 | 0 | 37 | 0.03 | 10.0 | 37.5 | 0.0 | 325 |
| max_pressure+shield | 173.9 | 0 | 0 | 19 | 0.01 | 5.0 | 44.4 | 0.0 | 482 |
| in_domain+shield | 81.9 | 0 | 0 | 5 | 0.00 | 1.8 | 21.1 | 0.0 | 0 |

**real_heavy** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native | 118.5 | 1081 | 0 | 0 | 0.02 | 0.0 | 31.1 | 0.0 | 0 |
| native+shield | 131.4 | 0 | 0 | 13 | 0.15 | 0.0 | 40.4 | 0.0 | 177 |
| actuated+shield | 175.1 | 0 | 0 | 56 | 0.19 | 12.8 | 47.7 | 0.0 | 410 |
| max_pressure+shield | 210.1 | 0 | 0 | 38 | 0.29 | 7.6 | 50.4 | 0.0 | 567 |
| in_domain+shield | 99.0 | 0 | 0 | 14 | 0.13 | 2.0 | 30.2 | 0.0 | 0 |
