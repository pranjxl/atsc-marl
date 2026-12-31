**off_peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native+shield | 13.4 ± 4.8 | 70.4 ± 31.2 | 235.4 ± 183.9 | 314.6 ± 4.5 | 3.3 ± 0.6 | 1076 ± 3 | 2 ± 3 |
| actuated+shield | 6.2 ± 0.5 | 29.5 ± 1.5 | 431.0 ± 10.8 | 307.3 ± 0.9 | 1.4 ± 0.2 | 1079 ± 2 | 2 ± 1 |
| max_pressure+shield | **5.9 ± 1.5** | **26.5 ± 2.8** | **174.4 ± 122.1** | **307.3 ± 1.9** | **1.2 ± 0.3** | 1080 ± 3 | **1 ± 1** |
| transfer_best+shield | 7.7 ± 0.9 | 30.4 ± 2.3 | 450.2 ± 13.0 | 308.9 ± 1.2 | 1.9 ± 0.2 | 1080 ± 3 | 2 ± 0 |
| transfer_last+shield | 8.7 ± 1.6 | 39.0 ± 8.7 | 431.1 ± 14.3 | 310.0 ± 1.8 | 2.3 ± 0.4 | **1080 ± 2** | 2 ± 1 |

**peak** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native+shield | 165.1 ± 18.5 | 997.4 ± 91.3 | 1418.1 ± 179.4 | 479.8 ± 15.2 | 7.2 ± 1.4 | 1992 ± 36 | 24 ± 10 |
| actuated+shield | **147.6 ± 17.0** | **944.3 ± 47.4** | **1301.4 ± 97.8** | **463.1 ± 16.2** | **4.1 ± 1.8** | **2024 ± 23** | **19 ± 12** |
| max_pressure+shield | 167.7 ± 19.1 | 954.3 ± 83.3 | 1410.4 ± 139.6 | 483.4 ± 15.7 | 5.0 ± 0.8 | 2004 ± 37 | 24 ± 10 |
| transfer_best+shield | 155.4 ± 19.4 | 975.9 ± 70.9 | 1311.9 ± 122.3 | 471.3 ± 17.9 | 6.9 ± 2.0 | 2023 ± 20 | 19 ± 6 |
| transfer_last+shield | 170.7 ± 24.9 | 1022.9 ± 71.4 | 1418.6 ± 138.7 | 485.9 ± 25.1 | 8.6 ± 2.1 | 1996 ± 29 | 20 ± 10 |

**rush** (10 seeds, mean ± std)

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue (veh) | Throughput | Teleports |
|---|---|---|---|---|---|---|---|
| native+shield | 351.9 ± 26.7 | 1643.1 ± 89.6 | 2071.7 ± 84.9 | 643.4 ± 25.9 | 11.0 ± 1.6 | 2238 ± 60 | 110 ± 27 |
| actuated+shield | 347.4 ± 12.7 | 1680.2 ± 61.1 | 2106.6 ± 65.1 | **637.0 ± 12.9** | **7.4 ± 1.7** | 2240 ± 34 | 112 ± 22 |
| max_pressure+shield | 352.0 ± 23.2 | 1632.8 ± 84.9 | 2064.1 ± 90.3 | 645.2 ± 21.8 | 7.9 ± 1.1 | 2232 ± 70 | 114 ± 21 |
| transfer_best+shield | 356.6 ± 23.2 | 1648.6 ± 127.5 | **2058.6 ± 104.0** | 649.5 ± 21.0 | 14.1 ± 2.4 | 2240 ± 57 | 124 ± 17 |
| transfer_last+shield | **346.6 ± 16.1** | **1622.9 ± 67.4** | 2080.1 ± 43.5 | 641.0 ± 14.7 | 14.7 ± 1.7 | **2263 ± 34** | **106 ± 10** |


## Paired comparison (same seeds)



## Safety

**off_peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native+shield | 13.4 | 0 | 0 | 1 | 0.06 | 1.7 | 1.0 | 0.0 | 41 |
| actuated+shield | 6.2 | 0 | 0 | 0 | 0.01 | 2.2 | 0.6 | 0.0 | 87 |
| max_pressure+shield | 5.9 | 0 | 0 | 1 | 0.03 | 0.8 | 0.4 | 0.0 | 99 |
| transfer_best+shield | 7.7 | 0 | 0 | 0 | 0.01 | 2.2 | 0.9 | 0.0 | 0 |
| transfer_last+shield | 8.7 | 0 | 0 | 0 | 0.02 | 2.4 | 1.2 | 0.0 | 0 |

**peak** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native+shield | 165.1 | 0 | 0 | 6 | 0.29 | 23.6 | 25.4 | 0.0 | 186 |
| actuated+shield | 147.6 | 0 | 0 | 4 | 0.19 | 18.6 | 23.4 | 0.0 | 192 |
| max_pressure+shield | 167.7 | 0 | 0 | 8 | 0.36 | 24.3 | 27.2 | 0.0 | 337 |
| transfer_best+shield | 155.4 | 0 | 0 | 5 | 0.26 | 19.4 | 25.0 | 0.0 | 0 |
| transfer_last+shield | 170.7 | 0 | 0 | 5 | 0.28 | 20.0 | 26.7 | 0.0 | 0 |

**rush** - violations per 1 h episode, mean of 10 seeds

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red >90 s | Spilled links (avg) | Teleports | Waits >120 s (%) | Ambulance wait (s) | Shield overrides |
|---|---|---|---|---|---|---|---|---|---|
| native+shield | 351.9 | 0 | 0 | 8 | 0.33 | 110.4 | 40.4 | 0.0 | 212 |
| actuated+shield | 347.4 | 0 | 0 | 7 | 0.22 | 112.3 | 39.4 | 0.0 | 204 |
| max_pressure+shield | 352.0 | 0 | 0 | 12 | 0.39 | 113.6 | 41.3 | 0.0 | 367 |
| transfer_best+shield | 356.6 | 0 | 0 | 9 | 0.43 | 123.8 | 43.0 | 0.0 | 0 |
| transfer_last+shield | 346.6 | 0 | 0 | 9 | 0.33 | 106.0 | 41.0 | 0.0 | 0 |
