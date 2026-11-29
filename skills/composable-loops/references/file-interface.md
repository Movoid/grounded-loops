# Portable file interface

Use ONE catalog, `loop-state/unified-draft-2`, for operator-neutral state and
structured shell I/O. Use **separate YAML signatures** and ordinary semantic
Markdown. Do not translate the old inline/profile-2 proof forms into new fields.
The executable shared catalog (`scripts/loopstate/schema.py`) and signature
consumer (`scripts/loopstate/signatures.py`) own grammar; this is a use guide,
not a second schema. All decoded catalog keys are required; unused slots are
explicit null/empty lists. Unknown keys/enums, duplicate explicit keys, invalid
scalars/versions and wrong-role joins are errors, not extension mechanisms.

## Select the receiving role

A Ref's **explicit receiving role**, not extension, content sniffing or a familiar
key, selects the consumer. The same bytes can be data in one role and opaque in
another. State/attachment readers do not recursively classify business content.

| Role | Consumer and boundary |
| --- | --- |
| `state.index/call/return/operation/input` | UTF-8 JSON; fixed state grammar, exact refs/identity, transitions, issue arithmetic. No verdict/grant/qualification decoder. |
| `state.binding/materialization` | JSON and explicit typed joins to the selected separate signature. Not required for an untyped leaf. |
| `signature` | Separate safe YAML; fixed signature grammar. Selects core, semantics, modes and whole procedure files. Does not execute them. |
| `type.schema` | Separate JSON StructuralTypes; only an explicit external Type reference/definition or role-selected check invokes it. No arbitrary schema keywords, executable validators or semantic predicates. |
| `data.json` | Explicit JSON value, including scalar/null. Value/type/export consumers alone interpret it. No implicit permission or state meaning. |
| `attachment` | Exact opaque bytes for the actual Agent to read. Source, assignment, Plan, procedure, report, evidence or handoff is an attachment label, not another protocol grammar. |

JSON rejects duplicate keys/non-finite numbers. Values use exact decimal/rational
comparison; booleans are not integers. YAML allows safe finite acyclic data
aliases/anchors and merges: reject explicit duplicate keys in every original
mapping, including merge sources; expand merges with explicit keys overriding
inherited keys and **earlier merge-sequence mappings winning**; then check exact
signature grammar. Preserve decimal precision; reject non-finite/custom-object
values. Do not impose JSON-only or a blanket alias/merge ban on signatures.
Valid data such as `{"authorized":true}` or a report saying “Pass” grants nothing.

## Resolve exact references

Every physical reference has exactly four coordinates:

```json
{"workspace":null,"fullcommit":null,"member":"inputs/assignment.md","receivingrole":"attachment"}
```

This **LocalRef** inherits only the containing file's already selected immutable
workspace/commit, never the receiver's workspace or live HEAD. A **SnapshotRef**
has both workspace and fullcommit non-null; partial-null is invalid. Normalize
before comparison. Workspace is a canonical non-root absolute allowed directory;
fullcommit is the full lowercase 40/64-hex commit of that repository's object
format. Member is a normalized relative regular-file member, with no empty,
absolute, dot/dot-dot, backslash, colon, NUL or `.git` path components. The resolver
also checks real allowed roots, commit/tree/blob type and symlink/gitlink/escape
boundaries. Lexical validity alone is not enough.

Read **that commit/member**, not a working-tree copy, latest branch or equal-byte
substitute. Missing objects/bytes, unsafe roots and unavailable members stay
unavailable; no silent fetch or fallback. Identity includes all four coordinates.
A local cache/copy retains its original logical Ref. A file-pointer value is
interpreted as a Ref only in an explicitly declared file export slot; other
Ref-shaped business objects stay data.

When a later Index or record carries an old reference, anchor it to the old
containing commit **before** writing it. Only newly created co-published members
can use LocalRefs. Moving old LocalRef bytes into a later Index must not change
what they identify. Ordinary artifact commits can supply attachments/values;
a later arbitrary commit containing `state/index.json` is not automatically a
new canonical state publication.

## Read the selected public interface

Discover immediate operator entries without a central inventory. Read common
entry → selected public entry → separate signature, semantics and selected whole
procedure, including active indispensable readings. The signature's core,
semantics and procedure refs resolve in their own containing snapshot. The public
entry can link its co-located assets; it does not contain an authoritative YAML
signature fence. Extract the **whole referenced Markdown procedure**. Missing
signature/selected body is a named affected-promise blocker, never an invitation
to infer an interface or fall back to a legacy inline grammar.

