# Model, approximation and lifecycle checks

Read the relevant subsection when relying on an external guarantee or dealing with inference,
sampled decisions, resource budgets, asynchronous work or retained results. These checks target
assumptions that small happy-path tests can share with the implementation.

## Check applicability and trace real discrepancies

Before relying on a guarantee from a dependency, upstream service or published method, read the
applicable primary contract. Match its version, scope, preconditions and failure behavior to the
actual use, including retries or failover where relevant. Do this for a recommendation as well as a
change. If a premise is unverifiable, qualify the claim rather than treating it as guaranteed.

For an unfamiliar algorithm, search by objective, feedback, actions and constraints, including
related formulations. Read the primary paper or specification and relevant implementation before
relying on a claim; change the query, source or tool when it stops adding evidence. Match the
method's objective, stopping rule, observation and action assumptions, costs and resource needs to
the actual task. Check which guarantee conditions still hold after adapting feedback, sampling,
actions, costs or termination. Evaluate a useful adaptation without inheriting a theorem whose
premises no longer hold; keep theoretical and empirical claims separate.

If actual behavior contradicts the model, trace authorized inputs from external rules and
configuration through source or cache freshness, decoding, computation and publication. Reduce the
first divergence to an example with expected and observed behavior; check versions, units,
rounding, boundaries and timing where relevant. Fix the layer the evidence identifies instead of
adding a cutoff, exclusion or fallback to make the symptom disappear.

## Preserve the right kind of uncertainty

Track unknown separately from proven true and proven false. When correctness requires retaining
all possible hypotheses, eliminate one only with evidence of impossibility. Approving an action
requires evidence for its preconditions. A location can remain a possible target while lacking
enough evidence to approve an action there. Keep these predicates separate.

When rule membership is unverified, preserve the union of compatible possibilities. An upstream
configuration file or display label needs a verified link to the actual deployed rule before it
can justify exclusion. Check cache freshness independently from whether future updates are enabled.

## Adapt a new request to an existing model

Before inventing another strategy, write a small adapter contract: assumed state/domain; actual
observations; legal actions; objective and success condition; and stage entry, exit and handoff.
A finite prior can make an otherwise unbounded request usable without changing the solver. It is
a conditional assumption, not proof that a target exists in the region. Creating that prior need
not create an observation. Distinguish no reading from a valid negative reading; inferred absence
needs an observation protocol that rules out the relevant missing-check or delayed-message cases.

Map new inputs onto the actual old response rules. Do not invent a sensor band, precise distance
or probability merely to fit an interface. Use a small equivalence example and a counterexample
to a tempting shortcut. Test evidence outside the assumed domain, an empty set, and stage handoff;
define which restrictions and history remain valid. Candidate states and legal actions can have
different domains. If the objective or response mechanism cannot be preserved, revise the model
explicitly instead of forcing reuse.

## Recheck inference and scoring together

Choose the latent state that accounts for how responses are generated. Multiple interacting causes
can produce correlated feedback when conditioning on one cause, even when the full configuration
has deterministic responses. Test conditional independence before treating omitted causes as
independent noise. Expanding the state creates a representation and resource problem of its own;
prototype a tractable form before adopting it.

A conservative feasible set can retain truth without assigning calibrated probabilities. If one
hypothesis permits several observations, response sets can overlap. Rederive information gain,
response partitions and decision scores when filtering becomes tolerant or set-valued. Merely
making the filter conservative cannot validate the old mutually exclusive feedback histogram.

For quantized feedback, compare actual response signatures over allowed actions. Two hypotheses
with identical full signatures cannot be distinguished by repeating those actions. Distinct
signatures establish some available information, not that the implemented policy will use it well.
Keep local rank, numerical conditioning, global ambiguity, exact identification and reaching a
success condition separate. Require concrete counterexamples before prescribing mandatory
exploration distances or declaring convergence impossible.

## Test the sampled model's feasibility

Keeping the full problem outside the scorer does not ensure the restricted scoring model contains
the actions needed to succeed. Measure whether sampled hypotheses retain terminal or necessary
witness actions in the sampled action set. Full-domain feasibility and sampled-model feasibility
are separate facts.

