**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 34.3 ± 1.3 | 73.9 ± 2.1 | 127.7 ± 10.8 | 101.7 ± 1.4 | 17.1 ± 0.9 | 1741 ± 38 | **0 ± 0** |
| actuated | 18.5 ± 0.9 | 49.2 ± 2.5 | **87.7 ± 8.5** | 87.3 ± 1.1 | 9.2 ± 0.6 | 1749 ± 40 | **0 ± 0** |
| max_pressure | 17.3 ± 0.6 | 49.3 ± 1.9 | 183.6 ± 47.1 | 86.4 ± 0.8 | 8.6 ± 0.4 | 1749 ± 40 | **0 ± 0** |
| single_ppo_transfer | 16.6 ± 0.5 | 51.4 ± 1.5 | 232.1 ± 46.7 | 85.0 ± 0.4 | 8.2 ± 0.3 | 1748 ± 40 | 0 ± 0 |
| idqn_shared | **15.8 ± 0.5** | **44.1 ± 1.8** | 218.4 ± 43.8 | **84.7 ± 0.8** | **7.9 ± 0.4** | **1750 ± 40** | **0 ± 0** |
| ippo_shared | 18.0 ± 0.4 | 58.0 ± 1.1 | 234.8 ± 60.3 | 85.7 ± 0.5 | 9.0 ± 0.3 | 1748 ± 39 | 0 ± 0 |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 47.8 ± 1.6 | 98.6 ± 4.1 | 195.4 ± 32.0 | 118.9 ± 2.0 | 45.8 ± 2.1 | 3357 ± 56 | **0 ± 0** |
| actuated | 34.8 ± 1.4 | 86.4 ± 3.0 | **167.3 ± 14.5** | 106.6 ± 1.6 | 33.4 ± 1.8 | 3369 ± 59 | **0 ± 0** |
| max_pressure | 29.4 ± 2.2 | 82.0 ± 6.5 | 345.2 ± 81.8 | 103.7 ± 3.1 | 28.2 ± 2.5 | 3371 ± 58 | 1 ± 1 |
| single_ppo_transfer | 27.3 ± 1.5 | 78.2 ± 4.9 | 327.4 ± 32.5 | 100.9 ± 2.3 | 26.2 ± 1.8 | 3373 ± 59 | 2 ± 2 |
| idqn_shared | 28.8 ± 1.5 | 75.1 ± 4.9 | 298.3 ± 37.4 | 103.6 ± 2.5 | 27.6 ± 1.8 | 3373 ± 59 | 1 ± 1 |
| ippo_shared | **27.2 ± 1.6** | **71.8 ± 3.7** | 326.2 ± 72.6 | **100.0 ± 2.3** | **26.0 ± 1.8** | **3374 ± 57** | 1 ± 1 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 73.8 ± 2.9 | 168.7 ± 14.2 | 499.6 ± 76.8 | 152.0 ± 3.6 | 84.0 ± 3.8 | 3937 ± 64 | **0 ± 0** |
| actuated | 53.3 ± 2.1 | **128.1 ± 5.3** | **240.4 ± 17.5** | **128.3 ± 2.8** | 61.8 ± 3.0 | **4087 ± 55** | **0 ± 0** |
| max_pressure | 53.7 ± 3.2 | 141.9 ± 11.6 | 518.4 ± 108.4 | 146.0 ± 4.5 | 62.0 ± 4.1 | 4027 ± 41 | 4 ± 2 |
| single_ppo_transfer | 55.3 ± 12.1 | 168.7 ± 56.8 | 599.1 ± 134.2 | 149.0 ± 14.9 | 63.8 ± 13.1 | 4018 ± 83 | 9 ± 4 |
| idqn_shared | 55.8 ± 9.2 | 148.8 ± 48.8 | 620.7 ± 128.9 | 148.8 ± 10.2 | 64.3 ± 10.8 | 3982 ± 79 | 6 ± 5 |
| ippo_shared | **51.4 ± 5.4** | 138.2 ± 20.0 | 592.5 ± 74.3 | 140.5 ± 7.7 | **59.6 ± 6.7** | 4058 ± 61 | 7 ± 2 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +17.0 [+16.2, +17.9] | +24.6 [+23.4, +25.8] | avg_wait: worse, p95_wait: worse |
| actuated | +1.2 [+0.8, +1.6] | -0.2 [-1.9, +1.6] | avg_wait: worse, p95_wait: tie |
| single_ppo_transfer | -0.7 [-1.2, -0.2] | +2.1 [+0.1, +4.0] | avg_wait: better, p95_wait: worse |
| idqn_shared | -1.5 [-1.9, -1.0] | -5.2 [-6.7, -3.8] | avg_wait: better, p95_wait: better |
| ippo_shared | +0.7 [+0.2, +1.3] | +8.6 [+6.9, +10.4] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +18.4 [+17.3, +19.5] | +16.6 [+12.5, +20.6] | avg_wait: worse, p95_wait: worse |
| actuated | +5.4 [+4.4, +6.5] | +4.4 [+0.3, +8.5] | avg_wait: worse, p95_wait: worse |
| single_ppo_transfer | -2.1 [-2.9, -1.2] | -3.8 [-6.2, -1.4] | avg_wait: better, p95_wait: better |
| idqn_shared | -0.6 [-1.3, +0.1] | -6.9 [-10.1, -3.8] | avg_wait: tie, p95_wait: better |
| ippo_shared | -2.2 [-3.1, -1.4] | -10.2 [-13.7, -6.7] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +20.6 [+19.0, +22.1] | +40.6 [+31.0, +50.2] | avg_wait: worse, p95_wait: worse |
| max_pressure | +0.4 [-1.2, +2.1] | +13.7 [+6.7, +20.7] | avg_wait: tie, p95_wait: worse |
| single_ppo_transfer | +2.1 [-6.7, +10.9] | +40.5 [-1.0, +82.0] | avg_wait: tie, p95_wait: tie |
| idqn_shared | +2.6 [-3.7, +8.8] | +20.7 [-14.3, +55.7] | avg_wait: tie, p95_wait: tie |
| ippo_shared | -1.8 [-4.8, +1.2] | +10.0 [-2.0, +22.1] | avg_wait: tie, p95_wait: tie |
