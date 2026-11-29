# reusable-engineering-guidance Specification

## Purpose

Help readers make and explain engineering decisions on another project without needing the history of the project where a lesson was learned.

## Requirements

### Requirement: Teach the decision, not the case
The skill entry, linked guidance and README SHALL explain when a decision arises, what evidence matters and how to act on it. They SHALL keep project histories, recognizable retellings and invented business scenarios out of reusable instructions. Technical details belong when they distinguish choices the reader needs to make.

#### Scenario: A case revealed a useful rule
- **WHEN** a lesson depends on a particular project's actors, data or incident to make sense
- **THEN** the author states the underlying question and evidence in terms another project can use, leaving the case in its evidence record. Renaming the actors alone does not suffice.

#### Scenario: A technical distinction changes the decision
- **WHEN** generalizing a passage would erase a necessary condition, exception or difference between two technical concepts
- **THEN** the author keeps and explains that distinction, without reconstructing the project that prompted it.

### Requirement: Make instructions usable without guessing
Guidance SHALL identify who acts, under what condition and what they do. Human-facing returns SHALL be readable; agent-facing instructions SHALL permit precise dense prose, code or pseudocode without a human-readability requirement. Preserve the strength and scope of existing rules except requested changes. Chinese overview and English guidance SHALL give compatible advice. Readability and template headings SHALL NOT substitute for resolved decisions or interfaces.

#### Scenario: A reader has no project history
- **WHEN** a reader applies a changed instruction to a new situation
- **THEN** the reader can explain the next action and why a different action would be appropriate if the relevant condition changed, without guessing what a metaphor or undefined term means.

### Requirement: Test the promise that could break
The skill SHALL tell readers to identify the requirement or supported observable consequence at risk, derive the expected result independently of the current implementation, and reuse a check that would catch the same regression. Add a permanent check only for meaningful missing coverage. An internal detail matters if a requirement binds it or evidence connects it to a consequential observable effect; where possible, test the effect directly.

#### Scenario: A valid alternative fails a test
- **WHEN** another implementation meets the same requirements but fails an assertion tied only to how the current implementation works
- **THEN** the reader removes the assertion if it protects no obligation or existing checks already catch the same regression. If removal would leave a real obligation untested, the reader replaces it with a check of that obligation. Correct code does not change merely to satisfy the old assertion.

#### Scenario: A real obligation is broken
- **WHEN** a check fails because a requirement or a supported observable outcome is violated
- **THEN** the reader retains coverage of that obligation and fixes the implementation rather than weakening the expected result.

### Requirement: Check the premise separately from the consequence
The skill SHALL distinguish evidence that a condition can occur on a supported path from evidence showing what happens if it occurs. Readers SHALL label a hypothetical as such. An invented input alone SHALL NOT justify a claim about a real producer, a review blocker or a permanent regression case. An explicit contract can require handling a condition even without an observed incident.

#### Scenario: A fixture can force a disputed condition
- **WHEN** a test demonstrates a failure only after forcing a state and reachability matters to the claim
- **THEN** the reader looks for a requirement, source trace or observation supporting that premise. If it is ruled out, the reader drops the finding for that path; if unresolved, the reader reports the uncertainty instead of declaring a defect. The conditional result remains usable for what it shows.

### Requirement: Stop when further testing has no identified purpose
The guidance SHALL tell readers to run required checks and checks for the identified risks. After they pass, readers SHALL stop expanding or repeating tests unless a change, a failure or a specific unresolved risk gives another check a decision to settle. Missing required evidence SHALL NOT be reported as a pass.

#### Scenario: Another variation is imaginable
- **WHEN** required and relevant risk checks pass and a proposed variation would not distinguish a remaining failure that matters
- **THEN** the reader stops rather than adding a case for completeness alone.

### Requirement: One skill with a clear route for each reader
The `composable-loops` install SHALL expose one meta skill bundling directory-sized callable subskills, discovered in the selected installation, or explicitly provided. Its entry SHALL teach the common semantics to every agent using a Loop and route by decision without requiring all subskills or technical references to be loaded.

#### Scenario: Choosing how to proceed
- **WHEN** the task is a small repair with a clear owner and outcome
- **THEN** the entry permits a direct repair with relevant checks; it does not require a spec, delegation, or a technical handbook.

