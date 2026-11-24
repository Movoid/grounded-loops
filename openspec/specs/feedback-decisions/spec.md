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
Guidance SHALL route by result and responsibility rather than an inventory, mandatory hierarchy or agent count. It SHALL distinguish assurance, authority and reservations where the distinctions matter. Three consecutive fresh final rejections of the same module or behavior and three consecutive independent failures of the same assignment SHALL trigger their respective owners' direction checks; unrelated successes do not reset either sequence.

#### Scenario: Repeated failure under different owners
- **WHEN** reviewing a sequence of attempts
- **THEN** count distinct qualifying attempts once, reset only on applicable success, reassess implementation versus reassess decomposition as appropriate, and act earlier on an established shared cause.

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
The common reading SHALL identify the evidence an independent reviewer can use and the input that would prime its verdict. It SHALL apply to direct and composed review calls.

#### Scenario: A reviewer is deciding whether a finding is supported
- **WHEN** preparing the reviewer's inputs
- **THEN** supply the question, proposed finding, relevant artifacts, observations and limits. Exclude private reasoning, prior verdicts, advocacy, the author's diagnosis of what the reviewer should find and the desired answer.

### Requirement: Locate duplicated prose during package maintenance
The full package check SHALL give file and line locations for matching top-level prose paragraphs in different package documents. Such a match is advisory and leaves the structural verdict intact.

#### Scenario: Copied paragraph and a fenced quotation
- **WHEN** two documents contain the same prose paragraph and a third reproduces it in a code fence
- **THEN** the two prose locations are reported and the fenced text contributes no location.
