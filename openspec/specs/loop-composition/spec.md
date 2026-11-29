# loop-composition Specification

## Purpose

Let people and agents compose independent decision processes as evidence arrives, without exposing the surrounding conversation or relying on a particular scheduler.

## Requirements

### Requirement: Give every executor the common language and a closed assignment
Every agent using an operator SHALL read the same concise meta skill, selected entry, separate signature and active semantic/procedure resources. The assignment SHALL supply or locate inputs, dependencies, permissions, resources and evidence needed for its decision. Initial independent work SHALL need no parent conversation or private neighboring history; same-reviewer repair SHALL retain its own findings. Reading the core is not authorization or a new orchestration call.

#### Scenario: Fresh leaf or human-hosted child
- **WHEN** a person directly calls an operator, or a parent delegates the same assignment to a fresh worker
- **THEN** the promise, access limits and return meanings are the same; the common primer and complete selected interface travel with the assignment. Name a missing prerequisite instead of inferring it from parent plans. A cold reader need not search private conversation history or unrelated nodes.

### Requirement: Declare compatible calls and returns
Each operator SHALL state its decision, input artifacts, permissible effects, normal outputs/guarantees, exceptional exits/evidence and recovery ownership in semantic resources. A separate fixed-grammar signature SHALL expose structural bindings. The call site SHALL compare meanings and guarantees, not shape alone. A human can own the child process without exposing its internal steps.

#### Scenario: Same output shape with different assurance
- **WHEN** two operators produce changes but only one supplies independent Plan and implementation review
- **THEN** only that promise, or a composition with equivalent assurance covering the same revisions and constraints, satisfies a caller requiring both. A shared type, signature parse or successful review grants no merge authority.

#### Scenario: Four results imply different decisions
- **WHEN** an experiment disproves a hypothesis, baseline contradicts a task assumption, two hard requirements provably conflict, or a worker runs out of evidence or authorized budget
- **THEN** return respectively a valid negative result, the contradicted premise with baseline, a bounded impossibility argument, or a named blocker/checkpoint. Dispatch/execution failure is no domain verdict. The caller decides continuation, revision or propagation without inventing a budget or treating its minimization as the requested goal.

### Requirement: Gate every consequential transition on evidence
Each operator SHALL state conditions for continuation, revision, suspension and return. Semantic gates SHALL name owner, subject, required evidence and permitted next step. Unknown or unmet conditions SHALL NOT count as true. A required direction check SHALL block another local retry pending its owner decision; structural validation SHALL NOT manufacture the gate verdict.

#### Scenario: Cannot cross the final gate on partial or stale evidence
- **WHEN** final reviewed acceptance is required but evidence is only a focused recheck, older materially different candidate, inconclusive verdict or Pass conditional on an unresolved blocker
- **THEN** keep success closed. Require an independently qualified whole-candidate decision on the exact complete current candidate, accepted contract and original baseline, with material blockers resolved and required evidence present. Initialize the whole-candidate review independently of producers; ordinary repair returns the whole changed subject to that same reviewer, not a replacement chosen to evade findings. Neither plan/package acceptance nor a schema check substitutes; Pass is not publication authority.

#### Scenario: A leaf does not control its caller's loop
- **WHEN** a reviewer returns an evidenced Revise on the identified candidate
- **THEN** its one-shot review assignment is complete but caller acceptance stays closed. The caller applies local repair, direction or escalation policy with its responsible owner. Missing evidence justifies neither Pass nor an invented defect; supported Revise is not failed review execution.

#### Scenario: A later pass edits a previously checked artifact
- **WHEN** a second pass revises a factual draft for a particular audience
- **THEN** supply the checked revision, still-applicable factual constraints and evidence. Acceptance covers them and the agreed audience task on the same complete revision; factual accuracy alone is a partial checkpoint. Audience readability is relevant for this actual audience, not an unconditional rule for agent handoffs.

