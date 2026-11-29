# Executable public consumer example

`complete.py` runs the actual co-installed `scripts/state.py`, public Builders,
and Resolver. It creates local repositories and exact receipts; it does not
install dependencies, read a host browser, use the network, delete files, or
grant business authority. Use the package's existing runtime prerequisites.

## Run a fresh local example

Choose an **absent canonical absolute destination** beneath an existing real
parent that you own. Replace both example paths; do not use a preexisting repo.

```sh
python3 -I -B /absolute/composable-loops/examples/complete.py \
  --destination /absolute/existing-parent/new-consumer-example
```

Package discovery is relative to the entry itself, so a physically copied
package works without the development checkout. To select a package explicitly:

```sh
python3 -I -B /absolute/composable-loops/examples/complete.py \
  --package-root /absolute/composable-loops \
  --destination /absolute/existing-parent/another-new-consumer-example
```

Existing destinations, destination symlinks, symlink ancestors, relative paths,
and missing parents refuse before creating the destination. Refusal exits2;
an incomplete run exits1 and retains `example-failure.log`; a completed run
exits0 and prints the same summary saved at `summary.json`. These are **example
process outcomes**, not another runtime status/catalog. Never rerun against the
same destination: inspect retained files, then choose a new absent destination.
The example does not clean up either successful or failed attempts.

## What the complete entry demonstrates

1. **Thin direct path.** Create a workspace and an untyped Call with an explicit
   local assignment: count physical text records in exact empty bytes. Compute0
   and attach the bounded report. A result without `host.close` is rejected;
   publish the corrected Return plus close in the same ordered bundle. No typed
   Binding, Materialization, review service, or Input is invented on this leaf.
2. **Reconcile a withheld application reply.** After the native terminal
   publication, inspect its actual head, read seq2's operation Ref, receive the
   exact operation body with `ref.read-exact`, then replay the **same** original
   request. Native replay reports unchanged/replayed, not a fresh business act.
   This is not a killed process or a crash/durability experiment. Inspect's
   `dirty_members` is retained as reported, not treated as an immutable-content
   comparison; the example never uses it to repair or discard caller files.
3. **Missing exact source.** An explicitly unavailable fullcommit returns a
   conflict and creates no destination artifact. No HEAD/latest/equal-value
   substitution occurs. A separately selected available exact report receives.
4. **Typed zero routing and actual use.** Publish constructed declaration assets
   in a separate ordinary immutable Git snapshot. A typed source returns
   `{"count":0}`. The caller selects its **exact Materialization**, named export
   `count`, receiving signature/mode and arg. `bind` resolves the selected source,
   pointer, both Types, and derives canonical received bytes `0` plus joins. The
   receiver reads its **published received argument** through Resolver, computes
   `{"seen":0,"incremented":1}`, and materializes the result with explicit close.
5. **A semantic condition is not a parser result.** The caller first supplies
   `unknown` for whether local verification is needed. Actual check and
   materialization hold. For this authored, local, no-external-effect arithmetic
   assignment the example owner explicitly stipulates `false`, with the exact
   authored semantics attachment as basis, then appends that observation.
   That dependency becomes **inactive**, not fulfilled; no verification result
   or authority is inferred from a condition string, zero value, or green check.
   A separate receiver explicitly stipulates **true**, selects no actual
   provider, and holds at a checkpoint with no result/close or increment. Its
   Ref is returned as `intentionally_pending_checkpoint`; completing the example
   process does not close or claim fulfillment of that pending invocation.
6. **Missing arg → checkpoint → resume.** A second receiver omits required
   `count`: it remains missing/PENDING, not null/default0. Publish an explicit
   checkpoint report without closing. Start a new dispatch in the **same
   invocation**, pinning `{relation:"resume",call:exactOldCall}`, use fresh Call
   and Binding member names, explicitly supply the actual source/export, then
   read the new received argument, compute, return and close.

The local fixture chooses `result`, `checkpoint`, variant names, affected
conditions and exact sources. None of those semantic choices is selected by
the runtime. Other values, Types and variants are not exercised here. No external
business side effect, semantic grant, whole Pass, review qualification, cold
trial, or model-effect benefit follows from a successful run.

## Inspect the actual wire and Builder use

Open `receipts/journal.json`: each CLI event contains its argv, exact request,
native response and exit code; Builder events contain the caller's explicit
arguments and blocked/native diagnostics or bundle filename. Corresponding
`*.request.json`, `*.stdout.json`, `*.stderr.txt`, `*.bundle.json` and the received
original operation retain raw bytes. Bundles include existing catalog records
and each generated file's receiving role, base64 bytes and SHA256. They are
ephemeral Builder results, not a persistent new wire family.

`Consumer` in the example is deliberately **example-local transport glue**: it
caches the explicitly inspected publication head/base/sequence, writes selected
files, and calls the existing `builders.publish` manifest constructor and CLI.
It is not a new public session/commit API, policy engine, scheduler or grant.
The caller still chooses ordered actions. In particular, initial `index.init`
precedes Builder items and explicit terminal `host.close` follows them; native
preflight remains authoritative for mechanical admission.

`assets` uses GitStore's existing config-masked native runner for named assets
only in its fresh unborn repository: private index, exact object writes,
`commit-tree --no-gpg-sign`, then CAS. There is no public artifact-only commit
helper; this isolated setup does not fabricate a state operation, invoke host
Git configuration/hooks/signing, or become an endorsed general private API.
Transport glue creates no business values for the Builder: the local example's
count/procedure computes them and the caller explicitly publishes them.

## Reproduce the finite installed checks

From an integrated checkout, run:

```sh
python3 -I -B tests/test_state_examples.py
```

`--package-root /absolute/composable-loops` selects a package containing this
same `examples/` directory; `--evidence-root /absolute/existing-area/runs` selects
the retained check area. The test physically copies the selected package and
runs **this same entry**, never a second expected implementation. It checks
the public blocked outcomes, joins/continuation, actual received-zero hashes,
computed values, native replay/final checks, installed module origins, package
inventory stability, and no-overwrite/symlink refusal. Python/Git and the native
validators remain trusted; finite success does not validate every protocol
path or the semantic truth of an arbitrary caller's assignment.

For the mechanical contract, return to [the file interface](../references/file-interface.md).
