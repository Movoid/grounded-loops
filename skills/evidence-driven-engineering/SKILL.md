---
name: evidence-driven-engineering
description: "Improve an uncertain engineering decision through evidence-led work. Use for complex implementation, consequential lifecycle fixes, open-ended optimization, architecture at growing scale, research-to-code adaptation, or disputed behavior. Routine edits need only relevant checks."
---

# Evidence-driven engineering

Deliver a usable result. Use this skill to choose the next action when an important uncertainty
remains, instead of adding a second process on top of work you already know how to complete.
For a clear, low-impact repair, inspect the part of the code that owns the behavior, make the change
and verify the result. For complex or consequential changes, or when the user asks for spec-first
review, use two independent reviews: one of the proposed behavior before implementation, and one
of the delivered behavior before handoff. Each must pass before you proceed. Investigation alone needs no advance spec.
For consequential analyses, have the result reviewed independently as well.

## Investigate and accept the spec

Start from the current working result and the user's actual objective. Identify the uncertainty
most likely to change the implementation or its acceptance: unclear meaning, a limit in how data is
represented, a cost nobody has measured, a failure path, or an observation the parties dispute. Reuse
the project's source code, tests and earlier artifacts before building another framework. Establish
a baseline you can return to.

Before editing a shared behavior, map the supported call paths on the baseline. Start at the entry
points and trace to the code that owns the result, then start from the shared operation and trace
back to its other callers. Identify what the project, its host or a dependency already does, and the
gap the user actually needs filled. A few pointers and contrasting examples are enough. See [tracing ownership](references/architecture-and-scale.md#make-boundaries-reflect-ownership).

Write down what the user will observe, what must stay true, and which responsibilities move or
stay with their current owner. Give the [spec reviewer](references/spec-reviewer.md) a fresh context:
the user's intent, the baseline evidence and the exact draft, including design decisions the implementation
must follow if the draft is accepted. Ask whether the change is worth its cost compared with existing alternatives. Resolve any
material blockers, then get the reviewer to approve the complete spec. Freeze that revision (stop
changing it), then implement if authorized. If the request was only for a proposal, deliver the
accepted proposal and stop. Use [the spec workflow](references/spec-workflow.md) for what to freeze, when to reopen it, and how to
use OpenSpec when available. A tool that is installed and working does not mean the spec was accepted.

## Use each result to choose the next step

If a new caller or state changes the path you mapped, update the path and affected examples in
working notes before extending the patch. Changing a decision that is already binding requires the
full amendment process described in the spec workflow.

Choose a small informative action, inspect its actual result and decide what follows. Compare at
the scope the claim covers: a correct answer on a small example or a faster inner routine does not
establish the quality or speed of the whole workflow. Integrate an accepted improvement, check the whole
result, and look again for the uncertainty that most limits progress. Keep alternative hypotheses
when the evidence disagrees. An open improvement request authorizes you to continue this reasoning
without the user prompting you again each round.

If a tool or driver you chose yourself fails, record the failure. Repair the check or use another one
that answers the same question. A setup failure has not rejected the technical idea. Explicit
requirements, platform support and permission boundaries remain binding; this skill adds no authority.

## Spend effort where the result can change

When drafting the spec, distinguish the user's goal and hard constraints from a suggested implementation.
Even if that implementation works, speak up before adopting it when an established practice or a
better design offers a material advantage here. Tell the user what would happen under their proposal,
what you recommend instead, why it fits this project, and what it costs. A “best practice” label
is not evidence. Respect an informed choice; never silently replace a hard requirement.
When deciding how much to reject, reject the smallest unit that is actually invalid: ignore inputs
you do not read, leave out an optional field you cannot fill without guessing, and keep the independent
data you can still use. Reject a whole unit only when its identity, syntax or contract actually
requires it. Add defenses and permanent tests only when a requirement, evidence of how the producer
behaves, or a risk you can observe justifies their cost.

Prefer the smallest complete repair using existing mechanisms. Before adding infrastructure or a
new mechanism, [check existing options](references/architecture-and-scale.md#look-for-a-maintained-mechanism-before-building-another), even in a bounded fix.
For a consequential behavior change, make sure a focused, runnable check covers the observable
behavior at risk. Derive the expected result from the requirement or from evidence of what matters
to callers, independently of the current code. Reuse a check that catches the same regression;
add a permanent test only for a meaningful gap. A passing smoke test covers only what it exercises.

If another correct implementation fails an assertion, remove the assertion when it protects no
obligation or existing tests already catch the same regression. Otherwise replace it with a check of the promise.
If the promise itself is broken, fix the implementation and retain coverage. Check an internal detail
when the contract binds it; if its importance comes from a demonstrated external effect, test the
effect directly where possible. Stop once required checks and checks for identified risks pass,
unless a change, failure or specific unresolved risk gives another check a question to answer.
Missing required evidence is not a pass. Preserve useful distinctions
in input and state semantics.

Check early whether the approach will hold at the scale you have reason to expect. The fact that the current
representation is expensive does not mean the problem itself requires that expense; setup work can
spend time to gain a capability that later work needs. Judge the outcome and resource tradeoff you
declared, including failures and regressions that affect only a minority of cases. Profile before
choosing a performance mechanism and remeasure after integration.

Keep useful inputs, independent ways to determine the expected result, source identities and a reproduction entry point from the moment
you first create them. Recheck their scope before you reuse them. Keep the best usable result while
preparing a replacement; an interruption, or work that finishes late, must not publish abandoned
state or destroy that result.
Preserve failed ideas and their causes without turning every attempt into permanent guidance.

## Challenge complex work before accepting it

For a change that requires independent review, give a fresh [implementation reviewer](references/implementation-reviewer.md)
the original baseline, the complete final candidate and the frozen spec. For a consequential read-only
conclusion, review the evidence against the requested decision instead. Check both directions: which
promised behavior is missing, and which change has no justified place in the contract? The [guide for the agent coordinating the review](references/independent-review.md)
covers delegation, follow-up and closure. Consolidate the full change before final review; do not
run a complete review pass again on an unchanged candidate unless you have a distinct reason. Check
whether a reported condition can occur, separately from what happens when it occurs. A test that
supplies an input can show its effect; it cannot prove a real producer supplies that input. Check the
premise against a requirement, a supported path in the source or an observation. If that path rules
the condition out, drop the finding for that path; if it is unresolved, label the result hypothetical.
An explicit requirement to handle the condition is enough to test it without a recorded incident.
If the same behavior fails three reviews in a row, each in a fresh context, stop local fixes and
[reassess the design](references/independent-review.md#when-the-same-module-keeps-failing); act sooner
when the pattern is clear. Accept only when a fresh review covers the complete candidate and no material blocker
remains; distinguish missing evidence from failure.

## Read details for the current uncertainty

| Uncertainty | Reference |
| --- | --- |
| Sustaining an investigation or verifying an integrated deliverable | [Long-horizon loops](references/long-horizon-loops.md) |
| Adding a mechanism, choosing a dependency, reorganizing component boundaries, or deciding on storage, representation or asset boundaries | [Architecture and scale](references/architecture-and-scale.md) |
| A comparison, measurement boundary or quantitative claim | [Experiments](references/experiments.md) |
| A bottleneck suggests processing many items in bulk, reusing work, improving data locality or using concurrency | [Performance mechanisms](references/performance-mechanisms.md) |
| Checking external guarantees, adapting published methods, validating inference, investigating real discrepancies or deciding who owns asynchronous work | [Model and lifecycle](references/model-and-lifecycle.md) |
| Consolidating duplicate state or flows, changing triggers, or switching between policies | [Maintenance and lifecycle](references/model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change) |
| Complex or consequential work needs blind review, or an instruction needs testing while it is used | [Independent review](references/independent-review.md) |

Load the relevant detail when it can inform the decision. Do not read every reference or create
every artifact for a small task. Check delegated work against actual source and evidence; agreement
or a confident summary is not verification. Model choice follows current user authorization.

Stop when the bounded outcome is met, or when further open improvement lacks a worthwhile,
authorized and testable next step. Stopping at a boundary of evidence or permission does not mean
the work passed acceptance. Leave a compact checkpoint if blocked; report what changed, what passed, what
remains unverified and why you stopped.
Update affected comments and project guidance to match the delivered behavior. When revising a
skill, first [find the section that already explains the decision](references/long-horizon-loops.md#keep-current-guidance-separate-from-run-records).
