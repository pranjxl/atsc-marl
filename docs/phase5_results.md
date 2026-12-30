**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | **27.7 ± 1.0** | **66.0 ± 2.1** | **120.0 ± 10.7** | **144.0 ± 1.8** | **23.6 ± 1.2** | 2945 ± 52 | **0 ± 0** |
| max_pressure | 30.3 ± 0.8 | 71.6 ± 2.0 | 213.4 ± 33.0 | 148.4 ± 1.4 | 25.9 ± 0.9 | 2939 ± 53 | **0 ± 0** |
| ippo_coop | 29.1 ± 0.7 | 74.2 ± 2.1 | 233.2 ± 33.1 | 144.2 ± 1.5 | 24.9 ± 0.9 | **2946 ± 51** | **0 ± 0** |
| actuated+shield | 44.3 ± 1.7 | 97.4 ± 3.9 | 184.8 ± 19.4 | 161.9 ± 2.4 | 37.9 ± 1.8 | 2928 ± 54 | **0 ± 0** |
| max_pressure+shield | 45.5 ± 1.3 | 103.2 ± 2.4 | 216.1 ± 25.2 | 164.0 ± 2.0 | 38.9 ± 1.4 | 2926 ± 51 | **0 ± 0** |
| ippo_coop+shield | 42.1 ± 1.1 | 100.1 ± 2.1 | 217.2 ± 14.2 | 159.1 ± 2.0 | 36.0 ± 1.4 | 2932 ± 53 | **0 ± 0** |
| shield_trained+shield | 48.6 ± 1.6 | 119.2 ± 2.5 | 261.9 ± 24.0 | 164.6 ± 2.3 | 41.5 ± 1.8 | 2924 ± 52 | **0 ± 0** |
| timing_lag+timing | 57.8 ± 1.1 | 116.2 ± 1.6 | 219.1 ± 13.1 | 178.5 ± 1.6 | 49.4 ± 1.3 | 2911 ± 51 | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 56.5 ± 1.7 | 127.5 ± 4.8 | **249.1 ± 33.3** | 180.0 ± 2.0 | 91.8 ± 3.3 | 5617 ± 75 | **0 ± 0** |
| max_pressure | 50.6 ± 1.2 | 123.7 ± 4.5 | 486.7 ± 89.1 | 177.4 ± 1.7 | 82.3 ± 2.6 | 5618 ± 72 | 5 ± 3 |
| ippo_coop | **43.2 ± 1.3** | **107.8 ± 3.6** | 512.9 ± 59.2 | **165.9 ± 2.0** | **70.3 ± 2.6** | **5627 ± 76** | 10 ± 5 |
| actuated+shield | 80.2 ± 3.8 | 170.7 ± 11.0 | 350.6 ± 41.0 | 206.9 ± 4.6 | 130.4 ± 6.6 | 5583 ± 69 | **0 ± 0** |
| max_pressure+shield | 74.6 ± 3.4 | 155.6 ± 8.9 | 318.4 ± 26.5 | 203.2 ± 4.6 | 121.2 ± 5.9 | 5589 ± 74 | **0 ± 0** |
| ippo_coop+shield | 66.9 ± 2.1 | 143.9 ± 5.8 | 305.3 ± 22.2 | 193.6 ± 2.9 | 108.7 ± 4.1 | 5601 ± 75 | **0 ± 0** |
| shield_trained+shield | 65.9 ± 2.6 | 144.0 ± 5.1 | 303.7 ± 32.4 | 191.8 ± 3.4 | 107.2 ± 4.7 | 5600 ± 75 | **0 ± 0** |
| timing_lag+timing | 75.8 ± 2.2 | 147.0 ± 6.8 | 438.5 ± 73.3 | 205.6 ± 3.2 | 123.3 ± 3.9 | 5576 ± 79 | 3 ± 2 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated | 86.7 ± 3.7 | **193.9 ± 12.8** | **426.3 ± 108.6** | 217.3 ± 4.7 | 170.3 ± 8.1 | 6802 ± 71 | **0 ± 0** |
| max_pressure | 95.9 ± 9.5 | 240.7 ± 41.4 | 808.1 ± 191.4 | 252.9 ± 11.1 | 188.1 ± 17.7 | 6648 ± 119 | 21 ± 6 |
| ippo_coop | **73.4 ± 9.0** | 210.7 ± 40.5 | 881.4 ± 183.2 | **212.3 ± 13.4** | **144.2 ± 18.0** | **6815 ± 73** | 37 ± 7 |
| actuated+shield | 177.5 ± 25.8 | 501.2 ± 102.9 | 1242.1 ± 305.5 | 323.5 ± 28.4 | 342.9 ± 51.1 | 6209 ± 148 | 14 ± 14 |
| max_pressure+shield | 145.3 ± 14.3 | 368.1 ± 65.2 | 876.3 ± 314.0 | 296.3 ± 16.0 | 280.9 ± 27.8 | 6309 ± 137 | 6 ± 8 |
| ippo_coop+shield | 133.0 ± 13.1 | 329.0 ± 48.6 | 734.9 ± 194.8 | 283.6 ± 15.1 | 261.0 ± 25.9 | 6499 ± 134 | 2 ± 7 |
| shield_trained+shield | 140.3 ± 18.6 | 384.3 ± 128.3 | 879.8 ± 222.5 | 291.4 ± 20.2 | 274.5 ± 36.8 | 6435 ± 190 | 7 ± 19 |
| timing_lag+timing | 126.3 ± 11.6 | 305.8 ± 51.4 | 927.1 ± 212.7 | 276.3 ± 14.2 | 248.0 ± 22.8 | 6619 ± 140 | 32 ± 7 |


