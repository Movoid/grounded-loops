## ADDED Requirements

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
