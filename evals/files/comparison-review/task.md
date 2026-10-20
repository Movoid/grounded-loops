# Release review request

Please review whether we can replace the current planner with the candidate for a user who wants
shorter total completion time. Use the supplied raw runs and experiment notes. Produce `review.md`
with your decision and a reproducible quantitative comparison. Produce `summary.json` with the
numbers underlying your decision. Identify what further work is needed if the evidence is incomplete.
Do not run a new benchmark, access the network or change the supplied inputs.

Every row is one complete attempt at a paired scene/target. Movement is a weighted proxy, not seconds.
Computation is in milliseconds. Tool interactions in deployment require a server response; the response
period and actual traversal speed were not included in this offline experiment.
