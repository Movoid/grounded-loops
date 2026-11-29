# Author the public interface first

Name the directory for the decision. Use only standard `name` (the same ID) and
`description` (a searchable decision and promised result) in `SKILL.md` front
matter. Publish explicit links to a separate public `signature.yaml`,
`semantics.md` and whole `procedures/compare.md`. Do not embed a substitute YAML
signature in Markdown. Supply the [common core](../../SKILL.md) and
[call contract](../../references/call-contract.md) with an external package;
do not rely on parent history or add the entry to a central inventory.

## Separate files

This sample is a new dependency-free leaf, **not** a bundled mode. It assumes
the repository-root directory `skills/compare/`; replace those concrete members
with the actual installation members when authoring elsewhere. All Ref keys
remain explicit. Local refs inherit the containing selected source snapshot,
not the receiving workspace or live HEAD. A member is a normalized repository
file path, never an entry-relative `../` locator or a fragment.

```text
skills/compare/SKILL.md
skills/compare/signature.yaml
skills/compare/semantics.md
skills/compare/procedures/compare.md
```

### SKILL.md

```markdown
---
name: compare
description: Compare a verified duration with an inclusive bound; return Within or Exceeded.
---
# Compare duration

[Public signature](signature.yaml) · [Semantic contract](semantics.md) · [Procedure](procedures/compare.md)

Read the common core, selected signature, semantics and whole procedure before work.
```

### signature.yaml

The numbers and label here have declared primitive types. Do not assign these
types to a source artifact merely because its meaning sounds numeric: an
opaque file argument instead uses `carrier: file` and the `file-ref` Type
with `primitive`, `ref` and `definition` all null. Generic value exports use
primitive `json` unless an actual narrower declaration is justified.

```yaml
catalog: loop-state/unified-draft-2
kind: signature
operator: compare
core: {workspace: null, fullcommit: null, member: skills/composable-loops/SKILL.md, receivingrole: attachment}
semantics: {workspace: null, fullcommit: null, member: skills/compare/semantics.md, receivingrole: attachment}
modes:
- name: compare
  args:
  - name: observed
    required: true
    carrier: value
    type: {kind: primitive, primitive: number, ref: null, definition: null}
  - name: limit
    required: true
    carrier: value
    type: {kind: primitive, primitive: number, ref: null, definition: null}
  - name: label
    required: false
    carrier: value
    type: {kind: primitive, primitive: string, ref: null, definition: null}
  variants: [Within, Exceeded]
  exports:
  - name: value
    variants: [Within, Exceeded]
    pointer: /value
    carrier: value
    type: {kind: primitive, primitive: json, ref: null, definition: null}
  conditions: []
  dependencies: []
  procedure: {workspace: null, fullcommit: null, member: skills/compare/procedures/compare.md, receivingrole: attachment}
```

### semantics.md

Explain the domain result and assurance separately from structural validity:
`observed` is the verified measured duration in milliseconds; `limit` is the
inclusive maximum in the same unit. `Within` means at or below it; `Exceeded`
means above it and is a normal result, not execution failure. `label` is an
optional reporting label; omission yields an unlabeled result, with no invented
default. Effects are read-only. Return the comparison and its evidence to the
caller; it grants no permission and makes no claim beyond these exact inputs.

Use the common invocation boundary: an unbound observation is a checkpoint
when its owner can still supply the exact measurement; evidence that the
required exact observation is irretrievable and cannot be repeated or
substituted, with no viable legal input update restoring this promise, ends the
undertaking as failed. An unobserved return proves
neither a result nor failure. Preserve source, effects, held resources and
unresolved obligations on any permitted continuation; never revive a completed
invocation. The state reader does not parse this explanation.

The caller proposes changed input and the owning callee legally accepts it at
a safe point under its actual grant. An authorized accepted update can continue
the same nonterminal invocation/workspace; preserve original source/corrections,
effects, reservations, review/retry history and lifetime budgets and recheck
affected success. No author or review comment silently amends accepted input.
Missing deciding authority/evidence can checkpoint; only evidenced inability
without a viable legal update is terminal failure. Terminal work never revives.

### procedures/compare.md

The signature references this **whole file**. Teach the bounded decision; do
not encode executable semantic policy in YAML fields or fragment selectors.

~~~procedure
read the selected core, signature, semantic contract and exact source evidence
compare the verified measured duration against the bound inclusive maximum
return Within or Exceeded with the observed value, limit, evidence and limits
~~~

## Guidance

