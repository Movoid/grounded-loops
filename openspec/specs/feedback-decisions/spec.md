# feedback-decisions Specification

## Purpose

Make evidence, decisions and portable reading requirements explicit at the existing engineering workflow boundaries while preserving direct, caller-neutral use and independent review gates.

## Requirements

### Requirement: Engineering evidence changes a named decision
Guidance SHALL trace supported failures after prior effects to the recovery owner and prioritize intermediate checks by the alternatives they distinguish. If Delivery requires a performance or quality measurement, the plan submitted for independent review and freeze SHALL state its role and decision owner. Handoff SHALL pair the scoped result with the decision it supports and any unresolved tradeoff. Required final checks and comparable evidence remain binding.

#### Scenario: Failure is visible beyond the first caller
- **WHEN** a changed failure exit can follow effects on a supported path
- **THEN** identify the state visible to the owner and which next actions are valid; distinguish genuinely different recovery policies.

#### Scenario: Expensive checks or uncertain thresholds
- **WHEN** a check would change the current choice, or a measurement is for reporting, investigation or acceptance
- **THEN** run discriminating checks before choosing, defer nondiscriminating expense to a stable candidate when appropriate, and do not infer a hard threshold from the measured value.

#### Scenario: Returning an independently reviewed plan only
- **WHEN** the proposal requires a measurement but does not say how its result affects the decision or who decides
- **THEN** resolve both before independent plan acceptance, even if measurement is later. Reporting alone needs no invented cutoff; a plan without relevant measurements needs no metric step.

### Requirement: Calls retain their original independence
Guidance SHALL route by result and responsibility rather than an inventory, mandatory hierarchy or agent count. It SHALL distinguish assurance, authority and reservations. Each applicable separately issued ordinary Revise SHALL count once at its responsible host, including repeated same-reviewer Revise. Three consecutive applicable review rejections or delegated-task failures SHALL trigger their respective direction checks; unrelated successes SHALL NOT reset either sequence.

#### Scenario: Repeated failure under different owners
- **WHEN** reviewing a sequence of attempts
- **THEN** count distinct qualifying attempts once, reset only on applicable success, and reassess implementation versus decomposition as appropriate. Before the established three-failure threshold an evidenced shared cause supports local reconsideration and authorized correction, not an early independent direction commission. At the threshold obtain required independent cumulative service before another affected correction; preserve unknown holds and issued lifetime positions.

#### Scenario: A supported adverse review is not failed review execution
- **WHEN** a reviewer completes its assignment with a supported ordinary Revise
- **THEN** the responsible subject owner counts one applicable review rejection, not a delegated-task execution failure; a valid negative result, checkpoint, duplicate notification, unresolved return or direction verdict does not manufacture an ordinary failure.

#### Scenario: Identity changes do not erase a host series
- **WHEN** work changes executor, input revision, method, branch, dispatch or name while the responsible owner judges it to concern the same assignment or behavior
- **THEN** preserve that series and its unresolved evidence; only applicable success resets its own consecutive streak, never cumulative issued direction positions. A materially changed assignment needs an attributable owner decision and linked history, not a rename reset.

### Requirement: Delivery binds evidence to the right checkpoint
A direct Delivery call SHALL distinguish existing evidence a caller can supply from evidence obtained during the assignment. Each independent reviewer receives accessible decision-specific inputs; an unavailable essential input blocks its verdict. Where an OpenSpec operation is chosen, bind its ordinary Skill from the intended action, artifact state and authority, rather than requiring a fixed pipeline.

#### Scenario: No checks exist yet at entry
- **WHEN** Delivery starts from a goal and identifiable baseline with no precomputed checks
- **THEN** it can gather plan evidence within scope, and on authorized implementation gather candidate-specific checks. If an essential source is inaccessible, identify the missing input and affected decision. Do not substitute a prior verdict for evidence.

### Requirement: Portable readings follow the selected promise
The complete package and a selected subset SHALL distinguish required methods and their active prerequisites from supplementary reading. A missing indispensable file or reviewer blocks the affected promise with a concrete diagnostic; unrelated or ordinary routes remain usable. Published reusable guidance SHALL teach the decision without needing an incident and use examples only briefly and explicitly when they clarify a choice.

#### Scenario: Only core and Investigation are installed
- **WHEN** choosing a simple observation, a method requiring omitted reading, or a conclusion requiring independent review
- **THEN** the first can return, the second identifies the missing resource and step unless explicitly supplied, and the third cannot claim reviewed assurance without the reviewer. A performance resource is not a callable operator.

### Requirement: Offline maintenance checks structure without claiming dispatch
A repository maintenance check SHALL distinguish broken installed paths, anchors or signatures from deliberately omitted portions and external or late-bound dependencies. It SHALL check the complete bundle and exercise a representative subset without imposing a runtime dependency on readers.

#### Scenario: A package is trimmed or damaged
- **WHEN** a maintainer checks the reference bundle and a chosen subset
- **THEN** malformed local entries, invalid bundled targets and broken fragments are identifiable; expected absences are reported at their own scope, not as global dispatch failures.