Signature fields are fixed while operator/mode/argument/export/condition/
dependency names are open values. A mode declares named required/optional args,
carriers/types, variants/exports and JSON pointers, semantic condition material
names, dependency strength/activation/use and a procedure ref. The signature
carries no effect/eligibility verdict, policy proof or arbitrary extension map;
read linked semantics for those promises. A standalone signature/type check
need not create a Call, Binding or Input. Validate unrelated entries independently;
a malformed neighbor or removed optional operator does not invalidate a leaf.

## Call, return and the local index

For complete executable local CLI/Builder examples, see
[Executable consumer example](../examples/README.md). The co-installed
examples/complete.py requires a fresh destination and retains actual requests
and results for direct return+close, typed-zero use, condition holds,
checkpoint/resume and same-request receipt reconciliation. Its transport glue
is example-local, not a session/scheduler API; native success grants no semantic
authority or whole Pass.

Call/Return share the same shape across operators. In this **illustrative untyped
leaf**, the assignment names its actual mode, materials, grant and acceptance;
the report contains its supported outcome. These are not issued execution facts.

```json
{
  "catalog":"loop-state/unified-draft-2","kind":"call",
  "invocation":"sample","dispatch":"sample-1","parent":null,
  "continuation":null,"binding":null,
  "attachments":[{"role":"assignment","ref":{"workspace":null,"fullcommit":null,"member":"inputs/assignment.md","receivingrole":"attachment"}}]
}
```

```json
{
  "catalog":"loop-state/unified-draft-2","kind":"return",
  "invocation":"sample","dispatch":"sample-1","status":"result",
  "input":null,"binding":null,"materialization":null,
  "attachments":[{"role":"report","ref":{"workspace":null,"fullcommit":null,"member":"reports/outcome.md","receivingrole":"attachment"}}]
}
```

No route, Binding, Materialization or Input is required here. Null Input says
control is **not enabled**, not never/accepted/unknown. Immutable original Call
materials can be complete, including a valid empty business binding.

