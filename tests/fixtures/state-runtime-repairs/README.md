# Runtime repair witnesses

`test_state_runtime_repairs.py` allocates fresh repositories below `runs/` and
retains them. `journal.json` records exact requests/results; `fixture.json` records
the case and workspace. Git is exclusively the existing config-isolated GitStore.
No historical untracked fixture is read and no generated repository is deleted.

Source obligations: appendix847 §§1/3/6/7, the approved interface joins, and E1–E4
of the specifically admitted runtime report. Expected outcomes are publication
identity, lazy consumption, partial-data honesty and causal diagnostic attribution,
not a semantic qualification or a whole-candidate Pass. See the execution evidence
for red/current commands and exact run paths.
