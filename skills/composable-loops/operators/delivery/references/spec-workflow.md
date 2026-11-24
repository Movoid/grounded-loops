# From investigation to a frozen spec

Use the project's existing change note, issue or spec as the contract (the accepted specification plus
the constraints that bind the work). If it already answers the question, review that version.
If the spec needs a small change, review the proposed wording against the existing text. Keep one authoritative spec.

## Write down the decision the investigation supports

Explain the difference between today's behavior and success on a supported path, whether a person or the system starts it. Trace the baseline entry point to the component
that owns the behavior. From that component, look back for other affected callers. Name what those mechanisms already provide and which gap remains.
If a supported failure can follow earlier effects, trace past the first error return to the owner who chooses recovery. What state does that owner see? Which actions remain valid, and which would repeat, lose or expose prior work? Follow different recovery policies separately.

Keep the user's outcome and hard constraints separate from assumptions and from suggested mechanisms.
A reading of the source, or a small throwaway experiment, can settle an assumption before review; keep
such experiments out of the deliverable. Do not start a production patch or prescribe an internal test
layout.

Even when the user's suggested approach works, explain a materially better option before adopting the suggestion. Show what each would do here, the evidence and cost, and which you recommend. Respect the user's informed choice and hard constraints.

State the observable change and the important behavior to preserve. Include only exclusions that
settle a real boundary, and examples that distinguish success from today's behavior. Specify who
remains responsible for each decision and how a caller can tell the rule was followed. Before moving
or duplicating a responsibility, show what is missing or costly in the current arrangement. A prototype
can show the alternative works; it cannot establish that a replacement is needed. Settle the
decisions about scope, compatibility, ownership and risk that matter before
freezing. If a decision that binds the implementation is in a design document, include that passage in
the same review; avoid duplicating it. Leave interchangeable mechanisms and task sequencing to design
and planning. Ask about ambiguities that matter after checking the available evidence. Label a minor
assumption rather than blocking on it.

Before submitting even a plan-only proposal, give each required performance or quality measurement a role and a decision owner. Is the result reported, does it trigger investigation, or must it satisfy an acceptance bound? Settle any binding criterion before seeing the result. Reporting alone needs no invented threshold.

## Freeze the accepted behavior, not the algorithm

Freezing means recording the accepted text as a fixed revision; any change to a term that binds the work goes through
the amendment procedure below. Record the spec review decision, the baseline it covers, and a
retrievable copy or revision of the accepted text. A file in version control or a saved snapshot is
enough. If the contract is spread over existing artifacts, identify which passages bind the work.
If a new caller or state changes the supported paths, update the path map and affected examples in working notes before extending the patch.
While implementing, update only task completion marks in the accepted planning artifacts. Keep test
evidence and working design notes separately. Changing what a task means, moving an acceptance threshold or dropping a scenario is not
progress tracking.

If another helper satisfies the same contract, use it and verify the same outcome. Never edit the
accepted revision in place to change a term that binds the work, even if a typical output looks
identical. If new evidence calls such a term into question, pause the affected implementation.
Preserve the old revision; show the evidence, the proposed change, the affected scenarios, and which
earlier checks or work no longer apply. Resolve any change in scope or tradeoff that belongs to the
user with the user. For every amendment, obtain a fresh independent pass on the complete successor
(including the design passages that bind it), then freeze it before resuming. A failing candidate is
not evidence that the requirement should be relaxed. Conversely, a mistake frozen into the spec is not
a reason to ship a workaround.

## Use OpenSpec optionally, when the project already uses it

Choose an OpenSpec operation from the requested decision, the artifacts already present and the authority granted. A complete existing draft can go directly to review; its presence neither requests implementation nor authorizes archiving. Use the matching installed skill for the operation selected. Read its
current instructions and follow the project's schema, the dependencies between artifacts, and the
limits on what you may do without asking:

- **Investigate:** use `openspec-explore` to trace behavior you are unsure about or to clarify a
  boundary.
- **Plan:** start a new change with `openspec-new-change`; use `openspec-continue-change` when the
  request is to complete missing artifacts in an existing change. Stop when
  the behavioral spec and the design decisions that bind it are ready for independent review. Drafting
  the whole change with `openspec-propose` does not count as accepting the spec.
- **Build or amend:** use `openspec-apply-change` for authorized implementation after the spec has
  passed review. If the contract must change, use `openspec-update-change` for the agreed amendment,
  and have the replacement revision independently reviewed before resuming.
- **Verify or close:** `openspec-verify-change` can supply evidence for the final reviewer, but that
  evidence is advisory, not decisive. Use `openspec-sync-specs` or `openspec-archive-change` only
  when the corresponding project action is authorized. Schema validation and checked tasks do not
  establish independent acceptance.

These are selectable operations, not a required sequence. If an operation selects an ordinary Skill, bind that exact stage dependency; if missing, return its name, blocked operation and required assurance. An explicit matching replacement must be checked and bound before retry. Existing project notes are an alternative planning route only when the task permits that route; never silently substitute them for a required Skill or required OpenSpec operation. Do not install tools, initialize a project or maintain a parallel spec just for these checkpoints.
