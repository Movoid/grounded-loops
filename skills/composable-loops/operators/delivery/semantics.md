# delivery: semantic contract

The separate [public signature](signature.yaml) owns structural names, carriers,
types, variants, exports and dependency coordinates. Read the [common core](../../SKILL.md),
this semantic contract and the selected whole [procedure](procedures/run.md)
before dependent work. The state reader never interprets this Markdown or the
procedure. Structural validity establishes neither actual reading nor truth,
authority, semantic suitability, independence or a qualified gate.

File arguments identify exact opaque source artifacts. Omission is not null,
false, zero or an empty artifact. Optional context, where declared, carries
only already available bounded context; omission does not make any original
required argument or separately required evidence optional. Dynamic provider
slots are selected just in time by the mode owner, not inferred from an equal
copy or an adjacent installation. Required unknown/conflicting activation or an
unavailable active provider blocks only its dependent promise; an applicable
false means inactive, not fulfilled. Resolve indispensable follow-on readings
only on the selected branch. Revalidate affected use after a relevant source,
provider, input or activation change, not every unrelated background link.

The shared [call contract](../../references/call-contract.md) owns call/return,
checkpoint, terminal failure, transfer, authority and held-resource boundaries.
Return a valid promised result (including an allowed adverse result); otherwise
checkpoint a resumable missing binding/evidence/authority with owner and next
action, or return evidenced terminal inability with actual effects and limits
to the direct caller. An unobserved return remains unknown. Preserve original
inputs, exact source identity, actual effects, reservations and unresolved work
on continuation. A lost session/process or publication reply proves neither
failure nor safe effect replay. Do not revive a terminal invocation.

Structured handoffs use the selected separate YAML signature and exactly seven
JSON State kinds: index, call, return, operation, input, binding and
materialization. Plans, route/gate/retry notes, evidence and procedures are
opaque attachments, not additional machine protocols. Follow the shared
[file interface](../../references/file-interface.md); never infer a receiving
role from a filename or parse Markdown into machine policy.

The caller proposes input changes; the owning callee accepts or rejects them
under its actual grant at a safe point. Delivery, an author or a reviewer cannot
silently amend a frozen term. A legally accepted, authorized update may continue
the same nonterminal invocation and workspace; preserve original wording and
corrections at their caller-selected source, decisions, effects, reservations,
review/retry history and lifetime budgets. Recheck affected bindings and gate
applicability. A renamed revision is no reset. If a necessary legal update is
not yet available but the undertaking can resume, checkpoint its owner and next
action; if no viable legal update can restore the promised result, report
evidenced failure one edge. Acceptance cannot revive a terminal invocation.
When an Input controller is needed, delivery is not acceptance: the callee's
decision, accepted binding, disposition, barrier and acknowledgement belong to
one local publication by its authorized registrant.
A mandatory terminal boundary, including the lifetime direction limit, is not
made resumable by proposing a new input; no update erases or postpones it.

Each actual call workspace owns its local Git metadata and immutable handoff.
Commit the return before notifying its containing full commit; the return
cannot contain its own future commit hash. Parents index child snapshots
without writing the child. Use local Git or the shared workspace/ref/diff
operations; no remote clone, push or publication authority is implied. Git
identity establishes source bytes, not actual custody, reading or eligibility.

Typed result exports use the actual selected producer dispatch, declared
variant and pointer. A checkpoint or failed return supplies no result export.
Generic JSON values, including admitted zero/false/null/adverse values, do not
prove permission or acceptance. A file export points to the exact attachment
Ref in the selected result data, not a same-bytes substitute. Ordinary unrouted
calls need no fabricated typed Binding, Materialization or Input controller;
their semantic assignment still carries the actual mode and named materials.

## Mode `reviewed-plan`

**Promise:** ReviewedPlan with exact binding revision, independent pass, supporting evidence and limits.

**Permitted effects:** Authorized planning artifacts only; no implementation.

### Named materials and omission

- Required `goal`: Intended observable outcome and constraints.
- Required `baseline`: Exact starting state including existing work.
- Optional `accepted_plan`: Frozen complete proposal plus independent verdict; omit to draft and review.
- Optional `source_evidence`: Accessible locators for existing observations; if omitted gather the evidence needed from the baseline.
- Optional context: already available bounded context used by the condition owner; omit without inventing a default artifact or imposing a new required input.

### Result variants and exports

- `ReviewedPlan`: ReviewedPlan with exact binding revision, independent pass, supporting evidence and limits. Return after the complete plan passes even if code writes are allowed.
- Export `plan_file` uses `/value/plan_manifest` on `ReviewedPlan`; carrier file.
- Export `value` uses `/value` on `ReviewedPlan`; carrier value.

### Dependency selections

