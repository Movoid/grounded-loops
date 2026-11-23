# Can this model support the decision?

Check which external guarantees apply, what the observations can distinguish, and whether a sampled policy can meet the objective. Choose the section that matches the uncertainty.

## Check applicability and trace real discrepancies

Before you rely on a guarantee from a dependency, an upstream service or a published method, read
the authoritative specification that applies. Match its version, scope, preconditions and failure
behavior to the actual use, including retries or failover where relevant. Do this for a
recommendation as well as for a change. If you cannot verify a premise, qualify the claim instead of
treating it as guaranteed.

For a literature search, choose a service based on the question and the evidence you need. Use what
you find to decide where to look next, rather than following a fixed order of providers. For an
unfamiliar algorithm, search by objective, feedback, actions and constraints, including related formulations. Read the primary paper or specification and the relevant implementation before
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
