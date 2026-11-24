---
name: loop-skill-creator
description: "Find an existing workflow or produce a portable operator for a distinct decision and verify its cold handoff."
---

# Loop Skill Creator

## Call signature

```yaml
provide:
  in: {decision: Decision and required promise or assurance, evidence: Available facts and representative inputs, scope: Installation or explicit locators to inspect for reuse}
  optional: {destination: Authorized output directory; omit to return a portable package without installing}
  out: Bound call | bound composition | method note | new operator directory with its public signature and checked outcomes
  needs:
    required:
      - {when: Authoring a directory, use: file:entry-outline.md}
      - {when: Revising an existing reusable decision rule, use: file:references/reusable-guidance.md}
      - {when: Binding an existing component for reuse or composition, use: 'loop:$component'}
  effects: Inspect available interfaces; write only authorized draft or portable output; no registration
  then: Prefer existing equivalent promises; for a new entry stop after independent cold binding and checked outcomes or return the concrete blocker.
```

## Procedure

Use the common [call contract](../../references/call-contract.md) and [composition guide](../../references/composition.md); [revising reusable guidance](references/reusable-guidance.md) covers deciding whether an existing rule should change. List the actual available entries. Compare promises, not names. Bind `$component` to a concrete candidate and mode; distinguish an unverified reference from a usable call. State which alternatives were inspected.

**Choose the smallest useful result.** If an existing call promises the required result, return its locator, mode, named arguments, context and resolved prerequisites. If only the order/selection changes, return the composition with each call signature, argument/result bindings, route-specific dependency conditions, effect grants and gates; surface unresolved calls as blockers, not as runnable steps. For example, when a user wants a reviewed change *only if* an investigation substantiates a bottleneck, call Investigation and conditionally Delivery; a negative finding ends that branch. Don't register a new operator for that sequence. If the content merely helps someone choose a method inside one decision, return it as a reference. Create a leaf when one independent decision has a distinct result contract. Add a feedback loop only if new evidence can change its next action and it has meaningful exit conditions.

**Author and check:**

    if there is no distinct missing promise: return the usable call, composition or guidance
    if key inputs, assurance or write permission are missing: resolve, return-only if allowed, or block
    write the directory and its discoverable signature and declared resources using the outline
    while a fresh reader cannot execute the promised call from its packet:
        locate the missing fact, hidden prerequisite, impossible assurance or ambiguous gate
        repair locally if within scope; reconsider the proposed operator if the design is the obstacle
        if the missing decision belongs to the caller or resources are exhausted: checkpoint
    return the candidate package, grouped dependencies, checked outcomes and limits

Place the entry in a disposable installation without editing the core. Give a fresh consumer the common entry, discovery scope, declared external bindings and concrete task inputs. Withhold the intended answer and parent history. Check discovery, binding, ordinary and adverse outcomes, and disappearance after removal. An adverse domain result can be a successful call; check that the consumer distinguishes it from insufficient evidence. For a required dependency, withhold it on a path where it is active and check the reported call chain. If another mode is independent of it, check that mode still works. A single-mode leaf with no dependencies needs neither an invented prerequisite nor a second mode.

Can the consumer find the exact sources, tell what they are authorized to do and return evidence without asking for the parent's plan? Check for circular prerequisites with no starting input, hints that disclose the desired answer, and weaker guarantees hidden by a familiar return type. For a new review promise identify independence, baseline and exact scope reviewed. Repair and repeat the affected handoff when it fails. A candidate is not installed or independently accepted just because its examples worked.

Use the grouped `needs` contract for each mode. Distinguish an optional argument from an optional aid, and either strength from a `when` condition. If there is a relevant optional aid, check the path with it and without it (including an unavailable child prerequisite): the result must retain the same assurance by the declared fallback. If it cannot, declare the dependency required. Do not invent dependencies for a leaf. If a promise relies on retained state, name what must survive transfer; if it relies on independence, name what the new context may receive.
