# Architecture, representation and scale

Read this when you consider a new mechanism, choose a representation, change storage, or trade
initialization time for lower memory use. Start with a simple calculation of feasibility; use
measurements to resolve the choices that remain. A small tool can keep a simple design with a clear
path for growth.

These are conditional semantic decision aids, not mandatory forms, a fixed
operator inventory or another machine state language. Use only the questions
that can change the current choice; the [owning quality guide](../references/quality-guidance.md)
separates binding constraints, defaults and unverified benefit claims.

## Look for a maintained mechanism before building another

When a capability is missing, check the project, its dependencies, documented public APIs and
maintained implementations. Compare suitable options on behavior, compatibility, maintenance,
licensing and resource cost. Prefer a small adapter; state the concrete requirement that no existing
option meets before you build custom infrastructure. If the adapter keeps growing into a framework,
reassess the need and the alternatives. Finding a dependency does not authorize installing it.

## Make boundaries reflect ownership

Refactor around responsibilities and one-way dependencies, not around file count. Expose only the
operations that another component needs; do not widen access to internal state just to move files.

Start with a supported operation that a user can perform. Follow the operation's configuration,
dispatch and defaults through to the visible result. Then trace backwards from the place where the
operation reads a shared resource, writes state, or calls a host API. Use symbol references and
search for the resource name, the configuration key and the lower-level operation. This search finds
callers that use a different wrapper, an injected callback or a default implementation. For indirect
dispatch and renames, check framework registrations, resource metadata, generators and tools. Check
the project's visibility rules automatically where practical.

