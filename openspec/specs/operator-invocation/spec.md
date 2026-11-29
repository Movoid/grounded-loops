# operator-invocation Specification

## Purpose

Make an installed workflow callable from its public interface without prior knowledge of its internal steps, bundled neighbors or the identity of its caller.

## Requirements

### Requirement: Discover the installation, not a fixed inventory
The common entry SHALL discover actual installed entries without listing operators or maintaining a separate registry. Adding or removing a package requires no root or sibling edits. A listed candidate need not be callable; an invalid entry does not hide others. Explicit external Loops and accessible ordinary Skills need not be copied into the bundle. The shared state catalog SHALL NOT be an operator allowlist.

#### Scenario: Change the installed set
- **WHEN** an unfamiliar operator is added and a shipped one removed in a portable installation
- **THEN** a fresh caller can discover the new promise and no longer select the absent entry from a stale menu. No automatic installation or host-specific recursive registration is necessary.

### Requirement: Bind calls from the public signature before executing
Each Loop SHALL expose a separate YAML signature with modes, named arguments/carriers/types, omission, variants/exports, dependencies and semantic references for result/assurance, effects and continuation. Its grammar SHALL be separate from JSON state/transport, opaque semantics and pseudocode. Inherited context need not be repeated. A caller SHALL bind or name missing choices before work without procedure/history; authority and reviewer independence remain explicit.

#### Scenario: Plan is not a change or a permission grant
- **WHEN** binding Delivery to plan-only, explicitly authorized full change, full change without write authority, or an ambiguous request
- **THEN** respectively return the reviewed plan and stop; after an applicable spec pass proceed without asking again; return the reviewed plan identifying the missing implementation authority at the gate; or report the missing choice before work. Plan mode does not require whole-candidate review (`implementation-review#change`). If producing evidence for a plan activates a method's independent finding review, resolve that dependency before relying on the finding. The full change requires both assurances and final review on the exact candidate. An applicable supplied plan verdict may be reused, never fabricated.

#### Scenario: Dispatch to an executor without parent history
- **WHEN** another executor takes a bound call
- **THEN** use accessible core then selected entry and its separate signature, exact mode, named arguments, bounded context and expected return. Extra instructions cannot replace a binding, widen authority, relax assurance or steer review. An unresolved required argument is reported by name.

#### Scenario: Structure does not establish permission or meaning
- **WHEN** a call matches its signature, and its effect-ceiling attachment names a write but no applicable grant authorizes that actual resource
- **THEN** structural binding succeeds only as structure; the executor does not perform the write, treat the ceiling as a grant or infer semantic eligibility from schema validity

#### Scenario: The signature is absent or incompatible
- **WHEN** only an old inline signature or an unsupported signature grammar is available
- **THEN** the caller names the missing or incompatible interface before dispatch and does not infer a replacement from the procedure

### Requirement: Resolve each applicable dependency or report it
Callers and executors SHALL resolve applicable Loop, ordinary Skill and resource dependencies before dependent work, separately from arguments. An unresolved, ambiguous or incompatible prerequisite identifies the caller/mode, dependency and affected step or assurance. No silent skip, implicit install or weaker success. Unrelated modes remain usable; optional aids cannot be necessary for the promise.

#### Scenario: Transitive and ordinary dependency failure
- **WHEN** a chosen route requires a Loop which in turn needs a missing ordinary Skill, while another route does not
- **THEN** identify the broken dependency chain, block the affected work only, and allow a retry after an accessible matching binding is supplied. A routine, unfavorable domain result is not a binding failure.

#### Scenario: A reading names an indispensable follow-on reading
- **WHEN** the selected method requires an accessible file whose necessary linked resource is missing
- **THEN** identify the originating step and missing resource before relying on that method; background links do not activate unrelated prerequisites

### Requirement: Create extensions using the same interface
The Creator SHALL use this protocol and the separate shared signature grammar for its own call, for comparing available contracts, for each call in a proposed composition, and for the public signature of a newly authored directory. A fresh consumer SHALL bind that directory without parent history or registry edits and detect an unsatisfied prerequisite without executing the affected operation. Domain-specific judgment SHALL NOT require new state fields.

#### Scenario: Author, discover, bind and remove
- **WHEN** an authored operator with a conditional dependency is copied into an existing set
- **THEN** a separate consumer can bind a valid route and interpret an adverse normal return, diagnose the unavailable route, and cease discovering the extension after it is removed. A package exercise establishes interoperability at the documented boundary, not native runtime scheduling.