- `file-references-spec-workflow.md`: required always; select `file:references/spec-workflow.md`.
- `file-references-review-coordination.md`: required always; select `file:references/review-coordination.md`.
- `loop-spec-review-plan`: required when loop-spec-review-plan applies; select `loop:spec-review#plan`.
- `skill-stage`: required when skill-stage applies; select `skill:$stage`. The mode owner binds slot `stage` to the actual matching skill source before dependent work.
- `loop-investigation-finding`: required when loop-investigation-finding applies; select `loop:investigation#finding`.

### Condition meanings

Each meaning is judged by the **mode owner** on this actual mode, use and material revision. The signature names its materials; optional context remains optional. The owner supplies an attributable scoped observation, never a parser-derived truth.

#### loop-spec-review-plan

Plan or amendment lacks an applicable independent pass.

#### skill-stage

A specific OpenSpec skill is selected for this stage.

#### loop-investigation-finding

Preparing the plan requires producing a new performance or quality comparison.

### Review eligibility and continuity

The reviewer must be a different executor from the accountable enclosing executor
and every actual producer of the assigned subject, and must not itself have
produced that subject. Initial review starts in a fresh independent context with
only the permitted public review view. Supply the original question/goal,
baseline, complete proposed subject, applicable contract, original source
artifacts, observations and limits. Exclude private reasoning, prior
current-subject verdicts, author diagnosis of what to find, advocacy and desired
answers. Establish actual actors, contexts and the contributing disclosure tree
from attributable evidence; a session ID, empty gap list, hash or structural
assertion proves none of these. A known prohibited disclosure is ineligible;
missing material coverage is unknown, not Pass.

After an ordinary Revise, return the **complete changed subject to the same
reviewer**, retaining its findings and adding relevant factual response evidence.
Recheck the entire assigned scope, including old open findings and effects of
the repair, not only the latest correction. This continuation is not a new
independent initial context. If that reviewer is unavailable, preserve the
findings and checkpoint the affected gate with its owner and resume condition;
do not shop for a replacement or treat a new engagement as closure. An
authorized change to the review requirement needs its owner's explicit decision
and a new engagement without erasing history. Each separately issued applicable
ordinary Revise counts once, including successive rounds by this same reviewer;
a duplicate notification or direction verdict adds no ordinary rejection.
An already completed review invocation remains terminal. A subsequent round is
a separately issued review call/occurrence with this retained reviewer, not a
revival of the old invocation or a freshly primed replacement.

A completed supported Revise or InsufficientEvidence is a normal Decision, not
review execution failure. Missing evidence opens no gate. Reuse of a historical
decision requires exact required subject/input identity and current relative
eligibility against the accountable executor and actual producers. Keep its
historical validity distinct from present applicability. A focused check,
package Pass or combination verdict is not separately required whole assurance.
No verdict grants write, merge or publication authority.

The internal `whole-plan` role applies only when actually used. Its executor differs from the enclosing executor and is not a producer of the whole subject; apply the initial freshness, public-view and same-reviewer continuity duties above. Do not invent a child call for an internal occurrence.

## Mode `reviewed-change`

**Promise:** ReviewedChange with baseline, exact candidate, both passes, candidate checks and limits; or ReviewedPlan with supporting evidence, limits and outstanding implementation grant.

**Permitted effects:** Authorized plan and scoped implementation writes; no release.

### Named materials and omission

- Required `goal`: Intended observable outcome and constraints.
- Required `baseline`: Exact starting state including existing work.
- Optional `accepted_plan`: Frozen complete proposal plus independent verdict; omit to draft and review.
- Optional `source_evidence`: Accessible locators for existing observations; if omitted gather the evidence needed from the baseline.
- Optional context: already available bounded context used by the condition owner; omit without inventing a default artifact or imposing a new required input.

### Result variants and exports

- `ReviewedChange`: ReviewedChange with baseline, exact candidate, both passes, candidate checks and limits; or ReviewedPlan with supporting evidence, limits and outstanding implementation grant. After applicable plan pass proceed if authorized; otherwise return the reviewed plan and needed grant. Return ReviewedChange only after whole-candidate pass.
- `ReviewedPlan`: ReviewedChange with baseline, exact candidate, both passes, candidate checks and limits; or ReviewedPlan with supporting evidence, limits and outstanding implementation grant. After applicable plan pass proceed if authorized; otherwise return the reviewed plan and needed grant. Return ReviewedChange only after whole-candidate pass.
- Export `plan_file` uses `/value/plan_manifest` on `ReviewedPlan`; carrier file.
- Export `candidate_file` uses `/value/candidate_manifest` on `ReviewedChange`; carrier file.
- Export `value` uses `/value` on `ReviewedChange`, `ReviewedPlan`; carrier value.

### Dependency selections

