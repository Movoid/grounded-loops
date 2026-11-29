# Check the promise that could break

**Start with the consumer.** Identify the supported action, the result or constraint that matters, and where the current behavior differs. Before adding a mechanism, even for a small fix, check what already exists; for more detail see [the architecture guide](../../../methods/architecture-and-scale.md#look-for-a-maintained-mechanism-before-building-another). Check the scale you have evidence the project needs. A cheap local result is not a capacity or performance guarantee for the whole task.

**Reject only what is invalid.** Ignore inputs you don't consume. Don't guess a missing value; keep usable fields or independent records. Reject the whole unit if its identity, syntax or contract requires it, including an explicit all-or-nothing requirement. Preserve meaningful differences such as unknown versus false. Add defensive behavior only for a requirement, supported producer behavior or observable risk that warrants its cost.

**Verify the premise and the consequence separately.** A fixture can demonstrate what happens *if* a condition holds. Use a requirement, supported source path or observation to establish why the condition matters. If the path rules it out, withdraw the finding for that path. If reachability is unknown, report the conditional result as such. An explicit requirement to handle the condition needs no recorded incident. A fixture alone is not grounds for permanent coverage or an upstream bug report.

**Choose a test by the regression it can detect.** Derive the expected result from the requirement or supported observable effect, independently of the implementation. For consequential behavior, make sure there is a focused runnable check. Reuse coverage that catches the same violation; add a permanent test only for a meaningful gap. A smoke test covers only the path it takes.

- The implementation breaks the promise: fix it and keep coverage that catches the violation.
- A different, correct implementation fails the assertion: remove it if it protects no obligation or the same regression is already covered. Otherwise replace it with a check of the obligation. Don't change correct code to satisfy the assertion.
- An internal detail is binding: check that constraint. If the detail matters because of a demonstrated effect on callers, check that effect directly where possible.

While alternatives are still open, run the check whose outcomes would change the next choice. That can be an expensive check; defer expense that cannot distinguish the alternatives until there is a stable candidate. This orders the work, not the acceptance criteria.

Run the required checks and those for identified risks. Once they pass, stop expanding or repeating them unless a change, failure or specific unresolved risk gives the next check a question to answer. Report missing required evidence; don't call it a pass.
