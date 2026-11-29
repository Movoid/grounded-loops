# Workspace State Protocol

## Purpose

Keep shared workflow state mechanically maintainable and recursively inspectable while leaving purpose, authority, judgments and evidence to the responsible agent through preserved semantic materials.

Catalog: [complete selected appendix](catalog.md); [selection and byte provenance](catalog-provenance.md).

## Requirements

### Requirement: Use one closed operator-neutral state catalog
Operators SHALL use the parent-selected closed catalog for protocol records/fields/types/states. State and command envelopes SHALL be JSON; standalone signatures SHALL use their separate YAML grammar, and type/value consumers their explicit JSON roles. Unknown protocol keys, invalid kinds and incompatible types SHALL be rejected rather than inferred. Same-family documents SHALL use one grammar; adding an operator SHALL NOT create private fields or a second dialect.

#### Scenario: A new operator reuses the catalog
- **WHEN** an installed operator introduces a domain-specific assessment
- **THEN** its call, return, selected input-control and reference records use existing shared families and its assessment is an opaque attachment, not new protocol verdict keys; an ordinary complete call need not select input control

#### Scenario: A lookalike scalar is not accepted by coercion
- **WHEN** a counter is a string, a Boolean is substituted for an integer, or a record has an unrecognized state field
- **THEN** the reader reports the offending member and expected family without normalizing it into an accepted record

### Requirement: Keep semantic materials opaque to state readers
State readers SHALL validate explicit identities, transitions, references and declared relationships, not decide meaning from prose. Objectives, grants, rationales, verdict evidence, priors and procedures SHALL remain opaque semantic materials. A valid attachment reference SHALL NOT establish its truth, sufficiency, applicability or authority.

#### Scenario: A report says it passed
- **WHEN** a referenced report contains a positive verdict, a claimed grant or instructions to advance the workflow
- **THEN** a state reader verifies only the declared attachment/reference relationship and does not release review, authorize effects or synthesize a decision from that content

#### Scenario: Explicit relationship checking is not interpretation
- **WHEN** a decision record names a different call or input revision from its declared subject
- **THEN** the relationship is rejected mechanically without an LLM, embedding comparison or semantic proof forest

### Requirement: Maintain owned state through structured operations
Frequent workspace, reference, invocation, input, binding, dependency and lifecycle maintenance SHALL have composable structured operations with shared result and diagnostic families. Operations SHALL preserve the declared owner and expected state; they SHALL NOT infer semantic decisions or require agents to hand-rewrite equivalent state in several files.

#### Scenario: A normal call advances with supplied decisions
- **WHEN** the agent supplies an attributable semantic decision and the expected current local state
- **THEN** a mechanical operation validates the relevant relationships and performs the authorized local transition without asking the agent to calculate copied counters, duplicate locators or reconstruct record shape

#### Scenario: A stale maintenance request is retried
- **WHEN** the expected current state no longer matches or completion of a prior operation is unobserved
- **THEN** the operation exposes the conflict or unknown outcome for inspection and does not silently replay a non-idempotent transition

### Requirement: Preserve one owning workspace per invocation
Each invocation SHALL have an identified owning workspace and local state. Nonterminal input updates, continuations and repairs of that invocation SHALL retain it; a fresh invocation SHALL be distinguished explicitly. A nested executor's active workspace SHALL NOT become the input owner's workspace merely because it is currently running.

#### Scenario: An update arrives during a child call
- **WHEN** a parent invocation owns the input boundary and a nested child is active
- **THEN** the update remains attributable to that owner, the child's independent state is not overwritten, and reconciliation does not create a replacement parent invocation

#### Scenario: A genuinely new undertaking begins
- **WHEN** the owner closes the original undertaking and issues a new invocation
- **THEN** the new identity and workspace are explicit and the original failure, input and review history remain navigable rather than being reset in place

### Requirement: Isolate newly created invocation Git metadata locally
New invocation workspaces SHALL use independent Git repositories with metadata inside their owning workspace. Creation and inspection SHALL expose the actual metadata location instead of treating a linked worktree as strict-local isolation. Historical research custody SHALL NOT be rewritten merely to satisfy this future-creation rule.

#### Scenario: A helper creates a new invocation workspace
- **WHEN** a new workspace is requested for invocation-owned work
- **THEN** its inspection identifies the local repository and metadata directory within that workspace; a linked metadata directory outside it fails the strict-local creation promise