### Requirement: Use a shared representation for calls and observed returns
Call/Return SHALL use the selected closed-catalog JSON shapes and match invocation/dispatch. Actual mode and named materials SHALL be bound by selected typed joins or the direct leaf's semantic assignment; route revision/step SHALL remain explicit in opaque route references. A null typed Binding SHALL NOT claim a machine mode echo. Agents SHALL preserve raw intake, deliver committed files or byte-identical attachments and validate final bytes against the actual assignment.

#### Scenario: Natural request and structured assignment
- **WHEN** the same inputs bind the same public mode by prose or structured call
- **THEN** capture the original human input and bind a file call; both yield the same work boundary. A fresh executor can load core then the selected entry assets/signature, identify the actual mode and named materials and return a result or named missing input. The consumer matches invocation/dispatch mechanically and checks actual mode fulfillment against the selected signature/assignment. Evidence, assurance and open decisions remain opaque referenced materials, not machine-derived semantic facts or publication authority.

#### Scenario: An untyped leaf does not echo a mode field
- **WHEN** a direct Call has null typed Binding and its Return has null Binding/Materialization
- **THEN** use the selected JSON shapes and invocation/dispatch join without adding mode or inventing typed records; the actual mode and named input obligation remain in the accessible semantic assignment, and the responsible consumer checks fulfillment rather than claiming that the state reader parsed that attachment

#### Scenario: A routed dispatch retains its selected step
- **WHEN** a caller dispatches a step of its selected route
- **THEN** preserve its declared parent Index reference and exact route revision/step in the opaque assignment/route context; the selected typed Binding supplies the actual signature/mode and exact producer/export joins. A null typed Binding is the ordinary unrouted leaf, not a way to omit a routed binding. No route revision/step fields or Call/Return mode echo are invented, and semantic attribution is not dropped merely because it is not a state field

#### Scenario: Local and remote executors supply different handles
- **WHEN** two attempts target the same worker or mode
- **THEN** each dispatch has a distinct ID and its return echoes that ID and the logical invocation. An unambiguous harness job ID may be the dispatch ID. A reusable worker/session is neither an attempt count nor a join key.

#### Scenario: Transferred checkpoint versus a new attempt
- **WHEN** another worker takes over a checkpoint, or the caller retries after that invocation ended in failure
- **THEN** record a new dispatch in both cases. Transfer retains the invocation and links the preceding dispatch; reconcile work, prior effects and reservations before resuming. Retry identifies the ended invocation as predecessor and starts a new invocation. Count a demonstrated failed attempt once, never a transfer, duplicate notice, unanswered dispatch or a supported negative verdict. A late notice remains attributable to the dispatch that produced it.

### Requirement: Every operator has the same invocation failure boundary
Every operator mode SHALL distinguish its promised result from invocation failure. End the invocation as failed if it cannot deliver a valid result and no permitted local adjustment or continuation of the same undertaking can restore it. Return the scoped reason, evidence, effects and outstanding decision to the direct caller. A resumable blocker SHALL yield a checkpoint; absent observations SHALL remain unknown, not a verdict or proved failure.

#### Scenario: The reviewer itself can fail
- **WHEN** a reviewer returns a supported Revise, or discovers that it authored the submission and therefore cannot independently decide its assigned review
- **THEN** the former completed its invocation; the gate stays closed. In the latter, if no legitimate independent continuation of that invocation exists, return failure, no verdict, and the reason to the caller. The caller can commission a fresh independent invocation. A mode's supported InsufficientEvidence verdict is a completed decision with limited assurance, not evidence of execution failure.

#### Scenario: An unfamiliar leaf has no special error policy
- **WHEN** a leaf is bound to compare two exact samples and one is temporarily unreadable, demonstrably irretrievable with no permitted equivalent, or validly differs from the other
- **THEN** checkpoint with the missing input and resume condition, fail to the direct caller with evidence of permanent loss, or return the valid comparison, respectively. Changing to a different sample would be a different assignment. These meanings apply to installed, authored and external operators without an operator allowlist or outer coordinator.

#### Scenario: Late delivery does not move a failure past an applicable success
- **WHEN** attempts A, B, C, D were issued in that order for one promised task, B succeeded, and A's failure is reported after B followed by failures of C and D
- **THEN** the failure streak is two, not three. Preserve task identity, caller-assigned issue order and observed terminal outcomes across transfers and route revisions. A different worker or dispatch is not a new task; a materially changed promised outcome or acceptance basis gets its own series without erasing the old one. Other tasks, duplicates, missing returns and transfer checkpoints are not reset events. If missing outcomes could decide the threshold, preserve the uncertainty rather than invent a failure or bypass the direction check. This example does not define the parent-owned service/review counter release boundary.

