---
name: evidence-driven-engineering
description: "Improve an uncertain engineering decision through evidence-led work. Use for complex implementation, consequential lifecycle fixes, open-ended optimization, architecture at growing scale, research-to-code adaptation, or disputed behavior. Routine edits need only relevant checks."
---

# Evidence-driven engineering

Deliver a usable result. Use this skill to choose the next action when important uncertainty
remains, rather than adding a second process around work you already know how to complete.
For a clear bounded repair, make the complete change, verify it and finish.
Bounded scope alone does not make a risky change routine; apply the review gate below when warranted.

## Keep an evidence-linked loop

Start from the current working result and the user's actual objective. Identify the uncertainty
most likely to change the implementation or its acceptance: missing semantics, a representation
limit, an unmeasured cost, a failure path or a disputed observation. Reuse the project's source,
tests and earlier assets before building another framework. Establish a recoverable baseline.

Choose a small informative action, inspect its actual result and decide what follows. Compare
at the scope being claimed; a correct small oracle or faster kernel does not establish a complete
workflow's quality or speed. Integrate an accepted improvement, check the resulting whole and
look again for the limiting uncertainty. Keep alternative hypotheses when the evidence disagrees.
An open improvement request authorizes continuing this reasoning without another hint each round.

If a self-chosen tool or driver fails, preserve what happened and recover an equivalent check of
the same question. A setup failure has not rejected the technical idea. Explicit requirements,
platform support and permission boundaries remain binding; this skill adds no authority.

## Spend effort where the result can change

Read the affected implementation through its callers, state transitions and publication point.
Prefer the smallest complete repair using existing mechanisms. Before adding infrastructure or a
new mechanism, [check existing options](references/architecture-and-scale.md#look-for-a-maintained-mechanism-before-building-another), even in a bounded fix.
For a consequential behavior change, leave a focused runnable regression for the public risk you changed: inherited smoke
tests only cover what they actually exercise. Use independently expected behavior, not assertions
that mirror the new implementation. Preserve useful distinctions in input and state semantics.

Check credible scale early. An expensive current representation is not a lower bound on the
problem; initialization can trade time for a capability that later work needs. Judge the declared
outcome and resource tradeoff, including failures and minority regressions. Profile before choosing
a performance mechanism and remeasure after integration.

Retain useful inputs, oracles, source identities and a reproduction entrypoint from their first
creation. Revalidate their scope before reuse. Keep the best usable result while preparing a
replacement; interruption and late work must not publish abandoned state or destroy that result.
Preserve failed ideas and their causes without turning every attempt into permanent guidance.

## Challenge complex work before accepting it

For complex or consequential engineering work, use [adversarial blind review](references/independent-review.md)
with a newly started subagent, when authorized and available. This covers read-only findings and
recommendations as well as implementation. Do not fork the work conversation or disclose its
diagnosis and decisions. Verify reports against reachable behavior and the actual contract before
fixing them. After each fix, resume the same reviewer by default to verify it and continue the review;
keep that session through further fixes. Reused sessions do not count as fresh blind passes.
Acceptance requires at least one fresh blind reviewer on the final result and no unresolved
material blocker. After code first passes a clean-context acceptance review, [reassess the whole change and obtain fresh acceptance](references/independent-review.md#consolidate-after-the-first-clean-pass)
before closing. Report review status separately from acceptance: if the gate is unmet, mark the
result provisional and say which acceptance requirement remains unmet.

## Read details for the current uncertainty

| Uncertainty | Reference |
| --- | --- |
| Sustaining an investigation or verifying an integrated deliverable | [Long-horizon loops](references/long-horizon-loops.md) |
| Adding a mechanism, choosing a dependency, reorganizing component boundaries, or deciding on storage, representation or asset boundaries | [Architecture and scale](references/architecture-and-scale.md) |
| A comparison, measurement boundary or quantitative claim | [Experiments](references/experiments.md) |
| A bottleneck suggests bulk work, reuse, locality or concurrency | [Performance mechanisms](references/performance-mechanisms.md) |
| Checking external guarantees, adapting published methods, validating inference, investigating real discrepancies or managing async ownership | [Model and lifecycle](references/model-and-lifecycle.md) |
| Consolidating duplicate state or flows, changing triggers, or switching between policies | [Maintenance and lifecycle](references/model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change) |
| Complex or consequential work needs blind review, or an instruction needs testing in use | [Independent review](references/independent-review.md) |

Load the relevant detail when it can inform the decision. Do not read every reference or create
every artifact for a small task. Check delegated work against actual source and evidence; agreement
or a confident summary is not verification. Model choice follows current user authorization.

Stop when the bounded outcome is met, or when further open improvement lacks a worthwhile,
authorized and testable next step. Stopping at an evidence or permission boundary does not mean
acceptance passed. Leave a compact checkpoint if blocked; report what changed, what passed, what
remains unverified and why you stopped.
Update affected comments and project guidance to match the delivered behavior; preserve useful
decisions and reproduction instructions without accumulating obsolete narratives.
