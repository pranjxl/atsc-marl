# Phase 6: real networks - paired comparisons (10 seeds; every adaptive controller shielded)

## Cologne (8 signals) vs `native`

**real** - reference `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native+shield | +11.5 [+6.4, +16.7] | -69.0 [-85.5, -52.5] | +0.0 [+0.0, +0.0] | avg_wait: worse, p95_wait: better, teleports: tie |
| actuated+shield | +20.2 [+17.3, +23.1] | -52.9 [-72.4, -33.4] | +10.0 [+9.4, +10.6] | avg_wait: worse, p95_wait: better, teleports: worse |
| max_pressure+shield | +56.6 [+51.0, +62.2] | +24.3 [-1.9, +50.5] | +5.0 [+3.7, +6.3] | avg_wait: worse, p95_wait: tie, teleports: worse |
| in_domain+shield | -35.4 [-38.7, -32.1] | -192.0 [-206.7, -177.2] | +1.8 [+1.3, +2.3] | avg_wait: better, p95_wait: better, teleports: worse |
| transfer_best+shield | +11.9 [+7.8, +16.1] | -111.1 [-130.0, -92.1] | +3.4 [+2.8, +4.0] | avg_wait: worse, p95_wait: better, teleports: worse |
| transfer_last+shield | -10.5 [-15.2, -5.8] | -192.9 [-205.5, -180.2] | +2.6 [+2.1, +3.1] | avg_wait: better, p95_wait: better, teleports: worse |

**real_heavy** - reference `native`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native+shield | +12.9 [+8.6, +17.2] | -73.2 [-86.9, -59.6] | +0.0 [+0.0, +0.0] | avg_wait: worse, p95_wait: better, teleports: tie |
| actuated+shield | +56.6 [+45.5, +67.8] | +25.2 [+4.1, +46.2] | +12.8 [+11.3, +14.3] | avg_wait: worse, p95_wait: worse, teleports: worse |
| max_pressure+shield | +91.6 [+80.9, +102.4] | +145.5 [+98.4, +192.5] | +7.6 [+6.0, +9.2] | avg_wait: worse, p95_wait: worse, teleports: worse |
| in_domain+shield | -19.5 [-25.1, -13.9] | -139.1 [-163.5, -114.8] | +2.0 [+0.4, +3.6] | avg_wait: better, p95_wait: better, teleports: worse |
| transfer_best+shield | +11.9 [+7.0, +16.7] | -124.2 [-139.2, -109.2] | +2.8 [+2.2, +3.4] | avg_wait: worse, p95_wait: better, teleports: worse |
| transfer_last+shield | +5.5 [-4.1, +15.0] | -124.3 [-148.0, -100.7] | +2.6 [+2.0, +3.2] | avg_wait: tie, p95_wait: better, teleports: worse |

## Cologne (8 signals) vs `native+shield`

**real** - reference `native+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | -11.5 [-16.7, -6.4] | +69.0 [+52.5, +85.5] | +0.0 [+0.0, +0.0] | avg_wait: better, p95_wait: worse, teleports: tie |
| actuated+shield | +8.7 [+3.0, +14.3] | +16.1 [-7.9, +40.1] | +10.0 [+9.4, +10.6] | avg_wait: worse, p95_wait: tie, teleports: worse |
| max_pressure+shield | +45.1 [+37.2, +53.0] | +93.3 [+67.2, +119.4] | +5.0 [+3.7, +6.3] | avg_wait: worse, p95_wait: worse, teleports: worse |
| in_domain+shield | -47.0 [-51.5, -42.4] | -123.0 [-140.2, -105.8] | +1.8 [+1.3, +2.3] | avg_wait: better, p95_wait: better, teleports: worse |
| transfer_best+shield | +0.4 [-3.5, +4.3] | -42.1 [-56.0, -28.2] | +3.4 [+2.8, +4.0] | avg_wait: tie, p95_wait: better, teleports: worse |
| transfer_last+shield | -22.0 [-27.1, -17.0] | -123.9 [-138.1, -109.7] | +2.6 [+2.1, +3.1] | avg_wait: better, p95_wait: better, teleports: worse |

