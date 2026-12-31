**real** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native | 183.1 ± 9.5 | 877.1 ± 89.0 | 2211.1 ± 68.1 | 258.9 ± 10.4 | 80.0 ± 1.6 | 2406 ± 50 | 32 ± 9 |
| native+shield | 143.5 ± 9.2 | 583.6 ± 68.6 | 2012.3 ± 148.8 | 217.5 ± 9.3 | 72.2 ± 1.9 | 2565 ± 59 | 18 ± 10 |
| actuated+shield | 45.2 ± 9.8 | 227.2 ± 46.2 | 693.3 ± 209.6 | 107.8 ± 11.5 | 16.1 ± 3.1 | 2622 ± 28 | 28 ± 10 |
| max_pressure+shield | **36.1 ± 0.4** | 143.9 ± 23.5 | 398.6 ± 17.0 | 99.2 ± 0.7 | **12.8 ± 0.4** | 2599 ± 19 | 22 ± 2 |
| in_domain+shield | 36.2 ± 0.8 | **132.0 ± 13.1** | **362.1 ± 11.8** | **98.1 ± 1.1** | 14.2 ± 0.5 | **2659 ± 21** | **16 ± 2** |

**real_heavy** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native | 304.7 ± 23.6 | 1354.4 ± 89.1 | 2681.8 ± 119.7 | 388.7 ± 23.2 | 119.2 ± 4.0 | 2434 ± 92 | 94 ± 24 |
| native+shield | 246.7 ± 37.7 | 1143.1 ± 206.5 | 2579.9 ± 356.9 | 329.2 ± 37.7 | 105.2 ± 7.0 | 2773 ± 159 | 78 ± 29 |
| actuated+shield | 48.3 ± 7.9 | 224.8 ± 50.5 | 692.3 ± 167.4 | 114.8 ± 9.2 | 22.8 ± 3.8 | 3300 ± 20 | 29 ± 5 |
| max_pressure+shield | 40.9 ± 1.3 | 142.9 ± 17.7 | 433.1 ± 92.0 | 108.8 ± 1.7 | **19.8 ± 0.8** | 3274 ± 12 | 23 ± 2 |
| in_domain+shield | **40.3 ± 1.7** | **135.7 ± 17.7** | **380.7 ± 25.4** | **107.0 ± 2.0** | 21.1 ± 1.3 | **3325 ± 25** | **17 ± 2** |


## Paired comparison (same seeds)

**real** - reference: best baseline `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| native+shield | -39.6 [-51.6, -27.6] | -293.4 [-399.9, -187.0] | avg_wait: better, p95_wait: better |
| actuated+shield | -137.9 [-149.0, -126.7] | -649.9 [-733.2, -566.6] | avg_wait: better, p95_wait: better |
| max_pressure+shield | -147.0 [-154.0, -140.0] | -733.2 [-794.0, -672.5] | avg_wait: better, p95_wait: better |
| in_domain+shield | -146.9 [-154.0, -139.8] | -745.1 [-806.8, -683.5] | avg_wait: better, p95_wait: better |

**real_heavy** - reference: best baseline `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| native+shield | -58.0 [-91.7, -24.3] | -211.3 [-380.2, -42.3] | avg_wait: better, p95_wait: better |
| actuated+shield | -256.3 [-273.2, -239.5] | -1129.6 [-1196.0, -1063.1] | avg_wait: better, p95_wait: better |
| max_pressure+shield | -263.8 [-281.2, -246.3] | -1211.5 [-1281.0, -1142.0] | avg_wait: better, p95_wait: better |
| in_domain+shield | -264.4 [-281.8, -247.0] | -1218.7 [-1289.7, -1147.6] | avg_wait: better, p95_wait: better |


## Safety

**real** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native | 183.1 | 826 | 209 | 60 | 1.06 | 32.4 | 31.5 | 0.0 | 0 |
| native+shield | 143.5 | 0 | 0 | 54 | 0.79 | 18.4 | 30.2 | 0.0 | 439 |
| actuated+shield | 45.2 | 0 | 0 | 4 | 0.02 | 28.0 | 9.4 | 0.0 | 250 |
| max_pressure+shield | 36.1 | 0 | 0 | 0 | 0.00 | 22.1 | 5.2 | 0.0 | 416 |
| in_domain+shield | 36.2 | 0 | 0 | 0 | 0.01 | 16.2 | 5.2 | 0.0 | 0 |

**real_heavy** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native | 304.7 | 826 | 209 | 129 | 1.29 | 94.5 | 43.6 | 0.0 | 0 |
| native+shield | 246.7 | 0 | 0 | 167 | 0.95 | 77.7 | 41.9 | 0.0 | 564 |
| actuated+shield | 48.3 | 0 | 0 | 3 | 0.07 | 28.6 | 9.8 | 0.0 | 227 |
| max_pressure+shield | 40.9 | 0 | 0 | 1 | 0.02 | 22.7 | 5.7 | 0.0 | 494 |
| in_domain+shield | 40.3 | 0 | 0 | 0 | 0.03 | 17.2 | 5.5 | 0.0 | 0 |