A Return matches the actual invocation/dispatch, at most once per dispatch.
`result` supplies the promised outcome (including supported adverse variants);
`checkpoint` preserves unfinished work; `failed` reports evidenced terminal
inability. Missing receipt is caller uncertainty, not Return status `unknown`.
Result/failed closes the invocation with `host.close` in the same publication;
checkpoint does not close. Resume is a new dispatch after checkpoint in the same
invocation; retry is a new invocation/workspace. Continuation pins the actual
predecessor Call. Parent and continuation refs are SnapshotRefs. A child parent
can pin an earlier host Index; no self-referential whole-tree commit is needed.
See [outcome and continuation rules](call-contract.md#decide-the-invocation-outcome).

Each workspace owns one invocation and one canonical `state/index.json` **per
snapshot**. Its refs progressively index its Calls, Returns, Bindings,
Materializations, Operations, optional current Input, child indexes and
attachments; children are pinned by child workspace/invocation, not copied into
the parent. The tool derives the Index. Records are append-only; Index.previous,
Input.previous and Binding.previous retain their exact chains. One current Index
replaces multiple separately writable projections, not historical evidence.

## Bind typed outputs only when selected

Typed calls choose an exact signature/mode through a Binding, independently of
whether Input updates are enabled. The builder binds named inputs or explicit
producer/export selections, creates materialized values and checks final joins.
Do not hand-copy a producer's value or invent per-consumer provenance forms.

| Selected edge | Required check |
| --- | --- |
| Direct argument | Declared name/carrier/type; source equals materialized Ref; export is null. Value uses data.json, file uses attachment. Missing arg is scoped pending; explicit null/zero/false/empty string is present. |
| Export argument | Source is the exact producer Materialization, joining its Binding → actual Call and returned → actual result Return at that dispatch. Variant/export must be declared and available. Equal output from another producer is not a substitute. |
| Value export | Read the declared RFC6901 pointer, check exporter type, exact structural equality to receiver materialization and receiver type. Missing pointer is pending, not null; invalid pointer/index syntax is rejected. |
| File export | Only this declared pointer decodes the unique attachment Ref in the producer data snapshot. Receiver must use that logical Ref, not another equal-byte file. The attachment body remains opaque. |
| Typed result | Return.binding and materialization are exact bidirectional joins to that Call/Binding and returned variant/data. Checkpoint/failed has null materialization and supplies no export. A negative variant is still a result, never automatically Pass. |

First typed Binding is co-published with the new Call; typed Materialization with
the new result Return. Do not retrofit immutable untyped Calls/Returns. A Binding
successor cannot change call/signature/mode/args/producer: it only appends
observations and permitted provider resolution. Consume the specified exact
Binding, not whichever arrived last.

Conditions remain actual owner observations with opaque basis evidence. Each
Activation names its exact Binding subject; compare its read-only projected
call/signature/mode/condition/materialized-argument tuple. A foreign false or a
same-name/same-value condition on another tuple cannot close this required use.
Unknown is not false; conflicting true/false holds affected work and cannot be
erased by a successor. Matched false means **inactive**, not fulfilled.

Each dependency Provider explicitly selects use/omit/unknown and the real entry,
mode and actual Binding where applicable. A discovered signature alone is not an
executed provider. Required always/true use with missing, unknown, inaccessible,
incompatible or unclosed active callable closure is scoped pending. Recurse only
through selected actual Bindings; selected cycles without a starting input hold.
An inactive optional branch reads no closure; active optional omission uses the
whole-aid fallback, judged by the owner. Dynamic slots discover JIT without
inventing future Calls. Actual reading, grant, assurance and compatibility remain
[semantic binding duties](call-contract.md#resolve-dependencies-on-the-selected-path).

## Enable input control only when needed

The [semantic owner](call-contract.md#handle-delivered-input-at-its-owning-boundary)
classifies actual input and selects the owning frame. If updates are needed,
`input.init` explicitly records `never` or `unknown`, owner_frame, delegated
registrant, execution and source evidence. It cannot initialize accepted.
Absence of old records is not evidence for never. Unknown cannot be reset to
never or treated as first acceptance; unsupported recovery checkpoints honestly.

Requests have stable identity, exact base Input and immutable source/candidate
attachment refs. Reposting the same request retrieves its state; changing its
refs conflicts. Compare the base's normalized accepted binding, not only Input
version: focus/deferment does not itself change acceptance. Registrant is the
currently delegated decision publisher, not necessarily the business executor.
Real delegation and safe boundary are owner judgments, not parsed truth flags.

- **Accept:** accepted binding is not unknown; request base matches; registered
  execution is the current invocation/Call at owner_frame boundary. Local
  publication couples the new binding, disposition, decision, acknowledgment
  Event and new barrier. Never → first accepted revision **1**; accepted → next
  revision, even for equal candidate bytes. Each acceptance retains older barriers.
- **Reject/defer:** the delegated registrant can publish the explicit decision
  while execution is running/in another frame; it needs no business-executor
  identity or owning boundary. Binding/barriers stay unchanged. Reject has a
  final ack; defer remains nonfinal. Neither grants effect authority.
- **Release:** explicitly dispose of the exact barrier Event with actual
  affected-work evidence; remove only that barrier. No automatic release from a
  favorable report. Other work need not stop, but affected successful consumption
  holds until actual reconciliation is complete.

Event is an exact Operation Ref plus item ID, not another file-locator shape.
An ack resolves the decision at that immutable cut; a late revision-1 ack cannot
roll current state back from revision 2. Acceptance does not rewrite old Call/
producer provenance or prove old work was performed under new input.

Terminal Return.input selects the current Input in the same publication. Result
needs no pending/deferred requests or barriers and no unknown accepted binding.
Known never plus complete original Call materials can result after all updates
are rejected; it need not invent an initial acceptance. Failed can retain
unresolved work; checkpoint remains open. Terminal closes future request/accept/
focus/resume; late facts remain historical. A known but unregistered material
update cannot be ignored to force success. These are local consistency checks,
not live child fencing, delivery completeness or external-effect atomicity.

## Account from the same Operation history

Explicit owner operations register issue positions and immutable
`occurrence.add/reset/omit` settlements, once per actual logical review/task
round. New applicable ordinary Revises each count; duplicates/resume do not add
rounds. The program computes bounds, never reads a report to infer Pass/Revise,
same problem, eligibility, authority or applicable reset. After the latest
qualified covered prefix, replay each series in **issue order**:

```text
start (lo,hi) = (0,0)
add -> (lo+1,hi+1); reset -> (0,0); omit -> unchanged
unsettled -> (0,hi+1)
hi < 3        : no arithmetic threshold block (not a readiness grant)
lo < 3 <= hi  : possible threshold; hold/reconcile
3 <= lo       : established threshold; hold for qualified direction service
```

The lifetime DIRECT ledger is the SAME Operation history:

- `service.record` registers an actual early/off-policy DIRECT issue or an
  attributable identity gap; it does not commission or qualify. Deduplicate by
  resolved child workspace/invocation, including aliases/checkpoint resumes.
  Explicit `service.order` supplies evidenced before-edges; observation order
  is not issue order. Resolve gaps/order before dependent commission/qualification.
  Only an unidentified gap actually established as nonissue/duplicate can be
  dismissed; known actual issues cannot be dismissed or refunded.
- `service.issue` registers an actual mandatory commission only on established
  unserved threshold plus actual owner evidence, known identity/order/history,
  no unsettled service and remaining lifetime capacity. Do not use it to
  retroactively approve an already recorded old service or reserve future work.
- `service.receipt` records exact returns; it does not qualify them.
  `service.qualify` explicitly selects actual eligible service on a received
  result, with owner service/authority/context evidence. The tool generates
  affected-series cuts at **qualification-time issued heads**, not issue/arrival
  time. Old late settlements retain their place and semantic significance.

Queries derive known/occupied/excess/unresolved/order/third/final from this one
history. Known count is not proof of zero omissions; gaps never imply free
capacity. Occupied is min(3,known), excess max(0,known−3). All actual issues,
including a real fourth violation, must be recorded; excess holds new service,
qualification and result close, not the ability to preserve the violation.
No failure, transfer, input update or reset refunds a DIRECT slot.

Capacity hold alone does not manufacture a final qualified boundary or failure.
The final boundary requires the actual known third service explicitly qualified
as third at that operation; late discovery of an earlier service does not move
an old qualification retroactively. Only an established triple of **new positions
issued strictly after that boundary** yields transient `TERMINATION_REQUIRED`,
rejects result close and requires the owner to publish evidenced same-host
failed. Uncovered old triples do not become new ones. The program never writes
business failed automatically; unavailable history and polluted earlier
settlements/cuts require owned hold/checkpoint, not rename/reset/undo inventions.
See [direction responsibilities](call-contract.md#count-ordinary-outcomes-bound-direction-service).

## Publish one local update

One publication is **one Operation + explicitly listed new members + derived
Index → one own Git branch commit**. The tool generates
`state/operations/<seq>.json` and `state/index.json`; caller-supplied members
cannot overwrite them or old immutable records. Operation seq/Index revision
start at 1 and advance together. A fixed-shape ordered item list allows one
local bulk update, not a cross-workspace transaction. Input/binding/accounting
use this same publication path and final preflight; no lower put bypass exists.

Prepare exact own-workspace bytes, roles, modes and SHA-256 digests for the new
member manifest. Keep unrelated dirty/staged files out; staging conflict is a
blocker, not permission to reset/stash. Preflight shape/roles/refs/transitions/
joins over all items, including same-publication LocalRefs. A definite invalid
item publishes **none** of the items; diagnostics identify it while all item
results are not-published. Successful bulk items share the containing snapshot.

Publication pins the exact base Index, expected head and concrete branch ref,
uses unsigned named-files Git compare-and-swap, and verifies actual single-parent
commit/member provenance. No hooks/filters/credential access/automatic maintenance
or arbitrary Git flags/commit messages are part of the operation. A backend that
cannot provide the promised boundary reports unsupported rather than blind
commit. New workspace creation has its own local Git metadata; inspect and
report an allocated linked worktree as it is, without migrating or pretending
it meets that physical-locality promise.

The visible Git ref update is one-repository publication, **not** a daemon,
whole-tree transaction, live writer fencing or atomic external dispatch. Prepared
files/objects can remain after failure. External issue/effect plus Git commit/
notification is not atomic; record actual happened work and uncertainty instead
of redispatching on a missing local receipt.

### Process interruption and durability limits

Retained local process-interruption tests killed the publishing process after
candidate preparation, immediately before ref publication, and immediately
after it. The first two kept the old selected head; the last exposed the new
head and its exact Operation even though the caller received no completion.
Prepared objects can remain without publication. Interrupted index installation
can leave an index lock after the ref has advanced; that lock is not evidence
that publication failed. An uncertain receipt requires the exact inspection
and same-operation reconciliation below, not automatic lock removal or a new
operation identity.

These observations cover the exercised process boundaries and cooperating Git
locks. They do not establish sudden-power-loss durability, arbitrary filesystem
behavior, protection from administrative-directory mutation, or retention of
unreachable objects after external garbage collection. No local commit makes
external dispatch, business effects or notification atomic.

## Use structured commands; distinguish their result

The installed public entry is `python3 -I -B scripts/state.py` from the common
skill directory: one UTF-8 JSON Request on stdin, exactly one JSON Result plus
newline on stdout. Builders/flags fill fixed nulls/lists, anchor refs, materialize
values, derive cuts/Index and use the same final validator. They are conveniences,
not another wire or open options map. If that entry/consumer is unavailable,
report the missing integration; do not fall back to old packet commands.

For example, this **illustrative inspection request** has no state mutation; the
placeholder workspace must be replaced by the actual selected allowed directory:

```json
{"version":1,"request_id":"inspect-1","command":"workspace.inspect","arguments":{"workspace":"/work/leaf"}}
```

Commands are `publish`, `read`, `check`, `workspace.create`,
`workspace.init`, `workspace.inspect`, `ref.read-exact` and `git.diff`;
each has its own fixed argument shape. `read` explicitly selects record/refs/
counts/operation; operation selection pins an Index and seq. `check` dispatches
only on receivingrole: attachment checks location, data checks JSON, signature
checks separate YAML; no semantic assurance results are inferred.

Result has fixed version/request_id/command/status/changed/snapshot/items/data/
diagnostics fields. Status is `ok/invalid/conflict/unknown`, not the business
Return status or a domain verdict. Item results are published/replayed/
not-published/unknown; diagnostic item ID, code, phase, field and effects expose
the bounded failure, not a free-form semantic judgment. Returned Refs are all
normalized SnapshotRefs. Exit **0** means requested mechanical operation ok;
**2** invalid shape/role/transition with no publication; **3** known conflict or
unavailable prerequisite with confirmed no publication; **4** partial/unknown.
Missing/truncated/contradictory reply is unknown, not failed. Unknown.changed is
null and partial prepared writes remain visible as such.

`ref.read-exact`/`git.diff` can save a selected source/two-cut named-member diff
to an exclusive own-workspace artifact, reporting its digest; they never overwrite
different content. That local artifact is **not** an immutable Ref until explicitly
published normally. Read/counts/inspect/check do not secretly publish state or
parse semantic attachments. No command launches the requested business work.

## Reconcile a lost reply; notify committed references

Operation identity is invocation+seq and the canonical command/arguments hash,
not request_id. Manifest digests cover prepared bytes; hashes correlate a
publication, not actual author/authority. Check an already committed same-seq
operation **before** testing the current base: same hash replays its original
refs/events with changed=false; different hash conflicts. Do not choose new
sequence or rename identity to repeat uncertain work.

After write → commit C, confirm the exact Operation/Index/Return **inside C**;
then notify its SnapshotRef and item ID. If reply is lost, inspect a selected head
and read that Index's operation at the original seq. A verified same operation
retrieves its original refs; proven absence plus still-matching base permits the
same seq/hash retry. Insufficient evidence stays unknown. Equal bytes without
that publication identity are not proof of success. No automatic resubmission
of external effects, no state rollback from a late ack, and no silent newseq.

## Traverse recursive trace progressively

Start from the entitled exact host Index → pinned child Index → pinned grandchild
Index, opening actual Calls/Returns, source/report/evidence attachments and
selected actual workspace files/diffs/checks. Parent updates its own child link;
it never edits the child or flattens the recursive state. Preserve exact earlier
cuts and material unknown/stale/unavailable intervals. Follow the whole entitled
cumulative prefix for direction service, not just the recent failure window.

A reviewer can run relevant experiments in its own workspace, keep actual
results and return committed artifacts. It has no blanket write permission in
examined workspaces, no authority to read private/global context and no proof of
source custody, zero omitted facts, independence or global time from traversal.
Carry only sources needed for the decision; do not recursively copy every file
or require a per-prior proof record. Report exact unreadable member, impact,
owner and next action once. Actual review/authority/currentness and whole-gate
obligations remain in the [call contract](call-contract.md), not in a semantic
parser or an author-written qualification certificate.