### Requirement: Type each protocol document at its receiving role
Protocol readers SHALL check the selected catalog and receiving role before decoding state JSON. The separate signature SHALL use its selected YAML grammar; explicitly selected type.schema/data.json consumers SHALL use their JSON grammars. Raw business data, original prompts and opaque reports SHALL NOT need protocol tags or become protocol records because they resemble YAML/JSON. Encoding SHALL follow role, not extension or content guessing.

#### Scenario: Pinned evidence has the wrong kind or version
- **WHEN** a required protocol assignment reference resolves to matching bytes for a different kind, an unsupported version or untagged content
- **THEN** diagnose the incompatible role and keep the dependent decision blocked; a digest or familiar key shape cannot restore evidence. A raw data role does not auto-promote YAML-looking input into a protocol file.

### Requirement: Re-evaluate authority for a bounded effect on delivered evidence
The responsible agent SHALL compare the proposed operation and actual resource with the attributable grant and caller-supplied updates for the invocation. A known applicable withdrawal SHALL close further affected work; material uncertainty SHALL NOT mean no change. Identity, accepted-input state and structural binding SHALL NOT prove authorization, semantic applicability or a safe continuation boundary.

#### Scenario: Same issued call with a later authority update
- **WHEN** the next proposed write follows a completed write and an applicable withdrawal is delivered
- **THEN** retain the earlier effect and stop the next one; a demonstrably unrelated update alone does not stop it. A structurally valid call is neither a live grant nor proof of the actual resource.

#### Scenario: An authority-changing proposal is unresolved
- **WHEN** a proposed update can affect permission for the next effect and its applicability has not been resolved
- **THEN** checkpoint the affected work at the responsible boundary, preserve the proposal, original call materials and any existing accepted basis, and do not execute on the assumption that an unaccepted proposal is irrelevant

#### Scenario: Lazy control cannot erase a delivered change
- **WHEN** no input-control record exists but delivered evidence can materially change the scope, grant or currentness of the next work or result
- **THEN** the responsible agent reconciles that evidence and holds affected continuation while its impact is unresolved; absence of a controller or record does not establish that the event never occurred or the old work remains current

### Requirement: Reconstruct an output-derived argument at the receiver
For an output-derived argument the sender SHALL deliver a pinned materialization and selected route/producer provenance. The receiver SHALL independently select the actual invocation/dispatch/result, match its public return variant/export, and compare the value or exact file with the consumer's carrier/type. A wrong producer, variant, export or source SHALL NOT bind even when bytes or scalar values match. Structural success SHALL NOT establish semantic fitness or authority.

#### Scenario: Two observations have the same value
- **WHEN** a cold receiver gets an integer zero from a correctly hashed alternate dispatch instead of the independently selected one
- **THEN** the selected provenance mismatch blocks the dependent call; a fully matched zero binds and its downstream return remains attributable.

#### Scenario: Null is not absence and zero is not failure
- **WHEN** a selected export explicitly contains null, zero, false or a negative value and the public consumer type admits it
- **THEN** that exact value binds without truthiness coercion; an omitted export, incompatible type or wrong variant remains a binding failure, while an allowed adverse domain result remains a result

#### Scenario: Equal bytes do not select the export or file source
- **WHEN** an alternate export, result variant or file from another source has the same bytes as the selected one
- **THEN** the receiver checks the independent selection, export membership, exact source and consumer carrier before binding and does not let the sender's copied carrier select its own producer

#### Scenario: A checkpoint has no promised result export
- **WHEN** a child only supplied a checkpoint, an unknown observation or a failed invocation rather than the selected result variant
- **THEN** the dependent edge remains blocked and does not extract a promised result from a report's prose

### Requirement: Distinguish an unmatchable envelope from a blocked operation
A receiver SHALL reject an unidentifiable envelope and SHALL return a matched checkpoint before effects when a valid identity and selected mode name a missing business argument. A malformed structural binding SHALL be diagnosed separately from a missing semantic decision; neither SHALL be converted to a supported negative domain verdict.

#### Scenario: Distinguish an unmatchable envelope from a blocked operation
- **WHEN** a dispatch lacks its ID, or an identified comparison lacks its baseline
- **THEN** respectively reject transport or name baseline, owner and next action; never count another dispatch's receipt.

