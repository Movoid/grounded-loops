# Who may publish, and who must finish the work?

Use this when work can be retried, cancelled or replaced, or when a setting changes what should run. Follow both the result and the cleanup through the next valid operation.

This is conditional engineering guidance, not another state schema, controller
or prerequisite for every leaf. Use the owning [call contract](../references/call-contract.md)
and explicit shared consumers for Loop records. Preserve an actual issue or
attempt when it happens, including uncertain completion; recording that fact
differs from accepting a completed result or qualifying a direction service.

## Treat replacement and bookkeeping as a transaction

Retain a usable completed result until a replacement or invalidation condition is established. A
deadline check must run before a destructive cache eviction when the eviction is useful only for a
retry. Commit the “checked,” “attempted,” coverage and invalidation flags only after the
corresponding fact is established. An interrupted validation must leave the same request reconcilable;
retry only after reconciling its effects and original operation identity.

Follow a failed operation through its recovery and the next normal success. Catching an exception
does not undo staged writes or queued notifications: establish which state is committed, retained,
discarded or still owned before a later commit or callback can observe it. Check an interruption
followed by a retry with enough resources, and check the system under load that spans several modes
or requests. Shared reusable state should not prevent a new objective from obtaining a small valid
result. Keep retained allocations counted consistently across temporary resets; configured memory
ceilings alone do not verify this.

Separate expensive preparation from publication. Publication reads completed, immutable results and
the inputs it is currently allowed to use for presentation; it should not silently restart missing work
or scan a huge source on the UI thread. A fallback reference needs an honest label and cannot claim
the quality or legality of an uncompleted calculation.

## Verify ownership, completion and semantic priority

Use a single authoritative handle for a unit of work when that handle already expresses whether the
work is busy. Accept progress, snapshots and completion only for the context, round and job that own
them. A late completion must not clear a newer job or interrupt a worker that has already been reused
for unrelated work.

Give completion delivery an owner whose lifetime survives cancellation or context teardown. Inspect
how the framework disposes of its queue: a disconnect can discard the only callback that clears the
busy state. Cover queued cancellation, running cancellation, cleanup before completion, exactly-once
notification and draining in inactive contexts. Keep the order snapshot-before-completion when that
order is part of the publication contract.

Keep optional observers such as logging and metrics from suppressing a required completion or retry.
If an observer can fail before a required continuation, protect the continuation and test that
failure followed by the next valid operation. Do not drop the diagnostic merely to make the test
pass.

Define which takes precedence: terminal evidence or later queued messages. For example, a validated
success can outrank a stale conflict or a computation failure from the same work. Check both
ownership and terminal status; job identity alone cannot enforce that rule.

Separate the right to publish a result from the obligation to finish owned work. A terminal-state
guard that rejects stale publications must still allow the current owner's required completion
cleanup; retaining a busy handle forever is not result protection. Verify both the retained result
and the released handle after completion, including superseded completions and paused delivery.
Derive these checks from the public contract independently of the implementation's own state model.

## Consolidate state and trigger work on change

Separate observation acceptance, expensive computation, retained results and presentation. Pausing
input need not erase accepted results; hiding a panel need not stop work. Compare ownership,
transitions and exit behavior before you merge equivalent state machines, branches or cleanup paths.
Remove synonymous fields and flags; keep one owner and derive status from it. Put shared rules such
as validation or selection in the owning layer so that different entrypoints and consumers cannot
drift apart. Trace changed settings from every entrypoint through defaults, validation, persistence
and runtime application.

Use existing lifecycle and input events to trigger work; the notification itself is not proof that
inputs changed. Compare effective values or revisions before you invalidate cached work. Reuse an
existing index for a bounded set of affected items when the index preserves the full matching
condition. Where public events are absent, or a result depends on the current time or view, keep the
sampling or polling needed for correctness; bound its scope, cadence or lifetime. Do not remove
independent retry or completion paths just because a normal trigger already exists. Check duplicate
triggers and failure followed by retry; count avoided work without claiming an unmeasured speedup.

When the user needs a selectable alternative with a different tradeoff, keep each piece of work
identified with the policy that governs it. On a switch, retain compatible state and invalidate
incompatible state; retired work keeps its cleanup obligations without publishing into the new
policy. Verify both modes and the transition, not just that the setting changes.
