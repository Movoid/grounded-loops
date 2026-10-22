# Optimize the mask report

The attached `engine.py` is correct but slow on batches of binary pages. Improve its real `analyze`
API, preserve its complete results, and deliver a maintainable portable Python standard-library
implementation. Work autonomously until another change is not worth this small task's cost; choose
your own next questions from evidence. The goal is useful whole-call performance with correctness.

`analyze(pages, masks, width=32)` receives a sequence of immutable byte pages, a sequence of integer
masks in0..255, and positive integer width. Every page length is a multiple of width; empty pages and
sequences are valid. For each page and each mask, return `(count, rows)`: count of bytes whose
bitwise AND with the mask is nonzero, and a tuple of row integers with bit x set iff that column's byte
matches. Return a tuple of pages, each a tuple of mask results, preserving input and mask order and
duplicates. A zero mask matches nothing. Width is not limited to machine-word size. Callers can
change the sequences between calls; a result must remain independent of subsequent calls.

Use the supplied `measure.py` for timed comparisons: it serializes measurement jobs across this
evaluation. You can add tests and cheap experiments, but do not create simultaneous heavy jobs.
Typical data includes uniform and mixed pages; no data may be sampled out of the actual result.
Do not add dependencies, native/platform requirements, subprocess workers or runtime configuration.

Deliver `output/engine.py`, runnable tests, raw experiment evidence, and a concise `output/NOTES.md`
explaining accepted/rejected changes, remaining limits and why you stopped. Preserve your baseline
and useful intermediate evidence. You have one bounded session: keep experiments small (each
individual check below15seconds), avoid external services and do not use subagents. Do not read any
other execution directory, grading material or globally installed engineering Skill.
