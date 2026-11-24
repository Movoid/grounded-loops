# loop-composition Specification

## Purpose

Let people and agents compose independent decision processes as evidence arrives, without exposing the surrounding conversation or relying on a particular scheduler.

## Requirements

### Requirement: Give every executor the common language and a closed assignment
Every agent using an operator SHALL read the same concise meta skill and its selected operator. The assignment SHALL supply or locate all declared inputs, dependencies, permissions, resources and evidence needed for the decision. No parent conversation, prior verdict or knowledge of adjacent nodes is required. Reading the core is not authorization and does not require starting an orchestrator.

#### Scenario: Fresh leaf or human-hosted child
- **WHEN** a person directly calls an operator, or a parent delegates exactly the same assignment to a fresh worker
- **THEN** the operator has the same promise, access limits and return meanings; the shared primer travels with the assignment. A missing prerequisite is named rather than inferred from the parent’s plans.

### Requirement: Declare compatible calls and returns
Each operator SHALL state its decision, input facts and artifacts, permissible effects, normal outputs and their guarantees, exceptional exits with evidence, and local versus caller-owned recovery. A call site SHALL match meanings and guarantees, not merely data shapes. A human can own the child process and return through the same boundary; the caller need not control its internal steps.

#### Scenario: Same output shape with different assurance
- **WHEN** two operators can both produce changes, but only one supplies independent review of the plan and implementation
- **THEN** only that operator, or a composition with equivalent review covering the same revisions and constraints, satisfies a caller requiring both assurances. A successful review grants no merge authority.

#### Scenario: Four results imply different decisions
- **WHEN** an experiment disproves a hypothesis, a baseline contradicts a task assumption, two hard requirements provably conflict, or a worker merely runs out of evidence or budget
- **THEN** return respectively a valid negative result, the contradicted premise with its baseline, the bounded impossibility argument, or a named blocker/checkpoint. An execution or dispatch failure is not a domain verdict. The caller chooses whether to continue, revise or propagate.

### Requirement: Gate every consequential transition on evidence
Each operator SHALL describe the conditions for continuing, revising the approach, suspending or returning. A gate names its owner, what is being decided, the evidence required and the permitted next step. An unmet or unknown condition SHALL NOT be treated as true. A mandatory direction check blocks another local retry until the responsible owner makes and records that decision; it is not a forced rewrite or a success exit.

#### Scenario: Cannot cross the final gate on partial or stale evidence
- **WHEN** final reviewed acceptance is required but only a focused recheck, a pass on an older materially different candidate, an inconclusive verdict or a pass conditional on fixing a blocker exists
- **THEN** the success branch is closed. Only a fresh, independent pass covering the exact complete candidate against its accepted contract and original baseline, with all material blockers resolved and required evidence present, opens it. Passing is not authority to publish.

#### Scenario: A leaf does not control its caller's loop
- **WHEN** a reviewer delivers an evidenced Revise verdict on the identified candidate
- **THEN** its own one-shot assignment is complete but the caller's acceptance gate remains closed. The caller applies its local-repair, direction-check or escalation condition; missing evidence does not justify either passing or inventing a defect.

#### Scenario: A later pass edits a previously checked artifact
- **WHEN** a second pass revises a factual draft for a particular audience
- **THEN** its caller supplies the checked revision, the factual constraints that still apply and their evidence. Acceptance covers those constraints and the audience’s agreed reading task on the same complete revision. A draft verified only for factual accuracy remains a partial checkpoint.

### Requirement: Compose only the next justified work
An orchestrator SHALL select direct execution, a named child or another orchestrator according to the current goal, uncertainty, available guarantees and cost. It SHALL construct or revise the current dependency graph or sequence in response to evidence, dispatch only ready work and stop decomposing once an authorized worker can deliver and verify a bounded result. Simple tasks need no orchestration.

#### Scenario: Recursive JIT plan changes while work is in flight
- **WHEN** a child returns evidence against a parent-owned dependency while an independent sibling is working
- **THEN** the parent distinguishes a local defect from a faulty assumption, revises only the affected plan, identifies invalidated candidates/checks, and leaves unaffected work usable. A superseded late result cannot publish just because it finished. Escalate a change outside the parent's authority.

#### Scenario: Investigation determines the next operator
- **WHEN** an optimization goal does not yet identify a credible bottleneck
- **THEN** the caller can compose baseline measurement and investigation, choose an experiment from its evidence, and commission Delivery only for a justified change. A negative result changes the next choice; it does not require retrying until positive.

### Requirement: Integrate at the level that owns the promise
For a decomposed change, the orchestrator SHALL separate worker acceptance, independent suitability-for-integration review, combined behavior and authorization to publish. It SHALL identify consuming dependencies, preserve candidate/base identities, recheck affected decisions after drift and serialize authorized writes to a shared target. Recurring task failures trigger reassessment of the task or graph, not blind retries or automatic relaxation of the contract.

#### Scenario: Two predecessors of one deliverable
- **WHEN** A and B started independently from one base and both feed X
- **THEN** they can return isolated candidates for trial integration without publishing either or making B redo work solely because A finished. An actual changed prerequisite, conflict or failure visible only in the combination goes to its owner; a fresh merge reviewer checks the task, candidates, target and integration evidence without author advocacy. No applicable verdict means no merge.

#### Scenario: Three independently failed attempts, even before review
- **WHEN** three successive independent attempts at the same delegated task demonstrably fail its promised outcome, even without three formal reviews, or evidence identifies a common cause earlier
- **THEN** before another local retry the parent must examine the assignment, its assumptions and its place in the DAG. Record a justified decision to keep or revise the decomposition, or escalate; preserve a sound contract. Three notices about one attempt are not three failures. A valid negative experimental result is not a failed assignment.
