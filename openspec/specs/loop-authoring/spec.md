# loop-authoring Specification

## Purpose

Support creating another callable Loop Skill for a decision not already covered, without requiring the author to build a workflow engine or know future callers.

## Requirements

### Requirement: Author an actual operator for an identified decision
The suite SHALL provide a callable Loop Skill Creator. Given the purpose, consumers, available inputs/effects and required assurance, it SHALL compare reuse, composition, ordinary guidance and a new operator, and return the justified disposition. When creation is appropriate, its result SHALL be a usable directory with an entry, declared dependencies and any required local resources, not just design advice or an empty manifest.

#### Scenario: A new one-shot operator is warranted
- **WHEN** a caller needs an independent measurement decision with a new result promise
- **THEN** the creator can deliver an operator that reads the common core, names the exact evidence it needs, reports a valid unfavorable measurement, distinguishes missing evidence, and binds the report to its inputs. The call is valid even without an internal retry.

#### Scenario: Existing composition already suffices
- **WHEN** only the ordering or selection of existing operators changes and no independently useful promise is missing
- **THEN** return the usable composition and why it fits; do not manufacture another globally installed Skill. Missing information or permission to author is reported, not silently invented.

### Requirement: Verify isolation and compatibility before handing off an authored operator
The Creator SHALL check that a fresh consumer can locate the primer, operator and declared dependencies, invoke it from explicit inputs, identify normal and non-normal outcomes and decide what those outcomes permit. It SHALL detect missing assumptions, accidental disclosure of upstream strategy, circular handoff requirements and incompatible guarantees. It SHALL distinguish checking a package from installing it or measuring its effect on agent quality.

#### Scenario: A sample requires private parent history or implies stronger assurance
- **WHEN** the only way to perform a call is to infer an undeclared constraint or a caller expects a review the operator never performed
- **THEN** repair the contract or composition, show a normal and an adverse handoff against the revised version, and state what remains unverified. Neither a README example nor a package check claims host scheduling or reliability.

#### Scenario: An authored loop says only “repeat until done”
- **WHEN** the draft tells an executor to iterate but supplies no evidence by which it can continue, change direction, stop successfully or report inability to proceed
- **THEN** the Creator elicits or writes those decision conditions, names who owns them, and checks a trace in which success stays closed. A one-shot leaf needs only its actual decision and return conditions, not an invented feedback cycle.
