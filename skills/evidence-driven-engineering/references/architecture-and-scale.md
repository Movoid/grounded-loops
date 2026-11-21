# Architecture, representation and scale

Read this when considering a new mechanism, choosing a representation, changing storage, or trading
initialization time for lower memory use. Start with a cheap feasibility calculation; use measurements
to resolve the choices that remain. A small tool can keep a simple design with a clear growth path.

## Look for a maintained mechanism before building another

When a capability is missing, check the project, its dependencies, documented public APIs and
maintained implementations. Compare suitable options on behavior, compatibility, maintenance,
licensing and resource cost. Prefer a small adapter; name the concrete unmet requirement before
building custom infrastructure. If the adapter keeps growing into a framework, reassess the need
and alternatives. Finding a dependency does not authorize installing it.

## Make boundaries reflect ownership

Refactor around responsibilities and one-way dependencies, not file count. Expose only the
operations another component needs; do not widen access to internal state just to move files.
For moves or renames, trace implicit callers as well as imports: framework registrations, resource
metadata, generators, tools and tests. Where dependency or visibility rules are cheap to enforce,
automate them and state what the check misses; an import scan does not cover runtime wiring.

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

Checked reuse is legitimate work elimination when it matches the workload. Independent returned
values may share immutable cached data; independence does not prohibit all cross-call state. Define
validation, lifetime and retained cost, and measure changed-input setup and repeated calls separately.
Do not silently forbid an allowed optimization or label any amortization as missing work.

## Design intermediate products for reuse

At the start of a sustained task, identify which outputs are likely to be needed by later rounds:
raw and normalized fixtures, semantic adapters, independent oracles, benchmark drivers, profilers,
immutable source/compiled snapshots, raw measurements, review findings and decision records. Design
their smallest usable contract before producing them. Separate input generation, transformation,
execution and analysis so changing one stage need not repeat an expensive unrelated stage. Do not
build a general asset platform for a small task; ordinary files and one concise index often suffice.

Record identity/version, schema or interface, provenance, included/excluded semantics, dependencies,
known limits, owner, reproduction command and reuse/invalidation conditions. Keep large canonical
inputs once, referencing them from isolated experiment manifests. Keep source and compiled artifact
identities distinct. A historical preclassified fixture is reusable for its declared computation,
not evidence that native acquisition or a different runtime is covered. A repeatedly tuned fixture
is development data even when unchanged. Prior run authorization is not a transferable asset.

For decision-bearing measurements retain the exact candidate source, commit or reconstructible
patch, not only its hash. A digest identifies a missing version but cannot recover it. Link the
raw run to that version before overwriting a prototype; a short change description is not a snapshot.

On reuse, check coverage and compatibility before spending compute: bounds and halos, versions,
units, freshness, adapters, included setup and resource controls. Prefer a small adapter or focused
revalidation over rebuilding a driver; preserve the original and label the adapted cohort. Retain
negative results with their failure stage, so a later agent does not retry a rejected idea blindly or
mistake a broken harness for a disproven technique. Transfer knowledge, not only executable files.

Checkpoint a short inventory separating canonical raw inputs, reusable derived snapshots, current
and rollback deliverables, reproduction/evidence records and disposable generated work. Plan scoped
cleanup before repeated experiments multiply large outputs. Under authorized cleanup, verify needed
archive contents and preserve a manifest/receipt before moving originals via the permitted deletion
mechanism. Keep irreplaceable inputs and evidence; reproducible derived caches can be regenerated.
Do not rearrange frozen paths or delete user data merely to make directories tidy. An archive and
index do not mean every historical absolute path is immediately executable; record restoration steps.

## Keep resource budgets consistent with ownership

Distinguish a configured upper limit, an admission allowance, currently owned bytes and affordable
additional growth. Do not reserve an optional stage's full limit as mandatory preparation or charge
the same live allocation again against headroom that already excludes it. Define the lifetime of
the accounting snapshot, shared ownership, filtering/replacement copies and failure cleanup. A
protective refusal is not evidence of an actual allocation failure or persistent leak. Test the
specific accounting transition with bounded pressure rather than relying on global GC timing.

If admission would reject a losslessly compactable representation, consider compacting at the
rejection boundary and rechecking the same allowance. Include peak cost and cancellation; neither
refresh the allowance nor trim valid results merely to pass the guard.

## Judge the capability gained

Ask what the saved resource enables: a larger useful domain, more complete information, cheaper
repeated decisions, or acceptable latency. Check the downstream computation at that new scale.
Memory saved during preparation does not establish faster filtering or better executed decisions.

For large initialization, feasibility at target scale and bounded peak memory can outrank small-case
throughput when that matches the user's goal. State the acceptable preparation cost and required
post-build responsiveness first. A slower small case can be an acceptable tradeoff; scale benefits
must be demonstrated rather than invented after a timing loss. Preserve hard correctness and platform limits.

Distinguish a storage optimization from a changed model. Excluding unknown regions, reducing actions
or assuming a bounded world can change the problem. Obtain the relevant domain basis or user scope,
state that assumption, and compare implementations under the same declared model. Keep approximation,
failure behavior and evidence limits visible.