## Paired comparison (same seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +2.7 [+2.1, +3.2] | +5.6 [+3.8, +7.5] | avg_wait: worse, p95_wait: worse |
| ippo_coop | +1.5 [+0.9, +2.0] | +8.2 [+6.7, +9.8] | avg_wait: worse, p95_wait: worse |
| actuated+shield | +16.7 [+15.8, +17.5] | +31.4 [+29.1, +33.8] | avg_wait: worse, p95_wait: worse |
| max_pressure+shield | +17.8 [+17.0, +18.7] | +37.2 [+35.2, +39.2] | avg_wait: worse, p95_wait: worse |
| ippo_coop+shield | +14.5 [+13.8, +15.1] | +34.1 [+32.5, +35.7] | avg_wait: worse, p95_wait: worse |
| shield_trained+shield | +20.9 [+19.8, +22.1] | +53.3 [+51.4, +55.1] | avg_wait: worse, p95_wait: worse |
| timing_lag+timing | +30.2 [+29.5, +30.8] | +50.2 [+48.6, +51.7] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| actuated | +5.8 [+5.0, +6.7] | +3.8 [+0.4, +7.2] | avg_wait: worse, p95_wait: worse |
| ippo_coop | -7.4 [-7.9, -7.0] | -15.9 [-18.5, -13.2] | avg_wait: better, p95_wait: better |
| actuated+shield | +29.5 [+27.3, +31.8] | +47.0 [+40.3, +53.7] | avg_wait: worse, p95_wait: worse |
| max_pressure+shield | +23.9 [+21.9, +25.9] | +31.9 [+26.5, +37.3] | avg_wait: worse, p95_wait: worse |
| ippo_coop+shield | +16.2 [+14.8, +17.6] | +20.2 [+15.1, +25.3] | avg_wait: worse, p95_wait: worse |
| shield_trained+shield | +15.3 [+13.8, +16.8] | +20.3 [+17.1, +23.6] | avg_wait: worse, p95_wait: worse |
| timing_lag+timing | +25.2 [+23.7, +26.7] | +23.3 [+18.5, +28.1] | avg_wait: worse, p95_wait: worse |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +9.2 [+3.2, +15.2] | +46.8 [+20.6, +73.0] | avg_wait: worse, p95_wait: worse |
| ippo_coop | -13.3 [-19.3, -7.3] | +16.8 [-13.3, +46.8] | avg_wait: better, p95_wait: tie |
| actuated+shield | +90.8 [+72.8, +108.7] | +307.3 [+235.3, +379.2] | avg_wait: worse, p95_wait: worse |
| max_pressure+shield | +58.6 [+50.0, +67.2] | +174.2 [+130.3, +218.0] | avg_wait: worse, p95_wait: worse |
| ippo_coop+shield | +46.3 [+37.5, +55.2] | +135.0 [+100.3, +169.8] | avg_wait: worse, p95_wait: worse |
| shield_trained+shield | +53.6 [+40.8, +66.4] | +190.4 [+98.1, +282.7] | avg_wait: worse, p95_wait: worse |
| timing_lag+timing | +39.6 [+32.3, +46.9] | +111.9 [+76.5, +147.2] | avg_wait: worse, p95_wait: worse |


