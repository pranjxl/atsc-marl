# Phase 6: robustness on the 4x4 grid (shield on for everyone, 10 seeds)

Controller's detectors only are perturbed; the shield and the metrics read ground truth.

| Controller | Clean (peak) | Noise 20% | 20% detectors dead | 2x surge |
|---|---|---|---|---|
| actuated+shield | 80.2 ± 3.8 | 80.5 ± 4.0 | 103.0 ± 12.7 | 151.8 ± 33.2 |
| max_pressure+shield | 74.6 ± 3.4 | 76.4 ± 3.1 | 115.0 ± 10.1 | 118.7 ± 10.1 |
| shield_lag+shield | 65.2 ± 2.2 | 66.3 ± 2.6 | 103.0 ± 8.8 | 105.9 ± 10.4 |
| robust+shield | 72.4 ± 1.9 | 72.2 ± 2.4 | 90.2 ± 9.8 | 108.3 ± 11.8 |

## Paired: every controller vs the standard RL agent (shield_lag) under each condition

### clean

**peak** - reference `shield_lag+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ v_max_red [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | +14.9 [+13.4, +16.5] | +32.4 [+28.3, +36.5] | -4.8 [-7.1, -2.5] | avg_wait: worse, p95_wait: worse, v_max_red: better |
| max_pressure+shield | +9.3 [+8.2, +10.4] | +17.3 [+14.7, +20.0] | -1.4 [-4.4, +1.6] | avg_wait: worse, p95_wait: worse, v_max_red: tie |
| robust+shield | +7.1 [+5.8, +8.5] | +17.8 [+12.8, +22.8] | +2.2 [-1.1, +5.5] | avg_wait: worse, p95_wait: worse, v_max_red: tie |

### noise

**peak** - reference `shield_lag+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ v_max_red [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | +14.1 [+12.1, +16.2] | +31.3 [+25.1, +37.4] | -3.8 [-5.9, -1.7] | avg_wait: worse, p95_wait: worse, v_max_red: better |
| max_pressure+shield | +10.0 [+8.8, +11.3] | +18.7 [+13.6, +23.8] | -1.8 [-3.7, +0.1] | avg_wait: worse, p95_wait: worse, v_max_red: tie |
| robust+shield | +5.8 [+4.3, +7.3] | +15.5 [+11.3, +19.7] | +1.6 [-0.7, +3.9] | avg_wait: worse, p95_wait: worse, v_max_red: tie |

### fail

**peak** - reference `shield_lag+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ v_max_red [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | -0.0 [-5.3, +5.3] | -7.2 [-26.5, +12.2] | -3.0 [-5.6, -0.4] | avg_wait: tie, p95_wait: tie, v_max_red: better |
| max_pressure+shield | +12.0 [+7.2, +16.8] | +27.8 [+6.7, +49.0] | -0.2 [-4.2, +3.8] | avg_wait: worse, p95_wait: worse, v_max_red: tie |
| robust+shield | -12.8 [-17.4, -8.2] | -40.3 [-56.2, -24.5] | +0.6 [-2.0, +3.2] | avg_wait: better, p95_wait: better, v_max_red: tie |

### surge

**surge** - reference `shield_lag+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ v_max_red [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | +45.9 [+24.4, +67.3] | +191.0 [+39.5, +342.5] | +19.3 [-5.0, +43.6] | avg_wait: worse, p95_wait: worse, v_max_red: tie |
| max_pressure+shield | +12.8 [+3.5, +22.1] | +22.8 [+4.9, +40.8] | +1.3 [-12.7, +15.3] | avg_wait: worse, p95_wait: worse, v_max_red: tie |
| robust+shield | +2.4 [-3.9, +8.7] | +6.7 [-13.8, +27.2] | -2.7 [-12.2, +6.8] | avg_wait: tie, p95_wait: tie, v_max_red: tie |
