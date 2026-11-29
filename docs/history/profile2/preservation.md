# Maintained profile-2 obligation map

Baseline and byte/path identities are maintained in tests/fixtures/state-migration/baseline.json.
This map relates the fixed retired witnesses to current mechanical consumers and
remaining semantic duties; it is not an execution receipt or a proof of assurance.

## Meaning of this mapping

- **Mechanical** names an actual current consumer and concrete test, not a claim
  that every old case has an identical replacement or that the referenced
  existing test was executed here. Only `tests/test_state_migration.py` is the owning maintained migration consumer.
- **Semantic** remains an agent obligation, with source evidence and independent
  whole review. The retired classifier is NOT retained as an oracle.
- **Retired syntax** removes only the old encoding or invented closure, not its
  underlying source/assurance obligation. Gaps below remain explicit.

## Module-by-module consumers

- `skills/composable-loops/scripts/loop_dependencies.py` → current
  `skills/composable-loops/scripts/loopstate/bindings.py:BindingValidator.validate`,
  `skills/composable-loops/scripts/loopstate/entry.py:inspect_entry`, exact
  `skills/composable-loops/scripts/loopstate/refs.py:Resolver.read`. New JIT,
  exact source and activation tests; existing `tests/test_state_bindings.py`
  selected file/loop/transitive closure tests. Global child-directory closure is
  retired: only selected active dependencies are required. Actual readings,
  method fitness and required independent review remain semantic.
- `skills/composable-loops/scripts/loop_evidence.py` → explicit operation
  accounting in `skills/composable-loops/scripts/loopstate/accounting.py:replay`,
  activation joins in `skills/composable-loops/scripts/loopstate/bindings.py`.
  New unknown/conflict/finality/opaque-evidence tests. Gate votes, authority,
  role eligibility and gap-resolution truth are semantic, not machine Pass.
- `skills/composable-loops/scripts/loop_examples.py` → actual JSON records and
  `skills/composable-loops/scripts/loopstate/schema.py:validate_request`; current
  asset tests in `tests/test_state_entry_assets.py`. Marked inline examples and
  bundled-operator coupling regex are retired encodings. Ordinary data stays
  opaque; required dependencies remain explicit and must not become optional.
- `skills/composable-loops/scripts/loop_markdown.py` → whole selected Markdown
  assets via `skills/composable-loops/scripts/loopstate/entry.py:inspect_entry`.
  Slug/procedure-fence extraction is retired. Full current Markdown link audit
  is an existing asset-test obligation, not performed by this work package.
- `skills/composable-loops/scripts/loop_ready.py` → current Binding consumer plus
  explicit Input/accounting/publication transitions. New pending/actual-provider
  and checkpoint/finality tests. `dispatchable`/admit is not a current grant;
  readiness and permission still require owner reasoning and actual sources.
- `skills/composable-loops/scripts/loop_review_delivery.py` → exact snapshot
  `skills/composable-loops/scripts/loopstate/refs.py:Resolver.read`; source and
  assignment attachments. Exact-source tests cover only coordinates, not
  independent receipt, entitled inventory completeness or custody. Those
  original-delivery obligations remain semantic and require whole evidence.
- `skills/composable-loops/scripts/loop_review_policy.py` → no machine semantic
  replacement. Freshness, independence, not-producer, original/current subject
  applicability and subordinate disclosure completeness remain agent duties.
  `service.qualify` records a selected owner action, never proves eligibility.
  `tests/test_state_accounting.py:test_qualification_event_does_not_decode_or_certify_owner_attachment`
  expressly preserves that limit.
- `skills/composable-loops/scripts/loop_route.py` → explicit Calls, Bindings,
  Materializations and exact declared providers through
  `skills/composable-loops/scripts/loopstate/bindings.py`. New public source,
  variant, actual producer, decimal and optional/JIT tests; existing successor
  and actual transitive graph tests. Old route/carry/proof encodings retired,
  currentness/reuse applicability still agent-owned.
