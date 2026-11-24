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
The guidance SHALL use plain language that identifies who acts, under what condition and what they do. It SHALL preserve the strength and scope of existing rules except for the requested changes. The Chinese overview and English guidance SHALL give compatible advice on the decisions they both cover.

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
The `composable-loops` install SHALL expose one meta skill bundling directory-sized callable subskills, including Delivery, Orchestration, Investigation, standalone review and Loop Skill Creator. Its entry SHALL teach the common semantics to every agent using a Loop and route by decision without requiring all subskills or technical references to be loaded.

#### Scenario: Choosing how to proceed
- **WHEN** the task is a small repair with a clear owner and outcome
- **THEN** the entry permits a direct repair with relevant checks; it does not require a spec, delegation, or a technical handbook.

#### Scenario: A technical decision needs investigation
- **WHEN** the uncertainty concerns scaling a design or ownership of asynchronously replaced work
- **THEN** the reader can identify the relevant technical guidance from the entry by the decision it addresses, without first reading unrelated methods or a reviewer brief.

#### Scenario: An existing user directly wants reviewed delivery
- **WHEN** asked to deliver a complex change, without an outer orchestration graph
- **THEN** the entry locates Delivery with its inputs, internal review dependencies and return contract. The caller can use it directly, whether human or agent. Proposal-only work stops after the accepted proposal.

### Requirement: Deliver independent reviews without inherited context
Where two reviews are required, a fresh reviewer SHALL assess the full proposal and binding design before implementation; another fresh review SHALL assess the complete candidate before handoff. Each brief and its inputs SHALL identify what to compare, how to decide and how to report missing evidence, without prior conversation or a coordination guide. Acceptance SHALL remain separate from permission to act. Neither review SHALL require OpenSpec.

#### Scenario: Spec reviewer receives only its assignment
- **WHEN** given the user's intent, constraints, baseline and exact proposal including binding design decisions
- **THEN** the reviewer can compare existing alternatives and their costs, flag material choices for the user and decide whether the whole proposal is justified. A passing schema check does not answer that question.

#### Scenario: Implementation reviewer receives only its assignment
- **WHEN** given the user's objective, baseline, frozen contract and exact complete candidate
- **THEN** the reviewer can trace promises to evidence and material changes back to justified reasons. It reports missing inputs or evidence rather than accepting an editable task list or the author's summary as proof.

### Requirement: Separate delivery work from evaluating the skill
Installed guidance SHALL retain independent review of engineering work and the methods needed to evaluate engineering claims. It SHALL exclude instructions to benchmark whether using the skill improves an agent, including skill-on/off trials, version tournaments and grading a skill's effectiveness. Historical evaluation material retained in the repository SHALL be recognizable as historical, not a step a practitioner must follow or proof of the current edition's benefit.

#### Scenario: Finishing an engineering change
- **WHEN** a coordinator follows the final review route
- **THEN** they can check findings, resolve or report outstanding risks and decide whether the exact candidate passes without running a skill-effectiveness study.

### Requirement: Keep the two feedback decisions independently callable
Reviewed Delivery SHALL use separate, fresh Spec Review and Implementation Review operators. They each decide once on the exact inputs without picking the caller's recovery strategy. Delivery owns planning, freeze, implementation, local repair, reconsideration and amendment. It SHALL return changes relative to a named baseline only with their actual review history and limits; an internal failure does not by itself invalidate the goal.

#### Scenario: Different errors need different owners
- **WHEN** the spec contradicts the goal, an implementation misses a frozen term, or the implementation review finds evidence against a binding premise
- **THEN** revise and freshly review the complete plan, repair and freshly review the whole candidate, or preserve the old contract and initiate the amendment route, respectively. Review findings are valid normal reviewer outputs; missing evidence passes neither gate.

#### Scenario: No duplicate or fictitious assurance
- **WHEN** the caller supplies an already independently accepted plan or the task asks to skip plan review
- **THEN** reuse the first result only when it covers the same objective, baseline and whole binding revision; describe a deliberately weaker route as weaker. Do not substitute it where the user's task or consequential engineering policy requires both gates.

#### Scenario: Delivery cannot simply try a fourth patch
- **WHEN** the same module or behavior fails three successive implementation reviews in fresh contexts, or the verified common cause becomes clear earlier
- **THEN** the coordinator and implementer stop local patching, reconsider the implementation direction against the frozen contract and justify the next approach before resuming. This direction gate does not itself amend the spec or grant final acceptance.
