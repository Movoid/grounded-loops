# Coordinate independent engineering reviews

Use this when you own the delivery decision. Give each reviewer the inputs for their role, verify material findings, and record which revision passed. An independent verdict is not permission to act.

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

Before dispatching work, include the common entry, bound operator mode and its resolved resources. Specify the goal, the exact inputs, the output format and path, which files
the subagent may write, the constraints, the resources and time allowed, and what evidence will show
completion. Provide the context the task needs without giving the intended answer. When the task
calls for code, tests or other evidence artifacts, require them, not only a prose summary. If several
agents would write the same source files, or if timing-sensitive jobs would compete, run them one at
a time. Parallel delegation should shorten the critical path rather than multiply reviews that ask
the same question.

When you own a delegated assignment, retain consecutive qualifying failed attempts even if none reached final review. At three established consecutive qualifying failures, obtain the required cumulative independent direction service before redispatch. Before that threshold, a verified common cause warrants earlier reconsideration, source inspection and authorized correction or route revision, not an early independent direction commission. Use issue order for the promised task, not receipt order or worker count. An applicable success resets its series; another task, transfer, input revision, duplicate or silence does not. Unknown outcomes remain unknown and can hold the next issue; a possible threshold requires reconciliation, not speculative service commission. A valid negative result is a completed assignment, not failed execution. Use the [recursive recovery and actual-service rules](../../orchestration/references/recovery.md#count-in-issue-order-not-return-order). This is distinct from [reassessing a repeatedly rejected implementation](#when-the-same-module-keeps-failing).

On return, inspect the artifact against the contract (the accepted specification plus the constraints
that bind the work). If a failure shows that the task instructions or the test data were missing
something, fix that; if it shows a limit of the model's capability, reduce the assignment, take the
work over, or escalate to a stronger option that is already authorized. Avoid repeated rounds of
vague correction. A setup timeout is not a ranking of models. Fresh agents and different models can
share the same blind spots. Even when they agree, derive the expected result independently and
check what the system actually does.

## Give the reviewer a fresh context and the contract

Initialize an eligible fresh context independent of the accountable executor and every actual producer for each distinct initial review requirement. Ordinary correction keeps that same reviewer, its findings and the complete changed subject. Preserve the actual original wording and ordered corrections at the caller-selected source and supply their relevant exact cuts, not an authenticated-looking paraphrase. Include the original baseline (including relevant uncommitted work), the authority in force and the public evidence needed for verification. Check actual actors, contexts and disclosure provenance; a new session ID or commit cannot prove independence. Choose the instructions and questions from the decision at hand:

- **Before implementation:** the exact proposed spec (including design passages that bind the
  implementation), the baseline file paths and the source evidence, plus the
  resolved instructions for the independent plan reviewer. Ask whether this change is justified compared
  with what the project or the host application already does. Bring alternatives that matter (ones
  that could change the decision) and unresolved tradeoffs back to the direct caller before freezing;
  respect the choice made by the authorized decision owner.
- **After implementation:** the exact frozen spec revision (the accepted version, no longer open to
  silent change), the complete candidate (every changed file, not a sample) compared against the
  original baseline, and the resolved instructions for the independent candidate reviewer. Ask what the
  delivered result does.

Do not give an initial independent reviewer earlier current-subject verdicts, private reasoning, the author's diagnosis, or the answer the author hopes to receive. On ordinary correction retain that reviewer's own findings and relevant factual response evidence; this is not another initial blind context. Review the complete candidate itself, even when it contains a design constraint that was required.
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
matters and the spec missed it, return the evidence and a recommendation to the direct caller. Resolve the choice with its owner before another implementation round, even if the proposed mechanism technically meets the goal.

At the spec review checkpoint, revise the blockers that the evidence supports and resolve ambiguities
that matter. Return a materially changed complete proposal to the same reviewer for an applicable whole-scope decision; checking only the last correction cannot pass the gate. If that reviewer is unavailable, preserve its findings and checkpoint the gate with owner and resume condition, not a replacement reviewer. Record which revision was accepted so others can retrieve the exact text; see
[the freeze and amendment policy](spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm).
Do not start implementation after a review that failed, could not be obtained, or ended
inconclusive. Passing review speaks only to quality; permission to implement still comes from the
user's request and the workflow in force.

Gather the whole diff against the original baseline before the final candidate gate. Initialize this distinct whole-candidate reviewer independently; a plan reviewer's Pass is not candidate assurance. After ordinary repair, give the retained candidate reviewer the exact complete changed candidate, original baseline, currently accepted contract and its prior findings. A focused supplementary check may inform it but cannot replace the complete judgment. A material revision invalidates affected earlier gate applicability; an unchanged subject or unrelated harmless edit does not demand another blind reviewer. Keep each completed invocation terminal and issue any later review round separately to the retained reviewer. If continuity or required evidence is unavailable, name the owned checkpoint and what remains unverified. Stop when the contract is met and no supported material blockers remain.

## When the same module keeps failing

After three consecutive applicable ordinary Revise decisions on the same module or behavior in issue order, stop before the next local fix and obtain the required independent cumulative direction service. Successive rounds by the same retained reviewer count; duplicate notices and direction verdicts do not. A supported Revise completes the reviewer's decision and is not failed review execution. Before that threshold, act on a verified common cause through evidence-driven reconsideration and authorized correction, without inventing a mandatory service or commissioning independent direction early. This does not remove separately required ordinary plan/candidate assurance. A qualified success covering this behavior resets its ordinary series, not a success elsewhere or a renamed revision. This is a stop signal, not a quota of reviews. Read the verified findings from the different rounds side by side,
including what each earlier repair failed to explain. Trace them along one path that a user can
follow. Ask which assumption is wrong: who owns the state or behavior, how the system tells two items
or operations apart, which components depend on which, or how far a failure may spread. First discard
findings whose premise never held; those do not call for an architectural rewrite either.

Use the frozen spec to decide what to change. Correct an isolated implementation defect directly. If
a sound contract keeps failing under the same approach, keep the contract fixed and reconsider the
implementation. Repeated failure alone does not justify amending the spec. If new evidence instead
exposes a conflict, or shows that a decision fixed by the spec (such as scope, ownership or an
acceptance threshold) must change to meet the goal, hold affected implementation and follow the [input and spec amendment procedure](spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm). An authorized caller proposal legally accepted by the owning callee at a safe point can update this same nonterminal invocation; retain old source, effects, invalidations, findings and lifetime budget. Missing deciding authority/evidence can be a checkpoint. Only evidenced inability without a viable legal update ends the undertaking one edge; terminal work never revives. Repeated candidate failure alone never authorizes relaxing the contract.

The direction reviewer receives the complete entitled recursive host prefix and actual workspace, including earlier attempts, applicable findings, ordinary decisions, direct and recursive service history and material gaps; it has its own workspace for source inspection and checks. A handpicked latest patch or compressed favorable subset is insufficient. Actual qualified service, not registration, a declared actor, filename or hash, establishes a served boundary. Each host has at most three DIRECT issue positions over its lifetime; early/off-policy actual issues still occupy capacity, and recursive child services are not additional direct host capacity. Record an already actual early/off-policy issue in the shared ledger with its violation and no refund; this is history registration, not permission to commission or automatic qualified service. Mere self-reconsideration without an actual independent direct issue consumes no position. Three further qualifying failures issued after the final qualified boundary end that same call one edge, not a fourth direction service or renamed retry budget. Unknown evidence is not a fabricated failure or free slot. The shared Operation/reader rules own machine accounting; these sentences are semantic obligations, not another proof forest.

For recurring implementation defects, compare the current approach with a materially different one:
move the decision to the consumer when the contract allows it, remove a layer, restore the baseline
mechanism, or separate responsibilities. Try the promising alternative against the representative
failures and against an ordinary successful use. Substitute the simpler design and remove the
branches and tests it replaces. If the failures genuinely have different causes, or the current design
still wins, state why with evidence before resuming local repairs. Carry the resulting design
decision, not a growing list of special cases, into the next review.
