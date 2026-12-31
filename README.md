# Adaptive Traffic Signal Control with Multi-Agent RL and Safety Constraints

A learned, safety-shielded signal controller that cuts average waiting time by **30%** against the plan deployed on
a real Cologne corridor (117.3 s → 81.9 s, 95% CI −38.7 to −32.1 s, 10 held-out seeds), while meeting a safety spec
(all-red clearance, pedestrian greens, max-red, spillback, ambulance pre-emption) that the deployed plan doesn't.

Built from scratch: our own SUMO/TraCI environment (no sumo-rl) and our own PyTorch implementations of DQN, PPO,
MAPPO and Lagrangian PPO (no Stable-Baselines3).

![Actuated vs RL on the 4x4 grid, same traffic](docs/replay_grid4x4.gif)

| Result | Number |
|---|---|
| Cologne, recorded demand, vs the deployed plan | **−30%** average wait, P95 554 → 362 s |
| 4×4 grid at peak, vs max-pressure, both under the same safety rules | **−12%** (−9.3 s [−10.4, −8.2]) |
| Safety violations with the shield (all-red, pedestrian green) | **0** for every controller |
| Ambulance wait with pre-emption | 3–4× lower, for 0.2 s of everyone else's wait |
| 20% dead detectors, robust-trained agent vs the standard one | −12.8 s [−17.4, −8.2] |

**See it:** `dashboard/index.html` replays two controllers side by side on the same traffic
(`python scripts/record_trace.py`, then `python -m http.server -d dashboard 8000`).
**Read it:** the technical report covers setup, methods, safety, results and limitations.

| Phase | What | Status |
|---|---|---|
| 0 | Setup, config system, network generator, TraCI env, random agent | ✅ |
| 1 | Baselines (fixed-time, Webster, actuated, max-pressure) + evaluation harness | ✅ |
| 2 | Single-agent DQN + PPO from scratch, reward ablation, paired evaluation | ✅ |
| 3 | 2×2 and 4×4 grids, independent learners sharing one network (IPPO / IDQN) | ✅ |
| 4 | MAPPO (neighbour critic) + cooperative reward, factorial study, green-wave analysis | ✅ |
| 5 | Safety spec, shield (action masking), Lagrangian PPO, ambulance pre-emption | ✅ |
| 6 | Junction-agnostic agent, real networks (Cologne, Ingolstadt, OSM import), stress tests, robust training | ✅ |
| 7 | Replay dashboard, SUMO-GUI GIFs, technical report, resume bullets | ✅ |

## Setup (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

That's it: `eclipse-sumo` ships SUMO itself, including `sumo-gui`. If you already installed SUMO with
the official installer, `SUMO_HOME` is used instead. (Linux/WSL: same commands, `source .venv/bin/activate`.)

## Run

```powershell
python scripts/build_network.py                                   # network + off_peak / peak / rush routes
python scripts/run_controller.py --controller actuated env.gui=true   # watch any controller
python scripts/run_controller.py --controller webster --scenario rush
python scripts/evaluate.py                                        # full baseline table (150 episodes)
python scripts/evaluate.py eval.workers=8                         # use more cores
python -m pytest -q                                               # 50 tests
```

Controllers: `random`, `fixed_time`, `webster`, `actuated`, `max_pressure`, and the ablation variants
`max_pressure_lane` / `max_pressure_movement`. Any config value can be overridden as `key.sub=value`.
`evaluate.py` writes `runs/eval_<time>/` with `episodes.csv`, `summary.csv`, `results.md`,
`queue_timeseries.csv` and the exact config used.

## Train and evaluate RL agents (Phase 2)

```powershell
python scripts/train.py --algo ppo train.episodes=400                 # ~25 min on one core
python scripts/train.py --algo dqn train.episodes=400 agents.dqn.eps_decay_steps=60000
python scripts/train.py --algo ppo signal.reward=queue train.episodes=400
python scripts/reward_ablation.py --algo ppo train.episodes=400       # all 3 rewards in parallel + eval
python scripts/evaluate.py --controllers actuated max_pressure ppo=runs/<run>/best.pt
python scripts/plot_training.py PPO=runs/<run1> DQN=runs/<run2> --out docs/curves.png
```

Each run folder holds `best.pt` (best on the validation seed), `last.pt`, `train_log.csv`, `val_log.csv`
and its config. Seeds never overlap: training 0–399, validation 900, evaluation 1000–1009.
`evaluate.py` now also prints a **paired comparison**: each controller vs. the best baseline on the same
seeds, with a 95% confidence interval, and a verdict of better / worse / tie.

## Grids (Phase 3)

```powershell
python scripts/build_network.py --config configs/grid2x2.yaml
python scripts/build_network.py --config configs/grid4x4.yaml
python scripts/run_controller.py --config configs/grid2x2.yaml --controller actuated env.gui=true
python scripts/train.py --config configs/grid4x4.yaml --algo ppo           # ~30 min on one core
python scripts/evaluate.py --config configs/grid4x4.yaml --controllers actuated max_pressure ippo=checkpoints/phase3/g4_ppo.pt
```

`configs/grid*.yaml` start with `base: single_intersection.yaml` and override only what differs.

## Coordination (Phase 4)

