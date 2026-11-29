# spec-review: semantic contract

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

## Mode `plan`

**Promise:** Pass | Revise | InsufficientEvidence on this exact baseline and whole proposal.

**Permitted effects:** Independent read-only inspection; report only.

### Named materials and omission

- Required `goal`: Objective and nonnegotiable outcomes.
- Required `baseline`: Original revision.
- Required `proposal`: Complete proposed contract including binding design.
- Required `evidence`: Accessible evidence locators for this decision.
- Optional context: already available bounded context used by the condition owner; omit without inventing a default artifact or imposing a new required input.

### Result variants and exports

- `Decision`: Pass | Revise | InsufficientEvidence on this exact baseline and whole proposal. Return one Decision per review round with evidence and limits; never grant permission or repair the draft. Ordinary correction retains the same reviewer.
- Export `verdict` uses `/value/verdict` on `Decision`; carrier value.

### Dependency selections

- `skill-openspec-explore`: optional when skill-openspec-explore applies; select `skill:openspec-explore`. If unavailable, omit the whole aid and inspect the supplied actual artifacts directly; preserve the same promise and assurance. Missing required evidence still blocks the decision. The mode owner binds slot `openspec-explore` to the actual matching skill source before dependent work.

### Condition meanings

Each meaning is judged by the **mode owner** on this actual mode, use and material revision. The signature names its materials; optional context remains optional. The owner supplies an attributable scoped observation, never a parser-derived truth.

#### skill-openspec-explore

An OpenSpec proposal has an open question to investigate.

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

## Guidance

Start the initial review read-only in a fresh independent context; tie each verdict to the supplied whole revision. Ordinary correction continues with this same reviewer as specified above.

Use the project’s existing documents; no particular planning tool is required. Check the evidence yourself. Return a decision on the proposal, not a patch, a replacement design or a prediction of implementation quality. Do not commission another review or authorize implementation. If the draft meets the criteria on the first review, say so.

**If the project uses OpenSpec,** read the proposed change to the requirements alongside any current
spec it would change. Use the proposal to understand why the change is wanted, and include any
design decisions the implementation must follow. Ask for the exact draft if the handoff is unclear.
If it is available, `openspec-explore` can help investigate an open question. A valid schema tells
you nothing about whether the change is worth making. Return your verdict; leave edits to the author.

- **Start with the part of the system that already does this.** Trace a supported entry point, such as a user action or a system event, to its
  observable result. Then look for other callers and mechanisms that the host application or
  a dependency already provides. What works today? Can the existing mechanism meet the goal unchanged,
  or through a smaller extension? Cite the gap, or identify the requirement that assumes a gap without
  evidence. Review any design passage that binds the implementation together with the behavioral spec:
  who gains a responsibility, who keeps it, and what does the proposal exclude? If a changed failure
  can follow prior effects, what state reaches the owner who chooses whether to retry or recover?
  Does the plan distinguish the valid next actions?
- **Report a better option even if the proposal works.** Compare it with the strongest realistic
  alternative that your investigation turns up. If the proposal moves a responsibility, check what
  its current owner already provides and what would improve if the responsibility moved. Compare the
  result for users, the work to build and maintain it, and the risk to existing callers. Cite the path
  or the observation; label estimates as estimates. If a proposed change has a concrete downside but
  no established benefit, recommend keeping the baseline or return the tradeoff to the direct caller
  for decision. No return-on-investment calculation, exhaustive search or invented alternative is needed.
- **Check both directions.** Which requested outcome or hard constraint is missing? Which proposed
  requirement, exclusion or defensive case lacks a user need, a supported premise or a benefit that
  matters? A test setup that supplies malformed input can demonstrate the consequence, not that any
  upstream component produces that input. An explicit requirement for resilience needs no example of
  an upstream component producing the fault. Return unresolved product choices to the direct caller;
  identifying a policy choice does not give the reviewer authority to make it.
- **Check whether success can be told apart from failure.** Pick an ordinary operation and the most
  revealing boundary. Could an observer distinguish the proposed behavior, a regression and
  preserved behavior without knowing the implementation? Flag a mandated algorithm, package list or
  test matrix only when it fixes an incidental detail rather than a real constraint. A possible future
  use alone is no blocker. For a required measurement, who decides what to report, what needs
  investigation or what must pass? Resolve its role before freeze, not after seeing the value.

Return **pass / revise / insufficient evidence** on the exact draft and baseline, with reasons. For a
finding that matters, give the evidence, who is affected, the recommended way to handle it, and why.
If evidence is missing, name the smallest check or decision that would settle the question.
Distinguish a blocker, or a choice outside the reviewer's authority that must be resolved before freeze,
from a worthwhile but optional improvement. A pass does not require invented findings, but a plan
being feasible is not by itself a reason to pass it.

For illustrative result, named checkpoint and evidenced failure shapes, inspect the reviewer’s [three cold handoffs](references/cold-call.md). Their structural checks are not actual independent cold-execution or gate assurance.

## Applicable quality guidance

Use the relevant role questions in the owning [quality guidance](../../references/quality-guidance.md), not a heading/count threshold, mandatory six-form checklist or effectiveness-study duty. Resolve actual current-layer decisions and evidence; distinguish binding constraints, defeasible defaults and unverified hypotheses.
