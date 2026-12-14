# PPO Hyperparameters and Decision Frequency

Source: local train.py excerpts from pinned upstream commit 6c631c8ca1c8ad5986823602b1b5da181052a9e4. Defaults and runtime overrides are distinguished.

| Parameter | Default at repeat=2 |
|---|---:|
| Decision period | 32 ms |
| Gamma | 0.997 |
| GAE lambda | 0.95 |
| Learning rate | 0.0003 |
| PPO clip | 0.2 |
| Entropy coefficient | 0.01 |
| Epochs | 4 |
| Minibatch | 4096 |
| Rollout | 256 |
| Episode steps | 1000 |
| Eval interval (rounds) | 20 |
| Max KL | 0.03 |
| Rollback patience | 3 |
| Rollback regression | 0.03 |

## Time scaling
scale = repeat / 2. gamma = 0.997^scale, lambda = 0.95^scale, episode_steps = max(1, round(1000/scale)), rollout = max(1, round(256/scale)). Defaults filled only when unspecified. At repeat=2, rollout covers 8.192 s per environment; nominal episode step budget 32 s (actual episode termination/extension conditions require further analysis).

## GAE
TD error = reward + gamma * next_value * alive - value.
GAE recursion = delta + gamma * lambda * alive * previous accumulated GAE (backward in time). Reward scaling uses running spread of discounted returns. Loss values across stages with changed rewards are not directly comparable as raw prediction errors.

## Parallel rollout
EXP-001 192 environments × 256 = 49,152 decisions per round verified from CSV. S1 requested 6×32, C3 8×24. At default batch and epochs, 12 minibatches/epoch, at most 48 updates/round; KL early stopping may reduce this. CSV KL is round-level, not proof no minibatch exceeded threshold.

## Rollback
Default materially regressed predicate: unfinished or elapsed > best + max(2 seconds, best * tolerance). Default patience 3 consecutive regressions per CLI help; actual restore events not established. Explore mode changes constraints.

## EXP-001 runtime
S1 gauge reward 100; C3 gauge reward 0, entropy 0.005, lr 0.00015, wall-speed penalty 0.3, weak-start 0.4, official start 0.3, flying-start enabled. C2 full CLI unknown. Auto device default, actual selected device unverified. No isolated causal comparison yet.