- `file-references-spec-workflow.md`: required always; select `file:references/spec-workflow.md`.
- `file-references-review-coordination.md`: required always; select `file:references/review-coordination.md`.
- `loop-spec-review-plan`: required when loop-spec-review-plan applies; select `loop:spec-review#plan`.
- `skill-stage`: required when skill-stage applies; select `skill:$stage`. The mode owner binds slot `stage` to the actual matching skill source before dependent work.
- `loop-investigation-finding`: required when loop-investigation-finding applies; select `loop:investigation#finding`.
- `file-references-check-the-change-md`: required when file-references-check-the-change-md applies; select `file:references/check-the-change.md`.
- `file-references-iterative-delivery-md`: required when file-references-iterative-delivery-md applies; select `file:references/iterative-delivery.md`.
- `loop-implementation-review-change`: required when loop-implementation-review-change applies; select `loop:implementation-review#change`.

### Condition meanings

Each meaning is judged by the **mode owner** on this actual mode, use and material revision. The signature names its materials; optional context remains optional. The owner supplies an attributable scoped observation, never a parser-derived truth.

#### loop-spec-review-plan

Plan or amendment lacks an applicable independent pass.

#### skill-stage

A specific OpenSpec skill is selected for this stage.

#### loop-investigation-finding

The current planning or authorized verification step requires producing a new performance or quality comparison.

#### file-references-check-the-change-md

Implementing the change is authorized.

#### file-references-iterative-delivery-md

Verifying an iterative deliverable.

#### loop-implementation-review-change

Implementing the change is authorized.

### Review eligibility and continuity

The reviewer must be a different executor from the accountable enclosing executor
and every actual producer of the assigned subject, and must not itself have
produced that subject. Initial review starts in a fresh independent context with
only the permitted public review view. Supply the original question/goal,
baseline, complete proposed subject, applicable contract, original source
artifacts, observations and limits. Exclude private reasoning, prior
current-subject verdicts, author diagnosis of what to find, advocacy and desired
answers. Establish actual actors, contexts and the contributing disclosure tree
from attributable evidence; a session ID, empty gap list, hash or structural
assertion proves none of these. A known prohibited disclosure is ineligible;
missing material coverage is unknown, not Pass.

After an ordinary Revise, return the **complete changed subject to the same
reviewer**, retaining its findings and adding relevant factual response evidence.
Recheck the entire assigned scope, including old open findings and effects of
the repair, not only the latest correction. This continuation is not a new
independent initial context. If that reviewer is unavailable, preserve the
findings and checkpoint the affected gate with its owner and resume condition;
do not shop for a replacement or treat a new engagement as closure. An
authorized change to the review requirement needs its owner's explicit decision
and a new engagement without erasing history. Each separately issued applicable
ordinary Revise counts once, including successive rounds by this same reviewer;
a duplicate notification or direction verdict adds no ordinary rejection.
An already completed review invocation remains terminal. A subsequent round is
a separately issued review call/occurrence with this retained reviewer, not a
revival of the old invocation or a freshly primed replacement.

A completed supported Revise or InsufficientEvidence is a normal Decision, not
review execution failure. Missing evidence opens no gate. Reuse of a historical
decision requires exact required subject/input identity and current relative
eligibility against the accountable executor and actual producers. Keep its
historical validity distinct from present applicability. A focused check,
package Pass or combination verdict is not separately required whole assurance.
No verdict grants write, merge or publication authority.

The internal `whole-plan` role applies only when actually used. Its executor differs from the enclosing executor and is not a producer of the whole subject; apply the initial freshness, public-view and same-reviewer continuity duties above. Do not invent a child call for an internal occurrence.

The internal `whole-candidate` role applies only when actually used. Its executor differs from the enclosing executor and is not a producer of the whole subject; apply the initial freshness, public-view and same-reviewer continuity duties above. Do not invent a child call for an internal occurrence.

## Guidance

Choosing a named Delivery mode binds all of its assurances. If a required reviewer cannot bind, identify the blocked gate; an author’s self-check cannot complete it. A small direct repair is a different promise, available only when neither the request nor the applicable rules require reviewed delivery.

Use the stage guides declared above. Bind `$stage` to the ordinary Skill for the selected OpenSpec operation (see the spec workflow); it is not a dependency of unrelated stages. Delivery assembles each reviewer’s required `evidence` argument. For the plan, supply accessible observations of baseline behavior and the gap. For the candidate, supply checks on that exact revision, their inputs, outcomes and limits. The caller need not bring checks that do not exist at entry. Obtain essential evidence within scope or name the missing input and the verdict it blocks. For initial independent review send the reviewer its entry, separate signature, semantic/procedure assets, common core and decision-specific materials, without earlier verdicts or advocacy. Ordinary correction retains that same reviewer, its findings and the complete changed subject.

