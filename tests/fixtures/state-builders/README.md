# Installed low-friction builder witnesses

Run `python3 -I -B -m unittest discover -s tests -p test_state_builders.py`.
The outer test physically copies the delivered package, then a fresh isolated
interpreter imports only that installed copy. Generated repositories, exact
command requests/results, module origins and child-test logs remain in ignored
`openspec/changes/reorchestrate-state-only-loops/execution/E-builders/evidence/runs/actual-*/`.
Only this README and .gitignore are fixture source files; generated writes stay
within the worker's own execution evidence scope. No failed run is deleted.

The actual path is builders → same catalog records/files → CLI.run → Commands
→ GitStore prepared candidate → Validator → Resolver/Bindings/accounting → CAS.
No mock current Context, injected proof, duplicate validator or business oracle
is supplied. Operator names are fixture-local, not a built-in inventory. Owner
actions and semantic observations are explicit fixture assumptions. Opaque
`Pass authority:true` bytes do not establish authority or qualification.

Assertions cover false/zero/null/negative/string/nested/exact-Decimal extraction;
opaque fileRefs anchored to data snapshots; exporter and receiver Types; missing
pointer and export; copied-tree nonpublication rejection; absent material;
explicit unknown/false/conflicting activation; and qualification-time cuts after
the issue/receipt heads have advanced. This finite suite is not whole-candidate
assurance or a cold human/agent usability trial.

## In-memory API and normal use

Existing `ref`, `attachment`, `item`, `call`, `returned`, `request`, and `publish`
signatures are unchanged. New helpers return Python dictionaries with:

- `items`: ordinary catalog Items, in required local join order;
- `records`: member -> ordinary decoded Call/Binding/Return/Materialization;
- `files`: member -> `(receivingrole, bytes)`, including canonical received JSON.

This is a transient construction result, not a new JSON envelope or wire family.
No helper writes a file, moves a branch, creates business data, infers permission,
chooses a producer by value, or automatically closes the host.

```python
from loopstate import builders as b
from loopstate.refs import Resolver

# All coordinates/root capabilities below are explicit caller selections.
resolver = Resolver([consumer_workspace, producer_workspace, catalog_workspace])
built = b.bind(resolver, b.call("consumer", "dispatch-1"), signature_ref, "run",
               [b.selection("baseline", producer=materialization_ref, export="baseline")])
# Equivalent direct input: b.selection("baseline", input=exact_data_ref).
# Caller explicitly writes these selected files, then invokes normal preflight:
for member, (role, payload) in built["files"].items():
    path = caller_owned_root / member
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
request = b.publish("p1", consumer_workspace, "refs/heads/loop-state", head, base,
                    seq, actor, [b.item("init", "index.init")] + built["items"],
                    [(member, role) for member, (role, _) in built["files"].items()])
# Caller sends request through Commands/state.py; a built dict is NOT publication.
```

`bind` creates a NEW Call plus its initial Binding, never edits an already
published untyped Call. `call_member` and `binding_member` select output paths.
Signature/input/producer refs must be immutable snapshots; an explicit actual
`context=` can anchor LocalRefs. No current-checkout/HEAD fallback exists.
Only a named **value** export creates a received file; a **file** export retains
the exact logical attachment Ref anchored to its data's immutable snapshot.
The complete source producer graph, both value Types and RFC-6901 pointer are
checked through shared consumers. Declaration grammar and actual value validity
stay distinct: enum membership alone cannot waive recursive value constraints.

```python
# Explicit owner observations, never parsed from basis content:
next_binding = b.observe(resolver, binding_ref,
    [{"condition": "when", "value": False, "basis": evidence_ref}])
# True/False/None (or "true"/"false"/"unknown") are accepted choices.
# Old rows and anchored argument identities remain; conflicts are not erased.

result = b.materialize(resolver, ready_binding_ref, "Adverse", data_ref)
# Caller supplies business data and separately selects host.close, if appropriate.

qualified = b.service(resolver, current_index_ref, "qualify", "qualify-1",
    key="reviewer-1", series="review-series", subject=received_return_ref,
    affected_series=["review-series", "other-series"],
    attachments=[b.attachment("evidence", owner_judgment_ref)])

settled = b.settle(resolver, "review-series", "occurrence-1", "add",
    actual_return_ref, attachments=[b.attachment("report", owner_judgment_ref)])
```

`providers=` accepts existing catalog Provider rows (explicit dependency,
selection, entry, mode, binding). On `observe`, `None` preserves rows and a list
replaces the complete chosen rows. Ordinary publish preflight checks evolution
and readiness; a builder return is not a provider-fulfillment certificate.
`materialize` derives Return dispatch and reverse refs from the actual selected
Binding/Call. Its default result paths are `state/return.json` and
`state/materialization.json`; use `return_member=`/`member=` for other paths.
An unanchored LocalRef data parameter intentionally denotes caller-prepared
same-bundle data, checked only by final candidate preflight. Existing immutable
data is decoded immediately. `input=` is an explicit current Input choice.

`service` also accepts record/order/dismiss/issue/receipt with explicit `key`,
`series`, `subject`, `earlier`, and attachments as their existing Item slots
require. Qualify deduplicates/sorts **caller-selected** affected series and derives
each `upto` from `Ledger.counts()` replayed at the same canonical selected Index.
It does not select affected series or infer semantic qualification. No caller
total, `HEAD`, receipt-time total, report-text classifier or new ledger is used.
`settle` similarly constructs only the caller-selected add/reset/omit Item for
one exact canonical Return; final ledger preflight checks its occurrence join.

## Blocked use and limits

- Missing required argument remains absent and publishable PENDING, not null.
  Ready checks/result materialization remain blocked until actual material exists.
- Unknown/conflicting required activation remains PENDING. A false observation
  is a caller assertion scoped to the existing exact subject tuple, not a test
  result inferred from evidence text.
- Missing pointer is PENDING; a missing named export, wrong variant/carrier/type,
  invalid source cut or role mismatch is invalid. Source errors propagate as
  `ProtocolError`; no producer search or latest-cut fallback is attempted.
- A copied-tree nonpublication source is rejected by existing Publications
  (`JOIN`, `operation.previous_head` in the retained contrast).
- Cuts built before new occurrence issues become stale. Rebuild from the actual
  newer Index and use its matching publish base/head; ordinary preflight rejects
  stale cuts. No pretend Context for a not-yet-published prefix is accepted.
- Builder records containing future local data/provider refs still need the
  unchanged final Commands candidate preflight. Mechanical success is not a
  semantic grant, reviewer qualification, business fulfillment or assurance Pass.
