# Construct and sustain a long-horizon engineering loop

Read this for long investigations and for improving a system without step-by-step direction. A loop
is a decision process: each result changes what you do next. Repeating edits, tests or reviews without
learning anything new does not show progress. The loop extends the engineering effort you have
available; repeating steps alone does not fix an incorrect test oracle, evidence you cannot reach, or
something the model consistently fails to notice.

Keep the purpose stable while you change the tools and steps: usable outcomes, preserved invariants,
and evidence that changes the next decision. A script or sequence you chose yourself may be replaced
by another check that answers the same question when it fails; explicit requirements and authorization
remain binding. Diagnose a setup failure separately from a rejected technical idea, and record both
the failure and the reason the replacement answers the original question. Judge a workflow change by
the completed work it produces.

## Build a loop appropriate to the outcome

Use the accepted spec for the outcome and invariants of a change that goes through the gates. In your
working notes, keep the next uncertainty, the identities of inputs, the checks, the costs you left
out, and the evidence that would justify stopping. During discovery, probe the baseline or a
disposable copy; start edits to the deliverable only after the [spec gate](spec-workflow.md) is
passed. Record only what you need to resume the work or make the next decision.

Decide how you will verify results before you increase the scale of execution. Run a known baseline
and a small case whose answer you can derive independently; confirm that the check detects a
meaningful error. Determine whether the driver measures the outcome you were asked to improve. A mock,
a cached path or a bug shared by the reference and the candidate can make unlimited iterations optimize the wrong
thing. If no usable oracle exists, building one is the next engineering task; state explicitly what
remains unverifiable.

Set experiment batch sizes and review frequency in proportion to the user's budget, the task's risk
and the cost of measurement. A batch limit caps the next investment; reaching it is a point to
reassess, not evidence that no improvement remains. Do not treat a fixed number of rounds as proof
that the result is optimal. Do not read an open-ended optimization request as permission to operate
external systems, spend unlimited resources or change the user's requirements.

## Select the next step without waiting for direction

Keep a short queue of concrete uncertainties, and note the observation that makes each one worth
checking. For performance, profile the accepted pipeline, separate nested timers from setup time, and
estimate the whole-task benefit you could attain before you spend effort on one inner routine
(kernel). For correctness, start from the first divergence you can reproduce; for architecture,
examine the costs of scale, ownership and representation. Update the queue after every material
result: a stage that was secondary before can become the next limit.

Prefer the cheapest action that tells the options apart. The [performance guide](../techniques/performance-mechanisms.md) covers candidate
mechanisms; do not try each one in turn without a reason. When local attempts stall, reconsider the
representation or the limits of your evidence instead of making near-identical tweaks. The user does
not have to tell you which cause to investigate next.

For each selected question:

1. Name the mechanism you expect to be responsible, and separate what you observed from what you
   inferred. Predict which metric could change and which constraints must hold; keep the current
   accepted baseline.
2. Prototype the minimum change and check it against an independent calculation or public contract.
   Include the relevant unfavorable cases and failures. Keep rejected results as information.
3. Challenge substantive results with independent checks and follow the
   [blind review gate](review-coordination.md) for complex or consequential work. Agreement alone does not prove
   that the result is correct.
4. Integrate only the scope that the evidence supports, confirm that what you integrate is the same
   version you evaluated, and remeasure the actual outcome. A microbenchmark winner is still only a
   candidate. Keep a useful accepted version recoverable.
5. Reprofile or otherwise reevaluate the integrated result, revise your priorities and choose the
   next action you are authorized to take. Continue from the new evidence without requesting routine
   confirmation.

Run only the stages that the question justifies. A failed correctness gate does not require a full,
expensive benchmark; do not retest an unchanged measured component just to produce another round. An
independent implementation or review can run in parallel when authorized. Give each worker a separate
set of outputs to change, and run competing measurements one at a time. A reviewer should also question
whether the fixture is valid and whether the interpretation is right.

## Improve the loop when it fails

Before you draw a technical conclusion, classify the unsuccessful run: a setup or fixture failure, an
execution failure, a violated invariant, measurement noise, or a candidate that failed its objective.
A timeout that happens before the workers start does not measure parallel scaling. Read a bounded
trace or a phase counter, repair the driver and keep the failed attempt; do not quietly replace it
with a successful one.

