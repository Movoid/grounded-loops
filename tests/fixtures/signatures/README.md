# Maintained I-signature fixtures

These are ordinary authored tests for catalog loop-state/unified-draft-2, not
state records, candidate verdicts or scans of pending/private histories.

- standalone.yaml: open unfamiliar names and each type/carrier family.
- merges.yaml: finite aliases, earlier-source wins, explicit override, nested
  inheritance and exact decimal spellings (including safe YAML sexagesimal).
- duplicate-merge-source.yaml: a duplicate hidden in a nested merge source
  remains invalid even if its decoded key would be overridden.
- types.json: explicit JSON StructuralTypes, object/array/enum constraints.
- exact-data.json: explicit JSON data; authorization-looking text is only data.
- legacy-loader.py.txt: frozen source witness, NOT the current decoder. Taken
  from skills/composable-loops/scripts/check_entry.py:16–68 at
  819d425 in this implementation repository, preserving the original
  checked_mappings bookkeeping and flattening algorithm. Its actual
  PyYAML merge-sequence result is asserted separately from the selected parser.