- `skills/composable-loops/scripts/loop_shapes.py` → single explicit-role
  `skills/composable-loops/scripts/loopstate/schema.py:validate_record`. New
  explicit-role/proof-field/legacy-rejection tests. Old gate/forest discriminators
  are intentionally not reintroduced.
- `skills/composable-loops/scripts/loop_wire.py` →
  `skills/composable-loops/scripts/loopstate/{codec,refs,signatures,bindings,engine}.py`
  behind actual `state.py`/compatibility `check_loop.py`. New source/value/role,
  checkpoint, direct leaf and finality tests; current immutable-publication checks
  are required beyond a raw Git blob. Result status grants no permission.
- `skills/composable-loops/scripts/profile2.py` → standalone YAML
  `skills/composable-loops/scripts/loopstate/signatures.py:parse_signature` and
  selected whole-file `skills/composable-loops/scripts/loopstate/entry.py:inspect_entry`.
  New standalone/merge/duplicate/no-inline tests. Eligibility DSL/body fences
  retired; actual complete procedure reading and independent review persist.

## Every old test method

Original paths/line numbers below refer to the frozen baseline and identical
historical text. New-test names are in `tests/test_state_migration.py`.

### `tests/test_carry_boundary.py` (4)

- `:40 test_step_with_selected_result_is_complete` → new
  `test_direct_leaf_null_input_and_terminal_status_are_not_authority`,
  `test_checkpoint_resume_and_exact_request_replay`; existing
  `tests/test_state_runtime.py:test_checkpoint_same_invocation_resume_does_not_reopen_terminal`.
  No re-dispatch readiness inferred from result; reuse currentness is semantic.
- `:80 test_decimal_value_on_a_routed_argument` → new
  `test_decimal_materialization_is_exact_not_float_rounded`; existing
  `tests/test_state_bindings.py:test_exact_decimal_values_do_not_round_into_equal_exports`.
- `:101 test_guard_observes_presence_on_the_selected_variant` → new
  `test_actual_export_values_include_null_zero_false_negative_and_empty`,
  `test_actual_producer_variant_dispatch_reverse_join_and_nonresult`; existing
  `tests/test_state_bindings.py:test_missing_pointer_is_pending`. Old automatic
  guard skip is retired; owner chooses work, variant/missing/value stay distinct.
- `:123 test_conflict_and_installed_closure` → new activation/JIT tests and
  `tests/test_state_bindings.py:test_selected_actual_transitive_closure_is_checked`.
  Opposing qualified review retention is semantic; global installed closure
  replaced only by selected active closure, not by absence of required review.

### `tests/test_checkers.py` (4)

- `:43 test_yaml_declarations` → new
  `test_signature_merge_order_duplicate_and_standalone_boundary`; existing
  `tests/test_state_signatures.py:test_explicit_duplicates_are_rejected_before_nested_merge_flattening`.
  New earlier-source merge order is a deliberate correction, not old green.
- `:57 test_file_declarations` → current explicit Refs, new exact source and
  cross-root tests; existing `tests/test_state_refs.py:test_member_paths_reject_even_when_object_exists`
  and current entry `_regular`. URL-escaped fragment grammar retired.
- `:73 test_distributed_document_mutants` → existing
  `tests/test_state_entry_assets.py:test_authored_markdown_links_except_explicit_quality_join`,
  `test_no_old_inline_policy_grammar_in_current_owned_assets`; new separate-entry
  test. Old route-mutant/sibling-coupling API retired. Complete package/document
  mutant run NOT performed; see G3 below.
- `:91 test_full_check_preserves_distribution` → current
  `scripts/check-package.py`, existing `tests/test_state_entry_assets.py`; new
  archive exact-byte test covers only migration preservation, NOT package-wide
  no-write behavior. G3 remains explicit.

### `tests/test_checkpoint_return.py` (2)

- `:76 test_receipt_status_and_missing_arguments_are_separate_from_binding` → new
  missing-vs-null, direct null Input, checkpoint/resume tests; existing
  `tests/test_state_runtime.py:test_direct_complete_leaf_can_close_result_without_input_or_controller`.
  Old `route_binding` strings retired. Partial Binding publication does not
  assert readiness or result fulfillment.
