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

## Give enough context for independence

Supply the requirements and facts needed to derive expected behavior. During the first pass,
withhold the author's preferred diagnosis, confidence and reassuring test summary. Do not withhold
relevant constraints, public contracts or known input semantics. Add rationale after independent
analysis if it helps reconcile findings.

```text
Review question and acceptance conditions:
Required behavior, constraints and permission boundaries:
Exact source snapshot, interfaces and relevant files:
Raw evidence and verification entry points:
Read/write scope, output location and permitted tools:
Return source locations, triggers, expected/observed behavior,
impact, reproductions, inspected identity and remaining questions.
```

Ask for concrete counterexamples across normal, boundary, interrupted and resumed behavior. A
reviewer can discover a test-driver defect or an assumption problem outside the suspected code.
Label each finding as demonstrated, supported concern or unresolved; ask what evidence would
settle it. Do not add speculative fixes for every unverified concern.

## Reconcile

Inspect returned artifacts, resolve disagreement against the same source and reproduce material
findings. Repair causes through existing mechanisms with focused regressions. After substantial
corrections, independently check the failure and adjacent risks. Keep dispositions (fixed, rejected
with evidence, deferred or unresolved); another pass needs a concrete question rather than reassurance.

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
