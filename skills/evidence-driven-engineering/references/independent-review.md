# Independent review and forward tests

Read this when delegating a substantive review or validating a skill through use. Match the scope
to the decision; avoid creating reviews that have no distinct question or deliverable.

## Choose what to delegate and to whom

Delegate a bounded uncertainty or deliverable that can proceed independently and be checked. Small
implementations with explicit interfaces, focused regression tests, evidence collection and scoped
documentation are suitable starting points. Keep tightly coupled architecture choices, experiment
validity, failure reconciliation and acceptance with an integrator who understands the whole task.
Delegate those too only when their context, authority and verification are sufficient. A subagent's
confidence or apparent seniority never transfers the integrating agent's responsibility.

Do not override the default model unless the user explicitly names a model or offers selectable
models/capability tiers. A model directory or a skill recommendation creates no such permission.
When choices are authorized, discover the exact available identifiers through the proper interface;
do not guess names or variants. Do not hardcode model brands into a reusable workflow. Instructions
about data and delegation still apply independently of model choice.

Use observed task performance and the user's constraints, not a universal ranking. When the user
offers a cheaper/faster but less capable tier, give it narrower file ownership, explicit invariants
and an inexpensive verification path. Reserve a costlier/more capable option for ambiguity or
consequential reasoning when justified and authorized. Speed/cost claims need actual data; tiers are
assumptions until observed. A narrow successful assignment does not establish broad capability.

Before dispatch, specify goal, exact inputs, output format/path, write ownership, constraints,
resource/time envelope and completion evidence. Provide necessary context without the intended
answer. Require actual code/tests or evidence artifacts when the task needs them, not only a prose
summary. Keep shared source writes and competing timing jobs serialized. Parallel delegation should
save critical-path work rather than multiply reviews with the same question.

On return, inspect the artifact against the contract. If failures reveal a missing brief or fixture,
repair that cause; if they show a capability limit, shrink the assignment, take over, or escalate
within the already authorized choices. Avoid repeated vague correction loops. A setup timeout is
not a model ranking. Fresh agents and different models can share blind spots, so retain independent
oracles and direct verification even when all reviewers agree.

## Start blind; give the reviewer the contract

For complex or consequential work, use a fresh subagent to challenge the candidate and iterate on
verified findings. Start a new session with no author work or prior review conversation. Do not
fork, resume or seed it with a summary of that conversation. Supply actual requirements, input
semantics, documented scope limits and the exact candidate snapshot. Keep implementation logs,
previous review outputs, the author's diagnosis and rationale, and the preferred verdict out of the
review inputs; use an isolated snapshot if shared materials expose them. A neutral contract or
baseline is appropriate when a compatibility claim requires it. Do not pass disputed assumptions
off as scope limits.

```text
Review question and acceptance conditions:
Required behavior, constraints and permission boundaries:
Exact source snapshot, interfaces and relevant files:
Raw evidence and verification entry points:
Read/write scope, output location and permitted tools:
Return the inspected identity and scope, source locations, applicable contract,
reachable trigger, expected/observed behavior, impact and reproduction or evidence chain.
```

Ask reviewers to try to falsify the claimed behavior, including at relevant boundaries, failure and
recovery transitions. They can challenge the model, fixture, driver or interpretation as well as the
implementation. Do not require a finding or a favorable verdict; a clean result covers only the
inspected scope, not untested behavior.

## Require a reachable trigger and check the finding

Reproduce where possible on the relevant implementation and inputs. Include the commands or test,
initial state, triggering sequence, and actual result. When execution is unavailable, provide a
traceable evidence chain from a valid entry through the guards and state transitions to the failure.
For timing or concurrency claims, show why the assumed event order can occur under the real thread,
queue and atomicity rules. “If A happens, B breaks” is not a defect report unless A is reachable.
State any missing link and classify it as an unverified concern rather than a confirmed defect.

The orchestrator checks reachability, the required behavior and impact on the same snapshot, and
decides whether a fix is warranted; a failed reproduction calls for investigating the mismatch.
Distinguish a confirmed defect from intended behavior, a known limitation, a driver/model error or a
decision for the user. Do not silently turn an expected limitation into a new requirement. Repair
verified defects that matter to acceptance, add a focused regression where practical, and record the
disposition. Tell the user about relevant limitations, unresolved material risks and tradeoffs that
need their decision.

## Follow up on fixes; accept from fresh context

After the implementer fixes a verified finding, resume the reviewer who reported it in the same
session. Ask them to verify the fix and continue reviewing the affected scope. If they find more
issues, verify and fix them as needed, then return to that same reviewer. Reuse is the default for
this loop: do not launch a new reviewer after every fix just to satisfy the closing gate. If the
original session cannot continue, replace it as needed; treat that work as follow-up, not blind
acceptance. A resumed session is never a fresh blind pass.

