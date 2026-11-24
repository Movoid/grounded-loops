# Author the public interface first

Name the directory for the decision. Put `name` (same ID) and `description` (the decision it serves and the result it can return, in terms a caller would search for) in SKILL.md front matter. Use the common [call contract](../../references/call-contract.md) and [composition guide](../../references/composition.md) for the calling convention. Supply its locator with an external package; don't rely on parent history or add an entry to a central list.

Immediately after the title, publish one `## Call signature` section. For example:

## Call signature

```yaml
compare:
  in: {observed: Measured duration in milliseconds, limit: Inclusive maximum in milliseconds}
  optional: {label: Reporting label; omit for an unlabeled result}
  out: Within | Exceeded for this observation and limit
  needs: {}
  effects: Read only
  then: Return once; exceeding the limit is a successful comparison.
```

Add another mode only for a materially different promise. Declare every required input, including which decisions must be supplied, what optional inputs mean when absent, and what a valid adverse or blocked result means. Make stop versus continuation explicit for multi-stage work; a requested output is not permission. Declare active dependencies with `loop:id#mode`, `skill:id` or `file:path`; use `{when: ..., use: ...}` for a genuine branch. Name how a dynamic binding is selected. Declare indispensable method readings, including branch-specific follow-ons; label further reading so a partial install can still make the same decision without it. Shared context belongs to the common contract. Avoid caller-type switches.

Below the signature teach the executor how to decide, when to stop or escalate, and who owns recovery. State the evidence required for stronger claims. Return results to the caller rather than prescribing its whole workflow. For a composition, connect actual named outputs to the next signature's inputs and distinguish skipped branches from broken bindings.

Before handoff, copy the directory into a disposable set. Have an independent consumer discover it, bind from the signature, and exercise ordinary and adverse cases. If the selected path requires a dependency, also withhold it and check that the consumer identifies the blocked operation. A dependency-free comparison needs only its declared inputs. Check removal affects discovery without editing peers. Keep run-specific inputs and observations outside reusable guidance.

## Exercise the fallback

Use the grouped `needs` contract for each mode. Distinguish an optional argument from an optional aid, and either strength from a `when` condition. If there is a relevant optional aid, check the path with it and without it (including an unavailable child prerequisite): the result must retain the same assurance by the declared fallback. If it cannot, declare the dependency required. Do not invent dependencies for a leaf. If a promise relies on retained state, name what must survive transfer; if it relies on independence, name what the new context may receive.