#### Scenario: A technical decision needs investigation
- **WHEN** the uncertainty concerns scaling a design or ownership of asynchronously replaced work
- **THEN** the reader can identify the relevant technical guidance through the selected owner by the decision it addresses, without first reading unrelated methods or a reviewer brief.

#### Scenario: An existing user directly wants reviewed delivery
- **WHEN** asked to deliver a complex change, without an outer orchestration graph
- **THEN** the entry explains discovery by result and explicit binding. A named installed Delivery call locates its own inputs, internal review dependencies and return contract without a catalog entry or a named README link. The caller can use it directly, whether human or agent. Proposal-only work stops after the accepted proposal.

### Requirement: Deliver independent reviews without inherited context
Where required, initially independent qualified reviews SHALL assess the full proposal and binding design before implementation and complete candidate before handoff. Briefs SHALL state comparisons, missing-evidence reporting and decision criteria without private history or a coordination guide. Ordinary repair SHALL return to the same reviewer on the whole changed subject. Acceptance SHALL remain separate from effect authority; caller-required tools SHALL NOT become universal prerequisites.

#### Scenario: Spec reviewer receives only its assignment
- **WHEN** given the objective, constraints, original baseline and exact proposal including binding design decisions
- **THEN** compare existing alternatives and their costs and return the verdict and any material unresolved choices to the direct caller. A passing schema check does not answer whether the proposal is justified.

#### Scenario: Implementation reviewer receives only its assignment
- **WHEN** given the objective, baseline, frozen contract and exact complete candidate
- **THEN** trace promises to evidence and material changes back to justified reasons. Return missing inputs or evidence rather than accepting an editable task list or the author's summary as proof.

#### Scenario: Initial isolation and ordinary continuity apply at different times
- **WHEN** a review engagement starts or receives an ordinary revision
- **THEN** initially separate it from the accountable executor, actual subject producers, private reasoning, prior current-subject verdicts, advocacy and desired answers. On ordinary continuation preserve that same reviewer's findings and relevant new factual evidence while rechecking the complete assigned revision. Neither a session identifier nor a claim of clean inputs proves independence; missing coverage remains unknown.

#### Scenario: This caller requires OpenSpec and committed revisions
- **WHEN** a current assignment explicitly requires OpenSpec for Plan and Git commits for reviewer access
- **THEN** use the actual existing OpenSpec root and commit exact planning/revision/return artifacts before notifying the commit. Outside such a requirement the two reviews do not acquire an unconditional OpenSpec or Git prerequisite. Original inputs and exact reviewed subjects remain necessary evidence regardless of tool.

### Requirement: Separate delivery work from evaluating the skill
Installed guidance SHALL retain independent review of engineering work and the methods needed to evaluate engineering claims. It SHALL exclude instructions to benchmark whether using the skill improves an agent, including skill-on/off trials, version tournaments and grading a skill's effectiveness. Historical evaluation material retained in the repository SHALL be recognizable as historical, not a step a practitioner must follow or proof of the current edition's benefit.

#### Scenario: Finishing an engineering change
- **WHEN** a coordinator follows the final review route
- **THEN** they can check findings, resolve or report outstanding risks and decide whether the exact candidate passes without running a skill-effectiveness study.

### Requirement: Keep the two feedback decisions independently callable
Reviewed Delivery SHALL retain separate independent Spec/Implementation gates, SAME-reviewer whole-subject repairs and input-owner-controlled live updates. Binding changes SHALL NOT silently amend terms, revive terminal work or reset history/budgets; revalidate affected bindings and complete Plan assurance before dependent Act. An adverse review is a completed review, not execution failure.

#### Scenario: Different errors need different owners
- **WHEN** the spec contradicts the goal, an implementation misses a frozen term, or the implementation review finds evidence against a binding premise
- **THEN** during plan authoring correct a draft within the assignment and return the complete proposal to the same initially qualified reviewer. Under a sound frozen spec repair the implementation and return the whole candidate to the same initially qualified reviewer. If a frozen term must change, preserve the term and counterexample, hold affected work and return the proposal to its actual input owner. While the undertaking remains nonterminal and legally maintainable, the caller may propose and the callee may accept an authorized update at its safe boundary; revalidate affected evidence and obtain the applicable complete Plan review before affected implementation. Continue ordinary Plan repair with its same initially qualified reviewer and ordinary candidate repair with its same initially qualified reviewer. If the undertaking cannot deliver under any viable legal continuation, return evidenced failure one edge; if a necessary decision can let it resume, checkpoint with that owner and next action. A terminal invocation requires a distinct invocation for new work. A reviewer's supported Revise is a normal reviewer result; missing evidence passes neither gate.

