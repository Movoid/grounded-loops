# Hand off an iterative engineering change

## Keep current guidance separate from run records

Keep current guidance separate from raw execution evidence. Put behavior, constraints, consequential
decisions, verification entry points and unresolved limits in the knowledge base; keep raw attempts
under their experiment identities. After code changes, check the algorithm, complexity, ownership and
measurement claims against the final source, including comments and docstrings, and update any that
are stale.

## Verify the deliverable and decide when to stop

For a deliverable artifact, follow the project's checks and its build process. Confirm that the
artifact you actually hand off is the integrated, evaluated version; a passing source tree does not
verify a stale binary or package. Revalidate the affected behavior when integration changes inputs,
setup, budget accounting or scheduling. Respect checks that the user owns and runs on a real system.

Accept a bounded task when its outcome and material risks are verified, including the blind review
gate when that gate applies. Before handing off the result of an iterative blind review of code,
have the [retained independent reviewer assess the complete changed subject](review-coordination.md#check-the-findings-and-decide-whether-the-work-passes). Initialize a fresh eligible context only for the initial independent review; ordinary correction keeps that reviewer and its findings. If continuity is unavailable, checkpoint the gate rather than replacing the reviewer.
For a separate open investigation, use its [practical stopping criteria](../../investigation/references/extended-investigation.md#continue-or-stop).