Keep exploration and confirmation separate. Cases you have inspected repeatedly become development
data, so they no longer count as independent evidence. Where feasible, set aside a small independent
case, or use another separate source of evidence. If a check missed a material defect, strengthen the
oracle and revalidate the accepted changes it affects. Record the amended criteria separately instead
of rewriting earlier scores. Use one targeted follow-up to resolve a specific ambiguity, not repeated
trials until the candidate you prefer wins.

When evidence shows that sampling, instrumentation, how much review each part gets, or how finely
you split the question is limiting your decisions, change that part of the loop. Do not improve
reported numbers by narrowing the actual user outcome, discarding difficult inputs, weakening
freshness or correctness, or quietly moving measurement costs.

## Checkpoint so work survives interruptions

Keep useful inputs, independent checks, source identities and a reproduction entry point as soon as you create them. Check their scope before reusing them.
Keep a compact state from which you can resume: the best version, which version of each source and
input you used, the entry points that reproduce the evidence, the decision, unresolved risks, pending
jobs and the next action.
Asset contracts, canonical inputs and scoped cleanup are described in
[Architecture and scale](../techniques/architecture-and-scale.md); link to them instead of copying their contents.

When you resume, check completed and pending work against the artifacts. Do not restart completed
experiments, launch duplicate jobs, overwrite a frozen run, or treat a background completion as a new
task. Follow the harness's rules for waiting and notifications and continue the existing objective. A
durable checkpoint does not schedule work by itself: do not claim that the agent keeps running after
its session ends.

## Keep current guidance separate from run records

Keep current guidance separate from raw execution evidence. Put behavior, constraints, consequential
decisions, verification entry points and unresolved limits in the knowledge base; keep raw attempts
under their experiment identities. After code changes, check the algorithm, complexity, ownership and
measurement claims against the final source, including comments and docstrings, and update any that
are stale.

Before you revise a skill, name the decision another reader needs to make. State what triggers the
decision, what evidence changes the answer, and what the reader does in each case. Keep a technical
detail if removing it would change the answer; explain why it matters. Keep the incident, its actors
and its outcome in the evidence record. If readers still need that history to understand the rule,
renaming the actors or inventing a different incident does not fix it. Rewrite the rule itself.

Look for that decision in the skill's entry, linked references and relevant neighboring skills.
Search for the project's terms and their synonyms. Read the matching passages in context. If an existing rule
already answers the question, check whether readers can find it where they need it. If they cannot,
improve the link or the example. When the rule is incomplete, revise the section responsible for it,
and add links from other entry points to that section. Add a new rule only if readers must make a
decision that no existing section covers. Merge wording that has been superseded, and keep the
history in Git or in the evidence. Finish a substantial round by consolidating what the next reader
needs, not by recording every event.

## Verify the deliverable and decide when to stop

For a deliverable artifact, follow the project's checks and its build process. Confirm that the
artifact you actually hand off is the integrated, evaluated version; a passing source tree does not
verify a stale binary or package. Revalidate the affected behavior when integration changes inputs,
setup, budget accounting or scheduling. Respect checks that the user owns and runs on a real system.

Accept a bounded task when its outcome and material risks are verified, including the blind review
gate when that gate applies. Before handing off the result of an iterative blind review of code,
have a [fresh reviewer assess the complete change](review-coordination.md#check-the-findings-and-decide-whether-the-work-passes).
For open improvement, stop when any of these is true: the plausible remaining changes have too little
expected benefit relative to their complexity, resource cost and uncertainty; the gain cannot be
separated from variation at an affordable measurement cost; the remaining bottleneck needs evidence
you cannot obtain or crosses a permission boundary; the user ends the investment. Preserve hard
constraints even when an average would improve.

State which situation applies, the best accepted result and its tradeoffs, the directions you
rejected, and what new input, scale, runtime or authorization would justify reopening the loop.
Running out of ideas for one technique does not mean the problem is exhausted. Conversely, the
existence of another idea does not justify unlimited speculative work. Call this a practical stopping
point, not a proven global optimum.
