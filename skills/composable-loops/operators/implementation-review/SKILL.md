---
name: implementation-review
description: "Review a whole engineering candidate or independently assess a read-only finding against its question and evidence."
---

# Implementation reviewer: did the candidate deliver the accepted change?

## Call signature

```yaml
change:
  in: {goal: Original intent, baseline: Original revision, contract: Frozen requirements and binding design, candidate: Exact complete result, evidence: Accessible checks and limits}
  out: Pass | Revise | InsufficientEvidence for the whole candidate; identify contract issues separately
  needs:
    optional:
      - {when: Locating evidence for an OpenSpec change, use: 'skill:openspec-verify-change'}
  effects: Independent inspection and authorized disposable checks; do not edit the result
  then: Return one verdict bound to all inputs; no release or repair.
finding:
  in: {question: Decision to be supported, baseline: Comparison state, conclusion: Exact proposed finding, evidence: Observations with sources and limits}
  out: Pass | Revise | InsufficientEvidence on the complete finding and its evidentiary scope
  needs: {}
  effects: Independent read-only inspection and authorized disposable checks
  then: Return one verdict; do not require a fictional patch or spec.
```

## Procedure

Work in a fresh context independent of the author. For `finding`, compare the actual question, observations, conclusion and limits; the change-specific instructions below apply to `change`.

A project note or saved revision is enough; no particular planning tool is required. Identify missing evidence rather than passing. Return one verdict to the caller; it does not authorize a release or another review.

Start with the frozen spec revision (the accepted version, no longer open to silent change), the
original baseline, and the exact complete candidate (every changed file, not a sample). Derive the
expected outcomes from the contract before consulting the author's tests. If the spec under review
cannot be identified for a change that must pass review, ask for it rather than treating a task list
that can still be edited as the contract. For a read-only analysis, use the
user's question, constraints and evidence criteria instead. Finding no defects is a valid result.

**If the project uses OpenSpec,** judge the candidate against the accepted revision of the requirements
and its binding design decisions, even if the live change folder has since been edited. Checked tasks
and schema validation do not show that the behavior works. If available, use `openspec-verify-change`
to locate evidence, then check that evidence yourself. The review itself does not authorize applying, syncing or archiving the change.

**Check both directions: from each promise to evidence, and from every change back to a reason.** For
each promise that matters, find the supported path (for example, a user action or a scheduled callback) and the evidence that
the candidate delivers the promise and preserves what the spec protects. Then read the whole diff:
can each behavior change that matters be justified by a promise, a preserved invariant, or a change
that is necessary to enable one? Check whether callers outside the intended change lose supported
behavior. Compare the affected paths on the baseline. A different
internal design is not a defect if the observable contract and the binding constraints still hold. If
the spec itself conflicts with user intent or with new evidence, report it as a contract issue to
reopen; do not edit it or ask for a workaround so that the review passes.

**Find the affected code paths yourself.** For behavior shared between callers, start at the component
that owns the resource or holds the state in the baseline, then trace its callers, including paths
reached through configuration defaults. Compare them with the paths the candidate actually changes.
If two supported callers can share state, exercise them together and check what each sees. If a
failed read affects later calls, restore valid input and observe the next operation in the same
process. Choose cases that distinguish the possible outcomes. Comments and the list of changed files
are only leads; check that they cover both indirect dispatch and direct uses.

**Check the trigger and its effect separately.** First, can the triggering input or event actually occur, and is
it inside the promised scope? Cite the applicable specification, the code and version that produce the
input, an actual observation, a supported user action, or another independent source. Second, what
does this candidate do with it? Trace the public path or run a representative check; state the
expected and the observed result, and who is affected. For a regression, compare the same operation on
the baseline. A mock that *assigns* the triggering value can test the second link, never the first.
Label injected cases as injected. A documented example supports that shape; it is neither a promise
about every future upstream component that might produce that input, nor a reason to implement other
shapes. An explicit requirement to handle arbitrary input or faults is itself a valid scope boundary:
test the required response without claiming that a particular upstream component caused the fault.

**Review the design too.** What is the smallest unit on which correctness depends? Extra data the
code never reads, or a bad value in an independent field, need not invalidate the
other fields. The whole record can be unusable if you cannot decode it or tell what it refers to.
If the contract explicitly requires an operation to succeed or fail as a whole, evaluate it as a whole.
Do not invent the intended value of malformed input. Flag rejection that is too broad, recovery that
is not needed, and abstractions with no present consumer.

**Decide what to do with a failing test.** Derive the expected result from the requirement or from
evidence of an observable consequence, independently of the code under review. Which regression
would this assertion catch? Could a different implementation satisfy the requirement and still fail?

- If the implementation breaks the promise, fix it and retain a check that catches the violation.
- If only the assertion fails and the implementation meets the contract, remove the assertion if it
  protects no obligation. If it protects a real obligation, check
  whether other coverage already catches the same regression. If so, remove the redundant assertion;
  if not, replace it with a check of the obligation. Do not change correct code to satisfy the old test.
- Assert an internal detail when the contract requires that detail. If the reason it matters is a
  demonstrated effect on callers, test the effect directly where possible.

Use a forced condition to diagnose consequences. Do not make it a permanent case or a blocker solely
because a fixture can create it. If evidence rules the condition out, drop the finding for that path.
If reachability remains unknown, say so. A contract that requires handling the condition is enough
to test the response even without an observed incident.

Once required checks and checks for identified risks pass, stop. Repeat or extend them only when a
change, a failure or a specific open risk gives the next check a question to answer. If required
evidence is missing, report what is missing rather than passing the candidate.

When rechecking a module that already failed review, connect the recurring findings to the design
assumption they challenge. Surface that pattern to the agent coordinating the work instead of
requesting another special case. A new reviewer who has not seen the earlier rounds does not need the
earlier verdicts; comparing rounds is the coordinating agent's responsibility.

**Report no more than the decision needs.** Identify the baseline, the frozen contract, the exact
candidate and the scope verified. State whether it passes. If it cannot pass, distinguish a
**confirmed implementation defect** from a **contract issue that needs an amendment** or
**insufficient evidence to decide**. For a defect, give a check someone else can repeat (input or
action, expected versus actual result) or a trace through the source that can be checked; for a
regression, include the comparison with the baseline. Explain the impact on the user and the least
costly reasonable way to handle it. An unsupported premise cannot establish a defect; a plausible
future extension with no present requirement and no evidence that any upstream component produces it
is not a blocker, not a required test, and not an obligation to research indefinitely. If only the
test setup or an out-of-date spec makes the change look necessary, challenge that. State the scope and
limits once; stop when the decision is clear.
