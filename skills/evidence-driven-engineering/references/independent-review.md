# Independent review and forward tests

Read this when delegating a substantive review, or when validating a skill by watching it being used
on a realistic task. Match the scope of a review to the decision it informs; do not create reviews
that have no distinct question or deliverable. A "forward test" is a trial that runs the instructions
through such a task and grades what they actually produce.

## Choose what to delegate and to whom

Delegate a bounded uncertainty or a deliverable that can proceed independently and then be checked.
Good starting points are small implementations with explicit interfaces, focused regression tests,
evidence collection and documentation limited to a known scope. Keep tightly coupled architecture
choices, experiment validity, failure reconciliation and acceptance with the agent who owns the whole
task and understands it. Delegate those as well only when the subagent has enough context, authority
and verification to handle them; a subagent's confidence or apparent seniority never transfers the
responsibility of the agent who owns the whole task.

Do not override the default model unless the user explicitly names a model or offers selectable
models or capability tiers (for example, a cheaper weaker option versus a costlier stronger one). A
model directory or a skill recommendation does not grant that permission. When choices are
authorized, look up the exact available identifiers through the proper interface; do not guess names
or variants. Do not hardcode model brands into a reusable workflow. The rules about data and
delegation still apply no matter which model is chosen.

Use observed task performance and the user's constraints, not a universal ranking. When the user
offers a less capable option to save money or time, give it narrower file ownership (fewer files it may
change), explicit invariants (conditions that must stay true) and an inexpensive way to verify the
result. Reserve a costlier, more capable option for ambiguity or consequential reasoning when that is
justified and authorized. Claims about speed or cost need actual data; a tier is an assumption until
it has been observed. One narrow success does not establish broad capability.

Before dispatching work, specify the goal, the exact inputs, the output format and path, which files
the subagent may write, the constraints, the resources and time allowed, and what evidence will show
completion. Provide the context the task needs without giving the intended answer. When the task
calls for code, tests or other evidence artifacts, require them, not only a prose summary. If several
agents would write the same source files, or if timing-sensitive jobs would compete, run them one at
a time. Parallel delegation should shorten the critical path rather than multiply reviews that ask
the same question.

On return, inspect the artifact against the contract (the accepted specification plus the constraints
that bind the work). If a failure shows that the task instructions or the test data were missing
something, fix that; if it shows a limit of the model's capability, reduce the assignment, take the
work over, or escalate to a stronger option that is already authorized. Avoid repeated rounds of
vague correction. A setup timeout is not a ranking of models. Fresh agents and different models can
share the same blind spots. Even when they agree, derive the expected result independently and
check what the system actually does.

## Give the reviewer a fresh context and the contract

Use a fresh context independent of the author for each review checkpoint (a checkpoint that must pass
before the next stage can continue). Supply the user's intent and hard constraints, including
decisions made since the first request; you do not need to supply a word-for-word transcript. Include
the original baseline (including relevant uncommitted work), the permissions in force and the inputs
needed for verification. Choose the instructions and questions for the reviewer from the decision at
hand:

- **Before implementation:** the exact proposed spec (including design passages that bind the
  implementation), the baseline file paths and the source evidence, plus the
  [spec reviewer instructions](spec-reviewer.md). Ask whether this change is justified compared
  with what the project or the host application already does. Bring alternatives that matter (ones
  that could change the decision) and unresolved tradeoffs back to the user before freezing;
  respect the user's informed choice.
- **After implementation:** the exact frozen spec revision (the accepted version, no longer open to
  silent change), the complete candidate (every changed file, not a sample) compared against the
  original baseline, and the [implementation reviewer instructions](implementation-reviewer.md). Ask what the
  delivered result does.

Do not give the reviewer earlier verdicts, the author's diagnosis, or the answer the author hopes to
receive. Review the candidate itself, even when it contains a design constraint that was required.
Ask for a verdict tied to the exact inputs, the scope inspected, and the evidence behind each finding
that could change the decision; do not require a minimum number of findings. A reviewer returns
their verdict to the agent coordinating the work; they do not commission another review of the same
assignment.

## Check the findings and decide whether the work passes

Check three things separately: whether the triggering condition can actually occur (the premise),
what the change does when it occurs (the effect), and whether the difference matters to the user or
the contract (materiality). If only a mock or a hand-injected input supports the premise, report only
what it demonstrates conditionally; do not turn it into a bug in the upstream code that produces the
input, a mandatory test, or a required fix. If the contract itself requires handling that input, the
contract supplies the reason. When a case is unsupported, prefer removing behavior that is not needed
over adding defensive handling for that case. If a review reveals a tradeoff in the design that
matters and the spec missed it, report it to the user with a concrete recommendation before another
implementation round, even if the proposed mechanism technically meets the goal.

At the spec review checkpoint, revise the blockers that the evidence supports and resolve ambiguities
that matter. Obtain a fresh pass on the complete revision that changes anything of substance; a check
of only the last correction is not that pass. Record which revision was accepted so others can retrieve the exact text; see
[the freeze and amendment policy](spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm).
Do not start implementation after a review that failed, could not be obtained, or ended
inconclusive. Passing review speaks only to quality; permission to implement still comes from the
user's request and the workflow in force.

