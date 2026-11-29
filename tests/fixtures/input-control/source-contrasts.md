# Source-grounded contrasts, not a second protocol

Source: protocol-research commit `847dba720ff2105171e0deaffd3e741a794e7a61`,
`openspec/changes/research-state-only-protocol/unified-catalog-candidate.md`.
The package plan records the approved parent and additional relevant sources.

| Direct obligation | Discriminating test family |
| --- | --- |
| §1 LocalRef inherits its original immutable cut; identity is not bytes | carried refs pinned; copied unpinned local ref, wrong predecessor and same-bundle forward members |
| §2/§5 init never/unknown, not accepted; null is no state claim | init contrasts; ordinary null Return; known-never result; unknown hold |
| §5 owner_frame fixed; old registrant publishes delegation | changed owner/frame/actor; delegation then new reporter; executor differs |
| §5 registered execution call; acceptance at owning current boundary | foreign invocation, unregistered call, nested frame, running, old dispatch |
| §4 item-ordered prestate differs from final Ref availability; §5 current call | accept(c1)/later resumed put(c2) allowed; forward-focus(c2)/accept/later put(c2) rejects accept while focus resolves; earlier put(c2)/stale-c1 rejects; put/focus/accept and forward-focus/put/accept both allowed |
| §5 immutable request id/base/source/candidate; exact replay no version | request replay/conflict, reordered/deleted request, rejected/accepted final replay/rewrite; original ref bytes and Git HEAD unchanged |
| §5 compare base AcceptedInput, not Input.version | focus/defer successors still accept original base; after real acceptance stale base fails |
| §5 final ack=local Event; accept material=candidate, revision+1, retain all barriers | changed material/revision/ack, missing/extra/erased barriers; equal candidate repeat through a new request |
| §5 reject/defer no co-held actor, frame or safe-point prerequisite | unknown execution and nested running execution permit explicit negative/deferred report |
| §5 release only that Event with evidence | wrong event, two-at-once removal, text-only/no-evidence removal |
| §5 terminal selection/holds/history; late ack historical | result/checkpoint/failed, same-bundle host.close order, prior terminal, historical ack |

Fixtures are constructed examples. Test Git commits are ordinary local snapshot
fixtures, **not** canonical protocol publications or a GitStore CAS test. One
additional §1/§5 contrast uses the actual delivered GitStore.prepare to create
an unpublished commit: candidate-local acceptance/ack/barrier resolve through
that exact Context while actual HEAD and worktree remain at the old snapshot.
This exercises the U prepublication read seam, not full graph validation or
commit_prepared/CAS. No test infers publication from successful validation. Real K
Resolver supplies snapshot identity and bytes; no replacement K or in-memory
stand-in is installed. The tests never parse evidence text: the intentionally
untrusted evidence says neither actual delegation nor real safe point is proved.
Semantic completeness, grants, real process yield, omitted external updates,
typed candidate provenance and whole-result applicability are outside this
bounded module. Parent engine and responsible semantic consumers retain those
obligations.

F1 ordinary continuation adds eight maintained `InputOrderedBundles` tests using
real K prepared snapshots. Their checkpoint/resume setup distinguishes current
dispatch at the selected item's prestate from same-publication call membership.
Every setup also retains init before its initial Call's forward put. A five-Input
bundle separately preserves exact predecessor order, two acceptances, selective
release, immutable rev1/rev2 acknowledgement history, selected return and replay.
The pre-existing stale-dispatch test now places c2's put **before** acceptance;
its old later-put setup was a source-contradicting expectation, not an invariant
to preserve. The original committed source/results and F1 before/after experiment
remain in history; no adverse report or failure log is overwritten.
An additional two-order initial-bundle contrast starts from a null-control Index:
init/request/accept/put cannot promote a future initial Call to current, while
init/put/request/accept can accept; init's forward Ref resolves in both.