### Requirement: Supply decision evidence without steering the verdict
The common reading SHALL identify usable decision evidence and verdict-priming inputs for direct and composed reviews. Initial independent ordinary review SHALL use a self-contained unprimed brief; ordinary repair SHALL return to that same reviewer with its findings, exact complete changed subject and relevant evidence. Continuation SHALL NOT be represented as a new independent initial context or as closure of only the latest finding.

#### Scenario: A reviewer is deciding whether a finding is supported
- **WHEN** preparing the reviewer's inputs
- **THEN** supply the question, proposed finding, relevant original source artifacts, observations and limits. For initial independent ordinary review exclude private reasoning, prior current-subject verdicts, advocacy, the author's diagnosis of what the reviewer should find and the desired answer. For ordinary follow-up retain that reviewer's own findings and supply the whole changed subject and factual response evidence, without importing another reviewer's private opinions.

#### Scenario: A correction addresses the last finding but breaks another promise
- **WHEN** the same reviewer receives an ordinary repaired proposal or candidate
- **THEN** assess the entire assigned baseline-to-revision scope against its binding inputs, including unresolved findings and effects of the repair; a focused finding-closure check alone is not whole-subject acceptance.

#### Scenario: The continuing reviewer is unavailable
- **WHEN** a correction is ready but its required reviewer cannot continue
- **THEN** preserve the findings and report the blocked gate or resumable checkpoint; the executor does not shop for another reviewer or waive continuity. Any changed review requirement needs its authorized owner's decision and an explicitly new engagement, which does not itself close findings or reset history.

### Requirement: Locate duplicated prose during package maintenance
The full package check SHALL give file and line locations for matching top-level prose paragraphs in different package documents. Such a match is advisory and leaves the structural verdict intact.

#### Scenario: Copied paragraph and a fenced quotation
- **WHEN** two documents contain the same prose paragraph and a third reproduces it in a code fence
- **THEN** the two prose locations are reported and the fenced text contributes no location.

### Requirement: Rebind relative qualifications when applying a historical decision
The responsible gate owner SHALL authenticate the historical judgment on its original issue and re-evaluate evidenced actors, contexts and disclosure coverage against the current gate's independently supplied subject, eligibility requirements and target bindings. Historical verdict and current applicability SHALL be reported separately. Programs SHALL check explicit identities and references, not infer eligibility, authority or truth from proof flags, hashes or matching structure.

#### Scenario: Historical reviewer becomes the accountable executor
- **WHEN** the required public subject stays unchanged but the reviewer on the original eligible Pass is now the enclosing Delivery executor
- **THEN** keep the original receipt and exclude it from this gate. Under an unchanged eligible owner the same receipt can count once; absent a material target with no known violation, qualification is unknown, not a Pass.

#### Scenario: Identical structure carries different eligibility evidence
- **WHEN** two well-formed historical receipts have the same structural reference shape but attributable evidence establishes a prohibited disclosure for one and leaves coverage unresolved for the other
- **THEN** the semantic owner excludes the first and reports the second as unknown. Mechanical identity validation establishes neither independence nor a qualified Pass; it does not silently relax the original eligibility requirement.

### Requirement: Check the claimed edge on evidence received
Machines SHALL compare explicit catalog identities, exact references and fixed operations only. The responsible owner SHALL compare required and observed subject, scope, assurance, return identity, eligibility evidence, verdict and outstanding gaps using attributable sources and semantic attachments. A delivery seal identifies a transmission, not semantic sameness, independent context, complete coverage or effect authority.

#### Scenario: Check the claimed edge on evidence received
- **WHEN** the same inputs reach a new dispatch, or a reviewer's delegated context received private reasoning
- **THEN** retain an applicable earlier decision for the same subject; exclude a known contaminated decision and identify unknown disclosure coverage as unknown. Absence of a claim is not a missing independent review of low-risk work.

#### Scenario: Pass received with evidence about the wrong context
- **WHEN** the semantic receipt matches its public subject but the owner can only substantiate who ran a different dispatch or context
- **THEN** the observed decision is not a qualified Pass; report the missing assignment/execution join, preserve the receipt and keep the gate closed. An attributable matching Pass with adequate coverage and no material gap or conflict opens only that assurance gate.

#### Scenario: The reviewer context was observed but its contributing subtree was not
- **WHEN** a matching Pass has owner-observed delivery but no sufficient attributed account of all delegated review contexts
- **THEN** the gate is unknown even with no listed gaps; require an explicit attributable coverage account and connected evidence, and reject any independently known prohibited disclosure. A typed or Boolean assertion of coverage does not replace that semantic obligation.

#### Scenario: Reviewed delivery owner delegated all production
- **WHEN** the delivery executor D delegates a plan to P and a candidate to I but offers D under a clean context for either independent gate
- **THEN** reject D. Bind each gate to its accountable delivery executor, actual subject producers, initially fresh independent context and permitted disclosure tree; known violation is ineligible, missing evidence is unknown. An independently qualified R can review and continue ordinary repairs. Ordinary non-review reuse is unaffected.

