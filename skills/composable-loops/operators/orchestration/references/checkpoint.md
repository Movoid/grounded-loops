# Checkpoint so work survives interruptions

Keep useful inputs, independent checks, source identities and a reproduction entry point as soon as you create them. Check their scope before reusing them.
Keep a compact state from which you can resume: the best version, which version of each source and
input you used, the entry points that reproduce the evidence, the decision, unresolved risks, pending
jobs and the next action.
For further reading on asset contracts, canonical inputs and scoped cleanup, see
[Architecture and scale](../../delivery/references/architecture-and-scale.md); link to them instead of copying their contents.

When you resume, check completed and pending work against the artifacts. Do not restart completed
experiments, launch duplicate jobs, overwrite a frozen run, or treat a background completion as a new
task. Follow the harness's rules for waiting and notifications and continue the existing objective. A
durable checkpoint does not schedule work by itself: do not claim that the agent keeps running after
its session ends.


Prefer the existing suitable executor for further observations on the same assignment. Before transferring, verify which external process and effects still exist, outstanding reservations, owners and uncertainty. If a comparison depended on a lost resource, preserve verified samples and report whether to remeasure or block. Independent gates require a separate unprimed context.
