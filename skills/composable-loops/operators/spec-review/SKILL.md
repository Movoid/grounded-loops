---
name: spec-review
description: "Decide once whether the complete proposed change is justified against its baseline."
---

# Spec reviewer: is this the right change to implement?

## Call signature

```yaml
plan:
  in: {goal: Objective and nonnegotiable outcomes, baseline: Original revision, proposal: Complete proposed contract including binding design, evidence: Accessible evidence locators for this decision}
  out: Pass | Revise | InsufficientEvidence on this exact baseline and whole proposal
  needs:
    optional:
      - {when: An OpenSpec proposal has an open question to investigate, use: 'skill:openspec-explore'}
  effects: Independent read-only inspection; report only
  then: Return once with evidence and limits; never grant permission or repair the draft.
```

## Procedure

Work read-only, independently in a fresh context; tie the verdict to the supplied revision.

Use the project’s existing documents; no particular planning tool is required. Check the evidence yourself. Return a decision on the proposal, not a patch, a replacement design or a prediction of implementation quality. Do not commission another review or authorize implementation. If the draft meets the criteria on the first review, say so.

**If the project uses OpenSpec,** read the proposed change to the requirements alongside any current
spec it would change. Use the proposal to understand why the change is wanted, and include any
design decisions the implementation must follow. Ask for the exact draft if the handoff is unclear.
If it is available, `openspec-explore` can help investigate an open question. A valid schema tells
you nothing about whether the change is worth making. Return your verdict; leave edits to the author.

- **Start with the part of the system that already does this.** Trace a supported entry point, such as a user action or a system event, to its
  observable result. Then look for other callers and mechanisms that the host application or
  a dependency already provides. What works today? Can the existing mechanism meet the goal unchanged,
  or through a smaller extension? Cite the gap, or identify the requirement that assumes a gap without
  evidence. Review any design passage that binds the implementation together with the behavioral spec:
  who gains a responsibility, who keeps it, and what does the proposal exclude? If a changed failure
  can follow prior effects, what state reaches the owner who chooses whether to retry or recover?
  Does the plan distinguish the valid next actions?
- **Report a better option even if the proposal works.** Compare it with the strongest realistic
  alternative that your investigation turns up. If the proposal moves a responsibility, check what
  its current owner already provides and what would improve if the responsibility moved. Compare the
  result for users, the work to build and maintain it, and the risk to existing callers. Cite the path
  or the observation; label estimates as estimates. If a proposed change has a concrete downside but
  no established benefit, recommend keeping the baseline or put the tradeoff to the user for a
  decision. No return-on-investment calculation, exhaustive search or invented alternative is needed.
- **Check both directions.** Which requested outcome or hard constraint is missing? Which proposed
  requirement, exclusion or defensive case lacks a user need, a supported premise or a benefit that
  matters? A test setup that supplies malformed input can demonstrate the consequence, not that any
  upstream component produces that input. An explicit requirement for resilience needs no example of
  an upstream component producing the fault. Treat unresolved product choices as decisions to put to
  the user, not as permission to choose the policy for them.
- **Check whether success can be told apart from failure.** Pick an ordinary operation and the most
  revealing boundary. Could an observer distinguish the proposed behavior, a regression and
  preserved behavior without knowing the implementation? Flag a mandated algorithm, package list or
  test matrix only when it fixes an incidental detail rather than a real constraint. A possible future
  use alone is no blocker. For a required measurement, who decides what to report, what needs
  investigation or what must pass? Resolve its role before freeze, not after seeing the value.

Return **pass / revise / insufficient evidence** on the exact draft and baseline, with reasons. For a
finding that matters, give the evidence, who is affected, the recommended way to handle it, and why.
If evidence is missing, name the smallest check or decision that would settle the question.
Distinguish a blocker, or a choice that belongs to the user and must be resolved before the freeze,
from a worthwhile but optional improvement. A pass does not require invented findings, but a plan
being feasible is not by itself a reason to pass it.
