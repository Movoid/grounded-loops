# Design

## Context

The repo already has an entry, role-specific references and a Chinese overview. They share working guidance on ownership, independent review, test evidence and stopping. A check of the current text found the same project-specific illustrations in the overview, implementation review, spec review and architecture guidance. Fixing only the last edited example would leave other readers with the same problem.

## Goals / Non-Goals

**Goal:** Let a reader apply the rules from the place they already consult. Keep the distinction between a useful technical example and a disguised case history.

**Non-goals:** No rewrite of unrelated technical methods, new glossary, new testing framework or blanket ban on examples. This repository uses OpenSpec; its users need not adopt it for their own projects. Keep existing provenance and run records outside the reader instructions.

## Decisions

1. Read the entry, README and all linked references. For each suspect passage, name the decision it teaches. Keep the distinction that changes the answer; remove names, incident narratives and unnecessary sequences. If another section already explains the decision, link to it instead of restating a case. A word blacklist would both miss renamed stories and flag useful technical terms.
2. Keep the main test rule in the entry, the reviewer's decision about a failing assertion in the implementation review brief, and a short consistent explanation in the README. Give the authoring boundary a home in the existing section on revising guidance. Prefer short direct sentences to an abstract slogan; do not create a separate manual for these rules.
3. Before editing the skill, independently review the complete plan and preserve the accepted revision. Implementation starts only when the user requests it. At handoff, review the complete candidate against that revision and the pre-change documents. Use actual passages to show how a reader would decide between different actions. Schema validation alone cannot answer that question.

## Risks / Trade-offs

- **Over-generalizing loses a rule** → Compare the decisions before and after: what triggers action, what is required, what is optional, and when to stop. Correct wording that changes an unrelated outcome.
- **Clarity becomes a matter of taste** → Ask each reviewer to paraphrase a decision and its exception in their own words. Treat an ambiguity as material if plausible readings lead to different actions. Do not claim broader user testing from these reviews.
- **Review generates its own unbounded work** → Fix material findings; treat stylistic preferences as suggestions. Use the existing amendment and re-review rules when the contract or candidate changes. Keep review notes out of the reusable skill.