#### Scenario: A frozen-term update is proposed but not accepted
- **WHEN** an implementation has contradictory evidence and its caller proposes a revised term without current callee acceptance, applicable authority or required whole-Plan assurance
- **THEN** preserve the proposal and old work, hold the affected implementation and report the actual missing decision or assurance. Neither message delivery, a reviewer suggestion nor an editable Plan changes the accepted binding. Unaffected authorized work may continue; lack of a decision alone is not proof of terminal inability.

#### Scenario: An accepted update follows a terminal boundary
- **WHEN** the old invocation is already terminal or its final served direction boundary has a source-established further terminating triple
- **THEN** preserve that terminal outcome and history and return one failed edge where required. A proposed input revision, continued write authority or another executor cannot revive the invocation, refund direction positions or move the final boundary. A distinct admitted invocation is not retroactive success of the old one.

#### Scenario: No duplicate or fictitious assurance
- **WHEN** the caller supplies an already independently accepted plan or the task asks to skip plan review
- **THEN** reuse the first result only when it covers the same objective, baseline and whole binding revision and remains currently applicable under evidenced actors, contexts and eligibility. Never run a weakened named mode. If its required reviewer cannot bind, report the blocker. Simple work can instead be done directly only when neither the request nor the applicable assurance requires the named mode or its reviews.

#### Scenario: Delivery cannot simply try a fourth patch
- **WHEN** the same module or behavior receives three established consecutive applicable implementation-review Revise results, including from the same reviewer, without the required direction service
- **THEN** its owner stops affected local patching and obtains required independent cumulative direction service against the frozen contract, original purpose and entire entitled recursive workspace history. If the spec stands, justify a different approach or supported continuation locally after actual qualified owner service. A necessary term change follows the input-owner and live-update boundary above, not unconditional invocation failure or silent local amendment. Direct Delivery requires no outer coordinator. Retain all issued direct direction positions, cap them at three and count a next streak only from attempts issued strictly after actual qualified owner service. A source-established post-third-service further triple ends this same host as one failed parent edge, not a fourth service or a reset.

#### Scenario: A verified common cause is found before three failures
- **WHEN** evidence establishes a common cause before the mandatory direction threshold
- **THEN** reconsider, inspect and make authorized local corrections or route revisions without commissioning an early independent direction review. A possibly reached but unresolved threshold holds affected work for reconciliation. If an early or off-policy direct issue already actually occurred, retain its violation and consumed position in the same lifetime maximum; recording it neither authorizes that issue nor establishes qualified service.

### Requirement: Teach the same alignment model in the repository and installation
Repository and install SHALL teach risk-guided recursive composition, role ownership, edge-specific evidence, investigated priors and program/semantic separation as core. Install SHALL work without repository history. Evidence judgments SHALL retain verifier limits. Preserve original discussions, explicit whole review and upper-human family ownership; this series' all-original comparison is run-only. Long-term verifier aspiration SHALL NOT grant runtime/effects.

#### Scenario: Teach the same alignment model in the repository and installation
- **WHEN** a cold reader compares a self-check, an engineering double review, a composite review and a human-issued top-level task
- **THEN** they can identify what each comparison can establish and where a contradicted premise must be returned, from the appropriate owner.

#### Scenario: A Plan review is asked to enumerate the eventual implementation
- **WHEN** the current layer has resolved its actual semantic obligations and interfaces but detailed Act behavior still depends on downstream investigation
- **THEN** review that layer's alignment and decisive premises, not exhaustive imagined implementation corner cases. A core unresolved upstream choice blocks the affected handoff; an Act-discovered contradicted premise returns to its proper owner rather than forcing unlimited static Plan review.

