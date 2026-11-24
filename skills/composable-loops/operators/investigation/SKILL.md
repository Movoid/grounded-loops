---
name: investigation
description: "Answer a bounded question with evidence, including negative results, without authorizing implementation."
---

# Investigation

## Call signature

```yaml
finding:
  in: {question: Unknown and decision it informs, baseline: Identified source or starting state, criterion: What evidence decides this question and what assurance is needed}
  out: Scoped finding with method and limits; a disproved hypothesis is valid
  needs:
    required:
      - {when: "The conclusion is consequential or the evidence criterion or selected method requires independent review (including complex experimental comparisons and complex extended investigations)", use: 'loop:implementation-review#finding'}
      - {when: Investigation spans multiple decisions or checkpoints, use: file:references/extended-investigation.md}
      - {when: A specific technical method is selected, use: 'file:$method'}
      - {when: An active method requires another reading for this step, use: 'file:$reading'}
      - {when: Transferring the investigation, use: file:../orchestration/references/checkpoint.md}
  effects: Authorized observations and disposable experiments only
  then: Return when evidence suffices and required independent review passes; else narrow the claim or checkpoint. No implementation.
```

## Procedure

For a routine observation no method file is required. When selecting a method, bind `$method` to its guide. Bind `$reading` separately for each indispensable follow-on on the active branch; use the path relative to the guide that names it, or supply that same reading explicitly. Include each in the packet. Additional pointers are not preconditions. No advance spec is required. Do not transmit prior verdicts or advocacy.

For example, the experiment guide names `../../delivery/references/review-coordination.md` for a complex comparison. Carry that path with `references/experiments.md` as its source. In a packet that resolves bindings from this Investigation entry, the same reading is `file:../delivery/references/review-coordination.md`.

1. Trace the supported path. Separate *could this happen here?* from *what follows if it does?* Choose an informative comparison against the baseline. Optional method choices include [experiment](references/experiments.md), [inference](references/inference.md), [performance](../performance-optimization/references/performance-mechanisms.md), [architecture](../delivery/references/architecture-and-scale.md) or [async ownership](../delivery/references/async-ownership.md). A missing selected reading blocks the step that relies on it.
2. After each observation record what changed and whether the original decision can now be made. A hypothesis ruled out on the declared workload is a successful finding. If the comparison cannot distinguish the explanations, narrow the claim or name the missing measurement. Evidence of a false premise or conflicting constraints is returned with its scope, not silently repaired. When only an unauthorized action or exhausted resource could advance the question, leave a checkpoint with the baseline, evidence so far, missing input and owner.
3. Return a finding with exact inputs, method, results, uncertainty and the decision they support. When the review condition in the signature applies, bind the independent reviewer before relying on that route. Return the complete conclusion as accepted only after it passes against the underlying observations. Correct confirmed errors and seek a fresh review; if the reviewer or evidence is missing, report the blocked assurance. Do not implement as a side effect. The caller can commission Delivery when the evidence warrants an authorized change. For work across rounds, use [extended investigation](references/extended-investigation.md); for transfer use the [checkpoint guide](../orchestration/references/checkpoint.md).

**Example decision:** a faster isolated kernel that makes the full workload slower rules out shipping it on the stated speed criterion. If the quality oracle is absent, an elapsed-time improvement alone cannot establish a quality-preserving speedup: return that limit and the missing oracle. If a controlled full-task comparison shows a repeatable improvement at the required quality and budget, hand the comparable inputs, the quality check and remaining integration risks to Delivery. Even this result is not a reviewed production change.
