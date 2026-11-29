# Physical installation regressions

Run from the repository root:

```sh
python3 -I -B -m unittest discover -s tests -p test_state_installation.py -v
```

`test_state_installation.py` creates retained physical copies in `runs/`, never
imports product modules into the author process, and never discovers fixtures
in a pending OpenSpec change. Every layout preserves repository-root members:
`skills/composable-loops/...` plus the copied root `scripts/check-package.py`.
Only the actual current package and Creator outline supply package bytes.
Trimmed layouts omit operator directories when copying; they are not overlays
or stubs. A removed novel entry is moved outside its layout discovery scope.

Children use `-I -B` and run from their layout, not the source checkout. Public
entry/audit/state commands execute installed files. Small API probes report
real loaded module origins and exact selected reading paths; no second grammar
or semantic/procedure executor is provided. Root audits and standalone checks
share the actual installed signature parser. File/directory/content inventories
are compared around commands, so bytecode or other distribution writes fail.
Each scenario retains numbered command/stdout/stderr files outside its layout.
No automatic permanent cleanup is performed; use recoverable trash explicitly
after inspecting a concrete run if desired.

The assertions cover mechanical selected-asset/format behavior, discovery,
diagnostics and physical isolation. They do not prove active business
dependency fulfillment, independent cold binding, eligibility, semantic truth,
authority, measured agent effectiveness or whole engineering acceptance.
Those remain separate parent duties.

## Known parent-owned diagnostic gap at the author baseline

At `86f80ed8f8072d4fd426de70f8a91edc9e747723`, the dedicated
`test_full_inventory_malformed_diagnostic_locates_selected_asset` regression is
red: a malformed installed `operators/do-sth/signature.yaml` is reported only
as `field: signature.yaml`, without its entry/asset path. The approved
loop-authoring delta requires located malformed-declaration diagnostics. The
other format/isolation scenarios do not waive that gap. The suite deliberately
does not skip or mark the assertion as an expected failure; the parent owns
the checker repair. See the ordinary W-installation evidence and return.
