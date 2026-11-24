---
name: orchestration
description: "Compose the next bounded assignments and integrate their results against a shared goal."
---

# Orchestration

## Call signature

```yaml
outcome:
  in: {goal: Parent outcome and invariants, baseline: Identified starting state or evidence, acceptance: Evidence and assurance required at the combined boundary}
  optional:
    resume: Current plan revision, active owners and their inputs, accepted results, review and retry history, and outstanding resource reservations (or locators for those records); omit to start fresh
  out: Combined result and assurance tied to actual inputs and target; or scoped checkpoint or evidenced conflict
  needs:
    required:
      - {when: Creating a checkpoint or resuming or transferring checkpointed work, use: file:references/checkpoint.md}
      - {when: Dispatching a chosen child, use: 'loop:$child'}
      - {when: Joining changes, use: 'loop:integration-review#combination'}
      - {when: Owning a change that requires whole-change review, use: file:../delivery/references/review-coordination.md}
      - {when: Freezing or amending the binding plan for that change, use: file:../delivery/references/spec-workflow.md}
      - {when: A whole-plan gate is due, use: 'loop:spec-review#plan'}
      - {when: A whole-candidate gate is due, use: 'loop:implementation-review#change'}
      - {when: The common read-only review policy applies to the combined finding and it lacks a matching independent pass, use: 'loop:implementation-review#finding'}
  effects: Bounded delegated work and isolated trials; only a separately authorized owner may write the shared target
  then: Choose the next bounded operation from evidence; return only at the assigned assurance. No path bypasses required whole-change gates.
```

## Procedure

Bind `$child` only once the next verifiable subproblem is known. For interruption or transfer, use [checkpoint and reconcile](references/checkpoint.md). A reservation is capacity still held by another job, not permission to use it. On resume, subtract still-held reservations from the available budget before dispatch. If a reservation's status would change the decision, resolve it or checkpoint rather than assuming it was released.

**Return:** the combined result that meets the assigned promise, with component identities, evidence at the combined boundary, review scope and outstanding limits. An authorized publication is a separate effect; identify the actual resulting target if it occurred. Keep experiments and trial integrations isolated. Do not issue competing writes to a shared target.

## Build only the part of the graph you need now

    if the common assurance policy requires reviewed delivery: obtain the applicable whole-plan pass before dispatching implementation
    while the parent outcome lacks its required evidence:
        if no justified next action fits authority or remaining resources: checkpoint
        compare a direct action with calling a child or splitting a narrower question
        bind each ready call to the inputs it actually consumes; record owner and plan version
        dispatch only independent ready work in parallel; collect a result or account for a failed dispatch
        match the result against that assignment, then update affected dependencies
        if joining changes: trial the exact combination and call an independent Integration Review
        if the combined finding requires independent review: obtain a verdict on that finding, not its components alone
        if reviewed delivery is required and the whole candidate is ready: obtain the required independent whole-candidate verdict
        if whole-candidate review requires revision: apply the coordinator guide's direction gate before assigning another repair
    return the identified, verified result within the caller's authority

Stop splitting as soon as an authorized worker can perform and check a bounded action. A selected child can deliver a change, investigate a question, or recursively coordinate a narrower assignment; never recurse on the same unresolved problem with no new information or budget. Decide the next fragment from the returned evidence, not a predetermined list of stages. A completed worker does not certify its siblings' interaction.

Track whole-candidate findings by module or behavior, across assignments and owners. Apply [the whole-change direction rule](../delivery/references/review-coordination.md#when-the-same-module-keeps-failing) before another local repair: three consecutive fresh whole reviews rejecting the same module or behavior, or an earlier verified common cause, require reassessment. A success unrelated to that behavior does not interrupt the sequence. This is separate from the per-assignment retry rule below.

- **Local defect:** send the violated term and reproduction to its owner. Count distinct successive independently failed attempts at *that assignment*, even if none reached a reviewer; only success on that assignment resets the sequence. At three, or earlier on verified common cause, the parent must stop before redispatch: compare the failures, test the assignment's premise, scope, ownership and dependency edges. Record why to keep the division with a different implementation, change it and invalidate affected work, or escalate. A rejection, notification and timeout about one attempt do not make three failures. A sound negative finding counts as a result, not a failed attempt.
- **Premise conflict:** inspect the counterexample. If the parent owns the premise, update the plan, notify actual consumers, cancel or supersede affected work, and recheck their results. If required constraints conflict, return the bounded conflict to the caller. An inconclusive result or lost worker proves neither. Account for resources and cleanup even when a result is obsolete.
- **Shared target:** one authorized owner serializes writes. Immediately before applying an accepted combination, check that target, inputs and relevant invariants still match the review. If the target moved, rebuild and verify the affected combination on the actual target and obtain an applicable independent integration verdict. When there is no authority to publish, return the candidate and evidence instead.

## Two traces

**A, B → X.** On the accepted plan, A and B start independently on base v0 and return isolated candidates. Keep A when it finishes first; leave B running. Once both are ready, start X on their combined result. X's executor calls a smaller Orchestration: “With two read-only checks on v0, does the registration order A assumes survive reload?” That child compares an initial registration with a reload, stops splitting once both observations are available, and returns the two traces showing opposite orders. It cannot redefine A's interface.

X sends that counterexample to the parent, which owns the dependency. If the parent can revise the internal interface within the frozen contract, it notifies A and X, supersedes the old X attempt, and keeps independent B; if a binding term must change, it pauses for amendment instead. A late X candidate computed against the old interface is recorded and cleaned up, not merged. Rebuild X from the corrected A and unchanged B. Check combined behavior on v0 and give the task, invariants, candidate set, target and integration evidence to a fresh integration reviewer. A move to v1 calls for an applicable verdict on v1 before publication.

**Optimize an end-to-end operation.** No trustworthy baseline? Call Investigation for measurement first. If the proposed optimization makes the complete workload slower, return or retain that negative finding; choose a different hypothesis only if it can change the decision. If a repeatable gain survives the required quality and cost checks, bind those conditions to a Delivery call. If three separately dispatched measurements instead cannot produce their promised timing because the chosen boundary is unobservable, reassess the assignment before a fourth dispatch; three copies of one failed log warrant only one entry.
