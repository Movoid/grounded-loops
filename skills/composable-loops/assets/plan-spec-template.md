# Plan / Spec working asset

Use when authoring a consequential promise or Plan. The
[owning guidance](../references/quality-guidance.md#spec-and-plan-bind-the-consumer-promise)
defines applicability and overrides. This is semantic writing support, not a
second schema, mandatory form, signature or machine state. Start from the
actual schema; retain its required syntax, not the headings below.

Start with the common entry's [knowledge adequacy and independent-ground rule](../references/quality-guidance.md#begin-with-adequate-grounds),
not a completed template as evidence of sufficient knowledge. Reuse adequate
grounds; route a concrete material gap to its source or authorized retrieval/
checking work. Model-authored expected answers are candidates, not final oracles.

## Place content with its owner

In OpenSpec: proposal = why and observable scope; capability deltas = promised
behavior and discriminating scenarios; design = current-layer decisions,
interfaces and rationale; tasks = bounded work and real prerequisites. Link
existing facts rather than copy them here. Outside OpenSpec use the actual
accepted planning carrier; this asset creates no new OpenSpec prerequisite.

Use only prompts that change the decision:

- **Promise:** original/corrected input reference; consumer-observable success,
  meaningful exclusions, normal adverse result versus unknown/inability.
  Preserve explicitly mandated implementation details.
- **Decisive premise:** observation versus inference/assumption; the interface,
  owner or route it controls; evidence that would refute it and who resolves
  that case. Resolve shared boundaries here; defer local choices only when
  later change remains feasible. A bounded probe can be this layer’s work.
- **Decision:** chosen feasible route versus a meaningful simpler alternative,
  actual tradeoff and change condition. Do not manufacture candidate counts.
- **Discriminating check:** independent obligation/source → expected contrast
  → candidate evidence. Label constructed cases and model bounds. A finite
  pass cannot establish original-purpose adequacy or authority. Challenge the
  prior, oracle or checking setup too, not only the implementation.
- **Handoff / whole check:** actual inputs, writes, outputs, acceptance owner,
  consumed dependency and join comparison. Who checks the complete result
  against the original use even if every local test is green?

For a small normal leaf a reference, decisive choice, evidence and next action
can suffice. Missing decisive input adds only its exact gap, affected promise,
supplying owner and resumption/return; preserve useful unaffected work. No
repeated NAs, all-prior rationale table or minimum scenario/word count.
Plan→Act conversion carries the promise, grants, decisive unknowns and expected
feedback—not just completed fields. Use the owning [Act guidance](../references/quality-guidance.md#act-obtain-feedback-not-merely-execute-a-frozen-guess)
when observed evidence changes the choice; code in Plan and judgment in Act
remain valid, and neither implies a compulsory Plan/Act/Review sequence.

## Worked normal use — constructed, not a real caller grant

**Example commission (assumed source for this constructed task):** implement a local
library converting integer milliseconds to exact rational seconds; zero and
negative integers are allowed. No I/O, publication or external effects. The
consumer owner checks the final use. Internal algorithms are not prescribed.

Applied Plan: the observable promise is exact scaling, not a specific division
algorithm. Use a direct leaf: no coupled work benefits from decomposition.
`1000 → 1`, `0 → 0`, `-1 → -1/1000` distinguish a seconds/milliseconds error
and a positive-only implementation; they come from the commission above.
The complete consumer use still needs its owner's comparison.

This runnable candidate demonstrates a source-grounded check, not a required
implementation or framework helper. Only this explicitly marked example code
is executed by the maintained documentation tests.

<!-- worked-conversion-model:start -->
```python
from fractions import Fraction


def seconds(milliseconds):
    if type(milliseconds) is not int:
        raise TypeError("milliseconds must be an integer")
    return Fraction(milliseconds, 1000)
```
<!-- worked-conversion-model:end -->

**Model bounds:** tests enumerate integers -1000 through 1000 and stated
invalid-input examples. The commission itself is not capped at that range.
The oracle is exact unit scaling, independent of this candidate; equivalent
safe algorithms remain permitted. This is not proof of real input custody,
consumer integration, unlimited input coverage or independent review.
The stated toy commission is a premise, not independently established truth:
an unverified model-authored rule cannot become a final oracle by being put
here. For an established-rule contrast, use the owning [compiler example](../references/quality-guidance.md#begin-with-adequate-grounds).

## Worked blocked use — change only the decisive premise

The same request now supplies integer timestamps but omits their unit. A
seconds-versus-milliseconds choice changes the interface, so the Plan owner
cannot freeze scaling or dispatch dependent conversion. Missing item: the
caller's original unit statement. Supplying owner: caller/input owner. Ask for
that statement, retain the original unknown, and resume this decision only on
the applicable answer; if unavailable, return the gap to the direct caller.
Read-only examination of already granted local input shape can continue; it
does not establish the missing unit. Do not feed unknown to the model as zero
or silently assume milliseconds. This is a scoped blocker, not global failure.

For the claim “these timestamps can now be converted under the supplied unit,”
the evidence is unresolved, not refutation. The exact-unit question remains
with the input owner; no forced Yes/No label or new state field is needed.
If two source statements disagree on the unit, retain both and the same owned
gap rather than vote or invent a fourth truth value.

## Worked adverse check — challenge the oracle

Constructed extension of the same commission: a check expects output to equal
the input number, so a divisor-one candidate is green at every tested input.
Agreement between author and reviewer on that check would not establish exact
seconds. At `1000 ms` the independent commission requires `1 s`, not `1000 s`.
Act returns this witness to the check/Plan owner; Review inspects the criterion
and complete current subject rather than requesting more runs of the same
oracle. Do not relax the unit promise to preserve a green result.

A different check that requires the candidate’s exact helper expression can
reject an equivalent quotient/remainder implementation. Without a binding
internal-method requirement that is a defect in the check, not the library.
Conversely, an exact scaling assertion can refute a wrong model while still
not checking a real consumer’s unit contract or anyone’s grant. This finite
example is evidence for the contrast, not independent semantic-quality proof.

## Review the meaning, not this layout

Read the actual input and complete assigned Plan; compare promises/assumptions
with independent expected evidence. A core unresolved interface blocks the
affected handoff; optional hardening remains a suggestion. If Act disproves a
frozen premise, return the witness to its owner. A filled template, green
model or matching headings supplies no Plan verdict.