### Requirement: Bound a fallback call
An open-ended installed leaf SHALL require a bounded objective, inputs, extractable pseudocode procedure or referenced body, permitted effects and observable acceptance through the same signature and state boundaries. An authority or required review deficit SHALL NOT be discharged by the fallback.

#### Scenario: Bound a fallback call
- **WHEN** no installed specialist promises the task or the caller lacks its named independent reviewer
- **THEN** bind a scoped operation for the former; report the latter and preserve the original gate.

### Requirement: Separate public binding from optional input control
A public typed Binding SHALL describe structural fulfillment, not accepted-input control state. Complete ordinary calls SHALL be able to return without Input records or never/accepted/unknown claims. Absence of control SHALL NOT establish that no relevant input was delivered or that scope, grant or currentness is unchanged. Enabling input control SHALL require an evidenced initial state and preserve applicable input obligations.

#### Scenario: Complete direct arguments need no input controller
- **WHEN** an ordinary direct comparison has all required named materials, no input-control record and no delivered applicable change or unresolved input obligation
- **THEN** it can return its admitted result, including false or another adverse result, without manufacturing Input, an accepted revision or a never/accepted/unknown control-state claim

#### Scenario: A valid empty binding needs no input controller
- **WHEN** a direct mode has no required arguments or its omission rules make an empty argument map complete, and no applicable input work is unresolved
- **THEN** that complete public binding permits the ordinary result without enabling input control, inventing values or imposing a fictitious first-supply checkpoint

#### Scenario: A typed Binding does not register acceptance
- **WHEN** an explicit shared Binding validates the selected materials, public argument types or actual producer exports
- **THEN** its success establishes only the checked structural relationships and neither enables Input nor supplies an accepted revision, current accepted-input claim, authority or semantic fitness

#### Scenario: Complete initial materials survive rejected updates
- **WHEN** an immutable initial call is complete and current, input control records that no supply or update was ever accepted, and all delivered relevant updates are rejected with no unresolved impact, barrier or required acknowledgement
- **THEN** the call can return normally from its original materials while control remains known never; registering Input does not force initial accepted revision one or fake accepted revision zero

### Requirement: Keep input ownership distinct from the active executor
An input proposal SHALL identify its owning invocation/boundary and intended subject separately from the currently active frame, executor and dispatch. The owner SHALL resolve the actual affected boundary and semantic impact. A nested worker or enquiry SHALL NOT change accepted input merely by receiving text or becoming active.

#### Scenario: A parent update arrives while a reviewer runs
- **WHEN** the parent input owner receives a proposed scope change while a reviewer child is active
- **THEN** preserve both identities, stop affected continuation pending reconciliation, and route the owner's decision to the actual affected frame without granting the reviewer authority to rewrite the parent's accepted input

#### Scenario: An enquiry asks for progress
- **WHEN** the user asks what has happened without changing the undertaking
- **THEN** preserve and answer the enquiry without silently accepting a new scope, issuing a new invocation or resetting applicable review history

### Requirement: Preserve proposals until an attributable disposition
Each request SHALL retain immutable identity, source, subject, candidate and established base. Evidenced nonacceptance SHALL differ from unknown. Receipt SHALL NOT mean acceptance. Owner decisions and pending/deferred/rejected/accepted dispositions SHALL remain attributable without rewriting history. Recording SHALL respect actual reporting delegation, without universal business-execution safe-point, co-held-actor or executor-token premises.

#### Scenario: A newer proposal arrives before the first is decided
- **WHEN** two requests target the same accepted base
- **THEN** both remain attributable and neither silently supersedes the other; after one changes the base the other requires re-evaluation rather than automatic acceptance

#### Scenario: A proposal is deferred or rejected
- **WHEN** the owner decides not to incorporate a request at the current boundary
- **THEN** the disposition and rationale remain visible, the accepted binding is unchanged, and a deferred unresolved impact continues to block affected work

#### Scenario: A delegated reporter records a negative or deferred decision
- **WHEN** an actor has actual delegated authority to report the owner decision but is not the current business executor
- **THEN** it may record that report within the delegation without an invented execution token or universal co-held-actor rule; this does not grant acceptance authority or discharge an unresolved affected-work obligation

