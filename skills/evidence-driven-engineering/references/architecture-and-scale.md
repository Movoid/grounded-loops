# Architecture, representation and scale

Read this when choosing a representation, growing a workload, changing storage, or accepting
initialization work to reduce memory. Start with a cheap feasibility calculation; use measurements
to resolve the choices that remain. A small tool can keep a simple design with a clear growth path.

## Check credible scale before committing to a representation

Record current and credible target sizes, required latency and memory, and the operations that
must remain exact. Distinguish these quantities:

- Addressable domain, actual retained cardinality, density and unknown regions.
- Raw source facts, derived data, mutable inference state, legal actions and indexes.
- Stored bytes, decoded working set, retained objects, construction/filter copies and process peak.
- Limits of addresses, counts, library APIs and serialization; widening one does not widen the others.

Estimate how each grows. A dense bounding-volume allocation can dominate a sparse problem before
the solver starts. A compact real artifact can reveal representation headroom; it does not prove
that its file size is the complete online memory cost. Include the operations and missing data
needed to turn that artifact into a usable system: membership, filtering, iteration, rank/select,
updates, validation and complete action generation.

Test the cheap scale model before raising a parameter or investing in broad implementation. Use
small boundary fixtures or mathematical bounds when a giant allocation would only demonstrate a
known limit. When a prototype is unexpectedly costly, question its representation before treating
that cost as intrinsic to the feature.

Compare dense, compressed, partitioned or disk-backed forms against required operations. Dense data
can support cheap scans; compression can add filtering and indexing costs. Mature libraries and
embedded databases can avoid substantial custom infrastructure. Choose the simplest suitable
mechanism and expose boundaries that permit growth; a hypothetical future scale alone does not
justify a distributed system or a generic backend framework.

## Match storage and working memory to actual access

Trace representative calls before choosing an engine or changing a cache. Inspect key order,
point/range mix, traversal order, interleaving, reuse distance, returned-versus-consumed bytes,
batching and transaction boundaries. Compare plausible uses of each candidate, not only the old
API copied onto a different engine. A backend benchmark and a complete application pipeline answer
different questions.

Size bounded reuse around the active access pattern. A single cache window can thrash when a
traversal alternates between several rows, even with excellent individual queries. Check resource
costs and replacement under a larger working set; no particular slot count or engine is universal.
Use local counters to establish a mechanism, then check the claimed end-to-end benefit.

Preserve contracts across representation changes: complete membership, ordering where meaningful,
duplicates, rank samples and the difference between possible states and permitted actions. Equal
counts or unordered hashes cannot prove all these properties.

Treat persistent derived data as disposable, scoped acceleration. Bind it to the relevant source,
rules, coordinates and dependencies. Compute its signature and result from the same input snapshot;
prefetch does not authenticate neighboring entries. Define how missing, changed, corrupt or
unavailable input is handled. A matching cache proves consistency with the input it describes,
not freshness of that input against the outside world.

## Trade initialization time for space at the right lifetime

Separate first build, each load, required source validation, incremental refresh, repeated queries
and disposal. Record which work can be amortized, how long the result stays valid, and who owns it.
For an unchanged reusable artifact, a simple accounting model is:

`total work = build + loads + validations + updates + queries`.

State reuse and invalidation assumptions before calculating a break-even point. Expensive
preparation can be acceptable when the user accepts it and enough valid reuse follows. Frequent
rebuilds, a blocking UI, unsupported persistence or expensive mandatory validation change that
decision. Keep preparation cancellable and usable completed results available through replacement.

Measure cold construction, warm reuse and changed-source behavior separately when they affect the
decision. Loading a precomputed file and deriving it from raw source perform different work; their
time ratio is not automatically an implementation speedup. A warm database can still be dominated
by decoding or validation upstream. Trace the remaining work before replacing the database again.

## Judge the capability gained

Ask what the saved resource enables: a larger useful domain, more complete information, cheaper
repeated decisions, or acceptable latency. Check the downstream computation at that new scale.
Memory saved during preparation does not establish faster filtering or better executed decisions.

Distinguish a storage optimization from a changed model. Excluding unknown regions, reducing actions
or assuming a bounded world can change the problem. Obtain the relevant domain basis or user scope,
state that assumption, and compare implementations under the same declared model. Keep approximation,
failure behavior and evidence limits visible.
