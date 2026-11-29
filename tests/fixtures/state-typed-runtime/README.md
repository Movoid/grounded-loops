# Typed public runtime fixtures

`tests/test_state_typed_runtime.py` generates new independent real repositories
here (`actual-*`), using the delivered public commands and isolated GitStore.
They are retained, not deleted. Each test prints its fixture path and writes a
request/result/exit transcript beside its repositories. There are no mocks,
alternate state interpreter, external effects, skipped missing dependencies or
pending-change fixture scans. Every Git commit is unsigned.

Current observations reuse `PublicationObservation` from the maintained
`tests/test_state_runtime.py`: every command uses the real isolated CLI with a
60-second process limit and a minimal PATH/LANG environment. The historical
`cli` fixture keyword is accepted; both keyword values now use that transport.
Each `*-evidence/` retains raw stdin/stdout/stderr, invocation metadata/digests,
native head/index/tree/reachable/object/private-index snapshots and newly seen
object payloads. `retained-writers.json` records all held Unknown roots. These
are bounded observations, not a second validator or semantic authority.

Read-only checks with known PENDING remain exit 3, `changed: false`, effects
`none`. A postprepare verify rejection is exit 4/status `unknown`, `changed:
null`, null snapshot, effects `partial`, and exact not-published item IDs. The
head/native index stays unchanged but new candidate objects/private indexes
remain. Every Unknown holds all next fixture writes and mutating commands;
receipts/read-only observations remain available. No blind retry is allowed.

Same-fixture continuations make an explicit fixture-owner decision only after
the helper inspects canonical head, checks the original base, proves the
original sequence absent, and reads the prior Operation/current Index with
matching native state. The original request/hash/result and residue are kept.
The next operation has the same base/sequence but a different canonical request
hash and an explicitly selected different action or Binding:

- Unavailable export/activation/transitive baseline/separate required review:
  choose checkpoint with null Materialization, never the rejected result.
- Rejected equal-producer successor: retain selected-A’s original Binding and
  publish a result from that Binding; never retry the equal-B successor.
- Old exact pending JIT Binding: choose the already published observed successor
  with the actual selected provider and both required scoped readings.

These alternatives are bounded by `engine.Validator.index` (nonresult returns,
registered exact Bindings), `bindings._Traversal.lineage/activation/closure`,
and the public file-interface’s typed-output and lost-reply reconciliation
sections. Stop/checkpoint remain alternatives; no generic recovery or permission
is inferred. An unborn rejection is retained without bootstrap recovery.
Independent invalid subfixtures retain their own held roots; starting a separate
negative control does not repair the rejected fixture or claim causal continuity.

The actual zero/negative producer data is read before constructing distinct
`zero-method`/`negative-method` providers. Both required manual and follow-on
attachments are actually read at exact published Refs. The fixture owner
stipulates branch semantics, permitted local effects and adequate optional whole
fallback; encoded observations do not authenticate that authority.

Run from the repository root:

```sh
python3 -I -B -m unittest discover -s tests -p test_state_typed_runtime.py -v
python3 -I -B tests/test_state_typed_runtime.py TypedPublicRuntime.test_public_scalar_export_roundtrips_external_types -v
```

The fixtures stipulate semantic condition decisions, permitted fixture effects,
selected sources and adequate fallback; structural success does not prove grant,
independence, business quality, complete history or whole-candidate assurance.
Standalone YAML signatures and JSON StructuralTypes/data are explicit roles;
opaque instructions/route assignments are never a hidden machine interpreter.
