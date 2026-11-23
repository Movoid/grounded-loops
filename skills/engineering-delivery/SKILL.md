---
name: engineering-delivery
description: "Deliver and verify complex engineering changes, or resolve an uncertain engineering decision. Use for consequential fixes, architecture and scaling, optimization, research-to-code adaptation and independent engineering review. Keep routine repairs lightweight."
---

# Engineering delivery

Start with the user's outcome, hard constraints and the current working result. Choose the route that fits the decision. This skill grants no additional permission.

- **Small, low-impact repair with a clear outcome:** inspect the code that owns the behavior and what it already provides. Make the smallest complete repair. Run the project's required checks and the checks for the behavior at risk; stop when they pass and there is no specific open risk. No spec or delegation is needed.
- **Read-only investigation:** start with the uncertainty most likely to change the answer. Trace the supported path and compare evidence with the baseline. No advance spec is needed. For a consequential conclusion, give a fresh [reviewer](references/reviewers/implementation-reviewer.md) the question, evidence and limits. Obtain their independent review before handing off the conclusion. Investigation does not authorize implementation.
- **Complex or consequential change, or a request for spec-first review:** use the two reviews below. Read the guide for the stage you're in. For a proposal-only request, stop after delivering the accepted proposal.

## Deliver a reviewed change

1. **Before implementation:** identify what already works, the gap, who owns the result and other callers that share it. Compare realistic alternatives, including keeping the existing mechanism. Write the observable promise and what must stay true. Give a fresh [spec reviewer](references/reviewers/spec-reviewer.md) the user's intent, original baseline, exact proposal and binding design decisions. Resolve material choices with the user, obtain a pass on the whole proposal and freeze it. Implement only if authorized. [Writing, freezing or amending the spec](references/workflow/spec-workflow.md).
2. **During implementation:** preserve a usable baseline. If you discover a new caller, update the path map before extending the change. If new evidence challenges a binding term, pause the affected work and follow the amendment procedure. [Check the change](references/workflow/check-the-change.md) against the promised result, including its failure and recovery paths where relevant.
3. **Before handoff:** consolidate the full change. Give a fresh [implementation reviewer](references/reviewers/implementation-reviewer.md) the original baseline, frozen contract and exact complete candidate. Check that each promise has evidence and each material change has a reason. A targeted recheck is not final acceptance. The [coordinator's guide](references/workflow/review-coordination.md) explains how to assign reviews, verify findings and handle recurring failures. Do not proceed on a missing or inconclusive review.

Report the exact result delivered, what passed, what remains unverified and why. If blocked, leave a checkpoint. Stopping at a limit of evidence or permission is not a pass.

## Choose a method for the open question

| Decision | Read |
| --- | --- |
| What should I try next, what survives an interruption, and when is the result ready? | [Run and hand off a long investigation](references/workflow/long-horizon-loops.md) |
| Should we reuse an existing mechanism, change ownership or choose another representation at credible scale? | [Architecture, storage and scale](references/techniques/architecture-and-scale.md) |
| Is a comparison fair, and what does its measurement establish? | [Design and interpret an experiment](references/techniques/experiments.md) |
| Which work causes this bottleneck, and will removing it improve the whole task? | [Choose a performance mechanism](references/techniques/performance-mechanisms.md) |
| Does a guarantee apply, can observations distinguish the possibilities, or does the sampled model support the decision? | [Check assumptions, inference and scoring](references/techniques/inference.md) |
| Who may publish or clean up after cancellation, replacement, retry or a policy switch? | [Trace asynchronous ownership and state changes](references/techniques/async-ownership.md) |

Load only what helps answer the current question. After each result, choose the next informative action within the user's scope. Keep useful inputs and a reproducible baseline; verify the integrated deliverable, not only a prototype. Update affected comments and guidance. For reusable instructions, [teach the decision and keep the incident in its record](references/workflow/long-horizon-loops.md#keep-current-guidance-separate-from-run-records).
