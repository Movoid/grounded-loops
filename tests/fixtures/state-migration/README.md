# Maintained state-migration witnesses

`baseline.json` is an exact byte-for-byte copy of the original migration manifest,
SHA-256 `e11f77cd3d6f201d2680b85b9f2b36aa30f123d883676747e8851d84fd364b07`.
`provenance.json` names the historical source without loading it at test time.
The original manifest source commit is `39456063bf2aa9950713e6c19dc5dae798d4e840`.
All 21 original/archive path pairs, hashes, byte/line counts, historical named
test locations, and protected signature-loader witness are unchanged. Historical
programs remain opaque `.py.txt` archives under `docs/history/profile2/`; they are
parsed for identity, never imported or executed as current classifiers.

The owning `tests/test_state_migration.py` pins this manifest's exact digest,
checks all archived bytes and original-path absence, protects the signature
witness, and audits imports of current versioned Python consumers. Altering both
an archive and its manifest hash cannot silently establish a new baseline.
An intentional future baseline change needs an explicit provenance decision and
corresponding independent review, not regeneration from current files.

Ship this directory with tests, current scripts/skills and `docs/history/`. No
OpenSpec change history, author checkout or legacy runtime is required. Run a
selected test with Python `-I -B`, using unittest discovery or a test loader that
adds the delivered `tests/` directory. These are synthetic engineering checks,
not semantic assurance or whole-candidate acceptance.

Runtime roots, raw requests/stdout/stderr, actual numeric subprocess exits and
case/quarantine decisions are retained in ignored `runtime/`.
Graph Git operations use the installed configuration-masked GitStore backend.
Every writer is guarded; an unknown/unobserved receipt holds that exact fixture
before any further writes. No automatic cleanup/retry runs, including at test
teardown. Retained roots require a separately authorized narrow cleanup decision.

`PublishedGraph` in the owning test publishes each selected Call/Binding and
actual producer Return/Materialization through the real public entry. Its
Index/Operation membership comes from that engine, never a synthetic envelope
or raw-resolver bypass. Selected provider and foreign observation Bindings are
also actual publications. Ordinary source Git commits supply exact immutable
signatures, JSON values and opaque attachments, not State membership. In
particular, raw decimal bytes and the file export's original data context are
preserved rather than reconstructed with floats or equal-byte substitutions.

Each adapter is an independently selected source-snapshot fixture, not a
continuation/recovery of an earlier rejected publication. A malformed producer
dispatch/reverse join is rejected at the legal producer publication boundary;
it cannot be admitted as canonical State for a later receiver to reject. A
real checkpoint publishes no Materialization, so the receiver remains pending
on that exact absent selected export. Missing pointers, wrong export variants,
type/value mismatches, discovery-only providers and unknown/foreign/conflicting
observations retain their independent consumer discriminations.

The maintained literal INDEPENDENT_CASES preselects all 16 methods and their
causally disjoint value/defect/decimal/activation/direct-leaf subcases before any
writer. No case has business dependencies on another case. That selection is
prospectively admitted by the test owner; neither a status nor a guard grants it.
Root ownership is case-local, repeated selections/cross-case prerequisites are
denied, and a held root cannot be cleared or reused by selecting a different case.
Discovery uses the original method definition order too.

Source-proven semantic negatives occur after real candidate/private-index
preparation. Their exact verify/partial Result and numeric exit4 can satisfy a
negative assertion, but the Result REMAINS Unknown: changed/snapshot null, all
formal Items not-published with empty refs, and the exact code/field/Item/phase/
effects. The root is irreversibly quarantined BEFORE interpretation; its entire
case admits no successor writer. Only the next already selected independent
case can start. This is not publication success, recovery, an exit4 allowlist,
or a replacement root for the stopped chain. Any mismatched/unexpected/lost/
malformed result aborts the WHOLE run before another writer. Schema preflight
none-effects and canonical read-only PENDING remain distinct boundaries.
