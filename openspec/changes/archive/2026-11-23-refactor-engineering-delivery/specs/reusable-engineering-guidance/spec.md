## ADDED Requirements

### Requirement: One skill with a clear route for each reader
The skill SHALL be installed under one name, `engineering-delivery`, with migration instructions for old-name callers. The entry SHALL distinguish routine repairs, read-only investigations and consequential changes. It SHALL route readers to coordination instructions, standalone reviewer briefs or technical methods by the decision they face, without requiring them to read every reference.

#### Scenario: Choosing how to proceed
- **WHEN** the task is a small repair with a clear owner and outcome
- **THEN** the entry permits a direct repair with relevant checks; it does not require a spec, delegation, or a technical handbook.

#### Scenario: A technical decision needs investigation
- **WHEN** the uncertainty concerns scaling a design or ownership of asynchronously replaced work
- **THEN** the reader can identify the relevant technical guidance from the entry by the decision it addresses, without first reading unrelated methods or a reviewer brief.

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