- `:94 test_partial_path_rejects_unmatched_unsubstantiated_or_wrong_source` → new
  actual dispatch/reverse joins, no copied source, required-missing and proof
  rejection tests; existing `tests/test_state_bindings.py:test_nonresult_return_cannot_retain_materialization_ref`.
  Named checkpoint owner/next/reason are opaque assignment/report duties, not
  recreated state fields. Exact continuation and terminal joins stay machine checked.

### `tests/test_file_exports.py` (3)

- `:90 test_delivery_matches_manifest_exports_by_variant` → new actual variant
  and file export tests; existing
  `tests/test_state_entry_assets.py:test_preserved_modes_args_variants_and_exports`.
  Old manifest recursive proof interpretation retired; actual source/whole
  delivery and all promised exports remain owner duties.
- `:105 test_routed_export_checks_source_and_declared_consumer` → new file/value
  producer/receiver/source tests; existing
  `tests/test_state_bindings.py:test_exporter_type_and_receiver_type_are_both_checked`.
- `:147 test_direct_file_argument_uses_the_installed_interpretation` → new
  explicit-role/opaque and exact file source tests; existing
  `tests/test_state_bindings.py:test_file_export_accepts_exact_ref_without_decoding_attachment`.
  Attachment content is never promoted to machine authority by resembling a
  manifest; current explicit State roles still receive actual validation.

### `tests/test_gap_observations.py` (1)

- `:45 test_resolution_requires_all_applicable_observations_to_agree` →
  **Semantic**: retain all adverse/incomplete/unavailable relevant source records;
  an unappointed/foreign observation cannot settle the scoped check. New
  conflicting/unknown activation tests preserve only mechanical holds; existing
  `tests/test_state_accounting.py:test_unknown_is_not_an_omit` and gap tests cover
  accounting bounds, not truth or required agreement. G1 remains unsatisfied here.

### `tests/test_investigation_composition.py` (3)

- `:83 test_source_claim_is_not_enough_to_disable_review` → new foreign false,
  unknown/conflict and exact source tests; existing
  `tests/test_state_bindings.py:test_foreign_equal_value_material_ref_is_not_current_activation`.
  Source authenticity and actual independent review remain semantic.
- `:112 test_order_and_export_on_scoped_dependencies` → new actual producer and
  JIT/required/optional tests; existing
  `tests/test_state_bindings.py:test_selected_actual_transitive_closure_is_checked`.
  Legacy route `after` scheduling retired; owner must still order consequential
  effects correctly and bind actual active assurance.
- `:128 test_current_mode_binding_is_distinct_from_historical_condition` → new
  immutable-snapshot/foreign-source and current-entry tests; existing
  `tests/test_state_bindings.py:test_successor_preserves_anchored_args_and_old_observations`,
  `tests/test_state_refs.py:test_read_context_is_containing_member_not_receiver`.
  Current applicability/requalification is semantic; same bytes do not choose a source.

### `tests/test_loop_wire.py` (22)

- `:35 test_scoped_conditions_and_physical_dependencies` → new activation and
  JIT tests; actual current Binding consumer; no boolean semantic parser.
- `:42 test_relocated_reading_requires_the_selected_source` → new
  `test_exact_input_source_not_equal_bytes`, snapshot/cross-root tests; existing
  `tests/test_state_bindings.py:test_selected_file_dependency_is_exact_source_not_equal_bytes`.
- `:71 test_owner_inventory_and_requalification` → **Semantic**, current
  owner evidence and original/current contract; accounting records in
  `tests/test_state_accounting.py` do not prove qualification. G1/G2.
- `:85 test_gap_closes_only_on_identified_check` → **Semantic**, exact deciding
  check/subject/assurance/owner/source, not merely a positive observation.
  Accounting key/ref joins remain mechanical; G1.
- `:88 test_role_and_protocol_discriminators` → new explicit-role/opaque/legacy
  rejection; existing `tests/test_state_schema.py:test_role_kind_mismatch_and_no_role_inference`.
  Internal plan/review role qualification remains semantic.
