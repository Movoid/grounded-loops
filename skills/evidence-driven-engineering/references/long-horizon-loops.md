# Construct and sustain a long-horizon engineering loop

Read this for sustained investigations and autonomous improvement. A loop is a decision process:
each result changes what to do next. Repeating edits, tests or reviews without new information does
not establish progress. The loop extends available engineering effort; it does not overcome an
incorrect oracle, inaccessible evidence or the model's blind spots by repetition alone.

## Build a loop appropriate to the outcome

Translate the request into a compact working contract. Reuse project notes when possible:

```text
Outcome and primary measure; acceptance or improvement objective:
Invariants, supported environments and unacceptable tradeoffs:
Best accepted baseline and reproducible input identities:
Oracle/independent checks; actual workflow and omitted costs:
Authorized data, operations, delegation and resource budget:
Current uncertainty; cheapest discriminating experiment:
Next candidates ranked by expected benefit, uncertainty and cost:
Continue, reject, escalate or stop evidence:
```

Choose a verification path before scaling execution. Exercise a known baseline and a small case
whose answer can be derived independently; confirm the check detects a meaningful error. Determine
whether the driver measures the requested outcome. A mock, cached path or shared reference bug can
make unlimited iterations optimize the wrong thing. If a usable oracle is absent, constructing one
is the next engineering task; explicitly limit what remains unverifiable.

Set proportionate experiment batches and review cadence from the user's budget, task risk and
measurement cost. A batch limit bounds the next investment; reaching it is a checkpoint to reassess,
not evidence that improvement is exhausted. Do not impose a fixed number of rounds as an optimality
claim. Do not interpret open-ended optimization as authorization to operate external systems,
spend unbounded resources or change the user's requirements.

## Select the next step without waiting for direction

Keep a short queue of concrete uncertainties, with the observation motivating each. For performance,
profile the accepted pipeline, distinguish nested timers and setup, and estimate attainable whole-task
benefit before prioritizing a kernel. For correctness, use the first reproducible divergence; for
architecture, examine scale, ownership and representation costs. Update the queue after every
material result: a previously secondary stage can become the next limit.

Consider elimination of repeated work, a different representation or public bulk operation, locality,
batching, an adapted existing implementation and bounded concurrency where applicable. These are
hypotheses, not a mandatory tour of techniques. Prefer the cheapest experiment that separates
plausible explanations. When several local attempts fail, reconsider the abstraction or evidence
boundary instead of making near-identical tweaks. A user need not supply the next suspected cause.

For each selected question:

1. Name the expected mechanism, distinguishing observation from inference. Predict which metric
   could change and which constraints must hold; retain the current accepted baseline.
2. Prototype the minimum change and check it against an independent calculation or public contract.
   Include relevant unfavorable cases and failures. Save rejected results as information.
3. Challenge substantial changes with a fresh reviewer or independent tests. Supply requirements
   and raw inputs before author conclusions. Reproduce findings; reviewer agreement is not an oracle.
   If delegation is unavailable or disproportionate, use explicit local checks and state the gap.
4. Integrate only the supported scope, verify the evaluated identity and remeasure the actual
   outcome. A microbenchmark winner is still a candidate. Keep a useful accepted version recoverable.
5. Reprofile or otherwise reevaluate the integrated result, revise priorities and choose the next
   authorized action. Continue from the new evidence without requesting routine confirmation.

Use only stages justified by the question. A failed correctness gate need not incur a full expensive
benchmark; an unchanged measured component need not be retested to manufacture another round.
Independent implementation/review can run in parallel when authorized; isolate write ownership and
serialize competing measurements. A reviewer should challenge the fixture and interpretation too.

## Improve the loop when it fails

Classify an unsuccessful run before drawing a technical conclusion: setup or fixture failure,
execution failure, failed invariant, measurement noise, or candidate failing its objective. A timeout
before workers start does not measure parallel scaling. Read a bounded trace or phase counter,
repair the driver and preserve the failed attempt; do not quietly replace it with a successful one.

Keep exploration and confirmation distinct. Repeatedly inspected cases become development data.
Reserve a small independent case or another evidence boundary where feasible. If a check missed a
material defect, strengthen the oracle and revalidate affected accepted changes. Record amended
criteria separately rather than rewriting earlier scores. Use one targeted follow-up to resolve a
specific ambiguity, not repeated trials until the preferred candidate wins.

Change the loop's sampling, instrumentation, review allocation or question granularity when evidence
shows these limit decisions. Do not improve reported numbers by narrowing the actual user outcome,
discarding difficult inputs, weakening freshness/correctness or silently moving measurement costs.

## Checkpoint so work survives interruptions

After a meaningful round, retain source/input identities, actual commands and raw results, decision
and limitations, best accepted version, failed candidates, pending jobs and the next concrete step.
Design intermediates for later rounds before producing them: give fixtures, adapters, oracles,
drivers and snapshots stable contracts, identities, limits and reproduction entry points. See
[Architecture and scale](architecture-and-scale.md) for asset design, validation and scoped cleanup.
Keep expensive fixtures once and reference them; remove regenerable outputs only within authorized
cleanup scope. Keep enough evidence to reconstruct decisions without retaining every temporary copy.

On resumption, reconcile completed and pending work against artifacts. Do not restart completed
experiments, launch duplicates, overwrite a frozen run or treat a background completion as a new
task. Follow the harness's wait/notification contract and continue the existing objective. A durable
checkpoint is not an autonomous scheduler: do not claim the agent runs after its session terminates.

## Stop with a decision, not a ritual

Stop a bounded repair when its outcome and material risks are verified. For open improvement, stop
when plausible remaining changes have too little expected benefit relative to complexity, resource
cost and uncertainty; the gain cannot be separated from variation at an affordable measurement
cost; the remaining bottleneck needs unavailable evidence or a permission boundary; or the user
ends the investment. Preserve hard constraints even when an average would improve.

State which situation applies, the best accepted result and tradeoffs, rejected directions, and
what new input, scale, runtime or authorization would justify reopening the loop. Exhausting one
technique is not exhaustion of the problem. Conversely, the existence of another idea does not
justify infinite speculative work. Label this a practical stopping point, not a proven global optimum.
