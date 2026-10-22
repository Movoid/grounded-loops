---
name: evidence-driven-engineering
description: "Investigate and validate complex engineering changes through architecture checks, existing-solution research, prototypes, fair measurements and independent review. Use for growing workloads, unfamiliar algorithms, consequential lifecycle fixes and disputed behavior or performance claims. Routine edits need only relevant checks."
---

# Evidence-driven engineering

**Loop: investigate → prototype → measure → challenge → integrate.** Start from the user's outcome
and a recoverable baseline. Each iteration needs a concrete uncertainty, evidence that resolves it
and a decision that depends on the result. Use the relevant stages; a routine wording change needs
only proportionate checks. Stop when acceptance conditions pass and material findings are resolved.

Follow the current authorization for data, delegation, tools and real-system operation. This skill
adds no permissions. Use available tools and their own skills; report verification gaps when a
research service, independent reviewer or execution environment is unavailable.

Read supporting material only when its condition applies:

| Current work | Reference |
| --- | --- |
| Architecture, growing data, storage or initialization tradeoffs | [Architecture and scale](references/architecture-and-scale.md) |
| Performance claim, algorithm comparison or measurement dispute | [Experiments](references/experiments.md) |
| Inference, sampled planning, deadlines, cancellation or stale results | [Model and lifecycle checks](references/model-and-lifecycle.md) |
| Delegated review or improving a skill/workflow through actual use | [Independent review and forward tests](references/independent-review.md) |

## 1. Define the decision and inspect existing mechanisms

Record the desired outcome, primary metric, unacceptable tradeoffs, resource limits and behavior
that must remain correct. Use actual workload ranges and input semantics where evidence exists.
Read the project's relevant instructions, architecture and source. Locate shared calculations,
state ownership, cancellation and publication boundaries before adding mechanisms.

Before fixing data structures or interfaces, check their costs and hard limits at credible future
scale. Distinguish address volume, retained information and required operations. Test whether a
different representation can unlock the desired capability; the current allocation cost is not a
lower bound on the problem. Choose a growth path proportional to the task.

Search the project, dependencies, public interfaces and maintained implementations before building
infrastructure. Compare suitability, compatibility, maintenance, licensing and measured cost.
Prefer a small adapter around a suitable solution. If custom infrastructure keeps expanding, state
the missing capability and reconsider the minimum requirement before building another abstraction.

Keep baseline source and inputs recoverable. Give experiments separate outputs. Ask for missing
information only when it blocks a necessary decision; continue independent authorized work.

## 2. Investigate established methods and actual assumptions

For difficult algorithms, search by objective, feedback and constraints, including related problem
formulations. Choose Asta, Exa, `paper-search` or another available route by the question and evidence
returned, with no fixed service preference. Read original papers and relevant implementations.
When a route stops adding useful evidence, change the query, source or tool.

For a promising method, record its objective, stopping condition, observation model, allowed actions,
computational requirements, project-specific adaptations and the guarantees whose conditions still
hold. Changes to sampling, costs or feedback need explicit analysis. Mark remaining claims for
empirical testing. Distinguish task success from stronger properties such as exact identification.

Before adding a strategy, check whether explicit domain assumptions and an input/observation adapter
can express the new request in the existing framework. Separate assumptions from observations, keep
the actual actions and success criterion, and define how conflicting evidence or stage handoff works.

When real behavior contradicts the model, trace authorized inputs through external rules,
configuration, cache, decoding, computation and publication. Check versions, freshness, units and
boundaries. Reduce the discrepancy to a concrete example before choosing a fix. Repair the layer
supported by evidence; preserve unknowns instead of adding exclusions to hide the failure.

## 3. Prototype the smallest meaningful adaptation

Test the open question in isolation before broad integration. Reuse production representations,
feedback and costs where practical, and record simplifications. First use a small exhaustive or
independent reference calculation; then exercise realistic workload sizes. Verify the fixture and
the production path agree where the conclusion depends on that agreement.

Check that restricted inputs or scoring samples preserve required correctness and necessary actions.
For approximate methods, also try transformations that preserve the underlying problem, such as
reordering hypotheses with their weights. Investigate value or quality changes beyond documented
tie-breaking; approximation sensitivity needs measurement rather than an automatic defect label.

Freeze the candidate before unseen evaluation. Repeated tuning makes those cases development data.
Reject or defer changes that miss the agreed criteria and retain the useful negative result. A
method can help one objective and harm another; integrate the supported scope.

## 4. Measure benefit at the claimed scope

Read [Experiments](references/experiments.md) before designing or assessing a quantitative comparison.
Pair the same full inputs and targets under equivalent resource and timing conditions. Include
failed attempts and reconcile every requested run. Keep source, input and output identities.

Measure the complete workflow for whole-task claims: actual actions, feedback, updates and final
success or failure. Report the primary objective alongside computation, interactions, memory and
other consequential costs. A faster inner operation can change budgeted decisions and worsen final
quality. Profile the limiting work and validate both speed and executed quality after optimization.

Separate mathematical guarantees, measured results and remaining assumptions. Label synthetic
conditions and missing execution costs; limit the conclusion accordingly.

## 5. Challenge the implementation and the experiment independently

Use fresh-context subagents for substantial or difficult work when available and authorized. Give
each a bounded question, exact source snapshot, requirements, raw evidence and verification entry
points. Let reviewers derive expected behavior before receiving the author's diagnosis or confidence.
Ask them to challenge assumptions, the test driver and the code.

Require source locations, triggers, expected and observed behavior, impact and reproducible evidence.
Distinguish demonstrated defects from concerns and open questions. Reproduce material findings,
repair causes through existing mechanisms and add focused regression checks. Obtain another
independent pass after substantial corrections. An empty finding list supports only its inspected
scope; retain independent tests and authorized real-system validation.

Separate parallel write ownership and measurement resources. Check handoff artifacts and source
identities yourself; the integrating agent owns the combined result. Read
[Independent review and forward tests](references/independent-review.md) for briefs, execution tests
and blind comparisons. Give executors real tasks and raw inputs without intended answers.

## 6. Integrate without losing completed work or evidence

Reuse the existing lifecycle, shared calculations and resource accounting. Keep expensive
preparation separate from read-only publication. Preserve complete usable results while preparing
a replacement. Commit validation flags, cache invalidations and replacement state only after the
corresponding operation completes; interruption must leave unfinished work retryable.

For asynchronous or budgeted code, read [Model and lifecycle checks](references/model-and-lifecycle.md).
Verify completion delivery, ownership and cleanup across cancellation, context changes and late
callbacks. Match identity and semantic priority before accepting an update.

Check the integrated source and delivered artifact against the version evaluated. Integration that
changes data, preparation, budgets or scheduling needs relevant revalidation. Follow the project's
build process and the user's real-system boundary. Report actual checks, tradeoffs, evidence and
unresolved limits; state what remains for the user to validate.

Keep design decisions, rejected alternatives and reproduction entry points in project documentation.
For long tasks, record source identities, completed experiments, unresolved findings and the next
evidence-producing action. Start another cycle only for a concrete unmet requirement or new evidence.
