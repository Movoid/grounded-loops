## ADDED Requirements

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