#### Scenario: Core priors are mistaken for unlimited model improvement
- **WHEN** guidance explains the user's earlier near-30% stagnation interpretation, same-family blind spots or verifier-like long-term goal
- **THEN** preserve these as motivation/direction, not a reproduced cause, inevitable all-Loop degradation law, unlimited prompt augmentation or guarantee of provider independence. Teach the heuristic candidate-search/Loop-TDD prior-building perspective and prefer externally checkable compiler/verifier grounds for their explicit properties, without claiming universal capability or bypassing intent/premise/trust. Keep family supply/selection with upper human; add no dispatcher, Lean install, new runtime/dependency or per-leaf formalization. Current original goals/capabilities and whole assurance remain.

### Requirement: Make programmable logic executable and semantic assumptions explicit
Every component SHALL separate mechanical inputs/operations/outputs from semantic judgments and non-guarantees. Consequential mechanically answerable logic SHALL use executable models/tests/formal checks with independently source-grounded expectations and bounds. Parsing SHALL exclude embeddings, LLM interpretation and semantic classification. Green checks SHALL establish only their stated property/scope, not adequate intent translation, omitted premises, independence or authority.

#### Scenario: A finite model misses the real invariant
- **WHEN** all model cases pass but the source requires a writer-eligibility or whole-result condition that the model never varies
- **THEN** retain those finite measurements, identify the omitted obligation and repair its Plan or implementation without presenting case count as semantic coverage. The responsible agent evaluates the evidence and assumption rather than deriving a qualified result from proof booleans.

#### Scenario: A Plan contains runnable logic
- **WHEN** fixed issue-order arithmetic or a state transition has an already decidable answer during planning
- **THEN** permit a bounded executable model, dynamic checks or formal verification rather than repeated manual state enumeration; label its assumptions and constructed examples. The model is not a production controller, not evidence that an invented premise occurs and not a constraint on valid alternative implementations.

#### Scenario: Public signature and procedural guidance serve different readers
- **WHEN** reusable guidance publishes a callable skill or Loop
- **THEN** keep its machine-readable signature in a separate file using the shared fixed grammar, its business conditions and evidence in semantic attachments, and auxiliary procedural pseudocode extractable in Markdown. Uniform records and the catalog remain operator-neutral; explanatory prose does not become parser authority or bespoke per-loop keys.

### Requirement: Curate useful priors for each skill and Loop
Framework optimization SHALL investigate explicit discriminating/dialectical priors across every role, including Plan/Act/Review. Consequential new adoption SHALL use actual searches/direct source reads, applicability, counterexample/defeater, override and decision consequence. Candidates SHALL distinguish binding constraints, defaults and unverified hypotheses. Ordinary leaves SHALL be able to reuse applicable guidance without repeated research or mandatory prior matrices.

#### Scenario: Research is still pending
- **WHEN** a prior is proposed while its assigned source investigation has not returned committed evidence
- **THEN** record it as unverified or pending and define the evidence/adoption decision needed; do not claim the investigation established a result, prescribe a new unsupported prior or fabricate an LLM quality/adoption effect. Research support is not independent Plan acceptance.

#### Scenario: A default improves one role but harms another
- **WHEN** human-readable exposition helps an end-user document but obscures a precise agent handoff, or incremental work locks in a poor joint tradeoff
- **THEN** choose or override the default for the actual consumer and joint goal, preserving coupled tradeoffs and source rationale. Do not impose human readability or incremental delivery as universal laws.

#### Scenario: Goal and NonGoal headings exist without useful boundaries
- **WHEN** a Plan has the expected headings but leaves scope, competing alternatives or cross-package responsibility undecided
- **THEN** judge those missing decisions on the applicable original goal and constraints rather than heading count. An effective template exposes real decision boundaries and discriminating scenarios; syntactic completeness alone supplies no quality verdict.

#### Scenario: Research supplies positive and adverse controls
- **WHEN** ordinary investigations return primary engineering guidance and task/model-specific evidence about feedback, self-refinement or correlated errors
- **THEN** retain methods, versions, controls, counterevidence and transfer limits. Separate source facts from selected engineering defaults and unmeasured local benefit; do not infer binary wording as a universal causal mechanism, agreement as independent assurance, same-family uselessness or different-family independence. Research completion is not complete Plan acceptance or permission to install research dossiers.