**real_heavy** - reference `native+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | -12.9 [-17.2, -8.6] | +73.2 [+59.6, +86.9] | +0.0 [+0.0, +0.0] | avg_wait: better, p95_wait: worse, teleports: tie |
| actuated+shield | +43.7 [+29.8, +57.6] | +98.4 [+74.5, +122.3] | +12.8 [+11.3, +14.3] | avg_wait: worse, p95_wait: worse, teleports: worse |
| max_pressure+shield | +78.7 [+69.4, +88.1] | +218.7 [+171.4, +265.9] | +7.6 [+6.0, +9.2] | avg_wait: worse, p95_wait: worse, teleports: worse |
| in_domain+shield | -32.4 [-40.7, -24.0] | -65.9 [-89.7, -42.1] | +2.0 [+0.4, +3.6] | avg_wait: better, p95_wait: better, teleports: worse |
| transfer_best+shield | -1.0 [-7.4, +5.4] | -50.9 [-67.7, -34.2] | +2.8 [+2.2, +3.4] | avg_wait: tie, p95_wait: better, teleports: worse |
| transfer_last+shield | -7.4 [-18.3, +3.5] | -51.1 [-81.8, -20.4] | +2.6 [+2.0, +3.2] | avg_wait: tie, p95_wait: better, teleports: worse |

## Ingolstadt (7 signals) vs `native+shield`

**real** - reference `native+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | +39.6 [+27.6, +51.6] | +293.4 [+187.0, +399.9] | +14.0 [+4.4, +23.6] | avg_wait: worse, p95_wait: worse, teleports: worse |
| actuated+shield | -98.3 [-106.8, -89.7] | -356.5 [-403.0, -309.9] | +9.6 [+1.9, +17.3] | avg_wait: better, p95_wait: better, teleports: worse |
| max_pressure+shield | -107.4 [-113.9, -101.0] | -439.8 [-497.6, -381.9] | +3.7 [-3.9, +11.3] | avg_wait: better, p95_wait: better, teleports: tie |
| in_domain+shield | -107.3 [-113.8, -100.9] | -451.7 [-501.3, -402.0] | -2.2 [-10.1, +5.7] | avg_wait: better, p95_wait: better, teleports: tie |
| transfer_best+shield | -68.5 [-75.8, -61.2] | -289.1 [-338.7, -239.6] | -6.6 [-14.1, +0.9] | avg_wait: better, p95_wait: better, teleports: tie |
| transfer_last+shield | -62.8 [-69.7, -55.9] | -283.9 [-333.1, -234.7] | -8.0 [-15.4, -0.6] | avg_wait: better, p95_wait: better, teleports: better |

**real_heavy** - reference `native+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | +58.0 [+24.3, +91.7] | +211.3 [+42.3, +380.2] | +16.8 [-9.5, +43.1] | avg_wait: worse, p95_wait: worse, teleports: tie |
| actuated+shield | -198.3 [-224.9, -171.7] | -918.3 [-1055.3, -781.3] | -49.1 [-70.4, -27.8] | avg_wait: better, p95_wait: better, teleports: better |
| max_pressure+shield | -205.8 [-232.6, -178.9] | -1000.3 [-1148.3, -852.2] | -55.0 [-75.1, -34.9] | avg_wait: better, p95_wait: better, teleports: better |
| in_domain+shield | -206.4 [-233.4, -179.3] | -1007.4 [-1151.7, -863.1] | -60.5 [-80.5, -40.5] | avg_wait: better, p95_wait: better, teleports: better |
| transfer_best+shield | -153.1 [-177.8, -128.3] | -815.2 [-961.8, -668.6] | -65.2 [-86.9, -43.5] | avg_wait: better, p95_wait: better, teleports: better |
| transfer_last+shield | -142.7 [-172.3, -113.1] | -778.5 [-932.0, -625.0] | -66.8 [-86.0, -47.6] | avg_wait: better, p95_wait: better, teleports: better |

## Ingolstadt (7 signals) vs `max_pressure+shield`

**real** - reference `max_pressure+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | +147.0 [+140.0, +154.0] | +733.2 [+672.5, +794.0] | +10.3 [+5.0, +15.6] | avg_wait: worse, p95_wait: worse, teleports: worse |
| native+shield | +107.4 [+101.0, +113.9] | +439.8 [+381.9, +497.6] | -3.7 [-11.3, +3.9] | avg_wait: worse, p95_wait: worse, teleports: tie |
| actuated+shield | +9.2 [+2.2, +16.2] | +83.3 [+45.2, +121.4] | +5.9 [-1.4, +13.2] | avg_wait: worse, p95_wait: worse, teleports: tie |
| in_domain+shield | +0.1 [-0.4, +0.7] | -11.9 [-33.0, +9.1] | -5.9 [-7.9, -3.9] | avg_wait: tie, p95_wait: tie, teleports: better |
| transfer_best+shield | +39.0 [+36.3, +41.6] | +150.6 [+132.9, +168.4] | -10.3 [-11.9, -8.7] | avg_wait: worse, p95_wait: worse, teleports: better |
| transfer_last+shield | +44.7 [+43.0, +46.3] | +155.9 [+136.5, +175.2] | -11.7 [-13.2, -10.2] | avg_wait: worse, p95_wait: worse, teleports: better |

**real_heavy** - reference `max_pressure+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| native | +263.8 [+246.3, +281.2] | +1211.5 [+1142.0, +1281.0] | +71.8 [+54.5, +89.1] | avg_wait: worse, p95_wait: worse, teleports: worse |
| native+shield | +205.8 [+178.9, +232.6] | +1000.3 [+852.2, +1148.3] | +55.0 [+34.9, +75.1] | avg_wait: worse, p95_wait: worse, teleports: worse |
| actuated+shield | +7.5 [+1.6, +13.4] | +82.0 [+42.0, +122.0] | +5.9 [+2.3, +9.5] | avg_wait: worse, p95_wait: worse, teleports: worse |
| in_domain+shield | -0.6 [-2.3, +1.1] | -7.1 [-25.9, +11.7] | -5.5 [-6.7, -4.3] | avg_wait: tie, p95_wait: tie, teleports: better |
| transfer_best+shield | +52.7 [+47.4, +58.1] | +185.0 [+164.2, +205.9] | -10.2 [-13.2, -7.2] | avg_wait: worse, p95_wait: worse, teleports: better |
| transfer_last+shield | +63.1 [+55.8, +70.4] | +221.8 [+185.6, +257.9] | -11.8 [-16.0, -7.6] | avg_wait: worse, p95_wait: worse, teleports: better |
