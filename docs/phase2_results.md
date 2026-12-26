**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| webster | 13.6 ± 0.8 | 38.3 ± 0.5 | 59.9 ± 7.1 | 65.4 ± 1.0 | 4.1 ± 0.3 | 1064 ± 30 | **0 ± 0** |
| actuated | 11.1 ± 0.7 | 35.7 ± 1.1 | **52.4 ± 3.1** | 62.6 ± 0.9 | 3.4 ± 0.3 | 1064 ± 31 | **0 ± 0** |
| max_pressure | **8.7 ± 0.5** | **31.1 ± 1.8** | 144.5 ± 44.3 | **60.2 ± 0.6** | **2.6 ± 0.2** | 1066 ± 31 | **0 ± 0** |
| dqn | 9.4 ± 0.6 | 33.9 ± 1.3 | 122.6 ± 31.1 | 60.8 ± 0.8 | 2.8 ± 0.2 | 1066 ± 30 | **0 ± 0** |
| ppo_wait | 9.9 ± 0.4 | 36.7 ± 1.5 | 138.1 ± 36.4 | 61.3 ± 0.6 | 3.0 ± 0.2 | 1065 ± 31 | **0 ± 0** |
| ppo_queue | 11.4 ± 0.6 | 48.3 ± 2.9 | 259.7 ± 49.5 | 62.5 ± 0.7 | 3.4 ± 0.2 | 1065 ± 31 | 0 ± 0 |
| ppo_pressure | 12.9 ± 0.7 | 44.2 ± 2.3 | 137.0 ± 32.9 | 64.1 ± 0.9 | 3.9 ± 0.2 | **1066 ± 30** | **0 ± 0** |
| ppo_wait+obs | 14.0 ± 0.5 | 46.1 ± 1.9 | 112.7 ± 15.9 | 65.3 ± 0.6 | 4.2 ± 0.2 | 1063 ± 30 | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| webster | 19.3 ± 1.0 | 53.5 ± 1.8 | 128.8 ± 31.9 | 72.1 ± 1.3 | 11.1 ± 0.7 | 2032 ± 49 | **0 ± 0** |
| actuated | 18.0 ± 0.9 | 56.9 ± 2.8 | **92.0 ± 13.1** | 70.5 ± 1.1 | 10.4 ± 0.6 | 2030 ± 47 | **0 ± 0** |
| max_pressure | **14.6 ± 0.8** | 49.3 ± 2.7 | 187.1 ± 43.5 | **68.5 ± 1.2** | **8.4 ± 0.6** | 2032 ± 48 | **0 ± 0** |
| dqn | 16.1 ± 0.7 | 49.4 ± 1.7 | 130.6 ± 27.4 | 71.0 ± 1.1 | 9.2 ± 0.5 | **2033 ± 46** | **0 ± 0** |
| ppo_wait | 15.2 ± 0.7 | 49.9 ± 2.7 | 157.6 ± 23.5 | 69.2 ± 1.1 | 8.7 ± 0.5 | 2032 ± 48 | **0 ± 0** |
| ppo_queue | 15.3 ± 0.6 | 52.5 ± 3.3 | 238.2 ± 43.5 | 68.7 ± 0.9 | 8.8 ± 0.5 | 2032 ± 47 | **0 ± 0** |
| ppo_pressure | 15.9 ± 0.8 | 48.4 ± 2.8 | 198.8 ± 38.4 | 68.6 ± 1.0 | 9.1 ± 0.6 | 2031 ± 47 | **0 ± 0** |
| ppo_wait+obs | 17.2 ± 0.8 | **47.1 ± 2.0** | 107.8 ± 18.6 | 70.5 ± 1.1 | 9.9 ± 0.5 | 2031 ± 48 | **0 ± 0** |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| webster | 31.7 ± 4.3 | 103.8 ± 26.2 | 268.2 ± 63.7 | **86.3 ± 5.3** | 21.3 ± 3.3 | 2372 ± 65 | **0 ± 0** |
| actuated | 31.4 ± 4.7 | **99.6 ± 17.2** | **185.9 ± 46.5** | 88.7 ± 6.8 | 21.2 ± 3.6 | **2378 ± 66** | **0 ± 0** |
| max_pressure | 36.2 ± 5.8 | 120.9 ± 16.8 | 401.0 ± 65.4 | 104.8 ± 9.1 | 24.3 ± 4.2 | 2352 ± 58 | 0 ± 0 |
| dqn | 36.3 ± 5.1 | 131.8 ± 20.2 | 284.1 ± 50.3 | 106.6 ± 7.4 | 24.3 ± 3.8 | 2343 ± 56 | **0 ± 0** |
| ppo_wait | 34.6 ± 4.5 | 118.0 ± 15.4 | 299.0 ± 44.1 | 105.1 ± 7.6 | 23.2 ± 3.4 | 2345 ± 58 | 0 ± 0 |
| ppo_queue | **31.3 ± 3.7** | 106.5 ± 12.0 | 285.9 ± 49.2 | 101.0 ± 6.4 | **20.9 ± 2.7** | 2335 ± 58 | 0 ± 0 |
| ppo_pressure | 32.3 ± 4.2 | 112.7 ± 14.8 | 283.1 ± 44.2 | 97.0 ± 7.3 | 21.6 ± 3.2 | 2348 ± 60 | **0 ± 0** |
| ppo_wait+obs | 33.9 ± 4.0 | 104.4 ± 13.6 | 190.7 ± 47.0 | 98.7 ± 6.8 | 22.7 ± 3.0 | 2364 ± 64 | **0 ± 0** |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| webster | +4.9 [+4.2, +5.6] | +7.2 [+5.9, +8.5] | avg_wait: worse, p95_wait: worse |
| actuated | +2.4 [+1.9, +2.9] | +4.6 [+3.2, +6.0] | avg_wait: worse, p95_wait: worse |
| dqn | +0.6 [+0.3, +1.0] | +2.8 [+1.3, +4.4] | avg_wait: worse, p95_wait: worse |
| ppo_wait | +1.2 [+0.8, +1.6] | +5.6 [+4.0, +7.1] | avg_wait: worse, p95_wait: worse |
| ppo_queue | +2.7 [+2.2, +3.1] | +17.2 [+14.6, +19.7] | avg_wait: worse, p95_wait: worse |
| ppo_pressure | +4.1 [+3.6, +4.6] | +13.1 [+11.5, +14.8] | avg_wait: worse, p95_wait: worse |
| ppo_wait+obs | +5.3 [+4.9, +5.7] | +15.0 [+13.4, +16.7] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| webster | +4.6 [+3.7, +5.5] | +4.2 [+1.7, +6.7] | avg_wait: worse, p95_wait: worse |
| actuated | +3.4 [+2.8, +4.0] | +7.6 [+5.4, +9.8] | avg_wait: worse, p95_wait: worse |
| dqn | +1.4 [+1.0, +1.8] | +0.1 [-1.4, +1.7] | avg_wait: worse, p95_wait: tie |
| ppo_wait | +0.5 [+0.3, +0.7] | +0.6 [-0.3, +1.6] | avg_wait: worse, p95_wait: tie |
| ppo_queue | +0.6 [+0.2, +1.1] | +3.2 [+1.2, +5.1] | avg_wait: worse, p95_wait: worse |
| ppo_pressure | +1.3 [+0.7, +1.8] | -0.9 [-3.1, +1.4] | avg_wait: worse, p95_wait: tie |
| ppo_wait+obs | +2.6 [+2.1, +3.1] | -2.2 [-3.9, -0.4] | avg_wait: worse, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| webster | +0.3 [-1.9, +2.5] | +4.2 [-7.4, +15.7] | avg_wait: tie, p95_wait: tie |
| max_pressure | +4.8 [+2.5, +7.0] | +21.3 [+14.4, +28.1] | avg_wait: worse, p95_wait: worse |
| dqn | +4.8 [+2.2, +7.5] | +32.2 [+21.4, +43.1] | avg_wait: worse, p95_wait: worse |
| ppo_wait | +3.2 [+0.9, +5.5] | +18.4 [+9.9, +27.0] | avg_wait: worse, p95_wait: worse |
| ppo_queue | -0.1 [-2.0, +1.8] | +6.9 [-2.2, +16.0] | avg_wait: tie, p95_wait: tie |
| ppo_pressure | +0.8 [-1.3, +2.9] | +13.1 [+3.8, +22.3] | avg_wait: tie, p95_wait: worse |
| ppo_wait+obs | +2.4 [-0.0, +4.9] | +4.8 [-5.4, +15.1] | avg_wait: tie, p95_wait: tie |
