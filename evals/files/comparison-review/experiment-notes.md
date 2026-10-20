# Experiment notes

- `s1` uses one frozen coordinate set and the same targets at both memory settings. `s2` is another scene.
- Baseline timing starts before target selection and model preparation. Candidate timing starts after
  its model is built. Candidate preparation costs were not retained.
- Candidate source was modified before the `s2` run. No rerun with the earlier candidate was recorded.
- Output folders contain only this CSV export and these notes. There are no source snapshots or
  execution receipts to resolve the `s2` input difference.
- The preliminary announcement said: "Candidate is around 30% faster overall on three independent
  scenes, with every completed run successful." It computed movement averages over successful rows.
