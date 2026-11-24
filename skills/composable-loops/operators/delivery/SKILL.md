---
name: delivery
description: "Deliver an independently reviewed plan or complete candidate against a named engineering baseline."
---

# Delivery

## Call signature

```yaml
reviewed-plan:
  in: {goal: Intended observable outcome and constraints, baseline: Exact starting state including existing work}
  optional:
    accepted_plan: Frozen complete proposal plus independent verdict; omit to draft and review
    source_evidence: Accessible locators for existing observations; if omitted gather the evidence needed from the baseline
  out: ReviewedPlan with exact binding revision, independent pass, supporting evidence and limits
  needs:
    required:
      - file:references/spec-workflow.md
      - file:references/review-coordination.md
      - {when: Plan or amendment lacks an applicable independent pass, use: 'loop:spec-review#plan'}
      - {when: A specific OpenSpec skill is selected for this stage, use: 'skill:$stage'}
      - {when: Preparing the plan requires producing a new performance or quality comparison, use: 'loop:investigation#finding'}
  effects: Authorized planning artifacts only; no implementation
  then: Return after the complete plan passes even if code writes are allowed
reviewed-change:
  in: {goal: Intended observable outcome and constraints, baseline: Exact starting state including existing work}
  optional:
    accepted_plan: Frozen complete proposal plus independent verdict; omit to draft and review
    source_evidence: Accessible locators for existing observations; if omitted gather the evidence needed from the baseline
  out: ReviewedChange with baseline, exact candidate, both passes, candidate checks and limits; or ReviewedPlan with supporting evidence, limits and outstanding implementation grant
  needs:
    required:
      - file:references/spec-workflow.md
      - file:references/review-coordination.md
      - {when: Plan or amendment lacks an applicable independent pass, use: 'loop:spec-review#plan'}
      - {when: A specific OpenSpec skill is selected for this stage, use: 'skill:$stage'}
      - {when: The current planning or authorized verification step requires producing a new performance or quality comparison, use: 'loop:investigation#finding'}
      - {when: Implementing the change is authorized, use: file:references/check-the-change.md}
      - {when: Verifying an iterative deliverable, use: file:references/iterative-delivery.md}
      - {when: Implementing the change is authorized, use: 'loop:implementation-review#change'}
  effects: Authorized plan and scoped implementation writes; no release
  then: After applicable plan pass proceed if authorized; otherwise return the reviewed plan and needed grant. Return ReviewedChange only after whole-candidate pass.
```

## Procedure

Use the stage guides declared above. Bind `$stage` to the ordinary Skill for the selected OpenSpec operation (see the spec workflow); it is not a dependency of unrelated stages. Delivery assembles each reviewer’s required `evidence` argument. For the plan, supply accessible observations of baseline behavior and the gap. For the candidate, supply checks on that exact revision, their inputs, outcomes and limits. The caller need not bring checks that do not exist at entry. Obtain essential evidence within scope or name the missing input and the verdict it blocks. Send the reviewer its entry, the common core and decision-specific materials, without earlier verdicts or advocacy.

When a step needs a measured comparison, first check whether the available evidence covers its inputs, revision and decision. If it does, reuse it. Otherwise bind `investigation#finding` with the comparison question, baseline and evidence criterion. Select its [experiment method](../investigation/references/experiments.md) and resolve the method’s active prerequisites before measuring. If any required binding is missing, name what would unblock the comparison. A plan can specify a future measurement without running it; a finding never substitutes for whole-change acceptance.

    inspect baseline and existing owner; compare alternatives; write the observable promise
    while the whole plan lacks a clean applicable Spec Review pass:
        call Spec Review on intent, original baseline, complete binding proposal and its evidence
        if Revise: verify findings; resolve material choices; revise the whole proposal as needed
        if undecidable: obtain the missing evidence within scope or return blocked
    record exact accepted revision; if proposal-only: return ReviewedPlan
    if implementation is not authorized: return plan and identify permission needed
    implement within the frozen contract; check the delivered behavior
    while the exact whole candidate lacks a clean final Implementation Review pass:
        call Implementation Review on intent, original baseline, frozen contract, exact candidate and its checks
        if contract premise contradicted: pause affected work and consider an amendment
        if confirmed defect: check the scoped retry history before another local repair
        if undecidable: obtain required evidence within scope or return blocked
    return ReviewedChange(base, exact candidate, both review identities, checks, limits)

The loop exits only on an applicable pass; a reviewer returning **Revise** has completed its own job. A dispatch failure, a conditional pass with a blocker, a focused recheck and a stale pass cannot open a gate. For a material revision give a fresh context the whole new revision, not just the correction. A reviewed plan supplied by a caller can satisfy the first gate if its independent verdict covers the same goal, constraints, baseline and complete binding revision; verify identity and coverage before reusing it. A patch made with the plan gate skipped has weaker assurance; never return it as ReviewedChange or substitute it where both assurances are required.

Spec Review asks whether the proposed change is justified, not just feasible. Freeze accepted terms; task checkmarks and separate working notes can change. Update the path map before extending the patch to a newly discovered caller. Implementation Review checks the exact complete candidate from the original baseline, in a new context independent of its authors. Verify reported premises, effects and materiality. Fix an isolated implementation error under a sound contract. After three consecutive fresh rejections of the same module or behavior — or earlier if a common cause is verified — follow [the whole-change direction rule](references/review-coordination.md#when-the-same-module-keeps-failing) before another patch. Record why another approach, or keeping this one, addresses the evidence. That decision does not by itself change the contract or the verdict.

If evidence challenges a binding term, preserve the old contract, identify affected checks/work and the proposed successor, resolve user-owned choices, and require a fresh full spec pass and freeze before resuming affected implementation. Do not relax the spec merely because a patch failed. If the original goal has contradictory hard requirements, return the demonstrated conflict and its scope; an exhausted implementation effort only supports a checkpoint. For each required measurement, identify the candidate and conditions, report the result and say which decision it supports under the frozen plan. Name the owner of any unresolved tradeoff. Hand off evidence, limits and remaining risks. Acceptance does not merge, release or grant permission.

Further reading on design and ownership: [architecture and scale](references/architecture-and-scale.md) or [asynchronous ownership](references/async-ownership.md). For an iterative deliverable bind and follow [handoff and stop criteria](references/iterative-delivery.md).