### Requirement: Distinguish never accepted from unknown and first supply
Enabled input control SHALL distinguish never having accepted a supply/update, known acceptance and unknown on evidence. Never SHALL NOT mean that immutable initial call materials are absent. Before real acceptance there SHALL be no invented accepted revision/material. First complete acceptance from established nonacceptance SHALL be revision one; duplicate receipt SHALL NOT advance it. Admitted null SHALL differ from no binding; absent control SHALL make no control-state claim.

#### Scenario: A required argument has never been supplied
- **WHEN** an identified call lacks its required baseline and enabled input control establishes that no input has been accepted
- **THEN** return a matched checkpoint naming baseline and its owner, preserving never-accepted state rather than fabricated accepted revision zero

#### Scenario: First supply completes the binding
- **WHEN** the owner accepts a complete baseline from the established never-accepted base after the initial checkpoint
- **THEN** publish accepted revision one and its actual material consistently before resumption; an identical repeated observation does not create revision two

#### Scenario: The initial call is already complete
- **WHEN** input control is enabled with established nonacceptance and the owner actually decides to accept a complete initial supply, including a valid complete empty binding
- **THEN** first real acceptance is revision one without a fictitious checkpoint; merely enabling control does not require that decision or relabel complete immutable initial materials as accepted

#### Scenario: Recovery cannot establish the accepted base
- **WHEN** recovery of selected input control lacks enough evidence to know whether first supply was accepted
- **THEN** retain unknown, reconcile the actual state and do not initialize never-accepted state or overwrite a potentially accepted binding

### Requirement: Accept an update as one locally consistent boundary decision
Acceptance SHALL validate the evidenced current base and responsible boundary and consistently update accepted binding, request disposition, continuation barrier and acknowledgement. No success acknowledgement SHALL precede visible acceptance. Structural checks SHALL NOT decide impact, grant authority, select a safe point or substitute for the owner's semantic decision.

#### Scenario: A child is active when a valid update is accepted
- **WHEN** the owner supplies an attributable decision for the affected frame at its actual continuation boundary
- **THEN** the local acceptance state and acknowledgement agree, affected dependent work uses the new accepted input, and the same nonterminal invocation/workspace and historical decisions are retained

#### Scenario: A binding check fails during acceptance
- **WHEN** the proposed input has wrong producer/export provenance or a missing required argument
- **THEN** the responsible owner and any explicitly selected structural consumer hold acceptance and its success acknowledgement, preserve the request and expose the failed relationship; the Input reader does not decode the opaque candidate or automatically manufacture a typed Binding

#### Scenario: Two acceptances race
- **WHEN** two decisions use the same expected accepted revision
- **THEN** only the decision that still matches the current base advances it; the stale decision neither overwrites accepted input nor acknowledges success

### Requirement: Close input continuation without erasing unresolved history
A normal result SHALL require complete current inputs and no known unresolved applicable request, barrier or required acknowledgement. Complete immutable initial materials SHALL suffice with known-never control. Unknown current basis SHALL block; accepted input SHALL stay current and consistent. Checkpoints SHALL retain resume conditions; failed returns SHALL retain open history without fake acceptance. Terminal input transitions SHALL be rejected; late acknowledgements SHALL stay historical.

#### Scenario: An unknown current-input basis remains unresolved
- **WHEN** initial arguments are structurally complete but selected input-control recovery cannot establish whether a later supply/update was accepted and which materials are current
- **THEN** hold the affected result and reconcile the actual basis without converting missing records into never, discarding a possible acceptance or manufacturing accepted input

#### Scenario: An earlier accepted binding is no longer established current
- **WHEN** enabled control retains accepted input but relevant delivered evidence leaves its current scope, grant or affected-work reconciliation unresolved
- **THEN** preserve the actual accepted binding and hold affected result or continuation until reconciliation; neither a typed Binding nor omission of a new control record makes the old result current

#### Scenario: Result races with an unresolved scope change
- **WHEN** a worker proposes result while an applicable request or required acknowledgement remains unresolved
- **THEN** result is withheld at the owning boundary until reconciliation, rather than releasing old work as current or discarding the request

#### Scenario: Terminal failure retains an unresolved request
- **WHEN** the invocation demonstrably cannot deliver and an input request is still unresolved
- **THEN** failure returns to the direct caller with that open item and evidence; it does not fake acceptance merely to satisfy a success-only closure condition

#### Scenario: A terminal invocation receives first supply or a late acknowledgement
- **WHEN** a result or failed invocation later receives a proposed first supply, update or stale acknowledgement
- **THEN** retain the event as historical, do not reopen or replace its accepted binding, and require an explicitly new invocation for a new undertaking