### Requirement: Apply conditional role priors at public decisions
Public guidance SHALL offer conditional defaults for observable Spec promises, decisive Plan assumptions, evidenced Review defects, decision-changing Investigation evidence, Creator fragility and triggered loading, and shared facts with precise blockers. It SHALL distinguish source facts from local migration choices, preserve applicable hard constraints and justified overrides, and reach actual relevant consumers. These defaults SHALL NOT become a universal per-invocation checklist.

#### Scenario: A Spec or Plan needs a discriminating decision
- **WHEN** authoring a behavioral promise or making a consequential Plan choice
- **THEN** default to externally observable commitments and meaningful exclusions with source-grounded examples that distinguish incorrect behavior, and expose assumptions that can change the decision with evidence that could refute them. Do not pin an internal method without a binding reason, invent an alternative already excluded by authority, or block local implementation freedom that cannot change the promise. A decisive unresolved interface returns to its owner before affected handoff.

#### Scenario: Act feedback defeats the premise rather than the implementation
- **WHEN** actual authorized work contradicts a decisive Plan premise, or both endpoint versions work but a persistent/shared transition is unverified
- **THEN** retain inputs/method/contrary evidence, consider confounds and effects, and return the frozen-premise witness to its owner instead of silently weakening the goal or patching endlessly. Check relevant transition/recovery and actual affected consumers, not only endpoint green or tracked-byte revert. Routine action needs no invented experiment; authorized urgent mitigation need not wait for root cause.

#### Scenario: Review can establish a defect or only a preference
- **WHEN** a reviewer compares its complete assigned subject with the applicable original purpose, contract and evidence
- **THEN** trace consequential promises to evidence and material changes or blocking findings to supported obligations; distinguish real defect, contradicted contract, missing evidence and optional preference. Do not manufacture findings, block solely on style preference, copy expected results from the candidate or accept a sample as the complete changed scope. Hard requirements remain binding despite overall improvement.

#### Scenario: Meta-Review questions the prior or checking method
- **WHEN** the current source-to-result transformation relies on an untested abstraction, shared unsupported expectation or inadequate oracle
- **THEN** examine that premise/method at the assigned layer using independent expected contrasts and actual evidence. Complete whole approval requires the current whole assigned subject, not last-patch-only approval; an early supported adverse return or scoped narrow review is valid on its own scope. Reuse evidence only while its premises/dependencies remain applicable. Stop at a supported claim or precise owned gap/adverse return; no endless recursive review or waived required gate follows.

#### Scenario: Investigation returns a negative result
- **WHEN** a diagnostic or feasibility investigation selects an observation or cannot reproduce a proposed condition
- **THEN** prefer authorized evidence that can change its named decision, record method and negative-result limits, and narrow or stop when another observation cannot distinguish the remaining question. Local non-reproduction does not establish global impossibility; open-ended literature work need not invent a unique root cause. Missing intervention authority calls for useful permitted evidence or a precise grant blocker, not unauthorized experimentation.

#### Scenario: Creator chooses constraint strength and support loading
- **WHEN** reusable guidance needs an existing promise, a default method or branch-specific support material
- **THEN** compare existing suitable promises before adding an operator, give an evidence-based default with its change conditions, constrain genuinely fragile actions to the actual grant and retain freedom among equivalent safe methods. Load support at identifiable triggers without hiding necessary global constraints; inactive material need not load, while a missing active prerequisite names its exact blocker. Format validity alone proves no callable assurance.

#### Scenario: A shared fact has several consumers
- **WHEN** authors, reviewers and other roles need the same original inputs or exact subject, or a required reference is absent
- **THEN** locate retained facts once through the shared input index and exact references instead of repeated semantic rewrites. Preserve original order, provenance and issued/judged versions; do not centralize inaccessible secrets or infer grants. A blocked path identifies the missing item, affected promise, supplying owner and valid continuation. Extra required safety or review confirmation is an obligation, not removable friction.

### Requirement: Minimize agent friction without weakening obligations
Every design SHALL minimize unnecessary normal-path inputs, repeated facts, manual state projections and navigation while preserving authority, assurance and source custody. Guidance SHALL compare concrete normal and blocked paths and make continuation and diagnostics explicit. Frequent mechanical maintenance SHALL expose composable structured inputs/outputs through shared operations, not per-round bespoke glue. No universal numeric friction quota or causal adoption guarantee SHALL be inferred.

