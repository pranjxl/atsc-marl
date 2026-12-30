# Phase 4: every controller vs the best baseline (4x4 grid, same 10 seeds)

**off_peak** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +1.8 [+1.3, +2.2] | +4.2 [+2.3, +6.0] | avg_wait: worse, p95_wait: worse |
| ippo | +4.5 [+3.9, +5.1] | +21.2 [+18.9, +23.5] | avg_wait: worse, p95_wait: worse |
| mappo | +5.8 [+5.0, +6.6] | +28.5 [+24.7, +32.3] | avg_wait: worse, p95_wait: worse |
| mappo_coop | +2.5 [+1.8, +3.3] | +11.3 [+9.0, +13.5] | avg_wait: worse, p95_wait: worse |
| ippo_coop | +1.1 [+0.5, +1.7] | +7.5 [+5.7, +9.4] | avg_wait: worse, p95_wait: worse |

**peak** - reference: best baseline `max_pressure`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| actuated | +5.5 [+4.7, +6.4] | +1.7 [-1.9, +5.2] | avg_wait: worse, p95_wait: tie |
| ippo | -6.3 [-7.2, -5.4] | -10.2 [-12.9, -7.5] | avg_wait: better, p95_wait: better |
| mappo | -7.3 [-8.1, -6.4] | -21.6 [-25.1, -18.1] | avg_wait: better, p95_wait: better |
| mappo_coop | -7.0 [-7.9, -6.0] | -23.9 [-27.8, -20.1] | avg_wait: better, p95_wait: better |
| ippo_coop | -7.9 [-8.9, -7.0] | -17.4 [-21.0, -13.9] | avg_wait: better, p95_wait: better |

**rush** - reference: best baseline `actuated`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Verdict |
|---|---|---|---|
| max_pressure | +3.8 [+0.2, +7.3] | +27.9 [+10.7, +45.1] | avg_wait: worse, p95_wait: worse |
| ippo | -9.6 [-14.9, -4.2] | +30.6 [+7.9, +53.3] | avg_wait: better, p95_wait: worse |
| mappo | -12.2 [-20.9, -3.6] | +0.4 [-39.8, +40.5] | avg_wait: better, p95_wait: tie |
| mappo_coop | -5.5 [-15.6, +4.6] | +25.9 [-19.4, +71.3] | avg_wait: tie, p95_wait: tie |
| ippo_coop | -14.7 [-21.1, -8.4] | +6.2 [-17.1, +29.5] | avg_wait: better, p95_wait: tie |
