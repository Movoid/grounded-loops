# dependency-strength Specification

## Purpose

Distinguish the dependencies a mode needs to deliver its promised result from optional aids it can skip, so callers know whether they can proceed.

## Requirements

### Requirement: Declare strength independently of activation
Each mode SHALL declare required and optional dependencies in the separate public signature, independently of optional arguments and conditional activation. Both strengths can refer to a Loop mode, ordinary Skill or file and can be conditional. Applicable required dependencies are necessary for the declared result; absent optional aids leave its promise unchanged. Creator and external consumers SHALL use the same rules.

#### Scenario: Review without tooling
- **WHEN** a reviewer lacks its optional OpenSpec aid but has the frozen input artifacts and other necessary evidence
- **THEN** inspect those artifacts directly with the same assurance. If required evidence is absent, report the actual gap, not an invented tool prerequisite. Do not report irrelevant aids on unselected branches.

#### Scenario: An optional argument selects a required method
- **WHEN** an omitted argument uses the default route but an explicitly supplied optional argument selects a method with a required provider
- **THEN** the selected method's dependency is required before its dependent work; argument optionality does not lower dependency strength

### Requirement: Diagnose the affected promise
An unresolved active requirement SHALL identify the call, mode, selected dependency path, blocked step or guarantee and what enables it. An unavailable relevant optional aid SHALL be distinguished from required failure, including when its own prerequisite is unavailable. Other bindable modes remain usable. A skipped aid SHALL NOT waive a separately required dependency, lower promised assurance or replace an independent verdict.

#### Scenario: Required reviewer and optional chain coexist
- **WHEN** an optional extension needs an inaccessible ordinary Skill and an authorized whole-change mode also lacks its independently required final reviewer
- **THEN** skip the extension with its fallback and identify the final review as blocked. Plan-only remains available.

#### Scenario: The fallback cannot make the promised decision
- **WHEN** an optional aid is absent and the remaining materials do not support the required assurance
- **THEN** name the actual evidence or decision deficit instead of claiming success, blaming tool absence alone or silently downgrading the mode

### Requirement: Bind the observed activation separately from its description
A selected semantic condition SHALL have an addressable description and an attributable owner decision bound to the actual call, selected use and relevant material revision. Shared state SHALL record the decision and its scope, not evaluate the description. Unknown or conflicting required activation SHALL NOT mean inactive. Late-bound or absent providers SHALL remain distinct from incompatible declared requirements.

#### Scenario: Bind the observed activation separately from its description
- **WHEN** the same trimmed installation receives an ordinary call, one selecting a missing required method, and one missing an optional aid
- **THEN** only the dependent guarantee is blocked; report the active prerequisite or missing decision and allow the unaffected operations.

#### Scenario: True, false, unknown and conflict on an identified use
- **WHEN** a cold consumer has an attributable false on the right local condition ID but a different call or material subject
- **THEN** retain that decision on its own subject, do not mark the required dependency inactive, and name the missing applicable decision. On complete current evidence an applicable false deactivates it; an applicable true requires the provider. Conflicting applicable observations block the dependent work. A missing optional aid has its own fallback.

#### Scenario: A condition's text looks mechanically decidable
- **WHEN** an opaque condition description says that a file, authority or finding is sufficient
- **THEN** the state reader does not interpret that sentence or synthesize a true decision from file existence; the responsible agent supplies the applicable judgment

### Requirement: Resolve only the actual selected dependency closure
Resolution SHALL follow the selected provider and active transitive requirements just in time before dependent work. It SHALL include indispensable follow-on readings but not recurse into irrelevant alternatives or background links. An unavailable optional aid SHALL be skipped as a whole, not partially dispatched; an independently required use of the same item SHALL still block.

#### Scenario: Only one branch is selected
- **WHEN** an available route is selected and another route requires an unavailable package
- **THEN** resolve the selected closure without blocking on the alternative or searching for/installing its package

#### Scenario: A dependency chain has no usable starting input
- **WHEN** selected prerequisites form a cycle with no supplied usable starting material
- **THEN** diagnose the affected chain as blocked; finite recursive work on already available narrower evidence is not rejected merely for reusing an operator

### Requirement: Select provider and source independently of supplied copies
A dependency binding SHALL select its kind, identity, mode or resource, and source before comparing a supplied copy. Mechanical checks SHALL verify the selected source/material and declared relationships, not let matching bytes, a familiar name or the copy choose its own provider. Semantic fitness, assurance and permission SHALL remain the responsible agent's judgment.

#### Scenario: A copied reading has equal bytes from another source
- **WHEN** the carrier matches the expected bytes but names another installation or selected resource origin
- **THEN** the receiver reports the source mismatch rather than treating byte equality as fulfillment of the named dependency

#### Scenario: A name is ambiguous or has the wrong kind
- **WHEN** two installations expose the same name or an ordinary Skill is supplied for a required Loop mode
- **THEN** require an explicit matching source/kind selection; do not guess, promote the name or silently substitute a weaker contract

### Requirement: Revalidate scoped bindings after relevant change
A changed selected route, current input basis, activation decision, provider, source or relevant material SHALL require revalidation of affected bindings before dependent work. Reuse SHALL retain the original scope and explicit current relationship; stale observations SHALL NOT become current by copying them into a new record. Unaffected work SHALL not require a complete dependency forest rebuild.

#### Scenario: A prior inactive decision is copied after an update
- **WHEN** the current input basis or selected route changes and a prior false decision is copied without a current applicable scope
- **THEN** the required branch remains unresolved until the owner re-evaluates it; copying does not establish inactivity

#### Scenario: Only an irrelevant background attachment changes
- **WHEN** an unrelated reference changes without changing the selected use, its inputs, provider or activation basis
- **THEN** unaffected bindings remain reusable and the system does not demand readings of every unselected alternative