## Safety

**off_peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated | 27.7 | 3811 | 1978 | 0 | 0.00 | 0.0 | 0.0 | 30.6 | 0 |
| max_pressure | 30.3 | 3723 | 2187 | 15 | 0.00 | 0.0 | 0.6 | 29.2 | 0 |
| ippo_coop | 29.1 | 3789 | 1836 | 20 | 0.00 | 0.0 | 0.8 | 24.3 | 0 |
| actuated+shield | 44.3 | 0 | 0 | 0 | 0.00 | 0.0 | 1.4 | 7.0 | 1324 |
| max_pressure+shield | 45.5 | 0 | 0 | 2 | 0.00 | 0.0 | 2.3 | 6.7 | 1593 |
| ippo_coop+shield | 42.1 | 0 | 0 | 1 | 0.00 | 0.0 | 2.0 | 5.4 | 0 |
| shield_trained+shield | 48.6 | 0 | 0 | 2 | 0.00 | 0.0 | 4.8 | 3.7 | 0 |
| timing_lag+timing | 57.8 | 0 | 0 | 7 | 0.00 | 0.0 | 4.2 | 7.2 | 0 |

**peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated | 56.5 | 3072 | 682 | 7 | 0.00 | 0.0 | 6.5 | 57.6 | 0 |
| max_pressure | 50.6 | 4196 | 3024 | 137 | 0.00 | 4.6 | 5.4 | 42.6 | 0 |
| ippo_coop | 43.2 | 3976 | 2372 | 152 | 0.00 | 9.7 | 3.9 | 35.9 | 0 |
| actuated+shield | 80.2 | 0 | 0 | 2 | 0.02 | 0.0 | 19.8 | 14.0 | 568 |
| max_pressure+shield | 74.6 | 0 | 0 | 5 | 0.00 | 0.0 | 14.4 | 14.7 | 2021 |
| ippo_coop+shield | 66.9 | 0 | 0 | 8 | 0.00 | 0.0 | 10.3 | 11.9 | 0 |
| shield_trained+shield | 65.9 | 0 | 0 | 8 | 0.00 | 0.0 | 10.2 | 10.9 | 0 |
| timing_lag+timing | 75.8 | 0 | 0 | 87 | 0.00 | 3.0 | 12.3 | 14.5 | 0 |

**rush** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated | 86.7 | 2629 | 420 | 63 | 0.10 | 0.0 | 25.6 | 88.2 | 0 |
| max_pressure | 95.9 | 4140 | 2885 | 209 | 0.14 | 20.8 | 29.7 | 79.9 | 0 |
| ippo_coop | 73.4 | 3907 | 2284 | 234 | 0.05 | 37.1 | 15.2 | 62.9 | 0 |
| actuated+shield | 177.5 | 0 | 0 | 60 | 1.66 | 14.3 | 53.3 | 64.6 | 989 |
| max_pressure+shield | 145.3 | 0 | 0 | 30 | 0.65 | 6.0 | 47.4 | 52.4 | 2109 |
| ippo_coop+shield | 133.0 | 0 | 0 | 30 | 0.47 | 2.2 | 45.2 | 38.1 | 0 |
| shield_trained+shield | 140.3 | 0 | 0 | 38 | 0.70 | 6.9 | 45.3 | 48.9 | 0 |
| timing_lag+timing | 126.3 | 0 | 0 | 217 | 0.26 | 31.5 | 42.4 | 39.0 | 0 |