When a step needs a measured comparison, first check whether the available evidence covers its inputs, revision and decision. If it does, reuse it. Otherwise bind `investigation#finding` with the comparison question, baseline and evidence criterion. Select its [experiment method](../investigation/references/experiments.md) and resolve the method’s active prerequisites before measuring. If any required binding is missing, name what would unblock the comparison. A plan can specify a future measurement without running it; a finding never substitutes for whole-change acceptance.

Only an applicable pass opens the gate; a reviewer returning **Revise** has completed its own job. A dispatch failure, a conditional pass with a blocker, a focused recheck and a stale pass cannot open a gate. For an ordinary revision give the same reviewer the whole new revision and its unresolved findings, not just the correction. If it is unavailable checkpoint the gate; never shop for another reviewer. A reviewed plan supplied by a caller can satisfy the first gate if its independent verdict covers the same goal, constraints, baseline and complete binding revision; verify identity and coverage before reusing it. A patch made with the plan gate skipped has weaker assurance; never return it as ReviewedChange or substitute it where both assurances are required.

Spec Review asks whether the proposed change is justified, not just feasible. Freeze accepted terms; task checkmarks and separate working notes can change. Update the path map before extending the patch to a newly discovered caller. Implementation Review initially checks the exact complete candidate from the original baseline in a fresh context independent of its authors; ordinary repair returns the complete changed candidate to that same reviewer. Verify reported premises, effects and materiality. Fix an isolated implementation error under a sound contract. After three established consecutive applicable ordinary rejections of the same module or behavior, including repeated rounds by the same reviewer, obtain the required cumulative independent direction service under [the whole-change direction rule](references/review-coordination.md#when-the-same-module-keeps-failing) before another affected correction. Before that threshold, a verified common cause supports earlier reconsideration, inspection and authorized correction, not an early independent direction commission. Unknown possible thresholds hold affected work for reconciliation. Record an already actual early/off-policy direct issue with its violation and consumed lifetime capacity; recording is not permission or automatic qualified service. Record why another approach, or keeping this one, addresses the evidence. That decision does not by itself change the contract or the verdict.

A reviewer’s objection is evidence to investigate, not authority to change a frozen term. If the contract still stands, fix the implementation locally. If a binding term needs amendment, identify its owner, the original source, deciding evidence, effects/reservations and invalidated checks. Do not edit the accepted revision in place or treat the objection as acceptance. The caller may propose an authorized replacement; the owning Delivery callee may legally accept it at a safe point while this invocation is nonterminal. Follow the [input and amendment procedure](references/spec-workflow.md#freeze-the-accepted-behavior-not-the-algorithm), obtain the applicable independent whole-plan judgment before affected implementation, and continue the same invocation/workspace with all review/retry history and lifetime budgets intact. A new revision name resets nothing. Pending authorization or deciding evidence that can restore this undertaking is an owned checkpoint. Only when no viable legal update can make the promise attainable does Delivery return `failed` one edge with the evidence and outstanding decision. A terminal invocation cannot be revived; a separately commissioned successor then needs its own authority, with predecessor history preserved. Revising a still-editable planning draft remains the assigned work. For each required measurement identify the exact candidate and conditions, report its result and the decision it supports under the currently accepted plan. Hand off evidence, limits, unresolved tradeoff owners and remaining risks. Acceptance does not merge, release or grant permission.

Further reading on design and ownership: [architecture and scale](../../methods/architecture-and-scale.md) or [asynchronous ownership](../../methods/async-ownership.md). For an iterative deliverable bind and follow [handoff and stop criteria](references/iterative-delivery.md).

For ReviewedPlan, the plan_manifest result member is the exact attachment
Ref exported as plan_file; for ReviewedChange, candidate_manifest is the
exact attachment Ref exported as candidate_file. Each opaque manifest names
the exact artifact, checks, independent assurance and limits. Its content is
semantic evidence, not a profile-specific state envelope. In typed delivery,
the selected result data stores that Ref at the declared pointer, and the
consumer preserves its source snapshot when binding the file export. Neither
file identity nor valid JSON certifies the manifest's claims or gate credit.
The mode owner still checks actual independent assurance on exact inputs.

## Applicable quality guidance

Use the relevant role questions in the owning [quality guidance](../../references/quality-guidance.md), not a heading/count threshold, mandatory six-form checklist or effectiveness-study duty. Resolve actual current-layer decisions and evidence; distinguish binding constraints, defeasible defaults and unverified hypotheses.

For an actual Plan/Spec, the [Plan/Spec template](../../assets/plan-spec-template.md) supports the owning workflow. When the assignment explicitly requires OpenSpec, use its existing root and exact proposal/design/capability deltas/tasks; do not invent a parallel planning language. OpenSpec and committed revisions are not unconditional prerequisites for every future call.
