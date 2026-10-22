# Model, approximation and lifecycle checks

Read the relevant subsection when a change touches inference, sampled decisions, resource budgets,
asynchronous work or retained results. These checks target assumptions that small happy-path tests
can share with the implementation.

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

Define semantic precedence between terminal evidence and later queued messages. For example, a
validated success can outrank a stale conflict or computation failure from the same work. Check
both ownership and terminal status; job identity alone cannot enforce that rule.

Separate the right to publish a result from the obligation to finish owned work. A terminal-state
guard that rejects stale publications must still allow the current owner's required completion
cleanup; retaining a busy handle forever is not result protection. Verify both the retained result
and the released handle after completion, including superseded completions and paused delivery.
Derive these checks from the public contract independently of the implementation's own state model.

Separate observation acceptance, expensive computation, retained results and presentation. Pausing
input need not erase accepted results; hiding a panel need not stop work. Apply the behavior the
user requested, reuse existing state and test the permitted transitions without creating a flag for
every combination. Treat an event as a trigger to inspect state; invalidate reusable work only when
the underlying input or selected target actually changes.
