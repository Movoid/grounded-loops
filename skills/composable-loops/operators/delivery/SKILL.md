---
name: delivery
description: "Deliver an independently reviewed plan or complete candidate against a named engineering baseline."
---

# Delivery

## Call signature

```yaml
reviewed-plan:
  in: {goal: Intended observable outcome and constraints, baseline: Exact starting state including existing work}
  optional: {accepted_plan: Frozen complete proposal plus independent verdict; omit to draft and review}
  out: ReviewedPlan with exact binding revision and independent pass
  needs:
    required:
      - file:references/spec-workflow.md
      - file:references/review-coordination.md
      - {when: Plan or amendment lacks an applicable independent pass, use: 'loop:spec-review#plan'}
      - {when: A specific OpenSpec skill is selected for this stage, use: 'skill:$stage'}
  effects: Authorized planning artifacts only; no implementation
  then: Return after the complete plan passes even if code writes are allowed
reviewed-change:
  in: {goal: Intended observable outcome and constraints, baseline: Exact starting state including existing work}
  optional: {accepted_plan: Frozen complete proposal plus independent verdict; omit to draft and review}
  out: ReviewedChange with baseline + exact candidate + both independent passes; or ReviewedPlan with outstanding implementation grant
  needs:
    required:
      - file:references/spec-workflow.md
      - file:references/review-coordination.md
      - {when: Plan or amendment lacks an applicable independent pass, use: 'loop:spec-review#plan'}
      - {when: A specific OpenSpec skill is selected for this stage, use: 'skill:$stage'}
      - {when: Implementing the change is authorized, use: file:references/check-the-change.md}
      - {when: Implementing the change is authorized, use: 'loop:implementation-review#change'}
  effects: Authorized plan and scoped implementation writes; no release
  then: After applicable plan pass proceed if authorized; otherwise return the reviewed plan and needed grant. Return ReviewedChange only after whole-candidate pass.
```

## Procedure

Use the stage guides declared above. Bind `$stage` to the ordinary Skill for the selected OpenSpec operation (see the spec workflow); it is not a dependency of unrelated stages. Send each reviewer only the common core, its selected entry and decision evidence.

    inspect baseline and existing owner; compare alternatives; write the observable promise
    while the whole plan lacks a clean applicable Spec Review pass:
        call Spec Review on intent, original baseline, complete proposal and binding design
        if Revise: verify findings; resolve material choices; revise the whole proposal as needed
        if undecidable: obtain the missing evidence within scope or return blocked
    record exact accepted revision; if proposal-only: return ReviewedPlan
    if implementation is not authorized: return plan and identify permission needed
    implement within the frozen contract; check the delivered behavior
    while the exact whole candidate lacks a clean final Implementation Review pass:
        call Implementation Review on original baseline, frozen contract and complete candidate
        if contract premise contradicted: pause affected work and consider an amendment
        if confirmed defect: apply the direction gate below before another local repair
        if undecidable: obtain required evidence within scope or return blocked
    return ReviewedChange(base, exact candidate, both review identities, checks, limits)

The loop exits only on an applicable pass; a reviewer returning **Revise** has completed its own job. A dispatch failure, a conditional pass with a blocker, a focused recheck and a stale pass cannot open a gate. For a material revision give a fresh context the whole new revision, not just the correction. A reviewed plan supplied by a caller can satisfy the first gate if its independent verdict covers the same goal, constraints, baseline and complete binding revision; verify identity and coverage before reusing it. A patch made with the plan gate skipped has weaker assurance; never return it as ReviewedChange or substitute it where both assurances are required.

Spec Review asks whether the proposed change is justified, not just feasible. Freeze accepted terms; task checkmarks and separate working notes can change. Update the path map before extending the patch to a newly discovered caller. Implementation Review checks the exact complete candidate from the original baseline, in a new context independent of its authors. Verify reported premises, effects and materiality. Fix an isolated implementation error under a sound contract. If the same module **or behavior** fails three successive fresh implementation reviews, or the shared cause is already clear, coordinator and implementer must reassess the implementation direction **before another patch**. Record why another approach or keeping this one addresses the evidence. This decision alone changes neither contract nor verdict.

If evidence challenges a binding term, preserve the old contract, identify affected checks/work and the proposed successor, resolve user-owned choices, and require a fresh full spec pass and freeze before resuming affected implementation. Do not relax the spec merely because a patch failed. If the original goal has contradictory hard requirements, return the demonstrated conflict and its scope; an exhausted implementation effort only supports a checkpoint. Hand off exact evidence, limits, unresolved risks and ownership. Acceptance does not merge, release or grant permission.

For design and ownership questions use [architecture and scale](references/architecture-and-scale.md) or [asynchronous ownership](references/async-ownership.md). For an iterative deliverable follow [handoff and stop criteria](references/iterative-delivery.md).