Group code paths that share a decision. For each distinct path, write down its entry point, the
existing owner or helper, and one observable outcome you expect. Add an interaction case when two
supported consumers can interact, whether their calls overlap or run in sequence. Specify what each
caller must observe and which decisions each caller owns. If they share state, identify when it is
valid for each caller. For reusable results, state when the operation can be tried again. For further reading, see the
[recovery check](async-ownership.md#treat-replacement-and-bookkeeping-as-a-transaction).

Make a rule that must survive future changes easy to find. Prefer a descriptive symbol name at the
place that owns the rule. When the reason spans distant places in the code, use the terms the project
already uses in a short comment that explains the constraint. Look up those terms and the owning
symbol in both source and tests. Cross-check direct uses of the resource and registrations to
find code paths that have no comment. Keep the explanation beside the code it describes and update
it when the behavior changes. A name that already makes the rule clear is enough.

## Check credible scale before committing to a representation

Record the current sizes, the largest sizes you have reason to expect, the required latency and
memory, and the operations that must remain exact. Distinguish these quantities:

- The addressable domain, the number of items actually retained, how dense the retained items are,
  and the unknown regions.
- Raw facts from the source, data derived from those facts, mutable inference state, legal actions
  and indexes.
- Stored bytes, the decoded working set, retained objects, copies made during construction or
  filtering, and peak process memory.
- Limits on addresses, counts, library APIs and serialization; raising one limit does not raise the
  others.

Estimate how each quantity grows. A dense bounding-volume allocation can dominate a sparse problem
before the solver starts. A compact real artifact, such as a stored index, can show that the chosen representation
has headroom. Its file size does not prove the complete in-memory cost. Include the operations and the
missing data that are needed to turn that artifact into a usable system: membership tests, filtering,
iteration, rank/select queries, updates, validation and complete action generation.

Test the simple scaling estimate before you raise a parameter or invest in a broad implementation.
Use small test inputs at the boundary, or mathematical bounds, when a giant allocation would only
demonstrate a known limit. When a prototype is unexpectedly costly, question its representation
before you treat that cost as intrinsic to the feature.

Compare dense, compressed, partitioned and disk-backed representations against the operations you
require. Dense data can support cheap scans; compression can add filtering and indexing costs.
Mature libraries and embedded databases can avoid substantial custom infrastructure. Choose the
simplest suitable mechanism and expose boundaries that permit growth; the mere possibility of future
growth does not justify a distributed system or a generic backend framework.

## Match storage and working memory to actual access

Trace a set of representative calls before you choose an engine or change a cache. Inspect the order
of keys, the mix of point lookups and range scans, traversal order, interleaving, reuse distance (the number of distinct items
accessed between two accesses to the same item), the bytes returned versus the bytes consumed,
batching and transaction boundaries. Compare realistic uses of each candidate, not only the old API
copied onto a different engine. A benchmark of one backend and a complete application pipeline
answer different questions.

Decide how much data to keep for reuse based on the actual access pattern. A single cache window can
thrash (repeatedly evict entries that are needed again soon) when a traversal alternates between
several rows, even when each query is fast. Check resource costs and replacement behavior under a
larger working set; no single cache size or storage engine suits every case. Use local counters to
confirm that a mechanism works as intended, then measure the end-to-end benefit you claim.

Preserve the behavioral guarantees across representation changes: complete membership, ordering where
ordering matters, duplicates, rank samples, and the difference between possible states and permitted
actions. Equal counts or unordered hashes cannot prove all these properties.

Treat data that you derive and keep for later use as a disposable cache that applies only to a
defined scope. Bind it to the source data, rules, coordinates and dependencies it was derived from.
Compute its signature and its result from the same input snapshot; prefetching an entry does not
validate the entries next to it. Define how missing, changed, corrupted or unavailable input is
handled. A matching cache proves consistency with the input it describes, not that the input is still
fresh against the outside world.

## Trade initialization time for space at the right lifetime

Separate the first build, each load, the required validation of the source, incremental refresh,
repeated queries and disposal. Record which work can be amortized (spread over many uses), how long
the result stays valid, and who owns it. For a reusable result that does not change, a simple
accounting model is:

`total work = build + loads + validations + updates + queries`.

State the assumptions about reuse and invalidation before you calculate a break-even point. Expensive
preparation can be acceptable when the user accepts it and enough valid reuse follows. Frequent
rebuilds, a UI that blocks while it waits, persistence that the platform does not support, or
expensive mandatory validation each change that decision. Make preparation cancellable, and keep
usable completed results available while a replacement is prepared.

Measure cold construction, warm reuse and behavior after the source changes separately when they
affect the decision. Loading a precomputed file and deriving the same data from the raw source
perform different work; their time ratio is not automatically an implementation speedup. A warm
database can still be dominated by decoding or validation upstream. Trace the remaining work before
you replace the database again.

Reuse that revalidates its inputs is legitimate work elimination when it matches the workload.
Independent returned values may share immutable cached data; independence does not prohibit all
state shared between calls. Define validation, lifetime and retained cost, and measure changed-input
setup and repeated calls separately. Do not silently forbid an allowed optimization. If a cost is accounted for across several
uses, do not report that work as missing.

## Design intermediate products for reuse

At the start of a sustained task, identify which outputs later rounds are likely to need: raw and
normalized test fixtures, semantic adapters, independent ways to determine the expected result
(test oracles), benchmark drivers, profilers, immutable snapshots of source and
compiled artifacts, raw measurements, review findings and decision records. Define the smallest
usable interface for each output before you produce it. Separate input generation, transformation,
execution and analysis so that changing one stage need not repeat an expensive unrelated stage. Do
not build a general platform for managing reusable assets when the task is small; ordinary files and
one short index usually suffice.

Record the identity and version, the schema or interface, the provenance (where it came from), what
it includes and excludes, the dependencies, the known limits, the owner, the reproduction command,
and the conditions for reuse and invalidation. Keep large canonical inputs once, and reference them
from isolated experiment manifests. Keep the identity of source files distinct from the identity of
compiled artifacts. A test fixture that was classified in advance in an earlier run is reusable for
the computation it declares; it is not evidence that native acquisition, or a different runtime, is
covered. A fixture that you tune repeatedly is development data even when it does not change.
Permission granted for an earlier run does not transfer to a new run.

For measurements that will support a decision, retain the exact source of the candidate, its commit,
or a patch that reconstructs it — not only a hash. A digest identifies a missing version but cannot
recover it. Link the raw run to that version before you overwrite a prototype; a short description
of the change is not a snapshot.

Before you reuse an intermediate product, check its coverage and compatibility: bounds and halo
regions (nearby data outside the core region that the computation still needs), versions, units, freshness, adapters, included
setup and resource controls. Prefer a small adapter or a focused revalidation over rebuilding a
driver; keep the original data and label the adapted set of cases. Keep negative results with the
stage at which they failed, so that a later agent does not retry a rejected idea blindly or mistake a
broken harness for a disproven technique. Transfer knowledge, not only executable files.

Write down a short inventory that separates canonical raw inputs, reusable derived snapshots, current
and rollback deliverables, records of reproduction and evidence, and generated work that can be
discarded. Plan cleanup with a defined scope before repeated experiments multiply large outputs. When
cleanup is authorized, verify the contents of any archive you need and keep a manifest or receipt
before you move the originals with the permitted deletion mechanism. Keep irreplaceable inputs and
evidence; derived caches that can be reproduced can be regenerated. Do not rearrange frozen paths or
delete user data merely to make directories tidy. An archive and an index do not make every
historical absolute path immediately usable; record the steps needed to restore it.

## Keep resource budgets consistent with ownership

Distinguish the configured upper limit, the amount that admission control allows, the bytes
currently owned, and the additional growth you can afford. Do not reserve the full limit of an
optional stage as if it were mandatory preparation, and do not count the same live allocation again
against headroom that already excludes it. Define how long the accounting snapshot stays valid, which
allocations are shared, which copies are made for filtering or replacement, and what cleanup happens
on failure. A refusal that protects the budget is not evidence that an allocation actually failed or
that there is a persistent memory leak. Test the specific change in accounting under bounded memory pressure instead of
relying on when the global garbage collector runs.

If admission control would reject a representation that can be compacted without losing information,
consider compacting it at the point where admission rejects it and then checking the same allowance
again. Include peak cost and cancellation in the accounting; do not refresh the allowance, and do not
trim valid results, merely to pass the check.

## Judge the capability gained

Ask what the saved resource enables: a larger useful domain, more complete information, cheaper
repeated decisions, or acceptable latency. Check the downstream computation at that new scale. Memory
saved during preparation does not show that filtering is faster or that the policy makes better
decisions.

When initialization is large, the ability to work at the target scale within bounded peak memory can
matter more than throughput on small cases, if that matches the user's goal. State the acceptable
preparation cost and the required responsiveness after the build first. A slower small case can be an
acceptable tradeoff; you must demonstrate scale benefits rather than invent them after a timing loss.
Preserve hard correctness and platform limits.

Distinguish a storage optimization from a changed model. Excluding unknown regions, reducing actions
or assuming that the world is bounded can change the problem. Get the relevant basis for the domain,
or the scope the user defines, state that assumption, and compare implementations under the same
declared model. Keep approximation, failure behavior and evidence limits visible.
