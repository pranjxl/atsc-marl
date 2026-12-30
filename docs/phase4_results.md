**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | **28.2 ± 0.9** | **66.6 ± 2.2** | **123.7 ± 9.1** | **144.8 ± 1.6** | **23.9 ± 1.0** | 2930 ± 54 | **0 ± 0** |
| max_pressure | 30.0 ± 0.8 | 70.8 ± 2.2 | 251.9 ± 60.3 | 148.4 ± 1.4 | 25.4 ± 1.0 | 2929 ± 53 | 0 ± 0 |
| ippo | 32.7 ± 0.6 | 87.8 ± 2.8 | 255.4 ± 33.0 | 148.1 ± 1.1 | 27.8 ± 0.7 | 2927 ± 53 | **0 ± 0** |
| mappo | 34.0 ± 0.6 | 95.1 ± 4.2 | 260.2 ± 54.2 | 149.1 ± 0.9 | 28.9 ± 0.6 | 2926 ± 55 | **0 ± 0** |
| mappo_coop | 30.8 ± 0.5 | 77.9 ± 1.9 | 238.7 ± 51.6 | 146.3 ± 0.8 | 26.1 ± 0.6 | **2932 ± 52** | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 56.7 ± 2.1 | 127.7 ± 5.4 | **245.6 ± 19.6** | 180.2 ± 2.6 | 92.3 ± 4.2 | 5615 ± 67 | **0 ± 0** |
| max_pressure | 51.2 ± 1.9 | 126.0 ± 6.0 | 466.5 ± 115.4 | 178.1 ± 2.8 | 83.3 ± 3.7 | 5614 ± 67 | 5 ± 2 |
| ippo | 44.8 ± 1.1 | 115.8 ± 3.2 | 501.2 ± 75.5 | 167.3 ± 1.6 | 72.9 ± 2.4 | 5623 ± 70 | 11 ± 3 |
| mappo | **43.9 ± 1.0** | 104.4 ± 3.2 | 460.2 ± 64.7 | **166.7 ± 1.6** | **71.4 ± 2.4** | 5626 ± 73 | 7 ± 4 |
| mappo_coop | 44.2 ± 1.4 | **102.1 ± 4.7** | 438.5 ± 61.6 | 167.9 ± 2.2 | 71.9 ± 2.9 | **5628 ± 69** | 5 ± 3 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 90.7 ± 6.9 | **209.1 ± 24.0** | **477.9 ± 141.7** | **222.3 ± 8.8** | 177.9 ± 13.7 | 6784 ± 79 | **0 ± 0** |
| max_pressure | 94.5 ± 7.1 | 237.0 ± 33.2 | 693.3 ± 97.5 | 250.0 ± 9.1 | 185.3 ± 14.9 | 6638 ± 83 | 17 ± 6 |
| ippo | 81.1 ± 7.9 | 239.7 ± 35.0 | 956.0 ± 117.6 | 225.5 ± 12.0 | 159.2 ± 16.0 | **6786 ± 74** | 48 ± 5 |
| mappo | **78.5 ± 10.2** | 209.5 ± 47.4 | 848.0 ± 139.9 | 225.0 ± 13.7 | **154.0 ± 21.6** | 6777 ± 70 | 36 ± 7 |
| mappo_coop | 85.2 ± 12.7 | 235.0 ± 57.9 | 851.9 ± 161.6 | 230.2 ± 16.8 | 167.2 ± 25.0 | 6748 ± 120 | 27 ± 7 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +1.8 [+1.3, +2.2] | +4.2 [+2.3, +6.0] | avg_wait: worse, p95_wait: worse |
| ippo | +4.5 [+3.9, +5.1] | +21.2 [+18.9, +23.5] | avg_wait: worse, p95_wait: worse |
| mappo | +5.8 [+5.0, +6.6] | +28.5 [+24.7, +32.3] | avg_wait: worse, p95_wait: worse |
| mappo_coop | +2.5 [+1.8, +3.3] | +11.3 [+9.0, +13.5] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| actuated | +5.5 [+4.7, +6.4] | +1.7 [-1.9, +5.2] | avg_wait: worse, p95_wait: tie |
| ippo | -6.3 [-7.2, -5.4] | -10.2 [-12.9, -7.5] | avg_wait: better, p95_wait: better |
| mappo | -7.3 [-8.1, -6.4] | -21.6 [-25.1, -18.1] | avg_wait: better, p95_wait: better |
| mappo_coop | -7.0 [-7.9, -6.0] | -23.9 [-27.8, -20.1] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +3.8 [+0.2, +7.3] | +27.9 [+10.7, +45.1] | avg_wait: worse, p95_wait: worse |
| ippo | -9.6 [-14.9, -4.2] | +30.6 [+7.9, +53.3] | avg_wait: better, p95_wait: worse |
| mappo | -12.2 [-20.9, -3.6] | +0.4 [-39.8, +40.5] | avg_wait: better, p95_wait: tie |
| mappo_coop | -5.5 [-15.6, +4.6] | +25.9 [-19.4, +71.3] | avg_wait: tie, p95_wait: tie |