- `:95 test_host_and_internal_actor_have_separate_qualifications` → **Semantic**,
  actual host and each active internal/contributor role require independently
  applicable qualification; no host-freshness inference for an author reviewer. G1.
- `:106 test_child_role_requires_the_selected_pair_and_product` → new actual
  producer dispatch/reverse join tests; existing
  `tests/test_state_accounting.py:test_occurrence_return_must_match_actual_invocation`.
  Internal-role assignment/product adequacy remains semantic.
- `:120 test_shipped_engineering_plan_flows_into_change_as_a_file` → current
  typed file Binding/Materialization, new file export test; existing
  `tests/test_state_entry_assets.py:test_preserved_modes_args_variants_and_exports`.
  Exact shipped plan-to-change end-to-end trial not performed here: G4.
- `:130 test_selected_upstream_not_similar_values` → new exact source and actual
  producer tests; existing `tests/test_state_bindings.py:test_successor_cannot_replace_equal_value_arg_source`.
- `:140 test_effect_scope_independent_of_updates` → **Semantic**: a currently
  applicable grant/scope/resource/writer/bounded action is required even with
  no update. Explicit Input acceptance is NOT authority. G2.
- `:143 test_stale_local_resource_cannot_reuse_unchanged_grant` → new immutable
  read test proves exact snapshot only, NOT current resource suitability.
  Actual mapping/currentness/grant need fresh source reasoning. G2.
- `:154 test_effect_attribution_must_be_available_and_selected` → new source
  coordinate/root/missing-object tests cover addresses only. Selected issuer,
  withdraw/revoke/invalidate and current bounded effect remain semantic. G2.
- `:179 test_transfer_without_composer_uses_current_entry_and_shared_read` →
  new separate-entry and no-controller leaf tests; existing
  `tests/test_state_entry_assets.py:test_shared_entry_reader_inspects_each_actual_mode`.
  Actual reading, grant and source-context handoff remain semantic; no forced
  orchestration or unrelated closure is fabricated for a direct leaf.
- `:222 test_manifest_relocation_and_escape` → exact new snapshot/root tests;
  existing `tests/test_state_refs.py:test_symlink_gitlink_and_directory_members_rejected`.
  Copying old bytes no longer relocates logical workspace identity.
- `:227 test_rehashed_manifest_member_and_gate_subject` → new explicit role and
  real public canonical publication; existing
  `tests/test_state_schema.py:test_unknown_and_missing_keys_at_every_populated_object_layer`.
  Retyped digest cannot certify semantic subject; gate subject adequacy is semantic.
- `:247 test_manifest_protocol_kinds_have_content` → new legacy/proof-field
  rejection; existing `tests/test_state_schema.py:test_all_seven_minimal_and_populated_states`.
  Retired proof kinds are not read through an old manifest fallback.
- `:256 test_result_is_not_permission_or_fallback` → new result/failed/opaque
  evidence and value-presence tests; status `ok` is distinct from business status.
  Permission/fulfillment are semantic; no fallback manufactured from result.
- `:260 test_receipt_format_precedes_business_recovery` → new actual wrong
  producer joins, checkpoint and missing-vs-null tests; existing
  `tests/test_state_bindings.py:test_pending_does_not_hide_known_invalid_later_join`.
  Malformed stays invalid; unknown stays held, not a successful partial result.
- `:278 test_real_heading_not_similar_markup` → **Retired syntax**: whole-file
  procedures replace fence/slug selection. Existing current asset link audit
  retains real authored-link obligation; no standalone slug API promised. G3.
- `:280 test_marked_examples_but_not_ordinary_data` → new explicit-role/opaque
  test; existing `tests/test_state_entry_assets.py:test_shared_schema_accepts_ordinary_cold_call_return_samples`.
  No marked-inline parser or registry; examples do not authorize actions.
- `:282 test_required_readings_on_both_direct_endpoints` → new separate-entry
  requirement and no-inline test; current `inspect_entry` selects core, signature,
  semantics and whole procedure. Call/Return no longer contains a `read` proof
  list; actual reading remains an owner duty, not implied by inspection.
