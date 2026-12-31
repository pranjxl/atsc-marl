"""PPO (clipped surrogate) with GAE, written from scratch.

    ratio      = pi_new(a|s) / pi_old(a|s)
    L_clip     = E[ min(ratio * A, clip(ratio, 1-eps, 1+eps) * A) ]
    loss       = -L_clip + c_v * (V(s) - R)^2 - c_e * entropy
    A (GAE)    = sum_k (gamma*lambda)^k * delta_{t+k},  delta_t = r_t + gamma V(s_{t+1}) - V(s_t)

Rollouts are collected across episode boundaries. Episode ends are time limits, so at a
truncation we bootstrap: r_T <- r_T + gamma * V(s_final), then treat it as a boundary for GAE.
Rewards are scaled by a running std of discounted returns (no mean shift), which keeps the value
targets O(1) whatever reward function is used - important for the reward ablation.

The rollout buffer stores transitions from any number of agents (parameter sharing in Phase 3):
each agent's stream keeps its own GAE chain.
"""
from __future__ import annotations

import numpy as np
import torch
import torch.nn as nn

from atsc.agents.common import RunningMeanStd, mlp, save_agent

DEFAULTS = dict(
    lr=3e-4, gamma=0.99, gae_lambda=0.95, clip=0.2, epochs=10, minibatch=256,
    rollout_steps=2048, ent_coef=0.01, vf_coef=0.5, grad_clip=0.5,
    hidden=[128, 128], scale_rewards=True, lr_anneal=True, total_steps=150_000,
    critic_dim=None,   # None -> critic sees the actor's obs (PPO / IPPO); int -> separate input (MAPPO)
    # Phase 5 - Lagrangian PPO: maximise reward s.t. E[cost_k] <= budget_k per decision
    lagrangian=False, cost_budgets=None, lambda_lr=0.05, lambda_max=20.0,
    # Phase 6 - junction-agnostic networks for obs_mode="phase": {"P": 8, "F": 7, "G": 2}
    phase_net=None,
)


