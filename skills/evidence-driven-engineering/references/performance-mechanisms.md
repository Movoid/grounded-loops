# Choose and validate performance mechanisms

Read this when optimizing a measured cost. Use the mechanisms relevant to that cost, not a fixed
optimization checklist. Start with the actual pipeline, required outputs and supported environments.
Read [Experiments](experiments.md) for fair comparisons and [Long-horizon loops](long-horizon-loops.md)
for autonomous selection, repeated reassessment and stopping.

## Find removable work before tuning instructions

Separate nested phase timers, source acquisition/validation, transformation, storage, aggregation,
setup and finalization. Compare operation counts with time: file growth is not device bandwidth,
sampled stacks are not exact CPU fractions, and statistical allocation weights are not live memory.
Enable only necessary profiling events; inspect defaults before collection, especially metadata
containing process arguments, environment, properties or unrelated user data.

Estimate whole-task headroom. If only a phase taking fraction f accelerates by s, holding the rest
fixed gives total ratio (1-f)+f/s. Use this to prioritize and explain assumptions, not as a measured
speedup or a system-wide lower bound. Remeasure after integration because costs can move.

Treat an apparent cost floor as conditional on the current representation, call granularity and
reuse policy. Check public bulk operations and valid amortization before calling that work
unavoidable. A practical stop can still leave untried ideas; state the supported limit precisely.

First inspect duplicated preparation, unnecessary copies, repeated hashing, overbroad neighborhoods,
representation size and access order. Reuse requires an explicit lifetime and validity condition.
For example, recognizing exact freshly acquired content can avoid recomputation; it does not permit
skipping source freshness checks. Preserve unknowns, complete outputs and ownership. Distinguish
eliminating work from moving it outside a timer or into an unaccounted cache.

Batching can reduce crossings or commits while increasing transient journal/buffer cost and rollback
work. Measure actual calls, transaction behavior and failure boundaries. A main-file cap or cache
setting is not a bound on all native/transient memory. Test the whole batch cancellation boundary.
Locality optimizations should follow real interleaved access, with bounded residency and a fallback.

## Bulk operations, SIMD and bit parallelism

Prefer public runtime/library bulk primitives and portable representations before custom intrinsics.
Preserve the user's supported platforms and runtime as hard constraints. Narrowing them or adding
a platform requirement requires explicit user authorization; the desire for speed adds none.

Distinguish a source-level bulk API, a JIT's optional intrinsic, packed scalar operations (SWAR), and
observed CPU vector instructions. A faster bulk call alone does not prove SIMD instructions ran.
Do not require private APIs, experimental modules, a particular instruction set or native code
without assessing compatibility and authorization. A public portable primitive can accelerate on a
supported runtime and retain its standard fallback elsewhere; test semantics independently.

Validate endianness, signedness, lane isolation, clipping, overflow, alignment requirements, tails
and negative/boundary coordinates. For overlapping comparison ranges, prove complete adjacency
coverage and include changes at every chunk seam, two-run splits and the final element. Keep
cancellation checks at bounded public-call boundaries; do not promise checks inside an intrinsic.
Preserve output ownership when using shared scratch. Exhaustive small lane tests plus full-output
oracles are stronger than a few favorable inputs. Include late mismatches and mixed data so an
extra uniformity scan's unfavorable cost is visible.

Algebra can matter more than the instruction chosen: separate Cartesian reductions, use row/word
masks or compact indexes where equivalence can be proved. Keep independent scalar geometry or a
simple reference across irregular edges. Do not replace semantics with sampled/truncated outputs.

## Parallelization is a separate hypothesis

Identify independent work, owned mutable state, source/native thread-safety, output ordering and
publication/cancellation rules before adding workers. Try a bounded prototype over immutable inputs
with private scratch and bounded queued results. Prefer existing executors and lifecycle ownership;
do not introduce a pool per item or copy a whole domain solely to make tasks independent.

Measure setup, serial work, useful worker execution, scheduling, merge and cleanup separately.
Compare the caller/serial path with worker counts under declared CPU, memory and runtime conditions.
Include task granularity, backpressure and peak residency. Cheap work can lose to dispatch overhead;
source contention or serial validation can limit total benefit even with a fast parallel kernel.

A setup timeout, broken fixture or process never reaching workers establishes no scaling result.
Diagnose it separately. State a paused or unmeasured proposal honestly; do not extract a universal
"parallelism failed" lesson from it. Parallel subagents also need separate file ownership and cannot
run competing timing jobs without compromising the comparison.

## Accept at the scope of the evidence

Use warmed and adverse component cases, then cold/warm complete workflows with fixed inputs and
equivalent controls. Where feasible, inspect per-process variation before pooling. A corrected
warmup can resolve JIT variance; preserve the initial samples and label the follow-up. A whole
pipeline claim must include the actual path, or explicitly identify the proxy's missing costs.

Reconcile complete ordered outputs, rank/selection semantics and downstream results when relevant.
A sparse planning or deadline change needs executed-policy checks too. Report regressions as well
as gains; use the declared objective and workload weights rather than a veto by minority count.
Avoid attributing a phase fluctuation to code that did not change that phase without further evidence.
Keep the best supported scope, reprofile it, and move to the next limiting work or a justified stop.