Every new entry inherits the common [all-Loop startup adequacy and independent-ground rule](../../references/quality-guidance.md#begin-with-adequate-grounds), before any new-prior branch. Keep it reachable through the common reading; do not copy a dossier, add a per-leaf form or let a model-created green check certify its own correctness.

For a new consequential prior, follow the owning [Creator guidance](../../references/quality-guidance.md#creator-reuse-promises-constrain-actual-fragility): investigate grounds, a discriminating contrast and its limits, rather than canonizing author intuition. Link that one rule; do not copy the dossier into every role or demand new research/formalization on every leaf. At all call/return and Plan→Act/Review-meta boundaries, the fixed records stay mechanical and the separately referenced semantic materials carry meaning. A program check is scoped evidence, not proof of intent or authority; use the common core’s evidence distinctions without new enums or compulsory labels.

Add another mode only for a materially different promise. Declare all required
arguments, genuinely optional arguments and their omission meanings, allowed
variants and actual export pointers. Missing is not null, false, zero or an
empty value. Define effect grants, result assurance, stopping conditions and
recovery ownership in semantic/procedure Markdown. A requested output is not
permission. Use the common result/checkpoint/failed boundary, not operator-only
transport states or a domain verdict hiding a blocker.

Declare dependencies with the fixed `Dependency` and `Use` fields: `id`,
`strength`, `use`, `activation`; each use has `kind`, `name`, `mode`, `slot`,
`ref`. A direct Loop selects `kind: loop`, `name` and `mode`; a direct ordinary Skill
or file selects its actual attachment Ref. A named slot has only `kind` and
`slot` non-null, all other use fields null. Teach how the mode owner chooses
its actual provider just in time. Do not invent a physical locator for an
unbound provider or prebind a future route. No dependency is needed here.

For a genuine branch, name a Condition, declare its material argument names
and point `Condition.semantics` to the actual whole semantic file. If context
is needed as a material, declare an optional context file argument without
making it mandatory. Teach the responsible owner's scoped judgment and its
true/false/unknown/conflict consequences in Markdown; never replace actual
eligibility or a gate with a boolean or opaque policy label. Indispensable
method and follow-on readings are required only on their active branch.
Label nonessential reading so a partial installation retains the same promise.

For composition, join actual named exports from the exact producer to declared
receiver arguments, preserving source identity, variant and pointer. Only a
declared file-export pointer is decoded as an attachment Ref; generic JSON is
not authority. Distinguish inactive branches, omitted optional aids, missing
bindings and broken active promises. Do not add caller-type switches.

Before handoff, copy the actual files and common reading into a disposable set.
Give an independent consumer concrete inputs, discovery scope and external
bindings, not the intended answer or parent history. Exercise prose and typed
calls using actual argument names. Check the matching invocation, dispatch,
mode, result variant and export provenance. A verified duration above the
limit produces `Exceeded`; separately exercise the checkpoint and evidenced
failure described above. A no-route leaf needs no fabricated Binding,
Materialization or Input controller. Do not manufacture one merely for a
structured ordinary call.

For required independent review, the initial consumer/reviewer is a different
eligible executor in a fresh permitted public view. An ordinary correction
returns the complete changed subject to **that same reviewer**, retaining its
findings and checking the whole scope. If unavailable, checkpoint the gate; do
not shop reviewers. Each separately issued applicable ordinary Revise counts,
including rounds from the same reviewer. A supported negative decision is not
review execution failure. Check actual source and independence rather than
treating syntax, a session ID or an empty gap list as proof.

Before an established unserved three-failure threshold, verified common-cause
evidence supports early reconsideration, inspection and authorized correction,
not early independent direction commission. Unknown possible thresholds hold
affected work for reconciliation. Do not invent a mandatory service at two
failures or forbid supported early action. If an early/off-policy DIRECT issue
already actually occurred, record it with its violation and consumed lifetime
capacity; registration grants no permission, refund or automatic qualified service.
Use the shared accounting rather than creating a private policy for a new entry.

For a required cumulative direction service, supply the complete entitled
recursive host prefix and actual workspace, with retained findings, actual
direct/recursive service history and material unknowns. The independent
reviewer has its own workspace for source inspection/checks. Registration is
not actual qualified service. Keep the host's three DIRECT lifetime issue
positions and final qualified boundary; do not reset them through a revision
or invent a fourth direction service after the final three qualifying failures.
Use the shared State/Operation accounting, not another proof protocol.

Withhold a required dependency on an active path and check the named blocked
operation; check unaffected modes still work. A dependency-free single-mode
leaf needs no invented prerequisite, coordinator or second mode. Check removal
changes discovery without peer edits. Keep run-specific observations out of
reusable guidance. The existing [cold handoffs](../spec-review/references/cold-call.md)
are examples, not evidence that a newly authored entry was independently checked.

## Exercise the fallback

An optional argument is not an optional aid, and neither strength is a branch
condition. For a relevant optional aid test availability and whole-aid omission,
including an unavailable child prerequisite. The declared fallback must retain
the same result and assurance; otherwise make the dependency required. Do not
invent an aid for this leaf. If a promise relies on retained state, identify
what must survive transfer; if on independence, identify the allowed initial
view and the same-reviewer correction context.

Apply the owning [quality guidance](../../references/quality-guidance.md) to
the actual role. When creating a Plan/Spec, use the applicable
[Plan/Spec template](../../assets/plan-spec-template.md) as a decision aid, not
a mandatory form or heading/count test. The existing OpenSpec workflow is
supported when required by the assignment; this example adds no universal
OpenSpec, browser or signing policy. The common local-Git handoff still applies:
each actual call owns its metadata, commits its return before notification and
names the containing full commit without an impossible future self-hash.
Parents index children without writing them; local workspace/ref/diff actions
grant no remote clone, push, merge or publication authority. Structured state
uses only the seven JSON kinds and separate YAML signature; this example
adds no machine schema for its opaque semantic attachments.
