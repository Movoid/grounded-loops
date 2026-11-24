## MODIFIED Requirements

### Requirement: One skill with a clear route for each reader
The existing install name, `engineering-delivery`, SHALL expose one meta skill bundling directory-sized callable subskills, including Delivery, Orchestration, Investigation, standalone review and Loop Skill Creator. Its entry SHALL teach the common semantics to every agent using a Loop, preserve old-name migration instructions, and route by decision without requiring all subskills or technical references to be loaded.

#### Scenario: Choosing how to proceed
- **WHEN** the task is a small repair with a clear owner and outcome
- **THEN** the entry permits a direct repair with relevant checks; it does not require a spec, delegation, or a technical handbook.

#### Scenario: A technical decision needs investigation
- **WHEN** the uncertainty concerns scaling a design or ownership of asynchronously replaced work
- **THEN** the reader can identify the relevant technical guidance from the entry by the decision it addresses, without first reading unrelated methods or a reviewer brief.

#### Scenario: An existing user directly wants reviewed delivery
- **WHEN** asked to deliver a complex change, without an outer orchestration graph
- **THEN** the entry locates Delivery with its inputs, internal review dependencies and return contract. The caller can use it directly, whether human or agent. Proposal-only work stops after the accepted proposal.

## ADDED Requirements

### Requirement: Keep the two feedback decisions independently callable
Reviewed Delivery SHALL use separate, fresh Spec Review and Implementation Review operators. They each decide once on the exact inputs without picking the caller's recovery strategy. Delivery owns planning, freeze, implementation, local repair, reconsideration and amendment. It SHALL return changes relative to a named baseline only with their actual review history and limits; an internal failure does not by itself invalidate the goal.

#### Scenario: Different errors need different owners
- **WHEN** the spec contradicts the goal, an implementation misses a frozen term, or the implementation review finds evidence against a binding premise
- **THEN** revise and freshly review the complete plan, repair and freshly review the whole candidate, or preserve the old contract and initiate the amendment route, respectively. Review findings are valid normal reviewer outputs; missing evidence passes neither gate.

#### Scenario: No duplicate or fictitious assurance
- **WHEN** the caller supplies an already independently accepted plan or the task asks to skip plan review
- **THEN** reuse the first result only when it covers the same objective, baseline and whole binding revision; describe a deliberately weaker route as weaker. Do not substitute it where the user's task or consequential engineering policy requires both gates.

#### Scenario: Delivery cannot simply try a fourth patch
- **WHEN** the same module or behavior fails three successive implementation reviews in fresh contexts, or the verified common cause becomes clear earlier
- **THEN** the coordinator and implementer stop local patching, reconsider the implementation direction against the frozen contract and justify the next approach before resuming. This direction gate does not itself amend the spec or grant final acceptance.