## IPPO + co-op reward (separate run, same seeds)

**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | **28.2 ± 0.9** | **66.6 ± 2.2** | **123.7 ± 9.1** | 144.8 ± 1.6 | **23.9 ± 1.0** | 2930 ± 54 | **0 ± 0** |
| max_pressure | 30.0 ± 0.8 | 70.8 ± 2.2 | 251.9 ± 60.3 | 148.4 ± 1.4 | 25.4 ± 1.0 | 2929 ± 53 | 0 ± 0 |
| ippo | 32.7 ± 0.6 | 87.8 ± 2.8 | 255.4 ± 33.0 | 148.1 ± 1.1 | 27.8 ± 0.7 | 2927 ± 53 | **0 ± 0** |
| ippo_coop | 29.3 ± 0.5 | 74.1 ± 1.4 | 258.9 ± 46.3 | **144.6 ± 1.0** | 24.9 ± 0.5 | **2931 ± 55** | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 56.7 ± 2.1 | 127.7 ± 5.4 | **245.6 ± 19.6** | 180.2 ± 2.6 | 92.3 ± 4.2 | 5615 ± 67 | **0 ± 0** |
| max_pressure | 51.2 ± 1.9 | 126.0 ± 6.0 | 466.5 ± 115.4 | 178.1 ± 2.8 | 83.3 ± 3.7 | 5614 ± 67 | 5 ± 2 |
| ippo | 44.8 ± 1.1 | 115.8 ± 3.2 | 501.2 ± 75.5 | 167.3 ± 1.6 | 72.9 ± 2.4 | 5623 ± 70 | 11 ± 3 |
| ippo_coop | **43.2 ± 0.9** | **108.6 ± 2.7** | 511.7 ± 72.3 | **165.8 ± 1.5** | **70.4 ± 2.2** | **5628 ± 71** | 10 ± 3 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 90.7 ± 6.9 | **209.1 ± 24.0** | **477.9 ± 141.7** | 222.3 ± 8.8 | 177.9 ± 13.7 | 6784 ± 79 | **0 ± 0** |
| max_pressure | 94.5 ± 7.1 | 237.0 ± 33.2 | 693.3 ± 97.5 | 250.0 ± 9.1 | 185.3 ± 14.9 | 6638 ± 83 | 17 ± 6 |
| ippo | 81.1 ± 7.9 | 239.7 ± 35.0 | 956.0 ± 117.6 | 225.5 ± 12.0 | 159.2 ± 16.0 | 6786 ± 74 | 48 ± 5 |
| ippo_coop | **75.9 ± 6.7** | 215.3 ± 25.4 | 806.0 ± 139.3 | **216.6 ± 10.4** | **149.0 ± 13.4** | **6799 ± 81** | 38 ± 8 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +1.8 [+1.3, +2.2] | +4.2 [+2.3, +6.0] | avg_wait: worse, p95_wait: worse |
| ippo | +4.5 [+3.9, +5.1] | +21.2 [+18.9, +23.5] | avg_wait: worse, p95_wait: worse |
| ippo_coop | +1.1 [+0.5, +1.7] | +7.5 [+5.7, +9.4] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| actuated | +5.5 [+4.7, +6.4] | +1.7 [-1.9, +5.2] | avg_wait: worse, p95_wait: tie |
| ippo | -6.3 [-7.2, -5.4] | -10.2 [-12.9, -7.5] | avg_wait: better, p95_wait: better |
| ippo_coop | -7.9 [-8.9, -7.0] | -17.4 [-21.0, -13.9] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +3.8 [+0.2, +7.3] | +27.9 [+10.7, +45.1] | avg_wait: worse, p95_wait: worse |
| ippo | -9.6 [-14.9, -4.2] | +30.6 [+7.9, +53.3] | avg_wait: better, p95_wait: worse |
| ippo_coop | -14.7 [-21.1, -8.4] | +6.2 [-17.1, +29.5] | avg_wait: better, p95_wait: tie |
