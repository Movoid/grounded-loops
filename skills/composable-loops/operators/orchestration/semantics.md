# orchestration: semantic contract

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

## Mode `outcome`

**Promise:** Combined outcome on identified inputs and target, with evidence, actual assurance and limits.

**Permitted effects:** Authorized bounded direct or delegated work and isolated trials; only a separately authorized owner may write the shared target.

### Named materials and omission

- Required `goal`: Intended outcome and invariants.
- Required `baseline`: Identified starting state or observations.
- Required `acceptance`: Success criteria and applicable assurance at the combined boundary.
- Optional `resume`: Current route and observed state with owners, inputs, results, review and retry history, and live reservations or their locators; omit to start fresh.
- Optional context: already available bounded context used by the condition owner; omit without inventing a default artifact or imposing a new required input.

### Result variants and exports

- `Outcome`: Combined outcome on identified inputs and target, with evidence, actual assurance and limits. Choose the next justified operation or return at the combined boundary; use the common invocation exit rules when that result is not available.
- Export `value` uses `/value` on `Outcome`; carrier value.

### Dependency selections

- `file-references-route-records-md`: required when file-references-route-records-md applies; select `file:references/route-records.md`.
- `file-references-review-gates-md`: required when file-references-review-gates-md applies; select `file:references/review-gates.md`.
- `file-references-recovery-md`: required when file-references-recovery-md applies; select `file:references/recovery.md`.
- `file-references-checkpoint-md`: required when file-references-checkpoint-md applies; select `file:references/checkpoint.md`.
- `loop-child`: required when loop-child applies; select `loop:$child`. The mode owner binds slot `child` to the actual matching loop source before dependent work.
- `loop-integration-review-combination`: required when loop-integration-review-combination applies; select `loop:integration-review#combination`.
- `owns-change-assurance`: required when owns-change-assurance applies; select `file:references/combined-assurance.md`.
- `freezes-plan`: required when freezes-plan applies; select `file:references/combined-assurance.md`.
- `needs-plan-review`: required when needs-plan-review applies; select `loop:$plan-review`. The mode owner binds slot `plan-review` to the actual matching loop source before dependent work.
- `needs-change-review`: required when needs-change-review applies; select `loop:$change-review`. The mode owner binds slot `change-review` to the actual matching loop source before dependent work.
- `needs-finding-review`: required when needs-finding-review applies; select `loop:$finding-review`. The mode owner binds slot `finding-review` to the actual matching loop source before dependent work.

### Condition meanings

Each meaning is judged by the **mode owner** on this actual mode, use and material revision. The signature names its materials; optional context remains optional. The owner supplies an attributable scoped observation, never a parser-derived truth.

#### file-references-route-records-md

Recording a route or routed outcome.

#### file-references-review-gates-md

Deciding or handing off a routed review gate.

#### file-references-recovery-md

Recovering or retrying a delegated assignment.

#### file-references-checkpoint-md

Creating a checkpoint or resuming or transferring checkpointed work.

#### loop-child

Dispatching a chosen child.

#### loop-integration-review-combination

A proposed join still needs independent combination review to pass its gate.

#### owns-change-assurance

Owning a change that requires whole-change review.

#### freezes-plan

Freezing the binding plan for that change.

#### needs-plan-review

Owning a whole-plan gate without an applicable pass.

#### needs-change-review

Owning a whole-candidate gate without an applicable pass.

#### needs-finding-review

The combined finding is consequential or its criterion or chosen method requires review and it lacks a matching independent pass.

## Choose against the goal

Inspect the request and accessible baseline before asking. Separate hard requirements (including facts that edits must preserve) from preferences. Identify who can authorize a tradeoff. Compare feasible alternatives on the same decision-relevant evidence for all objectives; either preference can yield. Do not invent weights or floors, alternate independent maximizations, or require exhaustive search. Stage work for actual dependencies. Independent diagnostics can inform the choice; separate verdicts or a final veto cannot choose a compromise. Stop at a supported acceptable choice, or return the material unresolved choice to its owner. See [worked compositions](references/composition.md).

