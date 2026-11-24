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

### Requirement: Check one authored operator in isolation
An author SHALL be able to check a standalone operator directory or its SKILL.md for conformance to the documented public entry format. The command SHALL use the same operator grammar as the package checker and return a scoped diagnostic and nonzero status for malformed input. A successful result covers entry format only.

#### Scenario: Format before integration
- **WHEN** a correctly formed operator refers to a dynamic or external dependency and no bundle accompanies the operator
- **THEN** the command succeeds without resolving that dependency or scanning neighboring entries. A malformed declaration in the same file fails with the entry identified.

### Requirement: Preserve the authoring exercise at one source
Creator SHALL point authors to a single owner of its optional-aid exercise and explain how they can check format while retaining the independent consumer exercise.

#### Scenario: An optional aid has an unavailable prerequisite
- **WHEN** an author exercises the new entry with and without the aid
- **THEN** the outcome preserves the declared assurance by its fallback, or the dependency must be required.

### Requirement: Validate portable authored declarations consistently
The standalone and package checkers SHALL honor PyYAML merge precedence, reject repeated explicit mapping keys, and accept a concrete file declaration only when it identifies a relative reading. The package check SHALL leave the distributed skill file inventory unchanged.

#### Scenario: Reuse a mode declaration
- **WHEN** an author inherits a declaration with a YAML merge and explicitly changes one inherited field
- **THEN** both checkers validate the effective declaration and reject a local field written twice in one mapping.

#### Scenario: Declare a portable reading
- **WHEN** an author supplies a relative file or dynamic reading slot, a machine-rooted path, or a web address in a file declaration
- **THEN** both commands accept the relative or dynamic syntax and reject the rooted or web address. The package check also verifies concrete local bindings.

#### Scenario: Inspect a clean distribution
- **WHEN** a maintainer runs the documented full checker with normal Python settings on a writable distribution
- **THEN** the checked skill contains the same files afterward.
