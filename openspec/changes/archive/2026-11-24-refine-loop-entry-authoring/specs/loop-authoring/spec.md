## ADDED Requirements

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
