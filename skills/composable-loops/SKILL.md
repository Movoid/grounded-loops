---
name: composable-loops
description: "Run self-driven, long-horizon iterative loops that converge to end-to-end engineering outcomes by grounding every iteration in a valid external verifier prior."
---

# Composable Loops

Treat a long-horizon task like Reinforcement Learning: **the agent is the policy, the computer/workspace is the environment, and a valid external verifier is the reward signal.**

No amount of process, tracing, or multi-agent ceremony can make an autonomous loop converge if the verifier is weak, circular, or ungrounded. **The verifier prior is the only thing that makes the loop work.**

## 1. Core Law: Valid External Verifier First

An LLM does not have a stable, objective prior. When an LLM writes the implementation, invents the acceptance criteria, and judges itself, the loop becomes a closed system without external feedback — it stalls, oscillates on taste, or certifies bugs.

Before starting an autonomous loop, establish the strongest **external verifier** available:

1. **Executable / Empirical Oracle (strongest)** — compiler, type checker, static analyzer, black-box contract tests from independent specs, real benchmarks/backtests, live API/runtime output, or reproducible measurements.
2. **Primary Source Ground Truth** — official documentation, specifications, upstream source code, real datasets, or live system state.
3. **Independent Unprimed Review (complement only)** — a fresh reviewer checking concrete contract violations and hidden assumptions against authoritative inputs; never a substitute for #1 or #2.
4. **Human Owner** — the only valid verifier for ambiguous intent, trade-offs, and authorization.

**Gate**: If no valid external verifier exists for a critical premise, **do not loop blindly**. Stop to acquire one (investigate primary sources, build a real check, or ask the human). See [verifier-priors.md](references/verifier-priors.md).

## 2. Protect the Verifier from Collapse

- **No circular checks**: Do not let the same unverified assumptions that produced the candidate also define the test. Derive expected behavior from independent specs, real data, or physical/mathematical invariants.
- **Guard against reward hacking / overfitting**: In iterative optimization (e.g., trading strategies, tuning, benchmarks), keep an **unseen hold-out evaluation** outside the optimization loop so the agent cannot overfit to the feedback signal.
- **Check the verifier itself**: If a check fails an equally valid solution or passes a deliberately broken one, fix the verifier before trusting further iterations.

## 3. Run the Loop Leanly

Compose only the moves the current step needs (`Investigate`, `Plan`, `Act`, `Verify`) around verifiable vertical slices:

- **Slice by verifiability**: Build thin end-to-end increments that hit the external verifier early rather than large unverified layers.
- **Act on real feedback**: When the verifier refutes a premise, change the premise or approach instead of repeating minor patches on a dead end.
- **Know when to stop**: Stop and escalate to the human whenever external evidence refutes feasibility, an action requires missing authority or irreversible external risk, or the loop stops making measurable progress against the verifier.

See [loop-patterns.md](references/loop-patterns.md) for slicing, review discipline, and parallel vs. sequential iteration.