Once the fix-and-follow-up loop converges, use a clean session for the next independent acceptance
pass. Before closing complex or consequential work, run the relevant final checks and obtain at
least one blind review of the final substantive result from a newly started subagent with no author
work or prior review context. For an analysis or recommendation, supply the
final evidence and claims to verify, withhold prior deliberation and verdicts, and require the
reviewer to derive the conclusion from the evidence. Use the same neutral brief rules. Reconcile
material findings; a material revision invalidates acceptance of the older snapshot and needs a
fresh final pass. Except for the post-loop consolidation gate below, an unchanged, fully inspected
result can use its existing fresh pass. Do not add rounds for reassurance once all applicable gates
are met. If fresh review is unavailable or unauthorized, do the permitted checks and report the gate
as unmet and the result as provisional. Do not treat local checks or a resumed reviewer as a
substitute for fresh acceptance.

## Consolidate after the first clean pass

After the candidate passes its first clean-context acceptance review with no material blockers,
keep it recoverable and step back. Inspect the full diff from the task baseline
and its affected boundaries, not just the latest fixes. Look for patches that make sense alone but together leak
implementation details across abstractions or make the logic and structure harder to follow.
For state and lifecycle changes, see
[Consolidate state and trigger work on change](model-and-lifecycle.md#consolidate-state-and-trigger-work-on-change).
Compare ownership, transitions and exit behavior before merging apparently duplicate state or paths.
Simplify where it improves the design while preserving verified behavior and constraints. Stay
within scope; record a reason to keep the design unchanged rather than manufacture a refactor.

Run the relevant integrated checks and submit the resulting candidate to at least one different,
fresh blind reviewer for final acceptance, even if the consolidation pass makes no edits. Ask
them to assess the whole change for both correctness and structure, without the previous verdicts
or the author's preferred design. Resolve material findings before closing; apply the same fresh
acceptance rule to any subsequent material revision.

## Test behavior rather than rehearsal

Match effort to the change and user's budget. Lightweight structure/source review can suffice for
routine instruction edits; label it accordingly. Preserve earlier evidence rather than repeat an
unaffected suite. A comprehension answer tests explanation; an artifact-producing task tests use.

When validating instructions, give executors realistic requests and raw artifacts. Ask them to
complete the work within a bounded local environment. Preserve the resulting files and actual
verification. Keep intended answers and grading criteria outside their context. Avoid teaching the
failure in the prompt unless the real user request would contain that information.

Use separate executors for baseline and revised instructions. Keep their task text, input identities,
tool access and side-effect scope equivalent. Snapshot the instructions and conditionally loaded
references. Worklogs are useful but self-reported; retain execution transcripts when the harness
exposes them. Do not invent timing or token counts missing from the harness.

Choose the comparison that answers the question: Skill versus no Skill measures availability of
the workflow; old versus new measures a revision. Do not substitute one for the other. Keep shared
tooling and task instructions symmetric, record any ambient instructions that remain, and distinguish
the frozen tested version from later additions. A lightweight short task can expose a loop behavior
or instruction defect; it cannot establish long-horizon reliability or nearly unlimited iteration.

Give graders observable criteria and require evidence from artifacts. Deterministic checks can
validate calculations or run a public contract against repaired code. Qualitative review can assess
whether the conclusion matches the user's actual objective. A file merely existing or repeating a
preferred phrase is a weak assertion.

For blind comparisons, label outputs A/B and keep the version mapping outside reviewer context.
Ask which output better completes the task, with concrete evidence, and permit a tie. Freeze criteria
before seeing outputs where practical. If both pass, record that; do not force a winner to justify
the revision. Inspect untested requirements and the execution cost as available before claiming
improvement.

When evaluating whether a skill helps the model, include cases where its extra workflow should stay
mostly inactive. Look for constraints that suppress a good direct solution, unnecessary tool/process
cost and worse final outcomes, not just better records. Define benefit from each user's objective,
including capability at scale where relevant. A few selected tasks cannot establish improvement on
most tasks; broaden independent task coverage before making that claim. Do not tune repeatedly on
the same losing example and call the resulting development success a general regression guarantee.

For loop behavior, inspect evidence-linked next decisions, an accepted version, integrated checks
and a justified stop; round counts and elaborate records are not success measures. Short tasks cannot
establish hours of unattended reliability. Audit comments and notes against actual implementation
and raw evidence; preserve the distinction between observed actions and self-reported worklogs.
