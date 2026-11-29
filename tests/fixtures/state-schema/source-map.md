# Maintained catalog shape fixtures

Authority is the COMPLETE appendix at protocol-research commit
847dba720ff2105171e0deaffd3e741a794e7a61,
openspec/changes/research-state-only-protocol/unified-catalog-candidate.md,
SHA-256 8cf3855560731ff6ea196b1a1197aedcdd5046f62025fc5d91d74040de700083.
No discovery of pending OpenSpec documents is performed by tests.

- Lines 22–57: explicit-role encoding, Ref and lexical boundaries.
- Lines 60–126: seven families, nested Input/Binding shape and pinned slots.
- Lines 132–166: decoded signature, StructuralTypes, exclusive slots and joins.
- Lines 169–194: all Operation action slots and required attachments.
- Lines 225–241: Input action slots; no actual safe-point/delegation proof.
- Lines 257–292: MemberWrite, Request, Result, diagnostic/data fixed shapes,
  canonical Unicode-codepoint JSON, six-character control escapes, normalized
  transient refs and publication constraints.

catalog.json intentionally has no operator discriminator on states: ordinary
operator labels belong to signature values or opaque assignment materials.
Tests supply two operator signatures and two assignment attachments to the SAME
state family, not two hidden families. A Call remains a Call regardless of
operator wording. Ref-looking data and invalid-UTF8 attachment bytes do not
become machine records. Test numbers count mechanical cases, not semantic facts.
