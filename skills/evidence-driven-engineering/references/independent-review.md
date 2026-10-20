# Independent review and forward tests

Read this when delegating a substantive review or validating a skill through use. Match the scope
to the decision; avoid creating reviews that have no distinct question or deliverable.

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

## Coordinate and reconcile

Give research agents different candidate methods or risk areas, with separate output directories.
Assign write ownership explicitly and keep expensive measurement jobs from competing for resources.
Freeze inputs before comparing agents' variants. Have each report inspected versions, evidence,
limitations and next unresolved question.

Verify returned artifacts rather than trusting summaries. Reproduce a material finding or trace
the demonstrated source path. Resolve disagreement against the same source and inputs. Repair
causes through existing mechanisms, add focused regression cases and rerun affected checks.

After a substantial correction, independently recheck the failure and adjacent ownership behavior.
Fresh-context reviewers can inspect the wider result without the prior explanation. Keep finding
dispositions: fixed, rejected with evidence, deferred or unresolved. Stop when acceptance is met;
request another pass only for a concrete remaining risk or new change.

## Test behavior rather than rehearsal

When validating instructions, give executors realistic requests and raw artifacts. Ask them to
complete the work within a bounded local environment. Preserve the resulting files and actual
verification. Keep intended answers and grading criteria outside their context. Avoid teaching the
failure in the prompt unless the real user request would contain that information.

Use separate executors for baseline and revised instructions. Keep their task text, input identities,
tool access and side-effect scope equivalent. Snapshot the instructions and conditionally loaded
references. Worklogs are useful but self-reported; retain execution transcripts when the harness
exposes them. Do not invent timing or token counts missing from the harness.

Give graders observable criteria and require evidence from artifacts. Deterministic checks can
validate calculations or run a public contract against repaired code. Qualitative review can assess
whether the conclusion matches the user's actual objective. A file merely existing or repeating a
preferred phrase is a weak assertion.

For blind comparisons, label outputs A/B and keep the version mapping outside reviewer context.
Ask which output better completes the task, with concrete evidence, and permit a tie. Freeze criteria
before seeing outputs where practical. If both pass, record that; do not force a winner to justify
the revision. Inspect untested requirements and the execution cost as available before claiming
improvement.
