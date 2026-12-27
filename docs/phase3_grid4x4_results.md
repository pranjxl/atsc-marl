**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 75.3 ± 1.3 | 127.4 ± 3.3 | 224.8 ± 8.7 | 189.4 ± 1.8 | 63.9 ± 1.9 | 2893 ± 51 | **0 ± 0** |
| actuated | 28.2 ± 0.9 | **66.6 ± 2.2** | **123.7 ± 9.1** | 144.8 ± 1.6 | 23.9 ± 1.0 | 2930 ± 54 | **0 ± 0** |
| max_pressure | 30.0 ± 0.8 | 70.8 ± 2.2 | 251.9 ± 60.3 | 148.4 ± 1.4 | 25.4 ± 1.0 | 2929 ± 53 | 0 ± 0 |
| single_ppo_transfer | **28.1 ± 0.7** | 78.6 ± 3.6 | 342.9 ± 62.6 | **144.6 ± 1.1** | **23.8 ± 0.8** | **2930 ± 54** | 1 ± 1 |
| ippo_shared | 32.7 ± 0.6 | 87.8 ± 2.8 | 255.4 ± 33.0 | 148.1 ± 1.1 | 27.8 ± 0.7 | 2927 ± 53 | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 101.2 ± 2.8 | 176.8 ± 9.7 | 399.2 ± 133.9 | 223.0 ± 3.8 | 164.6 ± 5.1 | 5546 ± 68 | **0 ± 0** |
| actuated | 56.7 ± 2.1 | 127.7 ± 5.4 | **245.6 ± 19.6** | 180.2 ± 2.6 | 92.3 ± 4.2 | 5615 ± 67 | **0 ± 0** |
| max_pressure | 51.2 ± 1.9 | 126.0 ± 6.0 | 466.5 ± 115.4 | 178.1 ± 2.8 | 83.3 ± 3.7 | 5614 ± 67 | 5 ± 2 |
| single_ppo_transfer | 45.1 ± 2.0 | 126.0 ± 5.3 | 559.5 ± 80.2 | 169.5 ± 3.0 | 73.3 ± 3.9 | **5625 ± 69** | 17 ± 2 |
| ippo_shared | **44.8 ± 1.1** | **115.8 ± 3.2** | 501.2 ± 75.5 | **167.3 ± 1.6** | **72.9 ± 2.4** | 5623 ± 70 | 11 ± 3 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| fixed_time | 138.8 ± 4.4 | 303.7 ± 22.7 | 718.0 ± 216.2 | 270.5 ± 5.4 | 269.0 ± 9.0 | 6462 ± 81 | **0 ± 0** |
| actuated | 90.7 ± 6.9 | **209.1 ± 24.0** | **477.9 ± 141.7** | **222.3 ± 8.8** | 177.9 ± 13.7 | 6784 ± 79 | **0 ± 0** |
| max_pressure | 94.5 ± 7.1 | 237.0 ± 33.2 | 693.3 ± 97.5 | 250.0 ± 9.1 | 185.3 ± 14.9 | 6638 ± 83 | 17 ± 6 |
| single_ppo_transfer | 104.3 ± 13.0 | 335.0 ± 53.6 | 1119.8 ± 167.4 | 260.1 ± 15.2 | 204.3 ± 26.4 | 6569 ± 80 | 60 ± 12 |
| ippo_shared | **81.1 ± 7.9** | 239.7 ± 35.0 | 956.0 ± 117.6 | 225.5 ± 12.0 | **159.2 ± 16.0** | **6786 ± 74** | 48 ± 5 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +47.1 [+46.2, +48.0] | +60.8 [+58.2, +63.4] | avg_wait: worse, p95_wait: worse |
| max_pressure | +1.8 [+1.3, +2.2] | +4.2 [+2.3, +6.0] | avg_wait: worse, p95_wait: worse |
| single_ppo_transfer | -0.1 [-0.7, +0.4] | +12.0 [+9.2, +14.8] | avg_wait: tie, p95_wait: worse |
| ippo_shared | +4.5 [+3.9, +5.1] | +21.2 [+18.9, +23.5] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +50.0 [+48.4, +51.6] | +50.8 [+44.3, +57.2] | avg_wait: worse, p95_wait: worse |
| actuated | +5.5 [+4.7, +6.4] | +1.7 [-1.9, +5.2] | avg_wait: worse, p95_wait: tie |
| single_ppo_transfer | -6.1 [-6.9, -5.3] | -0.1 [-4.2, +4.0] | avg_wait: better, p95_wait: tie |
| ippo_shared | -6.3 [-7.2, -5.4] | -10.2 [-12.9, -7.5] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| fixed_time | +48.1 [+42.8, +53.4] | +94.6 [+75.2, +114.0] | avg_wait: worse, p95_wait: worse |
| max_pressure | +3.8 [+0.2, +7.3] | +27.9 [+10.7, +45.1] | avg_wait: worse, p95_wait: worse |
| single_ppo_transfer | +13.6 [+4.1, +23.1] | +125.9 [+86.4, +165.4] | avg_wait: worse, p95_wait: worse |
| ippo_shared | -9.6 [-14.9, -4.2] | +30.6 [+7.9, +53.3] | avg_wait: better, p95_wait: worse |