```powershell
python scripts/train.py --config configs/grid4x4.yaml --algo mappo                                   # neighbour critic
python scripts/train.py --config configs/grid4x4.yaml --algo ppo signal.neighbor_reward_weight=0.5   # co-op reward
python scripts/evaluate.py --config configs/grid4x4.yaml --reference ippo --controllers ippo=checkpoints/phase3/g4_ppo.pt mappo=checkpoints/phase4/g4_mappo.pt
python scripts/analyze_coordination.py --config configs/grid4x4.yaml --scenario peak --controllers max_pressure ippo=checkpoints/phase3/g4_ppo.pt mappo=checkpoints/phase4/g4_mappo.pt
```

## Safety (Phase 5)

```powershell
python scripts/build_network.py --config configs/safety4x4.yaml          # 4x4 grid + 12 ambulances/h
python scripts/evaluate.py --config configs/safety4x4.yaml --controllers actuated actuated+shield shield_lag=checkpoints/phase5/s_shield_lag.pt+shield
python scripts/train.py --config configs/safety4x4.yaml --algo ppo signal.neighbor_reward_weight=0.5 signal.shield.enabled=true agents.ppo.lagrangian=true
python scripts/run_controller.py --config configs/safety4x4.yaml --controller actuated signal.shield.enabled=true env.gui=true
```

Append `+shield` to any controller to run it with the shield, or `+timing` for the timing rules only.

## Real networks and stress tests (Phase 6)

```powershell
python scripts/fetch_resco.py                                     # Cologne-8 + Ingolstadt-7 (downloaded, not bundled)
python scripts/evaluate.py --config configs/real_cologne8.yaml --controllers native native+shield rl=checkpoints/phase6/p6_cologne8.pt+shield
python scripts/train.py --config configs/real_cologne8.yaml --algo ppo signal.neighbor_reward_weight=0.5 signal.shield.enabled=true agents.ppo.lagrangian=true

# your own city from OpenStreetMap (needs internet for step 1)
python scripts/fetch_osm.py --config configs/vijayawada.yaml       # edit network.bbox first
python scripts/build_network.py --config configs/vijayawada.yaml
python scripts/evaluate.py --config configs/vijayawada.yaml --controllers native+shield actuated+shield transfer=checkpoints/phase6/p6_robust.pt+shield

# stress tests: sensor noise, dead detectors, a 2x surge
python scripts/build_network.py --config configs/phase4x4.yaml
python scripts/evaluate.py --config configs/phase4x4.yaml --scenarios peak --controllers actuated+shield rl=checkpoints/phase5/s_shield_lag.pt+shield signal.obs_mode=lane signal.sensors.fail=0.2
```

## Layout

```
atsc/
  config.py              YAML + dotted CLI overrides
  evaluation.py          multi-seed parallel evaluation harness, summary + markdown table
  controllers/baselines.py  random, fixed-time, Webster, actuated, max-pressure
  controllers/rl.py      wraps a trained checkpoint as a controller
  agents/dqn.py          Double + dueling DQN, replay buffer, target network
  agents/ppo.py          PPO-clip, GAE, truncation bootstrapping, reward scaling, multi-agent streams
  agents/phase_net.py    junction-agnostic per-phase actor / critic (FRAP-style)
  agents/common.py       MLP, running stats, save/load
  training.py            training loop (multi-agent API, parameter sharing, MAPPO critic inputs)
  networks/grid.py       N×M grid generator + boundary-to-boundary demand (+ ambulances)
  networks/osm.py        OpenStreetMap import (netconvert) + randomTrips demand
  networks/build.py      generates the intersection (netconvert) and Bernoulli-arrival demand
  env/traffic_signal.py  one signal = one agent: phases, yellow insertion, min-green, obs, reward
  env/sumo_env.py        multi-agent env with a PettingZoo-parallel-style API
  utils/sumo_utils.py    finds SUMO binaries on Windows/Linux
configs/single_intersection.yaml
scripts/build_network.py, run_controller.py, evaluate.py, train.py, reward_ablation.py, plot_training.py,
        analyze_coordination.py, fetch_resco.py, fetch_osm.py, record_trace.py, record_gui_gif.py
dashboard/  index.html + data/*.json (replay viewer)
tests/test_env.py, test_baselines.py, test_agents.py, test_grid.py, test_mappo.py, test_safety.py, test_phase6.py
docs/  learning curves and the Phase 2 results table
```

## Environment design

**Network.** A 4-arm intersection, 300 m arms, 3 lanes per approach (right / straight / dedicated left).
The dedicated left lanes give 4 green phases: N-S through, N-S protected left, E-W through, E-W protected left.
Turns are **protected only** (no "go when there's a gap" lefts), so every phase is conflict-free. See finding 1.

**Demand.** Bernoulli arrivals per origin–destination pair, so every seed gives different traffic.
N-S is the major road (600 veh/h per arm vs 300). `off_peak` runs at 0.6×, `peak` ramps 0.8× → 1.4× → 1.0×,
and `rush` is near-saturated and directional (heavy inbound from N, 1.6× at its peak).

**Agent interface.**
- *Action*: which green phase to show next. Switching inserts a 3 s yellow automatically. A switch
  before `min_green` (10 s) is ignored.
- *Observation* (30-dim): one-hot current phase, a "can switch" flag, time in the current phase, and per
  incoming lane the density and the queue (each normalised by lane capacity). With `signal.obs_wait=true`,
  each lane's longest wait is appended (42-dim).
- *Reward* (configurable): `diff_waiting_time` (default), `queue`, or `pressure`.
- Agents decide every `delta_time` = 5 s. `step()` returns observations only for agents that must act,
  so signals in later multi-agent phases can run on different clocks.

