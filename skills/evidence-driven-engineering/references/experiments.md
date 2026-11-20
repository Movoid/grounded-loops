# Experiments and quantitative decisions

Read this when making or evaluating a performance or quality claim. Use only the parts relevant to
the claim. Runtime speed, model correctness and final user benefit need different evidence.
For complex or consequential work, apply the [blind review gate](independent-review.md) to the
final analysis even when no code changes.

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

Choose workload sizes from authorized observations where available. Declare synthetic geometry,
noise and distributions. Compare paired inputs and targets; hash or otherwise identify the full
inputs, not just the scoring sample. Keep a manifest of requested cells so missing runs are visible.
Do not combine different source versions under one variant name.

If several changes could explain a result, isolate the consequential factors where practical.
Use equivalent conditions to test the suspected mechanism, then check the combined result; an
isolated gain does not establish that it survives integration or interacts favorably with the rest.

Freeze parameters before unseen evaluation. A corrected source rerun on already inspected cases is
regression evidence. Reserve new cases for a new confirmation when practical. If no unseen cases
remain, report that limitation instead of calling a repeated case independent validation.

## Evaluate the actual workflow

For an iterative planner, execute its selected action, obtain feedback, update the complete state
and repeat through success, failure or the limit. Include the last action and movement. Root scores
with an optimal reference continuation answer a different question from executing the approximate
policy at every later step. Check which one the driver actually measures.

Report the main objective with consequential tradeoffs: interactions, computation, movement,
resource use and failure. If deployment has response periods, traversal costs or human waits that
the benchmark omits, identify them before interpreting total completion time. A proxy cost needs
its units and meaning; a weighted movement value is not elapsed time.

Keep failed, timed-out and missing attempts visible. Report success rate over all requested attempts.
If averaging successful outcomes, label that conditional average and its sample count. Preserve
partial costs without treating them as successful completion costs. Do not replace failure with an
arbitrary finite score merely to make averages possible.

## Match resource accounting to the claim

- Include optional sampling, action selection, model construction and solving in the declared
  computation budget. Identify mandatory preparation measured outside it and record its cost when
  relevant to user benefit.
- Distinguish algorithm allocation limits, retained allocations, runtime heap and peak process
  memory. A configured limit is not a measured peak. Keep shared retained allocations charged while
  temporary workspaces reset.
- State cold versus warm conditions, initialization and reuse. If a driver caches identical
  decisions, separate logical episode charges from actual timed executions and independent samples.
  Separate first construction, loading, mandatory validation and incremental refresh; declare the
  reuse lifetime before treating initialization as a one-time cost. See
  [Architecture and scale](architecture-and-scale.md) for representation and access-pattern checks.
  Valid content-checked reuse is allowed when the contract allows it. Report changed-input, cold and
  steady-state costs as applicable, including validation and retained memory; select the headline
  from the user's objective rather than universally preferring cold or warm results.
- Avoid competing jobs on the same processor resources. Record runtime, hardware, warmup, execution
  commands and resource assignments. Repeat timing-sensitive comparisons and show typical and slow
  calls, with sample counts. State when repetitions are insufficient for a stable estimate.

Multiple targets, budgets or runs on the same scene do not create independent scenes. Keep those
counts separate. Report paired wins, losses and ties where useful, not just an aggregate mean that
hides regressions. Retain variation between cases and repeated runs.

## Validate the driver and retained evidence

Independently check critical action legality, feedback, full-state updates, truth retention,
termination and final-cost accounting. Verify that fixture adapters preserve production semantics.
Check data constructed before the timer and any code transformed by the compiler or driver.

Keep commands, seeds, source revisions or hashes for uncommitted snapshots, input identities, raw
outputs, runtime versions and relevant compiled-file hashes. Reconcile source and output manifests.
New measurements use new directories; preserve exploratory and invalidated runs with their reason
for exclusion. Keep all failures within a valid comparison's denominator.

Before using a record in a decision or report, reopen it and verify the actual command, completion
stage, source identity and cited value. Quoted output must exist in the cited artifact; distinguish
derived calculations and source-based inference from observations. If a probe crashed before its
validation, retain that failure and do not report the planned check as having run. Audit universal
claims against all retained rows rather than extrapolating from the preferred subset.

Distinguish narrow reference evidence from full-system validation. A small exact solver can validate
recurrence while sharing a production sensing bug. Independent geometry checks address that shared
assumption; production data replay addresses another boundary. Name the boundary each check covers.

## Interpret optimizations and negative results

Locate the actual bottleneck before changing architecture. Compare fixed inputs when claiming an
operation preserves its results. Then check the complete budgeted workflow: faster scoring can
permit a larger approximate model or more search depth, changing decisions and final quality.
More time, memory or representative points does not ensure a better realized trajectory.

Separate calibration metrics, estimated objective, best next action with ideal continuation and
executed policy quality. Test the property needed for the user's decision. Keep unsuccessful
research useful by recording the hypothesis, tested conditions, rejected result and next viable
direction. Stop a weak approach when another iteration has no evidence-based question.

Judge the declared primary objective and hard constraints. The fraction of cases that regress does
not alone decide a tradeoff; a correctness failure or violated hard limit cannot be averaged away. For an
expected-benefit claim, declare workload weights and retain failures and censored outcomes. Show
how the decision changes with plausible weights when the real distribution is unknown. A selected
fixture average is not a measured user-population expectation.

## When the artifact being improved is a skill or workflow

The comparison procedure lives in [Independent review and forward tests](independent-review.md).
Use the quantitative controls above where relevant; do not duplicate that procedure or require a
behavioral campaign for a routine instruction edit.