Evaluate **every supplied route** before dispatch. If aligned, proceed without confirmation. If materially mismatched, explain the consequence and a better feasible route. Adapt a suggestion within delegated discretion. For a mandatory route, [record the objection and the direct caller’s later choice](references/route-records.md#disputed-mandatory-work).

While the reply is pending, ask of each proposed assignment: would we still send it if the caller rejected the disputed route? If its only purpose is that route, hold the assignment itself, not just its output. Continue independently authorized, unaffected work. Use existing evidence to illustrate the alternative; do not adopt or deliver it on the caller’s behalf. When the caller replies, act only on the scope they actually choose. On informed insistence, keep the required assurance and distinguish compliance from the outcome achieved. Do not reopen the objection without new material facts. Neither insistence nor a Pass grants new authority.

Ask only when an answer could change a material choice, at entry or later. Use evidence and delegated discretion first. If a factual question remains, answer directly or bind an available suitable child; put choices outside the grant to the direct caller, whoever that is. If asked to show the route first, share the steps, rationale, first gate and stop before changes. Await review if requested; notice alone adds no approval gate.

## Execute only justified next work

Supply every subagent access to ALL user original prompts of this current call,
including its supplements and corrections. The subagent decides when, which and
whether to read all for its task; no compaction-triggered reread is imposed.
These are this invocation's inputs, not a global session archive. Keep them on
same-call continuation; a new Orchestration call selects its own actual inputs
and any needed historical context explicitly, without automatically inheriting
all past or ancestral prompts. Archive retention is not current authority.
User-source access does not disclose private reasoning or other review opinions.
Maintain the original bodies upstream and hand off accessible exact references,
not prompt dossiers copied for every subagent. Providing access, not supervising
or collecting proof of reading, is the upstream responsibility. Downstream tasks
may read no user wording when unnecessary; Review independently selects sources
for its operator-required alignment comparison. This does not waive that promise.

Inspect the original source and the actual product at every consequential edge. Assess ambiguity, consequence, reversibility, verification cost and existing assurance promises. A self-check, deterministic check, independent comparison or no explicit review can fit different edges. For engineering and findings apply [combined assurance](references/combined-assurance.md). Do not invent a weight or mandatory stage.

1. Record why this decomposition **and join** can establish the combined outcome. This is the adopted premise; it is not a worker choice, a single edge or a tentative measurement. Name gate owners, evidence and permitted next actions.
2. Choose an authorized bounded direct action, a **full** named mode, or a narrower recursive assignment with a stopping condition and remaining resources. Use installed or explicitly bound promises, not a fixed inventory. Bind `$child` only when the next assignment is known. Stop splitting when an authorized executor can verify the bounded result. Direct work is not fallback when it would drop required assurance.
3. Dispatch only ready work; run it in parallel only when inputs, resources and effects are independent. On each observed return, match its dispatch, verify evidence/effects, and revise only invalidated dependencies. Unaffected work can proceed. Do not mistake silence or timeout for a verdict. Reconcile with the actual owner before resuming or releasing capacity.
4. Keep independent review on its exact inputs. Preserve both plan and whole-candidate gates for reviewed delivery; do not start implementation on an unpassed plan. For a required independent finding review, check the combined finding, not its components alone. Before joining changes, obtain the required independent combination judgment on the actual combination and intended target, reconciling all applicable decisions and material gaps; a single Suitable receipt cannot override a conflict or open material gap. Use authorized disposable checks. Only after the gate passes may one separately authorized owner serialize the writes. Recheck target, inputs and invariants immediately before applying; on drift, decide the gate again for the new inputs. Integration does not substitute for final whole-change review.
5. Return once combined evidence meets the promise. Identify actual inputs/target, achieved outcome, evidence, assurance and limits. Keep unauthorized publication out of the call. When blocked or unable to deliver, apply the [common invocation boundary](../../references/call-contract.md#decide-the-invocation-outcome) and identify outstanding work or the decision owed to the direct caller.

## Recover where the promise still holds

A child's failure does not choose this invocation's outcome. Verify its evidence. If another worker, input path or assignment under the same joint rationale can recover, keep the premise and revise only affected work; preserve the failed return, superseded work and uncertain effects. If even perfect replacements under this split and join cannot justify the goal, identify the disproved basis instead of masking it with a revision number. Distinguish authorized replanning that still meets the accepted promise from a change that needs caller proposal and legal callee acceptance at a safe point. Such an accepted update can keep this nonterminal invocation, but never erase history, effects or lifetime budgets; revalidate its affected gates before relying on it. Without a viable legal update, return evidenced failure **one edge** when this undertaking cannot deliver, or an owned checkpoint when a missing decision can let it resume. The parent applies the same test to its own promise. A rejected route suggestion before adoption is not an invocation failure. See [recursive recovery and retry history](references/recovery.md).

Before another delegated retry, apply the issue-ordered task-series check. If owning reviewed delivery, separately apply [the combined assurance direction check](references/combined-assurance.md): three established consecutive applicable ordinary rejections of the same behavior, including successive rounds by the same reviewer, require cumulative independent direction service before another affected correction. Before that threshold, a verified common cause supports earlier reconsideration, inspection and authorized correction or route revision, not an early independent direction commission. Unknown possible thresholds hold affected work for reconciliation. Record an already actual early/off-policy direct issue with its violation and consumed lifetime capacity; recording is not permission or automatic qualified service. A necessary binding-term change follows the input/amendment boundary above, not unconditional failure or silent local acceptance; an applicable whole-plan pass and authority are still required before affected implementation. Resume checkpoints only after [reconciling effects and reservations](references/checkpoint.md).

## Applicable quality guidance

Use the relevant role questions in the owning [quality guidance](../../references/quality-guidance.md), not a heading/count threshold, mandatory six-form checklist or effectiveness-study duty. Resolve actual current-layer decisions and evidence; distinguish binding constraints, defeasible defaults and unverified hypotheses.

Use the [Orchestration result template](../../assets/orchestration-result-template.md) only for applicable decision responsibilities, not six obligatory sections. Delivery is removable: with no matching producer, construct bounded callable procedures from available capabilities (including do-sth), or checkpoint missing assurance. Keep Plan and whole-candidate gates even without Delivery. When explicitly required by the caller, all actual Plans use the existing OpenSpec workflow and exact revisions are committed; this execution policy does not become a universal requirement.