**Episode metrics (per vehicle).** Average / 95th-percentile / max waiting time, average travel time,
average queue, throughput, teleports (SUMO removes a vehicle stuck for more than 300 s, a sign of gridlock),
and backlog (vehicles that could not enter a full lane). Vehicles still in the network at the end count
with their time so far, so a controller can't look good by trapping cars.

## Baselines

| Controller | How it decides |
|---|---|
| `fixed_time` | Cycles 30/10/30/10 s. A typical untuned plan. |
| `webster` | Fixed-time plan tuned with Webster's formula from the known demand (cycle ≈ 100 s in rush). The best a traffic engineer can do without sensors. |
| `actuated` | Min-green 10 s, then extends while a 30 m virtual loop sees vehicles, up to a per-phase max-green. Skips phases with no one waiting. What most real "smart" signals do. |
| `max_pressure` | After min-green, picks the phase with the largest (upstream − downstream) queue. Standard baseline in ATSC papers. |

All controllers act through the same environment as the RL agents: 5 s decisions, automatic 3 s yellow,
10 s min-green.

## Phase 1 results (10 seeds per cell, mean ± std, best non-random in bold)

Evaluation seeds are 1000–1009; training in later phases uses other seeds.

**off_peak**

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue | Throughput |
|---|---|---|---|---|---|---|
| random | 32.3 ± 7.9 | 121.3 ± 30.0 | 263.6 ± 78.1 | 85.7 ± 9.1 | 9.7 ± 2.4 | 1057 |
| fixed_time | 19.3 ± 0.4 | 58.8 ± 2.0 | 98.2 ± 18.9 | 70.7 ± 0.6 | 5.8 ± 0.2 | 1061 |
| webster | 13.6 ± 0.8 | 38.3 ± 0.5 | 59.9 ± 7.1 | 65.4 ± 1.0 | 4.1 ± 0.3 | 1064 |
| actuated | 11.1 ± 0.7 | 35.7 ± 1.1 | **52.4 ± 3.1** | 62.6 ± 0.9 | 3.4 ± 0.3 | 1064 |
| max_pressure | **8.7 ± 0.5** | **31.1 ± 1.8** | 144.5 ± 44.3 | **60.2 ± 0.6** | **2.6 ± 0.2** | **1066** |

**peak**

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue | Throughput |
|---|---|---|---|---|---|---|
| random | 89.1 ± 11.3 | 369.7 ± 61.0 | 587.2 ± 178.2 | 167.1 ± 12.0 | 47.0 ± 4.8 | 1799 |
| fixed_time | 29.3 ± 3.5 | 100.5 ± 25.8 | 269.5 ± 61.4 | 82.8 ± 4.0 | 16.8 ± 2.1 | 2024 |
| webster | 19.3 ± 1.0 | 53.5 ± 1.8 | 128.8 ± 31.9 | 72.1 ± 1.3 | 11.1 ± 0.7 | **2032** |
| actuated | 18.0 ± 0.9 | 56.9 ± 2.8 | **92.0 ± 13.1** | 70.5 ± 1.1 | 10.4 ± 0.6 | 2030 |
| max_pressure | **14.6 ± 0.8** | **49.3 ± 2.7** | 187.1 ± 43.5 | **68.5 ± 1.2** | **8.4 ± 0.6** | **2032** |

**rush**

| Controller | Avg wait (s) | P95 wait (s) | Max wait (s) | Avg travel (s) | Avg queue | Throughput |
|---|---|---|---|---|---|---|
| random | 96.7 ± 9.8 | 373.5 ± 60.9 | 602.6 ± 177.3 | 179.0 ± 11.9 | 56.1 ± 5.1 | 1979 |
| fixed_time | 63.9 ± 6.1 | 246.9 ± 50.9 | 645.6 ± 62.3 | 128.1 ± 7.5 | 41.7 ± 4.3 | 2249 |
| webster | 31.7 ± 4.3 | 103.8 ± 26.2 | 268.2 ± 63.7 | **86.3 ± 5.3** | 21.3 ± 3.3 | 2372 |
| actuated | **31.4 ± 4.7** | **99.6 ± 17.2** | **185.9 ± 46.5** | 88.7 ± 6.8 | **21.2 ± 3.6** | **2378** |
| max_pressure | 36.2 ± 5.8 | 120.9 ± 16.8 | 401.0 ± 65.4 | 104.8 ± 9.1 | 24.3 ± 4.2 | 2352 |

No baseline teleports a vehicle in any scenario.

**The bar for Phase 2:** beat **max-pressure** on average wait in off-peak and peak, and **actuated** in rush,
without a worse max wait than actuated.

## Findings so far

1. **Permissive left turns deadlock the junction.** In netconvert's default program, left-turners may go
   through gaps in oncoming traffic during the through phase. Under heavy demand they enter the box, wait for
   a gap that never comes, and block the through traffic that would create one. Fixed-time and actuated
   escape because they cycle to the protected-left phase. Max-pressure keeps re-selecting the locked phase:
   avg wait 305 s, 39 teleports per episode in rush. Protected-only turns remove it (`protected_turns_only`,
   regression-tested).
2. **How you measure "pressure" matters.** In rush, counting stopped vehicles per lane (`queue`, 36 s avg wait)
   beats counting all vehicles per lane (`lane`, 43 s) and the textbook per-movement count (`movement`, 50 s).
3. **Max-pressure starves light movements.** It has the best average wait off-peak and at peak, but its worst
   vehicle waits 2–3× longer than under actuated (401 s vs 186 s in rush). There is no cycle or max-red, so
   a left-turn queue can sit while through queues keep winning. That's the motivation for the max-red
   constraint in Phase 5, and RL agents will be judged on max wait too, not just the average.

