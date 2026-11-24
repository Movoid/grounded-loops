---
name: integration-review
description: "Decide once, independently, whether an exact combination can join an identified target."
---

# Integration Review

## Call signature

```yaml
combination:
  in: {task: Parent outcome and invariants, base: Exact original base, target: Exact intended target, candidates: Revisions and dependencies actually consumed, combination: Identified combined result, evidence: Reproducible combined checks}
  out: Suitable | Revise | InsufficientEvidence for this combination on this target only
  needs: {}
  effects: Independent inspection or authorized disposable trial; no candidate edit or publication
  then: Return once; caller owns repairs and target drift.
```

## Procedure

Work in a fresh context independent of the authors. Do not request earlier verdicts or advocacy. If identities cannot be resolved, name the missing input.

Derive the expected parent behavior from the assignment. Compare target alone with the specified combination. Check actual interface, configuration and shared-resource boundaries that matter; clean Git application and isolated worker tests don't establish combined behavior. Identify which task owns a breached term, or show the premise or missing responsibility that cannot be resolved within one task. Don't invent a defect from a hypothetical input. Separate material blockers from optional improvements.

Return **Suitable** only if the identified combination on this target satisfies the assignment and required evidence. Return **Revise** with the observed mismatch, impact, expected versus actual and reproduction; distinguish local defect from a parent-level conflict. Return **Insufficient evidence** when no supported decision is possible; name the smallest deciding check. Each is a completed single decision, bound to the task, candidate(s), target and scope checked. Missing return is not a verdict. The caller handles repairs, target drift and authority to write.
