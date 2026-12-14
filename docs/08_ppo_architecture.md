# PPO Actor-Critic Architecture

분석 대상: upstream KartSim commit `6c631c8ca1c8ad5986823602b1b5da181052a9e4`, 사용자가 확인한 train.py 및 action_space.py. 아래는 원본 구조 분석이며 KartPilot 자체 알고리즘 변경은 아니다.

## Network
```mermaid
flowchart TD
 O[82 observations] --> N[Running normalization]
 N --> A[Actor: 256 Tanh / 256 Tanh]
 N --> C[Critic: 256 Tanh / 256 Tanh]
 A --> H[13 logits: 4 / 3 / 2 / 2 / 2]
 H --> X[Five categorical choices]
 X --> E[Action ID 0-95]
 C --> V[Scalar state value]
```
Actor 90,381 + Critic 87,297 = 177,678 trainable parameters (default hidden=256, current 13-output heads), excluding normalization buffers. Separate MLP weights; shared normalized inputs. Orthogonal initialization, hidden gain sqrt(2), actor output gain 0.01, critic output gain 1.0. Actor output bias initially favors forward motion and discourages simultaneous steering, drift, boost and exceed. 

## Action space
Five independent categorical heads conditional on observation: steer 4, acceleration 3, drift 2, booster 2, exceed 2. Total 96 combinations, 13 logits. Legacy steering head 3 yields 72 combinations. IDs 0–71 preserve legacy encoding; 72–95 encode both-direction steering. For steer=2, accel=1, drift=1, boost=0, exceed=0, ID=14. Training samples via Gumbel-max; deterministic mode uses argmax per head. Joint log probability and entropy sum over heads.

## Normalization
Running per-feature mean and variance, standardized by sqrt(var)+1e-6, then clipped to [-8,8]. State dict stores normalization buffers. This is distinct from simulator observation scaling. Critic estimates value; actor chooses actions. Checkpoint also stores optimizer/state/args/heads in original save routine; exported PT contents not yet inspected.

## Next
Check actual checkpoint architecture and device; evaluate fixed baseline before comparing smaller hidden layers. Do not infer performance improvements from parameter count alone.