### Requirement: Move finding assurance to the decision owner
Investigation and a composer returning a combined finding SHALL independently validate consequential conclusions and those requiring review by criterion or selected method, including complex comparisons and extended investigation.

#### Scenario: Move finding assurance to the decision owner
- **WHEN** only an ordinary supported observation is needed, or a complex method is chosen without a reviewer
- **THEN** return the first directly; block the affected conclusion in the second case without depending on an unrelated delivery manual.

### Requirement: Account direction service at its actual host boundary
Each host SHALL retain cumulative history and at most three issued direct direction positions. Only qualifying attempts issued strictly after actual qualified owner service SHALL enter the next streak. Service SHALL include independent cumulative review and the responsible owner's disposition of material findings. Issue, receipt or a claimed service flag alone SHALL NOT advance that boundary or release affected work.

#### Scenario: A late result crosses a direction boundary
- **WHEN** a pre-service attempt returns after actual qualified owner service and a newly issued attempt also fails
- **THEN** preserve both in cumulative evidence but include only the latter in the post-service streak. An attempt issued between direction issue or receipt and actual qualified service remains before that boundary; late evidence still informs the next semantic decision.

#### Scenario: The third service is followed by another triple
- **WHEN** three consecutive further applicable failures were issued strictly after the third actual qualified service
- **THEN** end that host invocation as failed and return one failed edge to its direct parent, not separate propagated failures for every local rejection. Do not issue a fourth direct direction review, reopen the host, refund positions or reset through a rename, transfer or input change. Each recursive host has its own bound.

#### Scenario: A distinct direction attempt fails to provide service
- **WHEN** a logical direct direction invocation is issued but cannot furnish qualified service
- **THEN** retain its consumed issued position and affected hold. A replay, retransmission or ownership transfer of that same logical service adds no position; a distinct issue consumes another. Missing service cannot establish a next streak, and exhaustion with no permitted continuation returns terminal inability rather than issuing a fourth attempt.

#### Scenario: Early reconsideration and off-policy issues remain visible
- **WHEN** a common cause warrants reconsideration before a mandatory threshold, or a direct direction position was already issued off-policy
- **THEN** use earlier evidence for local reconsideration, inspection and authorized correction or route revision, not for an independent direction commission before the established threshold. Count actual distinct direct direction issues within the host bound, including already actual early or off-policy issues; retain policy violations without refund or relabeling. Recording an issue grants no commission permission or qualified service. Resource shortage is a blocker, not an adverse vote.

### Requirement: Automate arithmetic without automating semantic judgments
Accounting SHALL consume explicit owner-issued occurrences, settlements and service actions in the shared catalog. Programs SHALL validate identity, issue order, deduplication and fixed arithmetic; they SHALL NOT infer applicability, same behavior, Revise, service qualification, evidence truth or authority from prose or proof booleans. Unresolved material settlements SHALL remain visible and hold affected continuation; arithmetic readiness SHALL NOT authorize dispatch.

#### Scenario: Same reviewer returns three successive applicable Revise results
- **WHEN** the owner receives three separately issued, attributable ordinary reviews from that reviewer and explicitly settles each as an applicable rejection
- **THEN** count three rejections once each and obtain required independent direction service before another affected local correction. A duplicate return adds none; a direction Revise neither increments nor resets the ordinary streak and does not replace ordinary acceptance.

#### Scenario: Arrival order differs from issue order
- **WHEN** overlapping attempts return out of order and an unsettled issued occurrence could change the threshold
- **THEN** retain immutable issue ordering and reconcile the material unknown or hold for direction, without guessing a success or failure. Unrelated success, repeated settlements or mechanically valid syntax cannot conceal the unknown.

### Requirement: Direction reviews inspect cumulative work rather than just reports
Independent direction review SHALL examine the entitled cumulative recursive host trace and relevant actual workspace products, compare original purpose with current decomposition and distinguish contract, implementation, method and evidence defects. It SHALL progressively traverse references, state the accessed cut and limits, and work in its own workspace. Its verdict SHALL NOT authorize effects, amend caller promises or add an ordinary failure.

#### Scenario: Repeated green regressions coexist with a broken contract
- **WHEN** retained tests pass but the current executable model omits an original invariant
- **THEN** inspect the premise and source-grounded counterexample, route correction to its owner and preserve measured results with their limits rather than treating them as whole assurance. Core invariant or state-machine defects are blockers; optional wording or elegance improvements remain suggestions.

#### Scenario: The next service needs more than the latest three reports
- **WHEN** a host needs another direction service after earlier failures, revisions and nested calls
- **THEN** expose the entire entitled host prefix, previous services and referenced recursive child intervals progressively, without flattening or recursively copying all YAML. A stale childless endpoint or accessible report alone does not establish complete current coverage; missing intervals remain explicit unknowns.

#### Scenario: Review needs an experiment or a frozen-term change
- **WHEN** direction analysis needs executable investigation or finds a binding upstream premise contradicted
- **THEN** permit read/write/execute experiments in the reviewer's own workspace within its grant, never arbitrary mutation of coordinated caller records or another workspace. Return attributable evidence and suggestions; the proper input owner decides any term change. Under a caller-required Git policy commit the return before notification.
