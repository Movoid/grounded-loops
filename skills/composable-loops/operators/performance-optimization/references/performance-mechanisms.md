# Choose and validate performance mechanisms

Read this when you optimize a measured cost. Use the mechanisms relevant to that cost, not a fixed
checklist of optimizations. Start with the actual pipeline, the required outputs and the supported
environments. A performance comparison requires the [experiment method](../../investigation/references/experiments.md). For an investigation spanning multiple decisions, also bind [extended investigation](../../investigation/references/extended-investigation.md) for reassessment and stopping. Looking up a mechanism alone activates neither branch.

## Find removable work before tuning instructions

Separate nested phase timers, source acquisition and validation, transformation, storage,
aggregation, setup and finalization. Compare operation counts with time: file growth is not device
bandwidth, sampled stacks are not exact CPU fractions, and statistical allocation weights are not
live memory. Enable only the profiling events you need; inspect the defaults before collection,
especially metadata that contains process arguments, environment, properties or unrelated user data.

Estimate the headroom for the whole task. If only one phase, which takes fraction f of the time,
becomes s times faster and the rest stays fixed, the new total time divided by the old total time
is (1-f)+f/s. Use this ratio to
prioritize work and to explain assumptions, not as a measured speedup or a system-wide lower bound.
Remeasure after integration because costs can move.

Treat an apparent lower bound on cost as conditional on the current representation, the granularity
of calls and the reuse policy. Check whether public bulk operations or legitimate amortization can
remove that work before you call it unavoidable. A practical stop can still leave ideas untried;
state the supported limit precisely.

First inspect duplicated preparation, unnecessary copies, repeated hashing, search regions wider than
necessary, representation size and access order. Reuse requires an explicit lifetime and validity
condition. For example, if you can recognize that content was just acquired and is exactly the same,
you can avoid recomputation; that does not permit skipping checks that the source is still fresh.
Preserve unknowns, complete outputs and ownership. Distinguish eliminating work from moving it
outside a timer or into a cache that the accounting does not include.

Batching can reduce crossings (calls across a boundary) or commits while increasing the temporary
cost of journals and buffers and the work needed to roll back. Measure the actual calls, the
transaction behavior and the failure boundaries. A cap on the main file, or a cache setting, is not
a bound on all native or temporary memory. Test what happens when the whole batch is cancelled.
Optimizations that improve locality should follow real interleaved access, keep a bounded amount of
data resident, and keep a fallback.

## Bulk operations, SIMD and bit parallelism

Prefer public bulk operations from the runtime or a library, and portable data representations,
before writing custom intrinsics. Preserve the user's supported platforms and runtime as hard constraints.
Narrowing them, or adding a platform requirement, requires explicit user authorization; the desire
for speed grants no such authorization.

Distinguish a source-level bulk API, a JIT's optional intrinsic, packed scalar operations (SWAR,
where one machine word holds several values), and observed CPU vector instructions. A faster bulk
call alone does not prove that SIMD instructions ran. Do not require private APIs, experimental
modules, a particular instruction set or native code without assessing compatibility and
authorization. A public portable primitive can accelerate on a supported runtime and keep its
standard fallback elsewhere; test the semantics independently.

Validate endianness, signedness, lane isolation (each vector lane is computed independently),
clipping, overflow, alignment requirements, tails (the final elements that do not fill a vector) and
negative or boundary coordinates. When comparing adjacent elements in overlapping ranges, show that
no adjacent pair is skipped. Include changes at every chunk boundary, at splits into two runs, and at the
final element. Keep cancellation checks at bounded public-call boundaries; do not promise checks
inside an intrinsic. Preserve output ownership when you use shared scratch space. Exhaustive small
lane tests plus independent checks of the entire output are
stronger than a few favorable inputs. Include late mismatches and mixed data so that the unfavorable
cost of an extra scan that checks whether all data is the same is visible.

Algebra can matter more than the instruction you choose: restructure the computation, for example by
separating the reductions over each Cartesian dimension, and use row or word masks or compact indexes
where you can prove equivalence. Keep independent scalar geometry or a simple reference across
irregular edges. Do not replace semantics with sampled or truncated outputs.

## Parallelization is a separate hypothesis

Before you add workers, identify which work is independent, which mutable state each worker owns,
whether the source and native libraries are thread-safe, what order the output must have, and the
rules for publication and cancellation. Try a limited prototype over immutable inputs, with a
per-worker scratch space and a bounded queue of results. Prefer existing executors and existing
ownership of the lifecycle; do not introduce a pool per item or copy a whole domain solely to make
tasks independent.

Measure setup, serial work, useful worker execution, scheduling, merge and cleanup separately.
Compare the serial path on the caller thread with several worker counts, under declared CPU, memory
and runtime conditions. Include task granularity, backpressure and peak memory residency. Cheap work
can lose to dispatch overhead; source contention or serial validation can limit the total benefit
even with a fast parallel kernel.

A setup timeout, a broken fixture or a process that never reaches the workers establishes no scaling
result. Diagnose it separately. State a paused or unmeasured proposal honestly; do not extract a
universal "parallelism failed" lesson from it. Parallel subagents also need separate file ownership
and cannot run competing timing jobs without compromising the comparison.

## Accept at the scope of the evidence

Test the component after warmup and under conditions expected to be unfavorable. Then test the whole
workflow from both cold and warm starts, using the same inputs and controls. Where feasible,
inspect the variation between processes before you combine them
into one sample. A corrected warmup can resolve JIT variance; preserve the initial samples and label
the follow-up. A claim about the whole pipeline must include the actual path, or explicitly identify
the costs that the proxy omits.

Reconcile complete ordered outputs, rank and selection semantics, and downstream results when
relevant. A change to sparse planning or to a deadline also needs checks of the policy when it is
executed. Report regressions as well as gains; use the declared objective and workload weights rather
than letting a minority count veto the result. Avoid attributing a fluctuation in one phase to code
that did not change that phase without further evidence. Keep the best supported scope, profile it
again, and move to the next limiting work or a justified stop.