## Phase 2 results: RL on one intersection

All agents: 400 training episodes (1 h simulated each, about 290k decisions), the same network (2×128 MLP),
trained on a random mix of the three scenarios. Evaluated greedily on the 10 held-out seeds.
Full tables: `docs/phase2_results.md`. The five trained agents are in `checkpoints/phase2/`. Reproduce the table with:

```powershell
python scripts/evaluate.py signal.obs_wait=true --controllers webster actuated max_pressure dqn=checkpoints/phase2/dqn_wait_400.pt ppo_wait=checkpoints/phase2/ppo_wait_400.pt ppo_queue=checkpoints/phase2/ppo_queue_400.pt ppo_pressure=checkpoints/phase2/ppo_pressure_400.pt ppo_wait+obs=checkpoints/phase2/ppo_wait_obswait_400.pt
```

(`signal.obs_wait=true` is needed for the last agent. The others just ignore the extra features.)

**Average wait per vehicle (s), mean of 10 seeds**

| Controller | Off-peak | Peak | Rush |
|---|---|---|---|
| actuated | 11.1 | 18.0 | **31.4** |
| max_pressure | **8.7** | **14.6** | 36.2 |
| DQN (waiting-time reward) | 9.4 | 16.1 | 36.3 |
| PPO (waiting-time reward) | 9.9 | 15.2 | 34.6 |
| PPO (queue reward) | 11.4 | 15.3 | **31.3** |
| PPO (pressure reward) | 12.9 | 15.9 | 32.3 |
| PPO (waiting time + wait in observation) | 14.0 | 17.2 | 33.9 |

**Paired verdict against the best baseline** (95% CI on the same seeds):

| Scenario | Best RL agent | Δ avg wait | Verdict |
|---|---|---|---|
| Off-peak | DQN | +0.6 s [+0.3, +1.0] vs max-pressure | worse |
| Peak | PPO, waiting time | +0.5 s [+0.3, +0.7] vs max-pressure | worse (P95: tie) |
| Rush | PPO, queue | −0.1 s [−2.0, +1.8] vs actuated | tie |

![Learning curves, PPO vs DQN](docs/curves_algos.png)
![Reward ablation](docs/curves_rewards.png)

### What Phase 2 shows

1. **The agents learn real control from scratch, but a single intersection is a hard place to beat
   max-pressure.** Every RL agent beats fixed-time and Webster, and the best ones beat actuated off-peak and at
   peak. None is statistically better than the best baseline yet: on one isolated junction, max-pressure is
   close to optimal for average delay. RL's expected advantage is coordination across intersections
   (Phases 3–4), where no simple local rule is optimal.
2. **No reward wins everywhere.** Waiting time is best in light traffic, queue length is best in rush
   (tying actuated). Pressure learns slowest and is never best. The reward is a real design choice, not a detail.
3. **PPO is far more stable than DQN.** It reaches baseline-level performance in about 60 episodes;
   DQN's validation score swings by 20–40 s until episode 300 (see curves). DQN ends close: it is the best RL
   agent off-peak.