### Requirement: Compose only the next justified work
An orchestrator SHALL choose direct action, named child or recursive orchestration from goal, uncertainty, available guarantees, actual resource costs and constraints. It SHALL revise its actual dependency graph from evidence, dispatch only ready work and stop splitting when an authorized worker can deliver and verify a bounded result. Recursion SHALL have a smaller task or checkable stop/return, not an invented global budget or a cost-minimization goal substituted for the requested outcome.

#### Scenario: Recursive JIT plan changes while work is in flight
- **WHEN** a child contradicts a parent-owned dependency while an independent sibling works
- **THEN** revise the affected step within current discretion only while its acceptance basis remains sound; keep unaffected work and reconcile late results/effects. If the adopted split and join cannot justify the goal, retain the counterexample and hold affected work for its owning Plan/input decision. Distinguish authorized replanning within the accepted promise from changed binding terms needing caller proposal, legal callee acceptance and revalidated whole-Plan assurance. A viable legal update can preserve the same nonterminal invocation and its history; absent such continuation, return evidenced failure one edge or a resumable checkpoint for a missing owned decision. Never revive a terminal invocation through a route revision.

#### Scenario: Investigation determines the next operator
- **WHEN** an optimization goal has no credible bottleneck yet
- **THEN** compose measurement and investigation, then select an experiment from observed evidence and commission change production only if justified. A negative finding changes the next choice; it need not be retried until positive. Delivery is one removable producer, not a required next step.

#### Scenario: Competing preferences are not ordered constraints
- **WHEN** local objectives compete
- **THEN** compare feasible choices on the joint goal, distinguish constraints from preferences and use authorized tradeoffs on the same evidence. Do not lock the first preference or alternate independent maxima. Mandatory criteria rule out violations; stop at a supported acceptable result or name the unresolved choice. Useful incremental work does not waive joint evaluation.

#### Scenario: A supplied route conflicts with its intended outcome
- **WHEN** the direct caller suggests or mandates a route
- **THEN** follow aligned work without an extra confirmation gate; adapt advice within discretion. If a mandatory route materially harms the goal, give that caller the consequence and a better feasible alternative, and hold only disputed dispatch until an informed choice. On informed insistence follow a feasible authorized route with required assurance and report actual outcome. Do not put disputed-branch handling on the normal path.

#### Scenario: Requester asks for the orchestration before implementation
- **WHEN** a requester asks to see the route first
- **THEN** share proposed steps, rationale and first gate, and stop before changes. Respect requested route review; notice alone adds no approval gate. Plan-only work obtains no implementation permission from planning completion.

#### Scenario: A cold executor inherits a disputed mandatory step
- **WHEN** the caller insisted after an objection on R1 but a materially changed consequence on R2 is disputed again
- **THEN** bind objection and subsequent informed choice to the parent, step, revision and disputed premise/consequence in attributable semantic attachments. Neither old mandate nor reply to the old objection releases R2. Matching informed insistence does within authority and assurance; unchanged applicable links prevent asking again. Fixed references locate these decisions, not interpret consent.

#### Scenario: Material choice at any stage
- **WHEN** additional input would change a material decision
- **THEN** use available evidence and discretion, including a narrower factual child. Return choices outside that discretion to the direct caller, not a searched-for higher person. Identify blocked work; independent authorized work can continue. New-message arrival is not automatically an accepted input revision.

### Requirement: Integrate at the level that owns the promise
The orchestrator SHALL separate worker acceptance, independent integration suitability, combined behavior and publication authority. It SHALL name actual consuming dependencies, preserve candidate/base identities, recheck drift-affected decisions and serialize granted writes to shared targets. Repeated task failure SHALL trigger reassessment, not blind retry or automatic relaxation; capacity SHALL NOT be a parallelism quota.

#### Scenario: Two predecessors of one deliverable
- **WHEN** A and B independently start from one base and feed X
- **THEN** they can return isolated candidates for trial integration without publishing or making B redo solely because A finished. Parallel dispatch requires available actual inputs, distinct writes/resources and compatible shared versions; sharing X does not create A-to-B dependency. Actual changed prerequisites, conflicts and combined-only failures go to their owner. An initially independent integration reviewer checks task, candidates, target and evidence without author advocacy; ordinary repair returns to that reviewer. No applicable decision means no merge.

