# grounded-loops

A lean agent methodology skill for running **self-driven, long-horizon iterative loops** anchored on one core principle: **a valid external verifier prior is what makes an autonomous loop converge.**

## Why v2? (Lessons from v1)

`grounded-loops` (formerly `composable-loops` v1) was inspired by Reinforcement Learning: treat the **agent as policy**, the **computer/workspace as environment**, and a **verifier as reward/feedback** to drive long-horizon tasks to completion.

v1 failed because it tried to substitute an **LLM verifier + heavyweight trace/direction-review machinery** for real external grounding:

- Without a stable, objective external verifier, an LLM-driven loop is a closed system with no ground-truth feedback — it drifts, hallucinates consensus, or stalls instead of converging.
- Adding structured trace engines, JSON state protocols, YAML signatures, and formal direction-review ceremonies could not fix a missing verifier; it only buried the real work under broken infrastructure.

**v2 strips away all custom runtime infrastructure and ceremony** and focuses on what actually matters:

1. **Establish a valid external verifier first** (executable environment, real measurements/benchmarks, primary sources, or explicit human gates).
2. **Protect the verifier from self-confirmation and reward hacking** (independent specs, real fixtures, unseen hold-out evaluation).
3. **Iterate in small verifiable slices** and pivot or escalate whenever the verifier refutes your premise — or when no valid verifier exists.

## Structure

- [skills/grounded-loops/SKILL.md](skills/grounded-loops/SKILL.md) — Core skill entry point.
- [skills/grounded-loops/references/verifier-priors.md](skills/grounded-loops/references/verifier-priors.md) — Verifier hierarchy, anti-hacking rules, and reliable priors.
- [skills/grounded-loops/references/loop-patterns.md](skills/grounded-loops/references/loop-patterns.md) — Composing Investigate / Plan / Act / Verify around external verifiers.
- [SOURCES.md](SOURCES.md) — External engineering references.