## Shield + Lagrangian (separate run, same seeds)

**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated+shield | **44.4 ± 1.7** | **97.2 ± 3.9** | **184.1 ± 19.9** | **162.0 ± 2.4** | **37.9 ± 1.8** | 2927 ± 54 | **0 ± 0** |
| shield_lag+shield | 46.1 ± 1.2 | 107.3 ± 2.5 | 218.2 ± 21.4 | 163.5 ± 1.8 | 39.4 ± 1.2 | **2928 ± 51** | **0 ± 0** |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated+shield | 80.2 ± 3.8 | 170.7 ± 11.0 | 350.6 ± 41.0 | 206.9 ± 4.6 | 130.4 ± 6.6 | 5583 ± 69 | **0 ± 0** |
| shield_lag+shield | **65.2 ± 2.2** | **138.3 ± 6.4** | **292.1 ± 35.5** | **191.8 ± 3.0** | **106.1 ± 3.9** | **5600 ± 73** | **0 ± 0** |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| actuated+shield | 178.6 ± 28.3 | 513.5 ± 141.9 | 1238.3 ± 306.1 | 324.7 ± 30.0 | 344.8 ± 54.5 | 6184 ± 218 | 13 ± 15 |
| shield_lag+shield | **140.7 ± 10.6** | **363.8 ± 48.7** | **868.0 ± 206.9** | **293.1 ± 12.4** | **274.1 ± 19.9** | **6425 ± 112** | **4 ± 6** |


## Paired comparison (same seeds)



## Safety

**off_peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated+shield | 44.4 | 0 | 0 | 0 | 0.00 | 0.0 | 1.4 | 6.9 | 1322 |
| shield_lag+shield | 46.1 | 0 | 0 | 0 | 0.00 | 0.0 | 2.9 | 4.2 | 0 |

**peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated+shield | 80.2 | 0 | 0 | 2 | 0.02 | 0.0 | 19.8 | 14.0 | 568 |
| shield_lag+shield | 65.2 | 0 | 0 | 7 | 0.00 | 0.0 | 9.0 | 10.9 | 0 |

**rush** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| actuated+shield | 178.6 | 0 | 0 | 62 | 1.72 | 13.4 | 53.4 | 72.2 | 1005 |
| shield_lag+shield | 140.7 | 0 | 0 | 34 | 0.62 | 3.8 | 45.9 | 42.6 | 0 |

## Rule-by-rule cost (IPPO + co-op, peak, one rule enabled at a time)

Columns: controller | avg wait | no all-red | ped cut short | max-red >90 s | spilled links | teleports | waits >120 s % | ambulance wait | overrides

### all_red
| ippo_coop+shield | 64.4 | 0 | 2216 | 202 | 0.00 | 20.2 | 9.6 | 54.9 | 0 |
### ped
| ippo_coop+shield | 44.7 | 3285 | 0 | 166 | 0.00 | 9.7 | 4.6 | 37.9 | 0 |
### max_red
| ippo_coop+shield | 45.3 | 3990 | 2337 | 0 | 0.00 | 0.0 | 2.8 | 40.9 | 0 |
### spillback
| ippo_coop+shield | 43.2 | 3976 | 2372 | 152 | 0.00 | 9.7 | 3.9 | 35.9 | 0 |
### preempt
| ippo_coop+shield | 43.4 | 3977 | 2367 | 150 | 0.00 | 9.6 | 3.8 | 0.4 | 0 |