#### Scenario: Three independently failed attempts, even before review
- **WHEN** three successive independent attempts at the same delegated task demonstrably fail its promise without three formal reviews, or evidence establishes a common cause sooner
- **THEN** the parent examines assignment, assumptions and graph placement and records whether to keep, revise or escalate, preserving a sound contract. Earlier common-cause evidence supports local reconsideration, not an independent direction commission below the established threshold. At the three-failure trigger obtain required independent cumulative direction service before another affected retry. Three notices of one attempt are not three failures; a valid negative result is not task failure. This task-level trigger does not replace applicable ordinary-Revise accounting or reset served direction boundaries.

### Requirement: Recover at the nearest invocation that can keep its promise
A caller SHALL judge outcomes on its own promise. Contradicted terms return to their input owner. A legal caller-proposed/callee-accepted update MAY preserve a nonterminal invocation, with affected work held for revalidation. Checkpoint a resumable missing decision; fail one edge if no viable legal continuation can deliver. No update/executor/method SHALL revive terminal failure, postpone mandatory termination or reset history/capacity.

#### Scenario: A child cannot meet its assigned spec
- **WHEN** a Delivery child establishes that a frozen term must change but its parent can keep its own promise with another child task
- **THEN** the child returns the concrete conflict and holds affected work without changing that term. The parent may propose a revised or new assignment under its grant; a still-live callee decides its own update at the legal boundary, retaining its invocation/workspace and all input, review, effect and budget history. Recheck affected bindings and required whole-Plan assurance before implementation. A child already terminal stays failed and requires a distinct invocation for new work; a resumable missing decision is a checkpoint, not a fabricated prior failure. Reconcile effects and continue unaffected work; no automatic higher decision or parent failure follows.

#### Scenario: The orchestration itself cannot stand
- **WHEN** three distinct consecutive failures on the same assignment require direction review, or earlier evidence identifies a problem with the chosen orchestration
- **THEN** reassess before another affected dispatch, obtaining mandatory independent service only at its established threshold. An equivalent measurement worker preserves the acceptance basis. If independently maximizing two goals makes each optimum invalidate the other, perfect child execution cannot justify that split and join: return the counterexample to the actual owning Plan/input decision. Joint evaluation within current discretion or a legal caller-proposed/callee-accepted update may preserve a nonterminal undertaking, but a revision label or continued write authority alone does not repair it. If no viable legal continuation can meet the promise, return evidenced failure one edge. Preserve checkpoints, lifetime direction limits and terminality; no new input revives a failed orchestration.

### Requirement: Represent a proposed route separately from execution
The semantic Plan SHALL bind public modes, named inputs, dependencies, owners, rationale and stops to its invocation/revision. Shared fixed records SHALL reference that exact Plan and actual dispatches using the common signature/binding grammar, not encode rationale or inferred gates. Returns SHALL locate actual outcomes, evidence, assurance and open work. A planned step is not an observed child call.

#### Scenario: Review scheduled but not obtained
- **WHEN** a program reads a route and checkpoint for the same invocation
- **THEN** it can match explicit Plan/revision and dispatch references; the semantic reader locates pending gate and owner. Scheduled review is no verdict and no assurance. Programs do not infer the gate from Plan/report prose.

#### Scenario: Two route revisions exist for one coordinator call
- **WHEN** a caller receives the coordinator's structured outcome without its neighboring route in the transcript
- **THEN** exact references identify which route revision it concerns without arrival-order inference. A direct leaf with no route invents no revision. The shared envelope shape stays identical across operators; semantic route detail remains an attachment.

#### Scenario: Direct work by the coordinator produces no child call
- **WHEN** the same owner performed one internal check, skipped another and owes two similar actions
- **THEN** observations and open work identify actual steps and route revision under the enclosing invocation, preserving outcome/skip rationale/remaining work attribution independently of ordering. Planned callable operations have genuine dispatches even on the same executor. Internal decisions have no fabricated child calls. Semantic details use attachments, not custom state keys.