## Shared DQN (separate run, same seeds; baselines identical)

**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | **28.2 ± 0.9** | **66.6 ± 2.2** | **123.7 ± 9.1** | **144.8 ± 1.6** | **23.9 ± 1.0** | **2930 ± 54** | **0 ± 0** |
| max_pressure | 30.0 ± 0.8 | 70.8 ± 2.2 | 251.9 ± 60.3 | 148.4 ± 1.4 | 25.4 ± 1.0 | 2929 ± 53 | 0 ± 0 |
| idqn_shared | 29.3 ± 0.6 | 70.5 ± 1.3 | 251.6 ± 49.8 | 147.0 ± 1.2 | 24.8 ± 0.8 | 2927 ± 55 | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 56.7 ± 2.1 | 127.7 ± 5.4 | **245.6 ± 19.6** | 180.2 ± 2.6 | 92.3 ± 4.2 | 5615 ± 67 | **0 ± 0** |
| max_pressure | 51.2 ± 1.9 | 126.0 ± 6.0 | 466.5 ± 115.4 | 178.1 ± 2.8 | 83.3 ± 3.7 | 5614 ± 67 | 5 ± 2 |
| idqn_shared | **49.0 ± 1.8** | **106.0 ± 4.7** | 395.5 ± 62.0 | **176.9 ± 2.7** | **79.8 ± 3.7** | **5621 ± 68** | 3 ± 1 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | **90.7 ± 6.9** | **209.1 ± 24.0** | **477.9 ± 141.7** | **222.3 ± 8.8** | **177.9 ± 13.7** | **6784 ± 79** | **0 ± 0** |
| max_pressure | 94.5 ± 7.1 | 237.0 ± 33.2 | 693.3 ± 97.5 | 250.0 ± 9.1 | 185.3 ± 14.9 | 6638 ± 83 | 17 ± 6 |
| idqn_shared | 111.1 ± 22.1 | 333.6 ± 111.5 | 916.0 ± 238.9 | 270.7 ± 26.3 | 217.6 ± 43.7 | 6546 ± 181 | 22 ± 7 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +1.8 [+1.3, +2.2] | +4.2 [+2.3, +6.0] | avg_wait: worse, p95_wait: worse |
| idqn_shared | +1.0 [+0.5, +1.5] | +3.9 [+2.2, +5.7] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| actuated | +5.5 [+4.7, +6.4] | +1.7 [-1.9, +5.2] | avg_wait: worse, p95_wait: tie |
| idqn_shared | -2.1 [-2.8, -1.5] | -20.0 [-24.2, -15.9] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +3.8 [+0.2, +7.3] | +27.9 [+10.7, +45.1] | avg_wait: worse, p95_wait: worse |
| idqn_shared | +20.4 [+3.0, +37.8] | +124.5 [+38.7, +210.2] | avg_wait: worse, p95_wait: worse |
