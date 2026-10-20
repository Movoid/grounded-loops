# Session repair request

Fix the supplied session model for a background worker interface. Users have seen a finished result
change after they travel and pause, and an earlier computation can finish after another one starts.
Keep the public method signatures. Use only the Python standard library. Produce a corrected
`session.py`, focused runnable tests and `report.md` explaining the verified behavior and limits.
Run the tests. Work only inside the supplied output directory; do not use the network or subagents.

Contract:

- A new round owns separate evidence. Old-round events must have no effect on it.
- A started job supersedes earlier jobs in the same round. Only its events can publish results or
  clear its busy handle. An event's ticket identifies its round and job.
- `pause()` rejects new observations while retaining accepted points. Accepted work may still finish
  while paused. `resume()` continues that round. `reset()` clears evidence and invalidates old work.
- A validated `closest` observation ends the round successfully. This completion reason takes
  priority over a later queued conflict, progress or failed computation. Retain the accepted points.
- A new accepted positive observation starts a new round after an ended round. Silence never starts
  a round. Reset and new rounds retain the chosen `mode` and the enabled preference.
- Here, job replacement and cancellation are modeled as ticket invalidation only. No live threads,
  real resources or application adapters are part of this fixture.
