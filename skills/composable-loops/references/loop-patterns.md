# Composable Loop Patterns

Keep loop structure as light as the task allows. A direct, low-risk change needs no loop.

## Slice by External Verifiability

Long-horizon work stalls when verification is deferred to the end. Structure work around fast, grounded feedback:

1. **Thin vertical slices**: Deliver the smallest end-to-end slice that exercises the real external verifier early, then expand.
2. **One milestone = one concrete verifier**: Name the exact command, contract check, benchmark, or primary source that will confirm the milestone before acting.
3. **Freeze boundaries, keep internals reversible**: Lock down shared interfaces and data contracts first; let local implementation details evolve against the verifier.
4. **Drive next steps from observed output**: Do not pre-plan speculative branches five steps ahead; let actual verifier results pick the next move.

## Composable Moves

Use only the moves needed right now:

- **Investigate**: Gather primary-source facts or run a discriminating experiment to resolve a material unknown.
- **Plan**: Define observable outcomes, interface boundaries, and per-milestone verifiers.
- **Act**: Make the smallest coherent change that advances the milestone and yields observable feedback.
- **Verify**: Run the external verifier and read raw outputs (never paraphrase away errors or edge failures).
- **Review** *(optional, for high-stakes designs or final integration)*: Start in a fresh, unprimed context with authoritative inputs and the complete subject; separate concrete defects from preferences; return fixes to the same reviewer rather than shopping for a pass.

## Parallel vs. Sequential Iteration

- **Parallelize** independent work: separate modules behind frozen interfaces, or parallel candidate hypotheses evaluated against the same read-only benchmark/dataset.
- **Serialize** coupled state changes: shared schemas, overlapping file edits, or steps where step 2 depends on step 1's empirical result.
- **Join explicitly**: Always run an integrated verifier after parallel branches merge.

## Pivoting and Stopping

- **Pivot on refuted premises**: If repeated local fixes fail the same verifier, step back and question the upstream layer (premise, interface boundary, algorithm, environment, or the verifier itself) instead of patching symptoms.
- **Keep history lightweight**: Plain Git commits and brief notes of what failed are enough to avoid repeating dead ends — no custom trace engine needed.
- **Stop and escalate**: Halt the loop and report concise evidence + options to the human when feasibility is refuted, authority is missing, irreversible external side effects are at stake, or progress plateaus against the verifier.