Gather the whole diff against the original baseline before the final review. It is reasonable to send
the earlier reviewer a focused recheck of just the correction when their existing context helps, but
that recheck is not the independent final review. Final acceptance of code requires at least one
review, in a fresh context, of everything from the original baseline to the exact final candidate
that still stands. Any revision that matters cancels the earlier pass; unrelated small documentation
fixes, or resubmitting the same unchanged candidate, do not justify repeating the full review. If the
checkpoint cannot be passed, say plainly what remains unverified. Stop once the contract is met and
no blockers that matter and are supported by evidence remain.

## When the same module keeps failing

If the same module or behavior fails three reviews in a row, each in a fresh context, the agent
coordinating the work and the agent implementing it must stop before the next fix and reassess
whether the design path is wrong. Act earlier when the shared cause is already clear. Count separate
reviews of that behavior; three assertions of the same problem, repeated messages, or failures in
unrelated areas do not count. This is a signal to stop, not a quota of reviews to run. Stop adding
fixes for individual cases. Read the verified findings from the different rounds side by side,
including what each earlier repair failed to explain. Trace them along one path that a user can
follow. Ask which assumption is wrong: who owns the state or behavior, how the system tells two items
or operations apart, which components depend on which, or how far a failure may spread. First discard
findings whose premise never held; those do not call for an architectural rewrite either.

Use the frozen spec to decide what to change. Correct an isolated implementation defect directly. If
a sound contract keeps failing under the same approach, keep the contract fixed and reconsider the
implementation. Repeated failure alone does not justify amending the spec. If new evidence instead
exposes a conflict, or shows that a decision fixed by the spec (such as scope, ownership or an
acceptance threshold) no longer serves the user's goal, pause the affected work and follow the
[full spec amendment procedure](spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm).

For recurring implementation defects, compare the current approach with a materially different one:
move the decision to the consumer when the contract allows it, remove a layer, restore the baseline
mechanism, or separate responsibilities. Try the promising alternative against the representative
failures and against an ordinary successful use. Substitute the simpler design and remove the
branches and tests it replaces. If the failures genuinely have different causes, or the current design
still wins, state why with evidence before resuming local repairs. Carry the resulting design
decision, not a growing list of special cases, into the next review.

## Test the work in real use, not a rehearsal

Match effort to the change and to the user's budget. For routine edits to instructions, a quick review
of structure and source can be enough; say clearly that this is what was done. Preserve evidence
gathered earlier rather than repeating a test suite that the change does not affect. A question
answered in prose tests explanation; a task that produces an artifact tests use.

When validating instructions, give the agents that follow them realistic requests and the original
input files. Ask them to complete the work within a bounded local environment. Preserve the resulting
files and the actual verification. Keep the intended answers and the grading criteria outside their
context. Do not teach the failure in the prompt unless the real user request would contain that
information.

Use separate executors for the baseline instructions and the revised instructions. Keep their task
text, their exact input files and versions, their tool access and the scope of their side effects
equivalent. Snapshot the instructions and any references loaded conditionally. Worklogs are useful
but self-reported; keep execution transcripts when the harness records them. Do not invent timing or
token counts that the harness does not provide.

Choose the comparison that answers the question: skill versus no skill measures whether the workflow
is available at all; old versus new measures one revision. Do not substitute one comparison for the
other. Keep shared tooling and task instructions the same on both sides, record which other
instructions remain in effect on each side, including any differences, and distinguish the frozen tested version from later
additions. A short, lightweight task can expose a loop behavior or an instruction defect; it cannot
establish reliability over long runs or with nearly unlimited iteration.

Give graders observable criteria, and require evidence from the
artifacts. Checks that give the same result for the same inputs can verify calculations, or test the public
interface's requirements against the repaired code. Qualitative review can assess whether the
conclusion matches the user's actual objective. A file that merely exists, or that repeats a
preferred phrase, is weak evidence.

For blind comparisons, label the outputs A and B and keep the mapping from label to version outside
the judge's context, so the judge does not know which output came from which version. Ask which
output better completes the task, with concrete evidence, and allow a tie. Where practical, fix the
criteria before seeing the outputs. If both pass, record that; do not force a winner in order to
justify the revision. Before claiming improvement, inspect any requirements that were not tested and
the execution cost, where available.

When evaluating whether a skill helps a model, include tasks where the skill's extra steps should
mostly stay unused. Look for constraints that suppress a good direct solution, for unnecessary tool
or process cost, and for worse final outcomes — not only better records. Define benefit from each
user's objective, including capability at scale where that is relevant. A few selected tasks cannot
establish improvement on most tasks; broaden independent task coverage before making that claim. Do
not tune repeatedly on the same losing example and then present the resulting development success as
a general guarantee against regression.

For loop behavior, inspect the next decisions and the evidence each one links to, an accepted version,
the integrated checks, and a justified stop; round counts and elaborate records are not measures of
success. Short tasks cannot establish reliability over hours without supervision. Audit comments and
notes against the actual implementation and the raw evidence; keep the distinction between observed
actions and self-reported worklogs.