Distinguish absent sampled witnesses from proof that the original problem is unsolvable. Do not
drop uncovered probability mass or incompatible cases to force a finite answer. Test proposed
coverage repairs within the same resource limits and complete workflow. A valid continuation can
still rank next actions poorly if its approximation error varies between them.

Try transformations that preserve the modeled problem: reorder hypotheses with their weights,
translate coordinates when geometry allows, or relabel equivalent entities. Check values and
selected quality as well as exact coordinate ties. Record approximation sensitivity and investigate
its practical effect; use the actual invariance conditions rather than forcing every heuristic
to return identical coordinates.

## Treat replacement and bookkeeping as a transaction

Retain a usable completed result until a replacement or invalidation condition is established.
Deadline checks must precede destructive cache eviction when eviction is useful only for a retry.
Commit “checked,” “attempted,” coverage and invalidation flags only after the corresponding work
completes. Interrupted validation must leave the same request retryable.

Follow a failed operation through its recovery and the next normal success. Catching an exception
does not undo staged writes or queued notifications: establish which state is committed, retained,
discarded or still owned before a later commit/callback can observe it. Check an interruption followed
by a retry with enough resources, and cross-mode/request pressure. Shared reusable state should not
prevent a new objective from obtaining a small valid result. Charge retained ownership consistently
through temporary resets; configured memory ceilings alone do not verify this.

Separate expensive preparation from publication. Publication reads completed, immutable results and
current allowed presentation inputs; it should not silently restart missing work or scan a huge
source on the UI thread. A fallback reference needs an honest label and cannot claim the quality
or legality of an uncompleted calculation.

## Verify ownership, completion and semantic priority

Use one authoritative work handle when it already expresses busy state. Accept progress, snapshots
and completion only for their owning context, round and job. A late completion must not clear a
newer job or interrupt a worker already reused for unrelated work.

Give completion delivery an owner whose lifetime survives cancellation or context teardown. Inspect
framework queue disposal: a disconnect can discard the only callback that clears busy state. Cover
queued cancellation, running cancellation, cleanup before completion, exactly-once notification and
draining in inactive contexts. Keep snapshot-before-completion ordering when it is part of the
publication contract.

Keep optional observers such as logging and metrics from suppressing required completion or retry.
If an observer can fail before a required continuation, protect the continuation and test that
failure followed by the next valid operation. Do not drop the diagnostic merely to make the test pass.

Define semantic precedence between terminal evidence and later queued messages. For example, a
validated success can outrank a stale conflict or computation failure from the same work. Check
both ownership and terminal status; job identity alone cannot enforce that rule.

Separate the right to publish a result from the obligation to finish owned work. A terminal-state
guard that rejects stale publications must still allow the current owner's required completion
cleanup; retaining a busy handle forever is not result protection. Verify both the retained result
and the released handle after completion, including superseded completions and paused delivery.
Derive these checks from the public contract independently of the implementation's own state model.

## Consolidate state and trigger work on change

Separate observation acceptance, expensive computation, retained results and presentation. Pausing
input need not erase accepted results; hiding a panel need not stop work. Compare ownership,
transitions and exit behavior before merging equivalent state machines, branches or cleanup paths.
Remove synonymous fields and flags; keep one owner and derive status from it. Put shared rules
such as validation or selection in the owning layer so different entrypoints and consumers cannot
drift. Trace changed settings from every entrypoint through defaults, validation, persistence and
runtime application.

Use existing lifecycle and input events to trigger work; the notification itself is not proof
that inputs changed. Compare effective values or revisions before invalidating cached work. Reuse
an existing index for a bounded affected set when it preserves the complete match predicate.
Where public events are absent or a result depends on current time or view, keep the sampling or
polling needed for correctness; bound its scope, cadence or lifetime. Do not remove independent
retry or completion paths just because a normal trigger already exists. Check duplicate triggers
and failure followed by retry; count avoided work without claiming an unmeasured speedup.

When the user needs a selectable alternative with a different tradeoff, keep policy identity with
the work it governs. On switch, retain compatible state and invalidate incompatible state; retired
work keeps its cleanup obligations without publishing into the new policy. Verify both modes and
the transition, not just that the setting changes.
