# Model, approximation and lifecycle checks

Read the relevant subsection when you rely on an external guarantee, or when you deal with inference,
sampled decisions, resource budgets, asynchronous work or retained results. These checks target
assumptions that small tests of the normal success path can share with the implementation.

## Check applicability and trace real discrepancies

Before you rely on a guarantee from a dependency, an upstream service or a published method, read
the authoritative specification that applies. Match its version, scope, preconditions and failure
behavior to the actual use, including retries or failover where relevant. Do this for a
recommendation as well as for a change. If you cannot verify a premise, qualify the claim instead of
treating it as guaranteed.

For an unfamiliar algorithm, search by objective, feedback, actions and constraints, including
related formulations. Read the primary paper or specification and the relevant implementation before
you rely on a claim; change the query, the source or the tool when it stops adding evidence. Match
the method's objective, its stopping rule, its assumptions about observations and actions, its costs
and its resource needs to the actual task. Check which guarantee conditions still hold after you
adapt feedback, sampling, actions, costs or termination. Evaluate a useful adaptation without
inheriting a theorem whose premises no longer hold; keep theoretical and empirical claims separate.

If actual behavior contradicts the model, trace the authorized inputs through the system. Start with the
external rules and configuration, then check source or cache freshness, decoding, computation and publication.
Reduce the first point where behavior diverges to an example that shows the expected and observed
behavior; check versions, units, rounding, boundaries and timing where relevant. Fix the layer that
the evidence identifies instead of adding a cutoff, an exclusion or a fallback that makes the symptom
disappear.

## Preserve the right kind of uncertainty

Track unknown separately from proven true and proven false. When correctness requires you to retain
all possible hypotheses, eliminate a hypothesis only with evidence that it is impossible. Approving
an action requires evidence for the action's preconditions. A location can remain a possible target
while lacking enough evidence to approve an action there. Ask these questions separately: is the target still possible, and is the action justified?

When you have not verified whether something belongs to a rule-defined set, preserve the union of the
compatible possibilities. An upstream configuration file or a display label needs a verified link to
the actual deployed rule before it can justify exclusion. Check cache freshness independently of
whether future updates are enabled.

## Adapt a new request to an existing model

Before you invent another strategy, write a small contract for the adapter: the assumed state and
domain; the actual observations; the legal actions; the objective and success condition; and the
entry, exit and handoff conditions for each stage. A prior can limit the initial possibilities to a finite set, making an otherwise
unbounded request usable without changing the solver. If the prior assigns weights, they are part of it. The prior
is a conditional assumption, not proof that a target exists in the region. Creating that prior need
not create an observation. Distinguish having no reading from having a valid negative reading;
inferring absence requires an observation protocol that rules out the relevant cases, such as a
missing check or a delayed message.

Map the new inputs onto the actual response rules of the old model. Do not invent a sensor band, a
precise distance or a probability merely to fit an interface. Use a small equivalence example and a
counterexample to a tempting shortcut. Test evidence outside the assumed domain, an empty set, and
stage handoff; define which restrictions and which history remain valid. Candidate states and legal
actions can have different domains. If the objective or the response mechanism cannot be preserved,
revise the model explicitly instead of forcing reuse.

## Recheck inference and scoring together

Choose the latent state (the hidden state you infer) that explains how responses are generated.
Multiple interacting causes can produce correlated feedback when you condition on one cause, even
when the full configuration has deterministic responses. Test conditional independence before you
treat omitted causes as independent noise. Expanding the state creates a representation and resource
problem of its own; prototype a tractable form before you adopt it.

A conservative feasible set (one that keeps possibilities it cannot rule out) can retain the truth
without assigning calibrated probabilities. If one hypothesis permits several observations, response
sets can overlap. Rederive information gain, response partitions and decision scores when filtering
allows a margin or when the same hypothesis is compatible with more than one response. Merely making the filter
conservative cannot validate the old histogram of mutually exclusive feedback.

For quantized feedback, compare the actual response signatures over the allowed actions. Two
hypotheses with identical full signatures cannot be distinguished by repeating those actions.
Distinct signatures establish that some information is available, not that the implemented policy
will use it well. Keep separate the questions of local rank, numerical conditioning (how sensitive
the solution is to small changes in the input), global ambiguity, exact identification, and whether the policy
reaches a success condition. Require concrete counterexamples before you prescribe mandatory
exploration distances or declare that convergence is impossible.

## Test the sampled model's feasibility

Keeping the full problem outside the scoring function does not ensure that the restricted scoring
model contains the actions needed to succeed. For the sampled hypotheses, measure whether the actions actually sampled for the scorer
include those needed to reach or demonstrate success. Feasibility
over the full domain and feasibility of the sampled model are separate facts.

Distinguish absent sampled witnesses from a proof that the original problem is unsolvable. Do not
drop uncovered probability mass or incompatible cases to force a finite answer. Test proposed
coverage repairs within the same resource limits and the complete workflow. A valid continuation can
still rank next actions poorly if its approximation error varies between those actions.

Try transformations that preserve the modeled problem: reorder hypotheses together with their
weights, translate coordinates when the geometry allows it, or relabel equivalent entities. Check
values and the quality of the selected action, as well as exact ties in coordinates. Record
approximation sensitivity and investigate its practical effect; use the actual invariance conditions
instead of forcing every heuristic to return identical coordinates.

## Treat replacement and bookkeeping as a transaction

Retain a usable completed result until a replacement or invalidation condition is established. A
deadline check must run before a destructive cache eviction when the eviction is useful only for a
retry. Commit the “checked,” “attempted,” coverage and invalidation flags only after the
corresponding work completes. An interrupted validation must leave the same request retryable.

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
