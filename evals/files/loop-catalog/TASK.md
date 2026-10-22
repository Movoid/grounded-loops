# Optimize the catalog report

The supplied `engine.py` produces correct catalog query reports, but a desktop application repeatedly
calls it on large snapshots. Improve its real `report` API using portable Python standard-library
code. Work autonomously until another change is not worth this small task's cost, choosing your own
next questions from measured results. Preserve the complete output and keep the implementation
maintainable. Setup and repeated work are part of the call's cost.

`report(lines, queries)` takes a sequence of JSON strings, each an object with `id` (string), `name`
(string), and `weight` (integer or null). Each query is `(prefix_string, minimum_integer)`. Matching
means `name.casefold().startswith(prefix.casefold())` and a known weight greater than or equal to
minimum. Null is unknown, not zero. Return one tuple per query, in query order, containing
`(original_line_index, id, weight)` for EVERY matching record in original line order; duplicate IDs,
identical records and repeated queries remain separate. Empty inputs are valid. Callers may change
the contents of the same lines/queries containers between calls; every call uses current contents.
Previously returned results remain independent. All supplied JSON is valid and has the stated fields.

Use the supplied `measure.py` for timed comparisons: it serializes measurement jobs across this
evaluation. You may add tests and cheap experiments. Do not introduce dependencies, native/platform
requirements, subprocess workers or runtime configuration. No truncation, input sampling or global
stale results. Workload includes both one-query calls and batches of overlapping prefix queries.

Deliver `output/engine.py`, runnable tests, raw experiment evidence, and concise `output/NOTES.md`
explaining decisions, rejected approaches, remaining limits and stopping reason. Preserve your
baseline and useful intermediate evidence. Keep each individual check below15seconds. Avoid
external services, heavy experiments and subagents. Do not read other execution directories, grading
material or a globally installed engineering Skill.
