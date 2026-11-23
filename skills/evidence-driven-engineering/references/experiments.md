# Experiments and quantitative decisions

Read this when you make or evaluate a performance or quality claim. Use only the parts that are
relevant to the claim. Runtime speed, model correctness and final user benefit need different
evidence. For complex work, or work with significant consequences, apply the
[blind review gate](independent-review.md) to the final analysis even when no code changes.

## Declare the comparison before seeing its result

Record a compact protocol:

```text
Question and primary metric:
Baseline and candidate source identities:
Inputs, sizes, provenance and selection procedure:
Development cases and unseen evaluation cases:
Success, failure and stopping criteria:
Resource limits and included/excluded work:
Runtime and execution conditions:
Repetitions, acceptance conditions and independent checks:
Output directory and reproduction commands:
```

Where you have observations you are allowed to use, choose workload sizes from them. Declare
synthetic geometry, noise and distributions. Compare paired inputs and targets; hash or otherwise
identify the full inputs, not just the scoring sample. Keep a manifest of the requested experiment
cells (each combination of factors) so that missing runs are visible. Do not combine different
source versions under one variant name.

If several changes could explain a result, isolate the factors that could change the result where
practical. Use equivalent conditions to test the suspected mechanism, then check the combined
result; an isolated gain does not establish that it survives integration or that it interacts
favorably with the rest.

Freeze parameters before unseen evaluation. Rerunning a corrected source on cases you already
inspected is regression evidence. Reserve new cases for a new confirmation when practical. If no
unseen cases remain, report that limitation instead of calling a repeated case independent
validation.

## Evaluate the actual workflow

For an iterative planner, execute the action it selects, obtain feedback, update the complete state,
and repeat until success, failure or the limit. Include the final action and the movement it causes.
Scores computed at the search-tree root with an optimal reference continuation answer a different
question from scores obtained by executing the approximate policy at every later step. Check which
one the driver actually measures.

Report the main objective together with the tradeoffs that could change the decision: interactions,
computation, movement, resource use and failure. If deployment has response periods, traversal costs
or human waits that the benchmark omits, identify them before you interpret total completion time. A
proxy for cost needs an explanation: state what it measures and in what units. For example, a
weighted movement value is not elapsed time.

Keep failed, timed-out and missing attempts visible. Report the success rate over all requested
attempts. If you average successful outcomes, label that average as conditional and give its sample
count. Preserve partial costs without treating them as successful completion costs. Do not replace a
failure with an arbitrary finite score merely to make averages possible.

## Match resource accounting to the claim

- Include optional sampling, action selection, model construction and solving in the declared
  computation budget. Identify mandatory preparation that is measured outside that budget, and
  record its cost when the cost is relevant to user benefit.
- Distinguish the algorithm's allocation limit, the allocations it retains, the runtime heap and
  peak process memory. A configured limit is not a measured peak. Keep counting shared retained
  allocations while temporary workspaces are reset.
- State cold versus warm conditions, initialization and reuse. If the driver caches identical
  decisions, separate the cost charged to each logical episode from the actual timed executions and
  the independent samples. Separate first construction, loading, mandatory validation and
  incremental refresh; declare the reuse lifetime before you treat initialization as a one-time
  cost. See [Architecture and scale](architecture-and-scale.md) for checks of representation and
  access patterns. Reuse is allowed when the contract allows it and the content is checked. Report
  changed-input, cold and steady-state costs as applicable, including validation and retained
  memory; choose the headline number that matches the user's objective instead of always preferring
  cold or warm results.
- Avoid competing jobs on the same processor resources. Record runtime, hardware, warmup, execution
  commands and resource assignments. Repeat timing-sensitive comparisons and show typical and slow
  calls, with sample counts. State when the repetitions are insufficient for a stable estimate.

Multiple targets, budgets or runs on the same scene do not create independent scenes. Keep those
counts separate. Report paired wins, losses and ties where useful, not just an aggregate mean that
hides regressions. Retain the variation between cases and between repeated runs.

## Validate the driver and retained evidence

Independently check the critical parts of the driver: whether actions are legal, whether feedback is
correct, whether the full state is updated, whether the ground truth is retained, whether termination
is correct, and how the final cost is accounted. Verify that fixture adapters preserve production
semantics. Check any data constructed before the timer starts, and any code that the compiler or
driver transforms.

Keep commands, seeds, source revisions or hashes for uncommitted snapshots, input identities, raw
outputs, runtime versions and relevant compiled-file hashes. Reconcile the source and output
manifests. New measurements use new directories; keep exploratory runs and runs that were
invalidated, together with the reason each was excluded. Keep all failures within the denominator of
a valid comparison.

Before you use a record in a decision or report, reopen it and verify the actual command, completion
stage, source identity and cited value. Quoted output must exist in the cited artifact; distinguish
derived calculations and source-based inference from observations. If a probe crashed before its
validation, retain that failure and do not report the planned check as having run. Audit universal
claims against all retained rows instead of extrapolating from the preferred subset.

Distinguish narrow reference evidence from full-system validation. A small exact solver can validate
the recurrence relation while sharing a production sensing bug. Independent geometry checks address
that shared assumption; replaying production data addresses another boundary. Name the boundary that
each check covers.

## Interpret optimizations and negative results

Locate the actual bottleneck before you change the architecture. Compare fixed inputs when you claim
that an operation preserves its results. Then check the complete budgeted workflow: faster scoring
can permit a larger approximate model or more search depth, which can change decisions and final
quality. More time, memory or representative points do not ensure a better trajectory when the
policy is actually executed.

Separate the following quantities: calibration metrics, the estimated objective, the best next action
under an ideal continuation, and the quality of the policy when it is executed. Test the property
that the user's decision needs. Keep unsuccessful research useful by recording the hypothesis, the
tested conditions, the rejected result and the next viable direction. Stop a weak approach when
another iteration has no evidence-based question.

Judge the declared primary objective and the hard constraints. The fraction of cases that regress
does not by itself decide a tradeoff; a correctness failure or a violated hard limit cannot be
averaged away. For a claim about expected benefit, declare workload weights and retain failures and
censored outcomes (outcomes known only up to a limit, such as a timeout). Show how the decision
changes with plausible weights when the real distribution is unknown. An average over a selected
fixture is not a measured expectation for the user population.

## When the artifact being improved is a skill or workflow

The comparison procedure lives in [Independent review and forward tests](independent-review.md). Use
the quantitative controls above where relevant; do not duplicate that procedure or require a
behavioral campaign for a routine instruction edit.