#### Scenario: Negative result is consumable but does not satisfy a positive assurance
- **WHEN** a matched actual result selects a declared negative variant with a named export, or independent adjudication returns Revise
- **THEN** available declared exports from its verified actual result can feed downstream work, including zero, false or null when declared. A separate Pass gate stays closed. Checkpoints export nothing; an absent promised pointer blocks the consumer rather than becoming null or a fabricated result.

#### Scenario: Retry does not revoke an applicable verdict
- **WHEN** a step is redispatched and an earlier attempt returns late
- **THEN** keep its own dispatch and step attribution. Retry alone does not invalidate it. The semantic owner judges subject, scope and qualification before application or exclusion; preserve evidence/effects either way. Mechanical accounting consumes explicit attributable decisions through the shared catalog, never verdict prose.

### Requirement: Hand off a decidable review snapshot
The coordinator SHALL name required review scope, complete inputs, assurance and gate owner, and locate each verdict's actual reviewed materials. Fixed references SHALL preserve identity; semantic reports SHALL explain applicability, qualification and gaps. The responsible reader SHALL distinguish applicable, excluded, pending, conflicting and insufficient evidence without arrival-order or ID guesses. A direct leaf invents no route.

#### Scenario: Same records, different eligibility
- **WHEN** two calls concern one candidate, one independent verdict is required and only the first returned Pass
- **THEN** that verdict applies only when its actual qualification and subject are established, even after retry. Explicit exclusion leaves pending; missing qualification is unknown. Applicable Revise requires revision; opposite applicable verdicts require resolution regardless of arrival order. A machine eligibility label is no proof of independence.

#### Scenario: Unchanged candidate is not an unchanged review
- **WHEN** candidate bytes match but goal, original baseline, binding contract or proposed combination target changed
- **THEN** do not reuse the old verdict at the new gate. Reuse requires exact required inputs and assurance, with attributable applicability evidence; incomplete identity is unknown. A label, type or matching hash cannot override mismatch. Preserve the old decision and effects.

#### Scenario: A later review supplies evidence that was missing
- **WHEN** one independent review identifies a necessary missing check and another returns Pass on the same applicable inputs
- **THEN** retain both. Close the gap only with linked qualifying evidence satisfying that check on those inputs; Pass alone leaves it unknown. Gap closure does not replace an applicable positive verdict or resolve opposing verdicts. The semantic owner settles this explicitly, not by report parsing or last-arrival wins.

### Requirement: Derive decisions from independently received observations
The semantic owner SHALL reconcile independently issued/received review history, actual qualification, all material gaps and linked resolutions before deciding the gate. Projection lists, identical hashes and parser success SHALL NOT override that inventory. Machines SHALL check explicit references and fixed state consistency, not derive semantic acceptance or missing judgments from reports.

#### Scenario: A received opposing verdict is omitted from the proposed snapshot
- **WHEN** independent history contains an applicable Pass and separate applicable Revise on the same required subject but the projection shows only Pass
- **THEN** retain the conflict and projection mismatch even if another fact is unknown. If omitted evidence identifies a gap instead, remain unknown until qualifying evidence resolves it. Unanswered calls remain pending, never manufactured adverse verdicts. An explicit owner decision must address omitted evidence; a state label cannot erase it.

### Requirement: Settle order without manufacturing data
A normal applicable result or evidenced deliberate skip SHALL satisfy an ordinary after predecessor. Successor arguments, assurance, grants and resources SHALL be checked separately. Fixed state can record an explicit result/skip relationship; it SHALL NOT infer applicability, decide a guard from prose or manufacture outputs.

#### Scenario: A join after a skipped optional branch
- **WHEN** scan returned, locate was deliberately skipped on a matched applicable false decision and report follows both
- **THEN** report using scan alone can proceed if other prerequisites hold; requiring locate's export or positive gate blocks it. An unresolved guard, checkpoint or failed predecessor leaves ordinary ordering unmet. Skip evidence locates the actual semantic decision without a synthetic call.