- `:299 test_extract_actual_body_and_legacy_limit` → new no-inline and standalone
  checks; current entry selects whole referenced procedure. Duplicate fence
  extraction retired; unselected optional modes not recursively read.

### `tests/test_nested_selection.py` (2)

- `:99 test_call_reports_only_the_binding_it_verified` → new actual public
  publication and untyped direct leaf tests. Optional null Binding asserts no
  typed verification; an actual typed Binding checks its stated graph.
  Legacy verified/unchecked/unrouted projection strings retired.
- `:122 test_reopen_middle_call_on_issued_and_current_selections` → new exact
  snapshots/actual producer tests; existing
  `tests/test_state_bindings.py:test_successor_preserves_anchored_args_and_old_observations`,
  `test_successor_cannot_replace_equal_value_arg_source`,
  `test_successor_cannot_reselect_omitted_provider`. Actual reuse suitability and
  whole composed promise remain semantic; raw blob validity is not publication.

### `tests/test_review_qualification.py` (3)

- `:51 test_gate_and_manifest_require_a_list_of_unresolved_checks` → old
  review-coverage grammar retired, NOT its unresolved-check obligation. Current
  fixed schemas tested in `tests/test_state_schema.py`; new proof-field rejection
  prevents author boolean certificates. Material unresolved checks remain agent
  evidence, not automatically empty because no machine forest exists. G1.
- `:79 test_missing_view_does_not_undo_observed_owner_overlap` → **Semantic**:
  missing favorable evidence cannot erase an observed prohibited overlap.
  Actual review-source/owner-context examination required. G1.
- `:92 test_same_receipt_under_different_context_evidence_and_policies` →
  **Semantic**: freshness, source, subordinate executions, producer roles,
  original/current restrictions and strengthened policy all affect eligibility;
  same receipt bytes never establish it. `service.qualify` is an owner action,
  not a substitute proof tree. G1.

### `tests/worked_review_deliveries.py` (helper; zero test methods)

`retained_worked_deliveries` manufactured input-only physical copies with issuer
pins for the old hypothetical fixture. Byte-identical history retained; no
current synthetic receipt is presented as original custody. New exact-source
tests use separate actual repositories; true independent original delivery and
entitled input inventory remain semantic, not proven by these fixtures. G1.

## Semantic obligations outside mechanical fixture equivalence

- **G1 — review-source/qualification/gap truth**: not mechanically preserved as
  eligible/unknown/ineligible voting, disclosure forest, inventory completeness
  or all-applicable-observation consensus. Retained as source/evidence agent
  obligations under `skills/composable-loops/references/call-contract.md` and
  `skills/composable-loops/references/file-interface.md:364–378`. Parent must
  have independent complete-subject and fresh whole review inspect actual
  sources, initial independence, same-reviewer repairs, subordinate provenance,
  adverse evidence and unresolved checks. No satisfaction claim here.
- **G2 — actual authority/currentness**: no executable grant/effect admission
  equivalence. Exact Refs, CAS and Input transitions do not prove issuer scope,
  current resource mapping, writer, revocation handling, safe point or current
  bounded-effect permission. The acting agent must establish these from the
  actual source and stop the affected action when missing. Whole review must
  inspect this duty separately. No fabricated authority certificate.
- **G3 — full installed document/package mutant and no-write audit**: current
  authored asset tests and `scripts/check-package.py` exist, but the whole suite
  and broad package checks were outside this contributor run. Historical slug/
  route encodings do not count as current coverage. Parent owns package closure.
- **G4 — actual shipped multi-step engineering/investigation promise and cold
  independent receive**: primitive typed file/export/JIT tests do not establish
  complete shipped composition adequacy, read/custody completeness or actual
  engineering trial. Parent-assigned whole/trial work owns those judgments.

These are retained duties and coverage boundaries, not waived acceptance terms.
The whole-candidate comparison was completed on its exact subject; this mapping
and unit checks alone are not that comparison or a guarantee for future changes.
