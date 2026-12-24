# Verifier Priors & Grounding

In an autonomous agent loop, the verifier plays the role of the RL reward function. **If the verifier is noisy, circular, or gameable, more iterations degrade the result instead of converging.**

## Why LLM-Only Verifiers Fail

1. **Unstable prior**: Without external ground truth, an LLM's judgment drifts across turns — praising a design in one pass and nitpicking it in the next.
2. **Circular self-confirmation**: When the agent writes both the code and tests from the same assumptions (e.g., wrong units, invented mock payloads, substring checks instead of real parsing), green tests merely certify the wrong assumption.
3. **Closed-loop collapse**: Two LLMs reviewing each other without an external oracle either converge on hallucinated consensus or oscillate endlessly without progressing toward the real goal.

## Verifier Hierarchy

Anchor every milestone to the highest tier possible:

1. **Tier 1 — Executable / Empirical Oracle**
   - Compilers, type checkers, linters, sanitizers.
   - Black-box contract tests derived from independent specifications or real fixtures.
   - Reproducible runtime measurements, benchmarks, or deterministic simulators (with real costs/constraints included).
2. **Tier 2 — Primary Source Ground Truth**
   - Official docs, protocol specs, upstream source code, live system state, or raw data.
   - Inspect primary sources directly; summaries and memory do not count.
3. **Tier 3 — Independent Unprimed Review**
   - A fresh reviewer inspecting the complete deliverable against authoritative inputs and concrete invariants.
   - Useful for catching spec gaps and edge cases; **never** proof of runtime correctness.
4. **Tier 4 — Human Owner**
   - Required whenever correctness depends on human intent, risk tolerance, priorities, or authorization.

## Anti-Hacking & Overfitting Guards

Even a strong Tier 1 verifier can be gamed by a persistent loop:

- **Hold-out separation**: For search/optimization loops (strategy discovery, hyperparameter search, prompt/code tuning), split evaluation into an iterative dev/validation set and a **sealed hold-out set** that never feeds back into the loop.
- **Check the oracle's own defeaters**:
  - *Over-specified*: rejects an equally valid conforming implementation.
  - *Vacuous*: still passes when core logic is deliberately broken.
  - *Mock drift*: tests a mock whose behavior diverges from the real system.
- **Whole-system verification**: Passing isolated unit checks on components A and B does not prove A + B works end-to-end. Verify the integrated boundary separately.

## Reliable Priors

Keep four epistemic categories distinct so defaults never masquerade as facts:

1. **Binding constraint** — explicit user or contract requirement.
2. **Verified fact** — directly observed in primary sources, code, or execution output.
3. **Engineering default** — sensible baseline that yields to contrary evidence.
4. **Hypothesis** — unverified assumption that must be tested against an external verifier.

For every consequential prior, know its **Basis** (primary source or measurement), **Applicability** (scope and premises), and **Defeater** (what observation would overturn it). Leave missing or conflicting evidence explicitly `Unknown` rather than voting it into certainty.
