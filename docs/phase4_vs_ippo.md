# Phase 4: every variant vs IPPO (4x4 grid, same 10 seeds)

**off_peak** - reference `ippo`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| mappo | +1.3 [+0.8, +1.7] | +7.3 [+4.2, +10.4] | +0.0 [+0.0, +0.0] | avg_wait: worse, p95_wait: worse, teleports: tie |
| mappo_coop | -2.0 [-2.4, -1.5] | -10.0 [-11.9, -8.0] | +0.0 [+0.0, +0.0] | avg_wait: better, p95_wait: better, teleports: tie |
| ippo_coop | -3.4 [-4.0, -2.8] | -13.7 [-15.8, -11.5] | +0.0 [+0.0, +0.0] | avg_wait: better, p95_wait: better, teleports: tie |

**peak** - reference `ippo`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| mappo | -0.9 [-1.4, -0.4] | -11.4 [-13.5, -9.3] | -4.5 [-8.4, -0.6] | avg_wait: better, p95_wait: better, teleports: better |
| mappo_coop | -0.6 [-1.4, +0.1] | -13.7 [-16.7, -10.8] | -6.3 [-9.6, -3.0] | avg_wait: tie, p95_wait: better, teleports: better |
| ippo_coop | -1.6 [-2.1, -1.1] | -7.2 [-9.2, -5.2] | -0.8 [-4.5, +2.9] | avg_wait: better, p95_wait: better, teleports: tie |

**rush** - reference `ippo`; negative = better than reference

| Controller | Δ avg_wait (s) [95% CI] | Δ p95_wait (s) [95% CI] | Δ teleports [95% CI] | Verdict |
|---|---|---|---|---|
| mappo | -2.7 [-12.0, +6.6] | -30.2 [-75.8, +15.3] | -12.6 [-17.1, -8.1] | avg_wait: tie, p95_wait: tie, teleports: better |
| mappo_coop | +4.1 [-6.8, +14.9] | -4.7 [-55.5, +46.1] | -20.7 [-26.4, -15.0] | avg_wait: tie, p95_wait: tie, teleports: better |
| ippo_coop | -5.2 [-12.4, +2.1] | -24.4 [-55.0, +6.2] | -9.6 [-18.5, -0.7] | avg_wait: tie, p95_wait: tie, teleports: better |
