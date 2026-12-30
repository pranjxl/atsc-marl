# Phase 5 paired comparisons (4x4 grid, same 10 seeds)

## Shielded controllers vs shielded max-pressure

**off_peak** - reference `max_pressure+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ long_wait_pct (%) [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | -1.2 [-2.4, +0.1] | -1.6 [-2.4, -0.8] | -0.9 [-1.3, -0.6] | avg_wait: tie, v_max_red: better, long_wait_pct: better |
| ippo_coop+shield | -3.4 [-4.1, -2.7] | -0.9 [-2.0, +0.2] | -0.3 [-0.6, +0.0] | avg_wait: better, v_max_red: tie, long_wait_pct: tie |
| shield_trained+shield | +3.1 [+1.7, +4.4] | +0.8 [-0.6, +2.2] | +2.4 [+2.0, +2.9] | avg_wait: worse, v_max_red: tie, long_wait_pct: worse |
| timing_lag+timing | +12.3 [+11.8, +12.8] | +5.2 [+3.6, +6.8] | +1.8 [+1.7, +2.0] | avg_wait: worse, v_max_red: worse, long_wait_pct: worse |
| shield_lag+shield | +0.6 [-0.2, +1.4] | -1.1 [-1.8, -0.4] | +0.5 [+0.2, +0.8] | avg_wait: tie, v_max_red: better, long_wait_pct: worse |

**peak** - reference `max_pressure+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ long_wait_pct (%) [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | +5.6 [+3.7, +7.6] | -3.4 [-5.6, -1.2] | +5.4 [+4.3, +6.6] | avg_wait: worse, v_max_red: better, long_wait_pct: worse |
| ippo_coop+shield | -7.7 [-9.8, -5.5] | +2.8 [+1.0, +4.6] | -4.1 [-5.7, -2.5] | avg_wait: better, v_max_red: worse, long_wait_pct: better |
| shield_trained+shield | -8.6 [-10.3, -6.9] | +2.9 [-0.6, +6.4] | -4.1 [-5.6, -2.7] | avg_wait: better, v_max_red: tie, long_wait_pct: better |
| timing_lag+timing | +1.3 [-0.7, +3.2] | +81.8 [+74.1, +89.5] | -2.0 [-3.5, -0.6] | avg_wait: tie, v_max_red: worse, long_wait_pct: better |
| shield_lag+shield | -9.3 [-10.4, -8.2] | +1.4 [-1.6, +4.4] | -5.4 [-6.2, -4.6] | avg_wait: better, v_max_red: tie, long_wait_pct: better |

**rush** - reference `max_pressure+shield`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ long_wait_pct (%) [95% CI] | Verdict |
|---|---|---|---|---|
| actuated+shield | +32.2 [+14.7, +49.7] | +30.1 [+3.8, +56.4] | +6.0 [+3.5, +8.4] | avg_wait: worse, v_max_red: worse, long_wait_pct: worse |
| ippo_coop+shield | -12.3 [-22.1, -2.4] | -0.3 [-14.9, +14.3] | -2.2 [-4.2, -0.1] | avg_wait: better, v_max_red: tie, long_wait_pct: better |
| shield_trained+shield | -5.0 [-20.1, +10.1] | +8.1 [-4.5, +20.7] | -2.0 [-4.6, +0.5] | avg_wait: tie, v_max_red: tie, long_wait_pct: tie |
| timing_lag+timing | -19.0 [-29.3, -8.7] | +186.5 [+167.0, +206.0] | -5.0 [-6.7, -3.2] | avg_wait: better, v_max_red: worse, long_wait_pct: better |
| shield_lag+shield | -4.6 [-17.3, +8.2] | +3.3 [-11.2, +17.8] | -1.5 [-4.0, +1.0] | avg_wait: tie, v_max_red: tie, long_wait_pct: tie |


## Cost of the shield for each controller

### actuated: shield on vs off

**off_peak** - reference `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| actuated+shield | +16.7 [+15.8, +17.5] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | -23.5 [-27.0, -20.1] | avg_wait: worse, v_max_red: tie, teleports: tie, ev_avg_wait: better |

**peak** - reference `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| actuated+shield | +23.7 [+22.0, +25.4] | -5.3 [-7.0, -3.6] | +0.0 [+0.0, +0.0] | -43.6 [-53.1, -34.2] | avg_wait: worse, v_max_red: better, teleports: tie, ev_avg_wait: better |

**rush** - reference `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| actuated+shield | +90.8 [+72.8, +108.7] | -2.6 [-27.4, +22.2] | +14.3 [+4.0, +24.6] | -23.6 [-59.6, +12.4] | avg_wait: worse, v_max_red: tie, teleports: worse, ev_avg_wait: tie |

### max_pressure: shield on vs off

**off_peak** - reference `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| max_pressure+shield | +15.2 [+14.5, +15.8] | -13.3 [-18.4, -8.2] | +0.0 [+0.0, +0.0] | -22.6 [-26.5, -18.6] | avg_wait: worse, v_max_red: better, teleports: tie, ev_avg_wait: better |

**peak** - reference `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| max_pressure+shield | +23.9 [+21.9, +25.9] | -131.2 [-140.0, -122.4] | -4.6 [-6.6, -2.6] | -27.9 [-31.0, -24.8] | avg_wait: worse, v_max_red: better, teleports: better, ev_avg_wait: better |

**rush** - reference `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| max_pressure+shield | +49.4 [+39.7, +59.0] | -178.8 [-193.4, -164.2] | -14.8 [-21.5, -8.1] | -27.5 [-50.2, -4.8] | avg_wait: worse, v_max_red: better, teleports: better, ev_avg_wait: better |

### ippo_coop: shield on vs off

**off_peak** - reference `ippo_coop`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| ippo_coop+shield | +13.0 [+12.4, +13.6] | -19.4 [-22.2, -16.6] | +0.0 [+0.0, +0.0] | -18.9 [-22.5, -15.2] | avg_wait: worse, v_max_red: better, teleports: tie, ev_avg_wait: better |

**peak** - reference `ippo_coop`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| ippo_coop+shield | +23.7 [+22.5, +24.8] | -144.0 [-152.6, -135.4] | -9.7 [-13.0, -6.4] | -24.1 [-28.3, -19.8] | avg_wait: worse, v_max_red: better, teleports: better, ev_avg_wait: better |

**rush** - reference `ippo_coop`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ v_max_red [95% CI] | Δ teleports [95% CI] | Δ ev_avg_wait (s) [95% CI] | Verdict |
|---|---|---|---|---|---|
| ippo_coop+shield | +59.6 [+49.8, +69.5] | -204.2 [-216.9, -191.5] | -34.9 [-41.1, -28.7] | -24.8 [-42.3, -7.3] | avg_wait: worse, v_max_red: better, teleports: better, ev_avg_wait: better |