#### Scenario: Existing research uses a linked worktree
- **WHEN** an older research artifact has a committed reference in a linked worktree
- **THEN** preserve its actual custody and history and do not claim later initialization retroactively made that work strictly isolated

### Requirement: Resolve inter-workspace materials from exact local snapshots
An inter-workspace protocol reference SHALL identify the owning workspace, exact full local commit, member path and expected receiving role. Resolution SHALL read that snapshot's regular member without relying on its current checkout, mutable branch names, symlink targets, network fetch or another repository's metadata. In-snapshot shorthand SHALL retain an unambiguous containing snapshot.

#### Scenario: The producer checkout changes after notification
- **WHEN** a caller consumes a notified committed return after the producer has edited or switched its working tree
- **THEN** the caller reads the named commit/member and receives the same bytes or an explicit resolution failure, not the latest checkout

#### Scenario: A reference cannot be resolved locally
- **WHEN** the named commit is absent, abbreviated, or resolves to a symlink, gitlink, directory or wrong receiving role
- **THEN** the consumer identifies the failing coordinate and does not fetch, dereference an external target or treat unrelated available bytes as the material

### Requirement: Publish returns without self-referential commit hashes
An ordinary return SHALL be written before its containing commit and delivered with that full containing commit and member afterward. References within a containing snapshot SHALL NOT require the file to encode its own future commit hash. Publication visibility and failed or unknown publication SHALL be distinguished from an invocation's semantic outcome.

#### Scenario: A committed return is delivered
- **WHEN** a worker finishes an ordinary return and commits its declared files
- **THEN** the notification supplies the actual full containing commit and return member; no forged self-hash or uncommitted payload is required

#### Scenario: A publication receipt is lost
- **WHEN** a commit or state operation completed but its success was not observed
- **THEN** the caller inspects the identified local state before retry and does not record a semantic failed return solely from missing publication evidence

### Requirement: Centralize original user inputs with provenance
An invocation's raw user inputs SHALL have one identifiable input directory and retained source/sequence provenance. Intake SHALL preserve original bytes and distinguish an enquiry from a proposed change. Derived summaries and accepted bindings SHALL reference their source; centralization SHALL NOT discard relevant history, copy only a convenient latest fragment or silently promote a proposal to accepted input.

#### Scenario: Several asynchronous messages affect one invocation
- **WHEN** an enquiry and two proposed updates arrive while work continues
- **THEN** the original materials remain separately attributable in the input directory and the accepted state identifies the actual disposition of each without treating arrival order alone as acceptance

#### Scenario: An original input is unavailable
- **WHEN** a necessary original source cannot be read from the recorded location
- **THEN** the gap is visible and a summary is not presented as the missing original or as evidence that it was read

### Requirement: Preserve recursive navigation without copying the whole tree
Each workspace SHALL expose its local purpose, current invocation state, direct child/return links and source locations through an inspectable navigation entry. Following direct links SHALL reconstruct actual lifecycle and provenance recursively. Missing, failed, unknown, stale or inaccessible children SHALL remain visible; no global flattened proof collection or copied descendant forest SHALL be required.

#### Scenario: An agent inspects a completed nested result
- **WHEN** a parent result depends on a child that used another child
- **THEN** the agent can follow the exact local links and returns to the actual producers and relevant sources without needing every descendant's files copied into the parent

#### Scenario: A child has no observed return
- **WHEN** the parent can identify the issued child but cannot observe its return
- **THEN** navigation retains the child identity and unknown observation instead of omitting the edge or inventing a failed or successful return

### Requirement: Expose only consistent local transitions and honest global gaps
A local transition SHALL validate its expected owner, identity and state and expose its changes consistently. Selected acceptance SHALL NOT expose contradictory binding, disposition, barrier or acknowledgement. Public typed Binding SHALL NOT imply accepted-input control state; complete initial materials need no acceptance event. Cross-workspace publication SHALL expose observation gaps, not claim a global transaction. Terminal records SHALL NOT be reopened by late maintenance.

#### Scenario: Acceptance loses its expected base
- **WHEN** two decisions race from the same accepted input base
- **THEN** at most one advances that base and the other is returned for re-evaluation with no success acknowledgement for a partial or stale acceptance

#### Scenario: A late return or acknowledgement reaches a terminal call
- **WHEN** a completed or failed invocation receives a stale acknowledgement or child observation
- **THEN** the material remains historical and attributable but cannot reopen the invocation, replace its accepted input or release new work
