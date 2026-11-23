# Proposal

## Why

The skill is meant to help people and agents make engineering decisions on unfamiliar projects. Several passages teach a previous project's solution or use an invented business consequence to justify a test. Readers need to know what evidence to look for, what to test, and when they have tested enough without knowing that project.

## What Changes

- Keep the transferable decision in the entry, references and Chinese README. Remove case histories and business-specific illustrations. Keep technical terms where they name a real distinction.
- Explain how to decide whether a test protects a requirement, pins an incidental implementation choice, or assumes a condition without evidence. Give a clear stopping rule.
- Check readability by asking independent readers to use the instructions and explain their decisions. Manage this change through the repository's OpenSpec workflow.

## Capabilities

### New Capabilities

- `reusable-engineering-guidance`: how this skill turns evidence into reusable instructions and guides the choice, interpretation and stopping of tests.

### Modified Capabilities

None. This repository has no existing main specs.

## Impact

The deliverable is documentation. It changes what readers are instructed to do; it introduces no runtime, dependency or test framework. Existing sources and review evidence can retain their provenance outside the instructions readers follow.