class PPOAgent:
    """PPO / IPPO, and MAPPO when hparams["critic_dim"] is set.

    MAPPO = centralised training, decentralised execution: the actor (used at test time) sees only
    its own junction; the critic (used only to compute advantages in training) also sees the
    neighbours. A better value estimate means lower-variance advantages in a world where the
    neighbours keep changing - the non-stationarity seen in Phase 3.
    """

    algo = "ppo"

    def __init__(self, obs_dim: int, n_actions: int, hparams: dict | None = None, seed: int = 0):
        self.hp = {**DEFAULTS, **(hparams or {})}
        h = self.hp
        self.obs_dim, self.n_actions = obs_dim, n_actions
        self.critic_dim = int(h["critic_dim"] or obs_dim)
        if h["critic_dim"]:
            self.algo = "mappo"
        pn = h["phase_net"]
        if pn:
            from atsc.agents.phase_net import PhaseActor, PhaseCritic
            P, F, G = int(pn["P"]), int(pn["F"]), int(pn["G"])
            assert P * F + G == obs_dim and n_actions == P, "phase_net shape must match the observation"
            self.actor = PhaseActor(P, F, G, h["hidden"])
            self.critic = PhaseCritic(P, F, G, h["hidden"])
            self._cost_net = lambda k: PhaseCritic(P, F, G, h["hidden"], out=k)  # noqa: E731
        else:
            self.actor = mlp(obs_dim, n_actions, h["hidden"], act=nn.Tanh, out_gain=0.01)
            self.critic = mlp(self.critic_dim, 1, h["hidden"], act=nn.Tanh, out_gain=1.0)
            self._cost_net = lambda k: mlp(self.critic_dim, k, h["hidden"], act=nn.Tanh, out_gain=1.0)  # noqa: E731
        params = list(self.actor.parameters()) + list(self.critic.parameters())
        self.lagrangian = bool(h["lagrangian"])
        if self.lagrangian:
            self.budgets = np.array(h["cost_budgets"], dtype=np.float32)
            self.n_costs = len(self.budgets)
            # one value head per cost: expected discounted future cost from this state
            self.cost_critic = self._cost_net(self.n_costs)
            params += list(self.cost_critic.parameters())
            self.lambdas = np.zeros(self.n_costs, dtype=np.float32)
        self.params = params
        self.opt = torch.optim.Adam(params, lr=h["lr"], eps=1e-5)
        self.rng = np.random.default_rng(seed)
        torch.manual_seed(seed)
        self.ret_rms = RunningMeanStd()
        self._disc_ret: dict = {}          # per-agent running discounted return, for reward scaling
        self.streams: dict = {}            # agent_id -> list of transitions
        self.n_buffered = 0
        self.steps = 0
        self._last = {}                    # agent_id -> (logp, value) of its pending action

    # ------------------------------------------------------------------ acting
    def _dist(self, obs_t, mask_t=None):
        logits = self.actor(obs_t)
        if mask_t is not None:   # shield: forbidden phases get ~zero probability (-1e9, not -inf: no NaNs)
            logits = logits.masked_fill(~mask_t, -1e9)
        return torch.distributions.Categorical(logits=logits)

    def act(self, obs: np.ndarray, greedy: bool = False, agent_id="C") -> int:
        with torch.no_grad():
            o = torch.as_tensor(obs).unsqueeze(0)
            dist = self._dist(o)
            if greedy:
                return int(dist.probs.argmax(1).item())
            a = dist.sample()
            cv = self.cost_critic(o).numpy()[0] if self.lagrangian else None
            self._last[agent_id] = (float(dist.log_prob(a).item()), float(self.critic(o).item()), cv)
            return int(a.item())

    def act_batch(self, obs: dict, greedy: bool = False, critic_obs: dict | None = None,
                  masks: dict | None = None) -> dict:
        """One forward pass for every agent that must act (parameter sharing)."""
        ids = list(obs)
        with torch.no_grad():
            o = torch.as_tensor(np.stack([obs[a] for a in ids]))
            m = torch.as_tensor(np.stack([masks[a] for a in ids])) if masks else None
            dist = self._dist(o, m)
            if greedy:
                return {a: int(x) for a, x in zip(ids, dist.probs.argmax(1).tolist())}
            acts = dist.sample()
            logp = dist.log_prob(acts).tolist()
            c = o if critic_obs is None else torch.as_tensor(np.stack([critic_obs[a] for a in ids]))
            vals = self.critic(c).squeeze(1).tolist()
            cvals = self.cost_critic(c).numpy() if self.lagrangian else [None] * len(ids)
        for a, lp, v, cv in zip(ids, logp, vals, cvals):
            self._last[a] = (lp, v, cv)
        return {a: int(x) for a, x in zip(ids, acts.tolist())}

    # ---------------------------------------------------------------- learning
    def observe(self, o, a, r, o2, done: bool = False, agent_id="C", truncated: bool = False,
                c=None, c2=None, mask=None, cost=None) -> dict:
        """c / c2: critic inputs for o / o2 (MAPPO). mask: allowed actions at o (shield).
        cost: constraint costs incurred over this decision (Lagrangian)."""
        c = o if c is None else c
        c2 = o2 if c2 is None else c2
        mask = np.ones(self.n_actions, bool) if mask is None else np.asarray(mask, bool)
        cost = np.zeros(getattr(self, "n_costs", 0), np.float32) if cost is None else np.asarray(cost, np.float32)
        h = self.hp
        if h["scale_rewards"]:
            g = self._disc_ret.get(agent_id, 0.0) * h["gamma"] + r
            self._disc_ret[agent_id] = 0.0 if (done or truncated) else g
            self.ret_rms.update(np.array([g]))
            r = r / self.ret_rms.std
        logp, v, cv = self._last.pop(agent_id)
        if truncated:  # time limit: bootstrap from the final state's value (reward and costs)
            with torch.no_grad():
                c2_t = torch.as_tensor(c2).unsqueeze(0)
                r += h["gamma"] * float(self.critic(c2_t).item())
                if self.lagrangian:
                    cost = cost + h["gamma"] * self.cost_critic(c2_t).numpy()[0]
        cv = np.zeros(len(cost), np.float32) if cv is None else cv
        self.streams.setdefault(agent_id, []).append(
            (o, a, logp, v, r, float(done or truncated), c, c2, mask, cost, cv))
        self.n_buffered += 1
        self.steps += 1
        if self.n_buffered >= h["rollout_steps"]:
            return self.update()
        return {}

    def end_episode(self, last_obs: dict) -> dict:
        return {}

    def _build_batch(self):
        h = self.hp
        O, A, LP, ADV, RET, CO, MK, CADV, CRET, CRAW = [], [], [], [], [], [], [], [], [], []
        for stream in self.streams.values():
            if not stream:
                continue
            o, a, lp, v, r, d, c, c2, mk, cost, cv = map(np.array, zip(*stream))
            with torch.no_grad():
                c_last = torch.as_tensor(c2[-1:], dtype=torch.float32)
                v_last = float(self.critic(c_last).item())
                cv_last = self.cost_critic(c_last).numpy()[0] if self.lagrangian else None
            adv = self._gae(r, v, d, v_last)
            O.append(o); A.append(a); LP.append(lp); ADV.append(adv); RET.append(adv + v); CO.append(c)
            MK.append(mk)
            if self.lagrangian:
                cadv = np.stack([self._gae(cost[:, k], cv[:, k], d, cv_last[k]) for k in range(self.n_costs)], 1)
                CADV.append(cadv); CRET.append(cadv + cv); CRAW.append(cost)
        cat = lambda xs, dt: torch.as_tensor(np.concatenate(xs), dtype=dt)  # noqa: E731
        out = (cat(O, torch.float32), cat(A, torch.int64), cat(LP, torch.float32),
               cat(ADV, torch.float32), cat(RET, torch.float32), cat(CO, torch.float32), cat(MK, torch.bool))
        if self.lagrangian:
            out += (cat(CADV, torch.float32), cat(CRET, torch.float32), np.concatenate(CRAW))
        return out

    def _gae(self, r, v, d, v_last) -> np.ndarray:
        h = self.hp
        adv = np.zeros(len(r), np.float32)
        gae, next_v = 0.0, v_last
        for t in reversed(range(len(r))):
            nonterm = 1.0 - d[t]
            delta = r[t] + h["gamma"] * next_v * nonterm - v[t]
            gae = delta + h["gamma"] * h["gae_lambda"] * nonterm * gae
            adv[t] = gae
            next_v = v[t]
        return adv

    def update(self) -> dict:
        h = self.hp
        batch = self._build_batch()
        obs, act, old_logp, adv, ret, cobs, masks = batch[:7]
        self.streams = {k: [] for k in self.streams}
        self.n_buffered = 0
        lag_stats = {}
        if self.lagrangian:
            cadv, cret, craw = batch[7:]
            # dual ascent on the multipliers, relative to each budget: lambda grows while the constraint
            # is violated on average and shrinks (to 0) once it is satisfied
            mean_cost = craw.mean(0)
            # (relative violation clipped to [-1, 1] so an early random policy can't blow lambda up)
            rel = np.clip((mean_cost - self.budgets) / np.maximum(self.budgets, 1e-3), -1.0, 1.0)
            self.lambdas = np.clip(self.lambdas + h["lambda_lr"] * rel, 0.0, h["lambda_max"]).astype(np.float32)
            norm = lambda x: (x - x.mean(0)) / (x.std(0) + 1e-8)  # noqa: E731
            lam = torch.as_tensor(self.lambdas)
            # A = (A_r - sum_k lambda_k A_ck) / (1 + sum_k lambda_k): keeps the scale stable as lambda grows
            adv = (norm(adv) - (norm(cadv) * lam).sum(1)) / (1.0 + lam.sum())
            for k in range(self.n_costs):
                lag_stats[f"lambda{k}"] = float(self.lambdas[k])
                lag_stats[f"cost{k}"] = float(mean_cost[k])
        if h["lr_anneal"]:
            frac = max(1.0 - self.steps / h["total_steps"], 0.05)
            for g in self.opt.param_groups:
                g["lr"] = h["lr"] * frac

        n, stats = len(obs), {"pg_loss": [], "v_loss": [], "entropy": [], "kl": [], "clipfrac": []}
        for _ in range(h["epochs"]):
            perm = torch.as_tensor(self.rng.permutation(n))
            for s in range(0, n, h["minibatch"]):
                idx = perm[s:s + h["minibatch"]]
                b_adv = adv[idx]
                if not self.lagrangian:
                    b_adv = (b_adv - b_adv.mean()) / (b_adv.std() + 1e-8)
                dist = self._dist(obs[idx], masks[idx])
                logp = dist.log_prob(act[idx])
                ratio = torch.exp(logp - old_logp[idx])
                pg = -torch.min(ratio * b_adv, torch.clamp(ratio, 1 - h["clip"], 1 + h["clip"]) * b_adv).mean()
                v_loss = ((self.critic(cobs[idx]).squeeze(1) - ret[idx]) ** 2).mean()
                if self.lagrangian:
                    v_loss = v_loss + ((self.cost_critic(cobs[idx]) - cret[idx]) ** 2).mean()
                ent = dist.entropy().mean()
                loss = pg + h["vf_coef"] * v_loss - h["ent_coef"] * ent
                self.opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.params, h["grad_clip"])
                self.opt.step()
                with torch.no_grad():
                    stats["pg_loss"].append(pg.item())
                    stats["v_loss"].append(v_loss.item())
                    stats["entropy"].append(ent.item())
                    stats["kl"].append((old_logp[idx] - logp).mean().item())
                    stats["clipfrac"].append(((ratio - 1).abs() > h["clip"]).float().mean().item())
        return {**{k: float(np.mean(v)) for k, v in stats.items()}, **lag_stats}

    # ------------------------------------------------------------- persistence
    def state(self) -> dict:
        st = {"actor": self.actor.state_dict(), "critic": self.critic.state_dict()}
        if self.lagrangian:
            st.update(cost_critic=self.cost_critic.state_dict(), lambdas=self.lambdas.tolist())
        return st

    def load_state(self, state: dict) -> None:
        self.actor.load_state_dict(state["actor"])
        self.critic.load_state_dict(state["critic"])
        if self.lagrangian and "cost_critic" in state:
            self.cost_critic.load_state_dict(state["cost_critic"])
            self.lambdas = np.array(state["lambdas"], dtype=np.float32)

    def save(self, path) -> None:
        save_agent(path, self.algo, self.obs_dim, self.n_actions, self.hp, self.state())