### Requirement: Choose assurance per transformation
A composer SHALL identify source, actual product, material misalignment risk and promised assurance before choosing checks. An independent comparison SHALL NOT be replaced by self-check or structural validation. Engineering acceptance SHALL compare complete Plan and complete candidate with applicable original intent, baseline and accepted terms; consequential or criterion/method-required findings SHALL retain independent whole-finding review.

#### Scenario: Choose assurance per transformation
- **WHEN** a feasible Plan omits an original constraint while all implementation tests pass
- **THEN** Plan comparison can reject the omission; correct Plan with broken implementation goes to the implementation owner. A local package review, integration check or collection of leaf Passes supplies no whole-candidate assurance. Simple reversible work with no stronger promise needs no invented independent gate; ordinary supported observation can return directly absent a consequential, criterion or method requirement.

### Requirement: Compose from observed outputs in an open installation
A composer SHALL be able to bind a discovered external leaf after observation and expose the combination as one callable promise. No engineering provider, fixed route or central operator registry SHALL be required. Structural bindings SHALL preserve actual producer/dispatch, selected variant and named export; semantic actors SHALL judge applicability and unchanged-input reuse.

#### Scenario: Compose from observed outputs in an open installation
- **WHEN** specialized engineering producers are absent but reviewed output is requested
- **THEN** compose qualified alternatives recursively within scope and collect required Plan and whole-candidate reviews, or checkpoint. An installed reviewer cannot produce a missing Plan/change. A minimal core, orchestration and bounded fallback can construct justified work; removing Delivery changes no shared grammar or assurance obligation.

#### Scenario: A new branch consumes an existing observation
- **WHEN** a route revision adds a follow-up selecting an earlier actual producer result
- **THEN** retain original receipt and effects and bind its named export only with established applicability and unchanged actual required inputs. No rerun is required merely for a new branch. Changed sample, wrong actual argument or different producer blocks reuse even for equal values/type/bytes and even on one route revision; missing applicability is unknown. Fixed references preserve identity, not a semantic carry-proof certificate.

#### Scenario: Evidenced branch skip before dispatch
- **WHEN** a guard is controlled by an explicit semantic decision
- **THEN** mark skipped only on its matched applicable false for the actual route/step and material subject. Missing, foreign, unknown or conflicting determination leaves pending; do not invent a child dispatch or turn unknown into an else branch.

### Requirement: Own cross-package decisions before delegating bounded work
The parent SHALL resolve decomposition assumptions, shared interface ownership and join criteria before the affected handoff. Bounded packages SHALL state actual inputs, exclusive writes, outputs, non-guarantees and receiving comparison. An unresolved cross-package choice SHALL NOT be delegated as one oversized Spec or silently chosen by a leaf; independent packages can proceed on a shared committed contract.

#### Scenario: Several independent investigations feed one public interface
- **WHEN** state, signature, review and input-ownership investigations run concurrently
- **THEN** their reports are evidence/alternatives until the parent resolves shared joins. Distinct write files alone do not make runtime-dependent work ready. Name actual consumed artifact/version and shared resources for each edge; siblings on the same base need no artificial dependency. Package/agent counts and filled headings establish no quality.

#### Scenario: A useful early result changes later work
- **WHEN** an authorized increment supplies reusable evidence or capability
- **THEN** revise later work from the observation while preserving original acceptance. Compare joint alternatives before extending an increment that harms another objective. Incremental progress is an applicable strategy, not an unconditional law; unsupported source-prior claims remain pending evidence.

### Requirement: Separate package checks from combined assurance
The parent SHALL compare the actual joined result against original purpose and accepted interfaces, inspect incompatibilities and preserve adverse evidence. Local completion, individual Passes and schema success SHALL NOT substitute for whole comparison. A controlled joined candidate SHALL carry no implicit implementation or publication grant.

#### Scenario: Individually valid packages disagree at a join
- **WHEN** producer and consumer locally pass but disagree on unit, identity, ownership or decision scope
- **THEN** keep combined acceptance closed; the responsible interface owner resolves the mismatch and rechecks affected work without restarting unrelated work. A whole-plan gate precedes consequential implementation, and the separately qualified whole-candidate gate follows actual production.
