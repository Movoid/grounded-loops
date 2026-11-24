# dependency-strength Specification

## Purpose

Distinguish the dependencies a mode needs to deliver its promised result from optional aids it can skip, so callers know whether they can proceed.

## Requirements

### Requirement: Declare strength independently of activation
Each shipped mode SHALL expose required and optional dependencies separately from optional inputs. Both strengths can be conditional and refer to a Loop mode, ordinary Skill or file. Applicable required dependencies are necessary for the declared result; absent optional aids leave its promise unchanged. Creator and external consumers SHALL use the same rules.

#### Scenario: Review without tooling
- **WHEN** a reviewer lacks its optional OpenSpec aid but has the frozen input artifacts and other necessary evidence
- **THEN** inspect those artifacts directly with the same assurance. If required evidence is absent, report the actual gap, not an invented tool prerequisite. Do not report irrelevant aids on unselected branches.

### Requirement: Diagnose the affected promise
An unresolved active requirement SHALL identify the call, mode, dependency path, blocked step or guarantee, and what enables it. An unavailable relevant optional aid SHALL be distinguished from required failure, including when its own prerequisite is unavailable. Other bindable modes SHALL remain usable. A skipped aid SHALL NOT waive a separately required dependency or independent verdict.

#### Scenario: Required reviewer and optional chain coexist
- **WHEN** an optional extension needs an inaccessible ordinary Skill and an authorized whole-change mode also lacks its independently required final reviewer
- **THEN** skip the extension with its fallback and identify the final review as blocked. Plan-only remains available.