4. **Showing the agent waiting times trades average delay for fairness.** With each lane's longest wait in the
   observation, the worst-off vehicle waits much less (peak max wait 108 s vs 158 s, rush 191 s vs 299 s, and the
   best P95 of any controller at peak), but average wait rises. RL agents without it starve lanes like
   max-pressure does (max wait 2–3× actuated's). That's the gap Phase 5's safety constraints exist to close.
5. **A single validation seed lies.** On seed 900, PPO looked clearly better than the baselines in rush; on 10
   held-out seeds it is worse. That's why model selection uses one seed but the verdicts use 10 paired seeds.

## Phase 3 results: grids with independent learners

**Setup.** Every signal is an agent. All signals have identical lanes and phases, so one network controls
all of them (**parameter sharing**): every junction's experience trains the same weights, and each signal
acts on its own local observation. Junctions are 250 m apart, so queues can spill back into the junction
upstream. Training: 2×2 for 200 episodes, 4×4 for 150 (each 1 h simulated). Same 10 held-out seeds as before.

Also tested: the **Phase 2 single-intersection PPO run unchanged at every junction** ("transfer"), to see how
much grid training adds.

**Average wait per vehicle (s), mean of 10 seeds.** Bold = statistically better than the best baseline (paired 95% CI).

| | 2×2 off-peak | 2×2 peak | 2×2 rush | 4×4 off-peak | 4×4 peak | 4×4 rush |
|---|---|---|---|---|---|---|
| actuated | 18.5 | 34.8 | 53.3 | 28.2 | 56.7 | 90.7 |
| max_pressure | 17.3 | 29.4 | 53.7 | 30.0 | 51.2 | 94.5 |
| transfer (single-junction PPO) | **16.6** | **27.3** | 55.3 | 28.1 | **45.1** | 104.3 |
| shared DQN (IDQN) | **15.8** | 28.8 | 55.8 | 29.3 | **49.0** | 111.1 |
| shared PPO (IPPO) | 18.0 | **27.2** | 51.4 | 32.7 | **44.8** | 81.1 ⚠ |

⚠ = see "teleports" below; not counted as a win. Full tables with P95 / max wait / teleports and the paired
comparisons: `docs/phase3_grid2x2_results.md`, `docs/phase3_grid4x4_results.md`. Checkpoints: `checkpoints/phase3/`.

![4x4 learning curves](docs/curves_grid4x4.png)

### What Phase 3 shows

1. **RL now beats the baselines, at peak.** On the 4×4 grid at peak, shared PPO cuts average wait by
   **6.3 s (−12%) vs max-pressure** [95% CI −7.2, −5.4] and P95 wait by 10 s. On 2×2 it's −2.2 s.
   Shared DQN beats max-pressure on 2×2 off-peak (−1.5 s) and has the best 4×4 peak P95 (−20 s). That's
   the first statistically real RL win in the project. Phase 2's single junction never got one.
2. **Parameter sharing makes multi-agent training cheap.** 16 signals feed one network, so the 4×4 agent
   reached baseline level in about 20 episodes, faster than the single intersection did.
3. **But independent learners barely use the network structure.** The single-junction policy, never trained
   on a grid, is almost as good as grid-trained PPO at peak (45.1 vs 44.8 s on 4×4). Each agent optimises
   its own junction and treats neighbours as part of the environment. Nothing in training rewards helping
   the next junction downstream.
4. **Non-stationarity shows up where junctions interact most.** In rush, queues reach the neighbouring
   junctions, so each agent's environment is mostly the other agents, and they're all changing. 4×4 PPO's
   rush validation score swings between 80 s and 122 s over training while off-peak and peak stay flat
   (curve above). Shared DQN, which learns from replayed experience generated by older policies of its
   neighbours, collapses in 4×4 rush (111 ± 22 s, worst of all RL agents) despite being competitive at peak.
   This is the problem Phase 4's centralised critic targets.
5. **Teleports: RL agents cause spillback gridlock that the averages hide.** In 4×4 rush, shared PPO triggers
   48 teleports per episode (actuated: 0) and its worst vehicle waits 956 s (actuated: 478 s). SUMO moves a
   vehicle stuck for 300 s forward along its route, which removes its worst delay from the statistics. So
   PPO's −9.6 s in rush is not a real win. Phase 5's spillback constraint (don't send traffic into a full
   downstream link) and max-red constraint target exactly this. From Phase 5 on, teleports will count as a
   constraint violation.

## Phase 4 results: does coordination help?

**Two ways to make signals cooperate**, tested as a 2×2 design on the 4×4 grid (150 episodes each, same
settings, same network size):

- **Neighbour critic (MAPPO).** The critic sees the junction plus its 4 neighbours (154 inputs) during
  training. The actor, the part that runs on the street, still sees only its own junction (30 inputs).
  The critic only shapes the advantages that train the actor.
- **Cooperative reward.** reward = own + 0.5 × mean(neighbours' reward), measured over the agent's own
  decision interval. Now letting traffic through to a junction that can absorb it, rather than flooding it, pays.

| | Local reward | Co-op reward |
|---|---|---|
| **Local critic** | IPPO (Phase 3) | IPPO + co-op |
| **Neighbour critic** | MAPPO | MAPPO + co-op |

**Average wait (s), 4×4 grid, 10 held-out seeds.** Teleports per episode in brackets (actuated: 0 everywhere).

| | Off-peak | Peak | Rush |
|---|---|---|---|
| actuated | **28.2** | 56.7 | 90.7 (0) |
| max_pressure | 30.0 | 51.2 (5) | 94.5 (17) |
| IPPO | 32.7 | 44.8 (11) | 81.1 (48) |
| IPPO + co-op | 29.3 | **43.2** (10) | 75.9 (38) |
| MAPPO | 34.0 | 43.9 (7) | 78.5 (36) |
| MAPPO + co-op | 30.8 | 44.2 (5) | 85.2 (27) |

**Paired against IPPO** (95% CI, same seeds), full tables in `docs/phase4_vs_ippo.md`:

| | Peak Δ avg | Peak Δ P95 | Peak Δ teleports | Rush Δ teleports | Off-peak Δ avg |
|---|---|---|---|---|---|
| IPPO + co-op | **−1.6** [−2.1, −1.1] | **−7.2** | −0.8 (tie) | **−9.6** (−20%) | **−3.4** |
| MAPPO | **−0.9** [−1.4, −0.4] | **−11.4** | **−4.5** (−41%) | **−12.6** (−26%) | +1.3 (worse) |
| MAPPO + co-op | −0.6 (tie) | **−13.7** | **−6.3** (−57%) | **−20.7** (−43%) | **−2.0** |

Against the best baseline, every coordinated variant beats max-pressure at peak by 7–8 s (IPPO + co-op:
**−7.9 s, −15%**, P95 −17 s). Rush still has teleports for every RL agent, so no rush result counts as a win.

![Phase 4 learning curves](docs/curves_phase4.png)

### What Phase 4 shows

1. **The two mechanisms fix different things.** The co-op reward lowers **average** wait (best variant in
   all three scenarios, and it fixes IPPO's off-peak deficit). The neighbour critic lowers **unfairness and
   gridlock**: at peak, P95 wait −11 s and 41% fewer teleports vs IPPO, with the average almost unchanged.
   Together they give the biggest teleport cut in rush (−43%) but not the best average.
2. **The co-op reward also tames non-stationarity.** Validation score in rush over training (std from episode 30):
   IPPO 11.8 s → IPPO + co-op 4.0 s, MAPPO + co-op 5.4 s; MAPPO alone 10.2 s. Agents that are paid for
   their neighbours' outcome stop fighting each other. A better critic alone doesn't fix that.
3. **No green waves.** Share of downstream through-greens starting one travel time (18 ± 6 s) after the
   upstream one, compared with the same signals after randomly shifting their timelines
   (`docs/phase4_green_wave.txt`, peak, 3 seeds): actuated 1.03×, max-pressure 1.16×, IPPO 1.19×, MAPPO 1.15×,
   MAPPO + co-op 1.08×. The small lift above 1 comes from reacting to arriving platoons, and MAPPO doesn't add
   to it. The reason is structural: the critic sees the neighbours, but the actor that runs at test time
   doesn't, so it can't time its green to a platoon released upstream. Real green waves would need the
   neighbours' state in the **actor**, i.e. communication (CoLight-style graph attention). That's left as an
   extension; Phase 5's constraints come first.
4. **Caveat: one training seed per cell.** Differences around 1 s between RL variants may be training luck;
   the scenario-level gaps (7–8 s vs max-pressure, −40% teleports) are far larger than that.

## Phase 5 results: safety constraints

**The spec** (`signal.safety` in `configs/safety4x4.yaml`) is measured for **every** controller:

| Rule | Requirement | Kind |
|---|---|---|
| all-red | 2 s all-red after every yellow before a conflicting green | hard, timing |
| pedestrians | a through phase stays green ≥ 15 s (19 m crossing at 1.2 m/s + start-up) | hard, timing |
| max-red | no movement with a stopped vehicle is held red > 90 s | hard |
| spillback | no green into a link between junctions that is ≥ 85% full | hard |
| pre-emption | an ambulance ≤ 150 m from the stop line gets the green for its movement | hard |
| starvation cost | vehicles stopped > 60 s on my approaches, per decision (budget 0.15) | soft (Lagrangian) |
| spillback cost | my downstream links ≥ 85% full, per decision (budget 0.01) | soft (Lagrangian) |

Pedestrians are modelled as a timing requirement, not simulated walkers. Ambulances (12/h) obey signals:
they only get through faster if the controller pre-empts for them.

**How it's enforced.** The **shield** turns the rules into an action mask at every decision. In order of
precedence: holds (min-green, pedestrian green) > ambulance pre-emption > max-red (forced switch, triggered
early enough to cover the worst-case hold) > spillback (mask out phases feeding full links). The mask is never
empty, and all-red is inserted by the signal state machine. Baselines get the same shield as an override
(`+shield`). RL agents see the mask: forbidden phases get zero probability in training and at test time.
**Lagrangian PPO** adds one cost critic per soft constraint and a multiplier λₖ updated by dual ascent:
λ grows while the average cost is over budget, and the policy optimises (A_reward − Σλₖ A_costₖ) / (1 + Σλₖ).

**Results, 4×4 grid, 10 held-out seeds.** Full tables: `docs/phase5_results.md`, `docs/phase5_paired.md`.
Agents: *IPPO + co-op* is the Phase 4 agent (trained without safety), *shield-trained* and
*shield + Lagrangian* were trained with the shield on, and *timing + Lagrangian* had only the timing rules
enforced and had to learn max-red and spillback from costs (120 episodes each).

**Peak: violations per hour vs efficiency**

| Controller | Avg wait (s) | No all-red | Ped cut short | Max-red > 90 s | Teleports | Waits > 120 s | Ambulance wait (s) |
|---|---|---|---|---|---|---|---|
| actuated | 56.5 | 3072 | 682 | 7 | 0 | 6.5% | 57.6 |
| max_pressure | 50.6 | 4196 | 3024 | 137 | 4.6 | 5.4% | 42.6 |
| IPPO + co-op (unconstrained) | **43.2** | 3976 | 2372 | 152 | 9.7 | 3.9% | 35.9 |
| actuated + shield | 80.2 | **0** | **0** | 2 | **0** | 19.8% | 14.0 |
| max_pressure + shield | 74.6 | **0** | **0** | 5 | **0** | 14.4% | 14.7 |
| IPPO + co-op + shield | 66.9 | **0** | **0** | 8 | **0** | 10.3% | 11.9 |
| shield-trained | 65.9 | **0** | **0** | 8 | **0** | 10.2% | **10.9** |
| **shield + Lagrangian** | **65.2** | **0** | **0** | 7 | **0** | **9.0%** | **10.9** |
| timing + Lagrangian (no max-red / spillback shield) | 75.8 | **0** | **0** | 87 | 3.0 | 12.3% | 14.5 |

**Rush** (near-saturated; the safe timing removes capacity): shielded IPPO + co-op 133.0 s, max_pressure +
shield 145.3 s, actuated + shield 177.5 s; teleports 2.2 / 6.0 / 14.3. Unconstrained IPPO + co-op: 73.4 s but
234 max-red violations and 37 teleports.

**Where the cost comes from** (IPPO + co-op at peak, one shield rule on at a time; unconstrained 43.2 s):

| Rule alone | Avg wait (s) | Effect |
|---|---|---|
| all-red | 64.4 (+21.2) | 2 s lost on every switch, and this agent switches ~250×/h per signal |
| pedestrian green | 44.7 (+1.5) | |
| max-red | 45.3 (+2.1) | max-red violations 152 → **0** |
| spillback | 43.2 (+0.0) | links rarely fill at peak |
| pre-emption | 43.4 (+0.2) | ambulance wait 36 → 11 s |

### What Phase 5 shows

1. **Every controller is unsafe by this spec, including the classic ones.** Without all-red clearance every
   switch releases a conflicting stream immediately (2,600–4,200 times per hour), and pedestrian greens are cut
   short hundreds to thousands of times. The shield brings all timing violations to **exactly 0** for every
   controller, cuts max-red violations by 95% (152 → 8 at peak), and removes peak gridlock (teleports 0).
2. **Safety is expensive, and almost all of the cost is clearance time.** Shielded controllers wait 40–70% longer
   at peak. The rule ablation puts 21 s of that on the 2 s all-red: an agent trained without it switches every
   ~14 s, so clearance eats a large share of every cycle. Max-red costs 2 s, pedestrians 1.5 s, pre-emption almost nothing.
3. **Under the same rules, RL still wins.** Against shielded max-pressure on the same seeds:
   shield + Lagrangian **−9.3 s (−12%) at peak** [95% CI −10.4, −8.2], with 37% fewer vehicles waiting over
   2 minutes. In rush, shielded IPPO + co-op is **−12.3 s** [−22.1, −2.4] with a third of the teleports. This is
   the result that matters: a fair, safe comparison.
4. **Training under the shield helps only a little.** Shield-trained agents learned to switch somewhat less
   (≈ 175 vs 187 switches per signal per hour) and match or slightly beat the masked Phase 4 agent at peak
   (65.2–65.9 vs 66.9 s), but not in rush. A masked policy keeps most of its unconstrained skill.
5. **Soft constraints are not guarantees.** With max-red and spillback left to the Lagrangian, the agent breaks
   max-red 87 times per hour at peak (shield: 7–8) and gridlocks in rush (31 teleports). λ for starvation rose to
   4.9 and still couldn't meet the 0.15 budget in rush. The multipliers enforce constraints *on average* over
   training, not at every decision. Combining the two works best: the shield holds the hard limits and the
   Lagrangian cost lowers how often the shield has to act (best avg wait and fewest long waits at peak).
6. **Pre-emption is close to free.** Ambulance waits fall 3–4× (peak: 36–58 s → 11–15 s) for 0.2 s of everyone
   else's average wait.
7. **What remains in rush is a capacity problem, not a control bug.** With 5 s lost per switch and 15 s
   pedestrian minimums, the rush demand exceeds what a safe signal can serve. Every safe controller has some
   max-red violations and teleports there. A guarantee would need demand management (gating at the grid edge)
   or longer cycles; that's a Phase 6 robustness question.

## Phase 6 results: real networks and robustness

**A junction-agnostic agent.** Real junctions differ: Cologne's 8 signals have 2–4 phases and 2–6 lanes,
Ingolstadt's have 2–3 phases and up to 12 lanes, many with permissive turns. A per-lane observation has a
different size at every junction, so it can't transfer. With `signal.obs_mode=phase`, each signal reports
7 features per phase (exists, is current, queue, density, longest wait, downstream fullness, number of lanes),
padded to 8 phases, plus 2 globals: 58 numbers at every junction. The actor scores every phase with the same
small MLP (`agents/phase_net.py`), and the critic mean-pools phase embeddings. The policy is 4,865 parameters
and has no idea how many phases or lanes it controls (tested: permutation-equivariant, runs unchanged on
junctions it never saw). Two generalisations were needed for real junctions: through phases are detected from
SUMO's link directions, and "protected turns only" keeps a permissive turn when no phase protects it (otherwise
that turn would never get a green).

**Real networks**: the RESCO benchmark corridors with recorded demand: **Cologne** (8 signals, 07:00–08:00)
and **Ingolstadt** (7 signals, 16:00–17:00), each at real demand and ×1.3. `native` is the signal plan that ships
with the network ("as deployed"). Every adaptive controller runs with the Phase 5 shield; agents are PPO +
co-op reward + Lagrangian, as in Phase 5. Full tables: `docs/phase6_real_paired.md`.

| Avg wait (s), 10 seeds | Cologne real | Cologne ×1.3 | Ingolstadt real | Ingolstadt ×1.3 |
|---|---|---|---|---|
| native (deployed, **not** safe: no all-red) | 117.3 | 118.5 | 183.1 | 304.7 |
| native + shield | 128.8 | 131.4 | 143.5 | 246.7 |
| actuated + shield | 137.5 | 175.1 | 45.2 | 48.3 |
| max_pressure + shield | 173.9 | 210.1 | **36.1** | 40.9 |
| **RL trained on this network** + shield | **81.9** | **99.0** | 36.2 | **40.3** |
| RL trained on the grid only (zero-shot) + shield | 106.8 | 124.0 | 75.0–80.7 | 93.6–104.0 |

- **Cologne: −30% vs the deployed plan.** The in-domain agent cuts average wait by **35.4 s** [95% CI −38.7, −32.1]
  and P95 by 192 s against the deployed plan, while meeting a safety spec the deployed plan doesn't, and by
  **47.0 s** against the deployed plan made safe. Every classic adaptive controller is *worse* than the deployed
  plan here: this corridor's fixed plan is well tuned, and only the learned controller beats it.
- **Ingolstadt: the deployed plan is poor, and RL ties the best adaptive controller.** Max-pressure, actuated and
  RL all cut waits by ~75–80%. RL ties max-pressure on average wait (+0.1 s [−0.4, +0.7]) with fewer teleports
  (−5.9 per hour) and the best tail.
- **Zero-shot transfer works, but only partly.** The grid-trained policy, never shown either city, beats the
  safe deployed plan on both (Cologne −22 s with the final checkpoint, Ingolstadt −63 to −69 s), so it learned something general about signal
  control. It falls well short of in-domain training and of max-pressure on Ingolstadt. Generality costs on the
  grid too: the phase-based agent reaches ~83 s at peak in validation vs ~65 s for the per-lane agent, because
  pooling lanes per phase throws away detail. In practice: pre-train general, fine-tune per corridor.

**OpenStreetMap import.** `fetch_osm.py` + `build_network.py` turn any bounding box into a SUMO network with demand
(`configs/vijayawada.yaml`: central Vijayawada, left-hand traffic). OSM's servers are blocked in the build
environment, so the pipeline was validated end-to-end on a real OSM extract from SUMO's test data
(`configs/osm_test.yaml`, file `tests/complex/tutorial/gtfs/data/osm_bbox.osm.xml.gz` from the
SUMO repository, copied to `nets/osm_test/`: 33 tagged signals, merged by netconvert into 5 signalised junctions). There, generated
demand saturates the unsignalised junctions in peak and rush (~110 teleports for every controller), so signal
control barely matters. Calibrating demand is the first step for a real city import.

**Vijayawada** (`configs/vijayawada.yaml`: OSM import of central Vijayawada, left-hand traffic, 8 tagged signals,
generated demand; 10 seeds, all shielded):

| Avg wait (s) | Off-peak | Peak | Rush |
|---|---|---|---|
| deployed plan (from OSM / netconvert) | 6.4 | 7.5 | 23.8 |
| actuated | 4.3 | 4.9 | **19.2** |
| max_pressure | **2.7** | **4.3** | 19.8 |
| RL trained on the grid only (zero-shot) | 7.4 | 9.1 | 22.7 |

The zero-shot policy loses to every adaptive baseline here (+4.7 / +4.8 s vs max-pressure off-peak and at peak,
+3.5 s vs actuated in rush, all significant). Traffic is light, so the junctions barely interact. Next step: train on
the corridor itself, as for Cologne (`python scripts/train.py --config configs/vijayawada.yaml --algo ppo
signal.neighbor_reward_weight=0.5 signal.shield.enabled=true agents.ppo.lagrangian=true`), ideally after calibrating
demand to real counts.

**Stress tests** (4×4 grid, shield on, 10 seeds; only the controller's detectors are perturbed, while the shield
and the metrics see ground truth). Full tables: `docs/phase6_robustness.md`.

| Avg wait (s) | Clean (peak) | 20% sensor noise | 20% detectors dead | 2× surge (15 min) |
|---|---|---|---|---|
| actuated + shield | 80.2 | 80.5 | 103.0 | 151.8 |
| max_pressure + shield | 74.6 | 76.4 | 115.0 | 118.7 |
| RL (Phase 5 shield + Lagrangian) | **65.2** | **66.3** | 103.0 | **105.9** |
| RL robust (trained with random faults) | 72.4 | 72.2 | **90.2** | 108.3 |

- **Noise is harmless** (+1 s for everyone): every controller averages over many cars.
- **Dead detectors are the real threat.** A dead detector reads "empty", so demand-responsive controllers stop
  serving that lane, and every controller loses 23–40 s. The standard RL agent loses its whole lead and ties
  actuated. The max-red shield still caps the damage, since it reads ground truth.
- **Domain randomisation fixes it, at a price.** Training with 0–30% dead detectors and 0–20% noise drawn per
  episode gives the best controller under failure (**−12.8 s** [−17.4, −8.2] vs the standard agent, P95 −40 s),
  but costs 7 s in clean conditions. Which agent to deploy depends on how reliable the detectors are.
- **Surges:** RL stays best (actuated degrades badly and unpredictably: ±33 s across seeds).

## Phase 7: dashboard, GIFs, report

- **Replay dashboard** (`dashboard/index.html`). Two synchronised top-down replays of the same traffic under any two
  controllers: cars coloured by how long they've been stopped, stop lines in their live signal colour, play / scrub /
  speed. Below: the whole hour as a time series (stopped vehicles, vehicles in network, mean wait) with the replay
  window and clock marked, then outcome bars (average and P95 wait, throughput, skipped all-red clearances) and the
  phase-by-phase summary. Scenes: Cologne (deployed plan, actuated, RL) and the 4×4 grid at peak (actuated,
  max-pressure, RL). `scripts/record_trace.py` records them: 7.5 minutes of positions, headings, stop times and
  signal states per second, plus whole-hour series. Serve the folder (`python -m http.server -d dashboard 8000`),
  since the page fetches its data.
- **GIFs from the real SUMO GUI** (`docs/replay_grid4x4.gif`, `docs/replay_cologne8.gif`): two controllers, same seed,
  side by side, 150 s each. `scripts/record_gui_gif.py` runs `sumo-gui`, screenshots every simulated second and joins
  the two with ffmpeg. Headless Linux: `xvfb-run -s "-screen 0 1600x1000x24" python scripts/record_gui_gif.py`.
  `--box` picks the area and `--exaggerate` enlarges the cars.

![Cologne: deployed plan vs RL](docs/replay_cologne8.gif)

## Resume bullets

- Built a multi-agent reinforcement learning traffic-signal controller from scratch (PyTorch, SUMO): DQN, PPO, MAPPO
  and Lagrangian PPO, with a safety shield enforcing all-red clearance, pedestrian timing, max-red, spillback and
  ambulance priority.
- Cut average vehicle waiting time by 30% vs the deployed signal plan on a real Cologne corridor (10 seeds, 95% CI),
  and by 12% vs max-pressure on a 16-signal grid under identical safety rules.
- Designed a 4.9k-parameter junction-agnostic policy that runs unchanged on any intersection (imported a Vijayawada
  corridor from OpenStreetMap to test it); made it robust to
  failed detectors with randomised training (−12.8 s wait with 20% sensors down).
- Wrote the evaluation harness (paired seeds, confidence intervals, 50 tests) and an interactive replay dashboard.