#### Scenario: An agent can proceed or is missing an indispensable input
- **WHEN** a cold consumer starts a normal invocation or encounters a required unavailable input
- **THEN** derive only already explicit mechanical context, link rather than repeat common facts and provide the shortest valid call path. For the blocked path name the missing public input, affected decision, responsible owner and legal next action; do not silently infer a grant, skip a required review or ask the agent to recreate state by hand.

#### Scenario: Uniform records and centralized originals reduce bulk-handling cost
- **WHEN** a consumer maintains many invocation records or needs the actual user inputs for a decision
- **THEN** use the one shared record family across operators for batch parsing and a centralized original-input directory with retained-source mapping. Preserve original bytes, order, corrections and exact source identities; do not duplicate semantic facts into machine fields, equate hashes with authority or discard historical evidence for convenience.

### Requirement: Put adopted guidance on actual consumer read paths
The common entry SHALL expose all-Loop knowledge preparation and firm model-independent-checking grounds, linked to one owning quality reference and two compact conditional templates for role/authoring/composition consumers. Cold checks SHALL compare actual decisions/promises/joins, not links. Installed guidance SHALL NOT require per-call research, dossiers, headings/NA/prior forms or effectiveness studies, or treat support/structural green as whole assurance.

#### Scenario: Research notes exist but practitioners cannot find the guidance
- **WHEN** accepted source-grounded criteria remain only in a support report or inaccessible repository document
- **THEN** treat public adoption as incomplete, integrate the relevant concise guidance into actual selected read paths and check those consumers from their exact inputs. Package-scoped results still cannot substitute for the original-purpose whole integration comparison.

#### Scenario: Prior adequacy is hidden only in a role template
- **WHEN** a cold reader starts a direct leaf or another Loop without authoring a new prior
- **THEN** the common entry still leads it from the outset to consider whether reliable available knowledge/checkable grounds suffice for consequential decisions. Reuse adequate applicable grounds without ritual research or records. If insufficient, precisely report the material gap/impact/needed evidence/owner, actively advocate or undertake authorized high-quality human research/scientific retrieval, or construct authorized bounded independently checkable formal tools. A knowledge gap cannot be silently filled by confidence; no new gate/wire or permission is inferred.

#### Scenario: A generated checker passes its own expected answers
- **WHEN** model-generated rules, a checker or oracle with self-derived expected results are offered as requested absolute-truth priors
- **THEN** prohibit dependence on model priors as final acceptance grounds; intuition, agreement, executable status and unverified self-consistency do not suffice. Require independently established formal rules/dependencies, trusted checking and actual reproducible evidence for the bounded checked claim. Models may search/generate candidates, but statement/premise/intent/trust adequacy remains separate semantic work. Retain the precise gap/Unknown when grounding is absent; no Lean install/new runtime/universal decision procedure or infinite checker regress follows.

### Requirement: Judge evidence relative to the stated claim
Semantic guidance SHALL distinguish Yes as criterion-satisfying support, No as valid refutation/counterexample, and Unknown as insufficient evidence for the same statement/subject/premises/scope. It SHALL retain conflict diagnostics and reconciliation ownership rather than silently vote. Evidence judgments SHALL NOT become execution statuses, data coercions, new wire fields/enums/codecs or a semantic truth/authority oracle.

#### Scenario: Checking cannot finish or a source conflicts
- **WHEN** proof search times out, a check/premise is unavailable, proof is unfinished or material sources disagree
- **THEN** preserve the exact gap/contradiction and owner; do not infer No from absence of proof, Yes from consensus, or silent last-arrival resolution. Unknown does not erase an independently established violation. A supported No can be a normal result; result/checkpoint/failed have their own unchanged execution meanings, and false/null/0 remain valid data.

#### Scenario: A finite test or trusted proof checker accepts
- **WHEN** a tested domain passes or a formal checker accepts a statement under explicit dependencies/axioms and trust assumptions
- **THEN** report Yes only for that supported property/scope and inspect whether the statement/premises/environment represent the original promise, including incomplete proof placeholders where relevant. Acceptance does not certify intended-use adequacy, actual grants or independence. A valid counterexample refutes its same claim, not task feasibility in general. Lean is not declared three-valued or universally deciding; no installation/proof execution is mandatory.
