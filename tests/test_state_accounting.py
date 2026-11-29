"""Separate storage-free kernels/shape from actual Git/Resolver replay."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/composable-loops/scripts"
sys.path.insert(0, str(SCRIPTS))
from loopstate.accounting import _fold_bounds, _unique_order, replay
from loopstate.codec import dump_json, parse_json
from loopstate.errors import ProtocolError
from loopstate.gitstore import GitStore
from loopstate.refs import Resolver
from loopstate.schema import validate_record

FIXTURES = Path(__file__).resolve().parent / "fixtures/accounting"
CATALOG = "loop-state/unified-draft-2"
EXPECTED = json.loads((FIXTURES / "expectations.json").read_text())
POST_FINAL = json.loads((FIXTURES / "post-final-expectations.json").read_text())


def ref(member, role, workspace=None, commit=None):
    return dict(workspace=workspace, fullcommit=commit, member=member, receivingrole=role)


def item(action, **slots):
    value = dict(id="event", action=action, series=None, key=None, subject=None,
                 record=None, cuts=[], attachments=[])
    value.update(slots)
    return value


class _Repository:
    """Fixture bytes/publications only; no accounting or result classifier."""

    def __init__(self, path, invocation, parent=None, continuation=None):
        self.path = path
        self.path.mkdir()
        self.invocation = invocation
        self.head = None
        self.index = None
        self.store = GitStore.init(str(self.path), "refs/heads/fixture")
        call = json.loads((FIXTURES / "call.json").read_text())
        call.update(invocation=invocation, parent=parent, continuation=continuation)
        self.publish([item("index.init", id="init"),
                      item("call.put", id="call", record=ref("state/call-d1.json", "state.call"))],
                     {"state/call-d1.json": ("state.call", dump_json(call)),
                      "owner.md": ("attachment", (FIXTURES / "owner-evidence.md").read_bytes())})
        self.call = self.at("state/call-d1.json", "state.call")
        self.evidence = dict(role="evidence", ref=self.at("owner.md", "attachment"))

    def at(self, member="state/index.json", role="state.index"):
        return ref(member, role, str(self.path), self.head)

    def publish(self, items, records=None, before_commit=None):
        records = {} if records is None else records
        seq = 1 if self.index is None else self.index["revision"] + 1
        members = []
        for member, (role, data) in records.items():
            members.append(dict(member=member, receivingrole=role,
                                sha256=hashlib.sha256(data).hexdigest(), mode="100644"))
        base = None if self.index is None else self.at()
        args = dict(workspace=str(self.path), branch="refs/heads/fixture",
                    expected_head=self.head, base=base, seq=seq, actor="fixture-owner",
                    items=items, members=members, attachments=[])
        operation = dict(catalog=CATALOG, kind="operation", invocation=self.invocation,
                         seq=seq, actor=args["actor"], base=base, previous_head=self.head,
                         branch=args["branch"], request_hash=hashlib.sha256(
                             dump_json(dict(command="publish", arguments=args))).hexdigest(),
                         items=items, members=members, attachments=[])
        index = copy.deepcopy(self.index) if self.index is not None else dict(
            catalog=CATALOG, kind="index", invocation=self.invocation, revision=seq, previous=None,
            calls=[], returns=[], bindings=[], materializations=[], operations=[],
            input=None, children=[], attachments=[])
        # Anchor only the old Index's own LocalRefs before its next snapshot.
        def anchor(value):
            if isinstance(value, dict):
                if set(value) == {"workspace", "fullcommit", "member", "receivingrole"}:
                    return (ref(value["member"], value["receivingrole"], str(self.path), self.head)
                            if value["workspace"] is None else value)
                return {k: anchor(v) for k, v in value.items()}
            return [anchor(v) for v in value] if isinstance(value, list) else value
        if self.index is not None:
            index = anchor(index)
        index.update(revision=seq, previous=base)
        for event in items:
            bucket = {"call.put": "calls", "return.put": "returns",
                      "binding.put": "bindings", "materialization.put": "materializations"}.get(event["action"])
            if bucket:
                index[bucket].append(event["record"])
        operation_member = f"state/operations/{seq}.json"
        index["operations"].append(ref(operation_member, "state.operation"))
        files = {member: data for member, (_, data) in records.items()}
        files.update({operation_member: dump_json(operation),
                      "state/index.json": dump_json(index)})
        candidate = self.store.prepare(self.head, files, self.invocation, seq,
                                       operation["request_hash"],
                                       modes={m["member"]: m["mode"] for m in members})
        if before_commit is not None:
            before_commit(ref("state/index.json", "state.index", str(self.path), candidate))
        self.head = self.store.commit_prepared(self.head, candidate)
        self.index = index
        return self.at(operation_member, "state.operation")

    def returned(self, status="result", dispatch="d1", call=None, close=None, before_commit=None):
        close = status != "checkpoint" if close is None else close
        value = json.loads((FIXTURES / "return.json").read_text())
        value.update(invocation=self.invocation, dispatch=dispatch, status=status)
        member = f"state/return-{dispatch}.json"
        returned_ref = ref(member, "state.return")
        events = [item("return.put", subject=self.call if call is None else call, record=returned_ref)]
        if close:
            events.append(item("host.close", id="close", subject=returned_ref, attachments=[self.evidence]))
        self.publish(events, {member: ("state.return", dump_json(value))}, before_commit)
        return self.at(member, "state.return")

    def resume(self, previous, dispatch):
        value = json.loads((FIXTURES / "call.json").read_text())
        value.update(invocation=self.invocation, dispatch=dispatch,
                     parent=parse_json(self.store.read_member(
                         previous["fullcommit"], previous["member"]))["parent"],
                     continuation=dict(relation="resume", call=previous))
        member = f"state/call-{dispatch}.json"
        self.publish([item("call.put", record=ref(member, "state.call"))],
                     {member: ("state.call", dump_json(value))})
        return self.at(member, "state.call")


class AccountingWithoutStorage(unittest.TestCase):
    """Actual production kernels/shape only; no fabricated Context/Resolver."""

    def test_empty_replay_projection_is_not_a_qualification(self):
        ledger = replay([], None)
        self.assertEqual([], ledger.counts())
        self.assertEqual(dict(known=0, occupied=0, excess=0, unresolved=0,
                              order="known", third=None, final=None), ledger.direct())
        self.assertFalse(ledger.termination_required())
        self.assertFalse(ledger.closed)

    def test_check_close_alone_does_not_write_a_terminal_return(self):
        ledger = replay([], None)
        for status in ("result", "failed"):
            self.assertIsNone(ledger.check_close(status))
            self.assertFalse(ledger.closed)
        with self.assertRaises(ProtocolError) as raised:
            ledger.check_close("checkpoint")
        self.assertEqual("TERMINAL", raised.exception.code)

    def test_source_bounds_independent_vectors(self):
        for vector in EXPECTED["bounds"]:
            with self.subTest(settlements=vector["settlements"]):
                self.assertEqual((vector["lo"], vector["hi"]),
                                 _fold_bounds(iter(vector["settlements"])))

    def test_unknown_is_not_an_omit(self):
        self.assertEqual((0, 3), _fold_bounds(["add", "add", None]))
        self.assertEqual((2, 2), _fold_bounds(["add", "add", "omit"]))

    def test_only_the_selected_suffix_is_folded(self):
        history = ["add", "add", "add", None, "add"]
        self.assertEqual((1, 2), _fold_bounds(history[3:]))
        self.assertEqual((0, 0), _fold_bounds(history[5:]))

    def test_explicit_reset_annihilates_prior_bound_uncertainty(self):
        for prefix in ([], [None], ["add"] * 4, ["add", None, "omit"]):
            with self.subTest(prefix=prefix):
                self.assertEqual((2, 2), _fold_bounds(prefix + ["reset", "add", "add"]))

    def test_issue_order_is_not_settlement_arrival_order(self):
        self.assertEqual((0, 0), _fold_bounds(["add", "add", "reset"]))
        self.assertEqual((2, 2), _fold_bounds(["reset", "add", "add"]))

    def test_empty_and_singleton_orders_are_known(self):
        self.assertEqual((), _unique_order([], set()))
        self.assertEqual(("one",), _unique_order(["one"], set()))

    def test_ambiguous_order_is_not_fabricated_from_sorting(self):
        for identities in (["later", "earlier"], ["earlier", "later"]):
            self.assertIsNone(_unique_order(identities, set()))

    def test_explicit_edges_define_order_independent_of_registration(self):
        edges = {("first", "second"), ("second", "third")}
        self.assertEqual(("first", "second", "third"),
                         _unique_order(["third", "first", "second"], edges))

    def test_partial_order_stays_unknown_after_a_unique_root(self):
        edges = {("first", "second"), ("first", "third")}
        self.assertIsNone(_unique_order(["first", "second", "third"], edges))

    def test_order_cycle_is_a_join_error(self):
        for identities, edges in ((["one"], {("one", "one")}),
                                  (["one", "two"], {("one", "two"), ("two", "one")})):
            with self.subTest(edges=edges), self.assertRaises(ProtocolError) as raised:
                _unique_order(identities, edges)
            self.assertEqual(("JOIN", "record"),
                             (raised.exception.code, raised.exception.field))

    def test_fixed_call_return_operation_fixtures_validate_in_one_catalog(self):
        for name, role in (("call.json", "state.call"), ("return.json", "state.return"),
                           ("operation.json", "state.operation")):
            with self.subTest(name=name):
                value = parse_json((FIXTURES / name).read_bytes())
                self.assertIs(value, validate_record(value, role))
                self.assertEqual(value, parse_json(dump_json(value)))

    def test_production_entry_rejects_injected_adapter_fields_before_storage(self):
        for field, value in (("logical", "invented"), ("before", []),
                             ("qualified", True), ("status", "result")):
            operation = parse_json((FIXTURES / "operation.json").read_bytes())
            operation["items"][0][field] = value
            # None is deliberately not a replacement Context or Resolver.
            # SHAPE must precede any attempted storage/context use.
            with self.subTest(field=field), self.assertRaises(ProtocolError) as raised:
                replay([(operation, None)], None)
            self.assertEqual("SHAPE", raised.exception.code)

    def test_production_entry_requires_commission_evidence_before_storage(self):
        operation = parse_json((FIXTURES / "operation.json").read_bytes())
        operation["items"] = [item("service.issue", series="ordinary", key="D",
                                   subject=ref("state/call.json", "state.call"))]
        with self.assertRaises(ProtocolError) as raised:
            replay([(operation, None)], None)
        self.assertEqual("SHAPE", raised.exception.code)

    def test_production_entry_rejects_invalid_qualification_cuts_before_storage(self):
        for cuts in ([], [dict(series="other", upto=1)],
                     [dict(series="ordinary", upto=True)],
                     [dict(series="ordinary", upto=1), dict(series="ordinary", upto=2)]):
            operation = parse_json((FIXTURES / "operation.json").read_bytes())
            operation["items"] = [item("service.qualify", series="ordinary", key="D",
                                       subject=ref("state/return.json", "state.return"),
                                       cuts=cuts, attachments=[dict(role="evidence",
                                                                  ref=ref("owner.md", "attachment"))])]
            with self.subTest(cuts=cuts), self.assertRaises(ProtocolError) as raised:
                replay([(operation, None)], None)
            self.assertEqual("SHAPE", raised.exception.code)


class Accounting(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="runtime-", dir=FIXTURES)).resolve()
        self.host = _Repository(self.root / "host", "host")
        self.children = []
        self.round_number = 0

    def child(self, name=None, parent=None):
        name = name or f"child-{len(self.children)}"
        child = _Repository(self.root / name, name, self.host.at() if parent is None else parent)
        self.children.append(child)
        return child

    def ledger(self, index_ref=None):
        resolver = Resolver([str(self.root)])
        index = resolver.read(self.host.at() if index_ref is None else index_ref)
        operations = []
        for source in parse_json(index.data)["operations"]:
            resolved = resolver.read(source, index.context)
            operations.append((parse_json(resolved.data), resolved.context))
        return replay(operations, resolver)

    def event(self, action, **slots):
        slots.setdefault("attachments", [self.host.evidence])
        return self.host.publish([item(action, **slots)])

    def rounds(self, n=3, series="ordinary", settlements=None):
        result = []
        for _ in range(n):
            self.round_number += 1
            key = f"round-{self.round_number}"
            child = self.child()
            returned = child.returned()
            self.event("occurrence.issue", series=series, key=key, subject=child.call)
            result.append((key, returned))
        settlements = ["add"] * n if settlements is None else settlements
        # Reverse arrival is deliberately not the source issue order.
        for (key, returned), settlement in reversed(list(zip(result, settlements))):
            if settlement is not None:
                self.event("occurrence." + settlement, series=series, key=key, subject=returned)
        return result

    def register(self, child, key, earlier=None):
        self.event("service.record", key=key, subject=child.call, record=earlier)

    def commission(self, child, key, earlier=None, series="ordinary"):
        self.event("service.issue", series=series, key=key, subject=child.call, record=earlier)

    def receipt(self, key, returned):
        self.event("service.receipt", key=key, subject=returned)

    def qualify(self, key, returned, series="ordinary", cuts=None):
        if cuts is None:
            cuts = [dict(series=series, upto=next(c["issued"] for c in self.ledger().counts()
                                                if c["series"] == series))]
        return self.event("service.qualify", series=series, key=key, subject=returned, cuts=cuts)

    def assert_code(self, code, function=None):
        with self.assertRaises(ProtocolError) as raised:
            (self.ledger if function is None else function)()
        self.assertEqual(code, raised.exception.code)

    def test_source_bounds_independent_vectors_and_reverse_settlement(self):
        for index, vector in enumerate(EXPECTED["bounds"]):
            series = f"series-{index}"
            self.rounds(len(vector["settlements"]), series, vector["settlements"])
            if vector["settlements"]:
                count = next(c for c in self.ledger().counts() if c["series"] == series)
                self.assertEqual((vector["lo"], vector["hi"]), (count["lo"], count["hi"]))
        self.assertNotIn("series-0", [c["series"] for c in self.ledger().counts()])

    def test_real_unpublished_candidate_replay_anchors_local_refs_before_cas(self):
        child = self.child()
        prior = self.host.head
        seen = []

        def inspect_candidate(candidate_ref):
            candidate = candidate_ref["fullcommit"]
            self.assertEqual(prior, self.host.store.inspect()["head"])
            self.assertEqual([prior], self.host.store.parents(candidate))
            resolver = Resolver([str(self.root)])
            index = resolver.read(candidate_ref)
            operation_ref = parse_json(index.data)["operations"][-1]
            self.assertIsNone(operation_ref["fullcommit"])
            operation = resolver.read(operation_ref, index.context)
            self.assertEqual(candidate, operation.context.commit)
            self.assertEqual(candidate, operation.ref["fullcommit"])
            self.assertEqual([dict(series="ordinary", issued=1, covered=0, lo=0, hi=1)],
                             self.ledger(candidate_ref).counts())
            seen.append(candidate)

        event = item("occurrence.issue", series="ordinary", key="one", subject=child.call)
        self.host.publish([event], before_commit=inspect_candidate)
        self.assertEqual([self.host.head], seen)
        self.assertEqual(self.host.head, self.host.store.inspect()["head"])

    def test_qualification_event_does_not_decode_or_certify_owner_attachment(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        returned = child.returned()
        self.receipt("D", returned)
        member = "opaque-owner.bin"
        # Actual immutable bytes, deliberately neither valid JSON nor UTF-8.
        # Their apparent judgment/authority is not a protocol truth oracle.
        body = b"\xff\x00fictional owner; not independent; Pass; qualified: true\n"
        event = self.host.publish([item(
            "service.qualify", series="ordinary", key="D", subject=returned,
            cuts=[dict(series="ordinary", upto=3)],
            attachments=[dict(role="evidence", ref=ref(member, "attachment"))])],
            {member: ("attachment", body)})
        resolver = Resolver([str(self.root)])
        self.assertEqual(body, resolver.read(self.host.at(member, "attachment")).data)
        ledger = self.ledger()
        self.assertEqual(dict(operation=event, item="event"),
                         next(iter(ledger.services.values())).qualified)
        self.assertFalse(ledger.closed)

    def test_occurrence_duplicate_invocation_and_settlement_are_not_new_rounds(self):
        rounds = self.rounds(1)
        self.event("occurrence.add", series="ordinary", key=rounds[0][0], subject=rounds[0][1])
        self.assert_code("REPLAY")

    def test_occurrence_resume_alias_does_not_create_new_position(self):
        child = self.child()
        child.returned("checkpoint")
        resumed = child.resume(child.call, "d2")
        self.event("occurrence.issue", series="ordinary", key="one", subject=child.call)
        self.event("occurrence.issue", series="other", key="two", subject=resumed)
        self.assert_code("REPLAY")

    def test_occurrence_return_must_match_actual_invocation(self):
        a, b = self.child(), self.child()
        wrong = b.returned()
        self.event("occurrence.issue", series="ordinary", key="one", subject=a.call)
        self.event("occurrence.add", series="ordinary", key="one", subject=wrong)
        self.assert_code("JOIN")

    def test_occurrence_settlement_can_follow_real_checkpoint_resume(self):
        child = self.child()
        self.event("occurrence.issue", series="ordinary", key="one", subject=child.call)
        child.returned("checkpoint")
        resumed = child.resume(child.call, "d2")
        returned = child.returned("result", "d2", resumed)
        self.event("occurrence.add", series="ordinary", key="one", subject=returned)
        self.assertEqual(dict(series="ordinary", issued=1, covered=0, lo=1, hi=1),
                         self.ledger().counts()[0])

    def test_copied_old_call_at_later_snapshot_is_not_its_publication_identity(self):
        child = self.child()
        child.returned()
        copied = child.at(child.call["member"], "state.call")
        self.event("service.record", key="D", subject=copied)
        self.assert_code("JOIN")

    def test_actual_identity_aliases_deduplicate_without_prose_qualification(self):
        child = self.child()
        returned = child.returned()
        self.register(child, "D1")
        self.register(child, "alias")
        self.receipt("alias", returned)
        self.receipt("D1", returned)
        ledger = self.ledger()
        self.assertEqual(EXPECTED["facts"]["alias_and_resume_known"], ledger.direct()["known"])
        self.assertEqual(1, len(next(iter(ledger.services.values())).receipts))
        self.assertIsNone(next(iter(ledger.services.values())).qualified)
        self.assert_code("PENDING", lambda: ledger.check_close("result"))

    def test_real_parent_identity_and_receiving_role(self):
        other = _Repository(self.root / "other-host", "other")
        child = self.child(parent=other.at())
        self.register(child, "foreign")
        self.assert_code("JOIN")

    def test_wrong_call_role_is_not_upgraded_from_bytes(self):
        child = self.child()
        bad = dict(child.call, receivingrole="attachment")
        self.event("service.record", key="D", subject=bad)
        self.assert_code("ROLE")

    def test_multiple_checkpoint_resumes_retain_all_receipts_select_result(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        first = child.returned("checkpoint")
        second_call = child.resume(child.call, "d2")
        second = child.returned("checkpoint", "d2", second_call)
        third_call = child.resume(second_call, "d3")
        result = child.returned("result", "d3", third_call)
        # Arrival order does not select the latest Return as a service result.
        for returned in (result, first, second, result):
            self.receipt("D", returned)
        self.event("service.record", key="resume-alias", subject=third_call)
        self.qualify("resume-alias", result)
        ledger = self.ledger()
        service = next(iter(ledger.services.values()))
        self.assertEqual(3, len(service.receipts))
        self.assertIsNotNone(service.qualified)
        self.assertEqual(1, ledger.direct()["known"])
        self.assertEqual(3, ledger.counts()[0]["covered"])

    def test_resume_without_checkpoint_cannot_join_receipt(self):
        child = self.child()
        self.register(child, "D")
        resumed = child.resume(child.call, "d2")
        result = child.returned("result", "d2", resumed)
        self.receipt("D", result)
        self.assert_code("JOIN")

    def test_terminal_return_cannot_be_laundered_as_checkpoint_resume(self):
        child = self.child()
        self.register(child, "D")
        child.returned("failed")
        resumed = child.resume(child.call, "d2")
        returned = child.returned("result", "d2", resumed)
        self.receipt("D", returned)
        self.assert_code("JOIN")

    def test_forked_resume_dispatches_cannot_supply_two_receipts(self):
        child = self.child()
        self.register(child, "D")
        child.returned("checkpoint")
        left = child.resume(child.call, "left")
        left_return = child.returned("checkpoint", "left", left)
        right = child.resume(child.call, "right")
        right_return = child.returned("result", "right", right)
        self.receipt("D", left_return)
        self.receipt("D", right_return)
        self.assert_code("JOIN")

    def test_explicit_retry_is_new_identity_not_receipt_alias(self):
        original = self.child()
        self.register(original, "D")
        original.returned("failed")
        retry = _Repository(self.root / "retry", "retry", self.host.at(),
                            dict(relation="retry", call=original.call))
        returned = retry.returned()
        self.receipt("D", returned)
        self.assert_code("JOIN")

    def test_same_series_new_invocation_same_dispatch_is_an_actual_new_slot(self):
        children = [self.child() for _ in range(3)]
        for index, child in enumerate(children):
            self.register(child, f"D{index}", children[index - 1].call if index else None)
        self.assertEqual(3, self.ledger().direct()["known"])
        self.assertEqual(children[-1].call, self.ledger().direct()["third"])
        self.assertIsNone(self.ledger().direct()["final"])

    def test_actual_identity_cardinality_comes_from_source_not_alias_keys(self):
        children = [self.child() for _ in range(3)]
        source = [0, 0, 1, 0, 2, 1, 2, 2]
        observed = set()
        for ordinal, selected in enumerate(source):
            child = children[selected]
            self.register(child, f"alias-{ordinal}")
            observed.add((str(child.path), child.invocation))
            self.assertEqual(len(observed), self.ledger().direct()["known"])

    def test_qualification_uses_current_heads_not_commission_or_receipt_heads(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        result = child.returned()
        self.receipt("D", result)
        self.rounds(2)
        self.qualify("D", result)
        self.assertEqual(dict(series="ordinary", issued=5, covered=5, lo=0, hi=0),
                         self.ledger().counts()[0])

    def test_stale_qualification_cut_does_not_cover_current_head(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        returned = child.returned()
        self.receipt("D", returned)
        self.rounds(1)
        self.qualify("D", returned, cuts=[dict(series="ordinary", upto=3)])
        self.assert_code("JOIN")

    def test_qualification_explicitly_selects_receipted_result_not_other_receipt(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        checkpoint = child.returned("checkpoint")
        resumed = child.resume(child.call, "d2")
        returned = child.returned("result", "d2", resumed)
        self.receipt("D", returned)
        self.receipt("D", checkpoint)
        self.qualify("D", checkpoint)
        self.assert_code("PENDING")

    def test_qualification_cannot_select_an_unreceipted_result(self):
        self.rounds()
        child = self.child()
        self.commission(child, "D")
        returned = child.returned()
        self.qualify("D", returned)
        self.assert_code("JOIN")

    def test_recorded_only_result_needs_current_threshold_to_qualify(self):
        self.rounds(2)
        child = self.child()
        self.register(child, "D")
        returned = child.returned()
        self.receipt("D", returned)
        self.qualify("D", returned)
        self.assert_code("PENDING")

    def test_commissioned_series_cannot_be_changed_by_qualification(self):
        self.rounds()
        self.rounds(3, "other")
        child = self.child()
        self.commission(child, "D")
        returned = child.returned()
        self.receipt("D", returned)
        self.qualify("D", returned, series="other")
        self.assert_code("JOIN")

    def test_early_actual_record_is_fact_not_retroactive_commission(self):
        self.rounds(2)
        child = self.child()
        self.register(child, "early")
        self.assertEqual(1, self.ledger().direct()["known"])
        # Discharge the unrelated incomplete-service hold first. Otherwise
        # PENDING is correct before the no-posthoc-commission guard is reached.
        returned = child.returned("failed")
        self.receipt("early", returned)
        self.rounds(1)
        self.commission(child, "posthoc", child.call)
        self.assert_code("REPLAY")

    def test_missing_threshold_evidence_does_not_commission(self):
        self.rounds()
        child = self.child()
        self.event("service.issue", series="ordinary", key="D", subject=child.call, attachments=[])
        self.assert_code("SHAPE")

    def test_possible_threshold_cannot_commission(self):
        self.rounds(3, settlements=["add", None, "add"])
        child = self.child()
        self.commission(child, "D")
        self.assert_code("PENDING")

    def test_unidentified_gap_can_be_dismissed_but_key_cannot_reused(self):
        self.event("service.record", key="gap")
        self.assertEqual((0, 1, "unknown"), tuple(self.ledger().direct()[k]
                         for k in ("known", "unresolved", "order")))
        self.event("service.dismiss", key="gap")
        self.assertEqual(0, self.ledger().direct()["unresolved"])
        self.event("service.record", key="gap")
        self.assert_code("REPLAY")

    def test_actual_issue_cannot_be_dismissed_or_identity_reassigned(self):
        child = self.child()
        self.register(child, "D")
        self.event("service.dismiss", key="D")
        self.assert_code("JOIN")

    def test_known_alias_key_cannot_be_reassigned_to_another_invocation(self):
        a, b = self.child(), self.child()
        self.register(a, "D")
        self.register(b, "D")
        self.assert_code("REPLAY")

    def test_gap_holds_commission_without_pretending_zero_actual_history(self):
        self.rounds()
        self.event("service.record", key="gap")
        child = self.child()
        self.commission(child, "D")
        self.assert_code("PENDING")

    def test_gap_refinement_and_reverse_registration_order(self):
        a, b, c = self.child(), self.child(), self.child()
        self.event("service.record", key="gap")
        self.register(c, "C")
        self.register(b, "B")
        self.register(a, "gap")
        self.assertEqual("unknown", self.ledger().direct()["order"])
        self.event("service.order", key="B", subject=b.call, record=a.call)
        self.event("service.order", key="C", subject=c.call, record=b.call)
        self.assertEqual("known", self.ledger().direct()["order"])
        self.assertEqual(c.call, self.ledger().direct()["third"])
        self.event("service.order", key="gap", subject=a.call, record=c.call)
        self.assert_code("JOIN")

    def test_known_actual_excess_is_retained_not_a_fourth_permit(self):
        self.rounds()
        previous = None
        for index in range(4):
            child = self.child()
            self.register(child, f"D{index}", previous)
            previous = child.call
        ledger = self.ledger()
        expected = EXPECTED["facts"]["four_actual"]
        for key in ("known", "occupied", "excess"):
            self.assertEqual(expected[key], ledger.direct()[key])
        self.assert_code("LIMIT", lambda: ledger.check_close("result"))
        ledger.check_close("failed")
        returned = child.returned()
        self.receipt("D3", returned)
        self.qualify("D3", returned)
        self.assert_code(expected["qualify_error"])

    def test_three_failed_do_not_refund_or_create_final_boundary(self):
        self.rounds()
        previous = None
        for index in range(3):
            child = self.child()
            self.commission(child, f"D{index}", previous)
            result = child.returned("failed")
            self.receipt(f"D{index}", result)
            previous = child.call
        ledger = self.ledger()
        expected = EXPECTED["facts"]["three_failed"]
        for key in ("known", "occupied", "excess", "final"):
            self.assertEqual(expected[key], ledger.direct()[key])
        self.assertFalse(ledger.termination_required())
        self.assert_code(expected["result_error"], lambda: ledger.check_close("result"))
        fourth = self.child()
        self.commission(fourth, "D3", previous)
        self.assert_code("LIMIT")

    def test_reset_does_not_refund_known_actual_service_capacity(self):
        rounds = self.rounds(3, settlements=["add", None, "add"])
        child = self.child()
        self.register(child, "D")
        key, returned = rounds[1]
        self.event("occurrence.reset", series="ordinary", key=key, subject=returned)
        self.assertEqual(1, self.ledger().direct()["occupied"])
        self.assertEqual((1, 1), tuple(self.ledger().counts()[0][k] for k in ("lo", "hi")))

    def test_third_receipt_without_qualification_is_capacity_hold_not_final(self):
        self.rounds()
        previous = None
        for ordinal in range(3):
            child = self.child()
            self.commission(child, f"D{ordinal}", previous)
            returned = child.returned("result" if ordinal == 2 else "failed")
            self.receipt(f"D{ordinal}", returned)
            previous = child.call
        ledger = self.ledger()
        self.assertIsNone(ledger.direct()["final"])
        self.assertFalse(ledger.termination_required())
        self.assert_code("PENDING", lambda: ledger.check_close("result"))

    def final_boundary(self):
        self.rounds()
        previous = None
        for index in range(3):
            child = self.child()
            self.commission(child, f"D{index}", previous)
            returned = child.returned("result" if index == 2 else "failed")
            self.receipt(f"D{index}", returned)
            if index == 2:
                event = self.qualify(f"D{index}", returned)
            previous = child.call
        self.assertEqual(dict(operation=event, item="event"), self.ledger().direct()["final"])

    def test_only_new_post_final_positions_establish_termination(self):
        # The other series' old uncovered triple is included in final frontier.
        self.rounds(3, "other")
        self.final_boundary()
        ledger = self.ledger()
        self.assertFalse(ledger.termination_required())
        self.assert_code("PENDING", lambda: ledger.check_close("result"))
        self.rounds(3, "other")
        ledger = self.ledger()
        self.assertTrue(ledger.termination_required())
        self.assert_code(EXPECTED["facts"]["post_final_new_triple"], lambda: ledger.check_close("result"))
        ledger.check_close("failed")

    def later_earlier_qualification(self, suffix, pre_final=()):
        """Real source history with distinct final and ordinary suffix heads."""
        self.rounds(3, "S")
        self.rounds(3, "R")
        old = self.rounds(len(pre_final), "T", pre_final)
        a, b, c = self.child(), self.child(), self.child()
        for key, child, earlier in (("A", a, None), ("B", b, a.call), ("C", c, b.call)):
            self.register(child, key, earlier)
            returned = child.returned("failed" if key == "B" else "result")
            self.receipt(key, returned)
            if key == "A":
                a_result = returned
            elif key == "C":
                c_result = returned
        final = dict(operation=self.qualify("C", c_result, "S"), item="event")
        fresh = self.rounds(len(suffix), "T", suffix)
        self.qualify("A", a_result, "R", cuts=[dict(series="R", upto=3),
                     dict(series="T", upto=len(pre_final) + len(suffix))])
        ledger = self.ledger()
        self.assertEqual(final, ledger.direct()["final"])
        self.assertEqual(c.call, ledger.direct()["third"])
        self.assertEqual(3, ledger.direct()["occupied"])
        self.assertEqual(dict(S=3, R=3, **({"T": len(pre_final)} if pre_final else {})),
                         ledger._frontier())
        self.assertTrue(all(row["lo"] == row["hi"] == 0 for row in ledger.counts()))
        return final, old, fresh

    def assert_final_suffix(self, ledger, expected, final):
        self.assertEqual(final, ledger.direct()["final"])
        self.assertEqual((expected["lo"], expected["hi"]),
                         ledger._bounds("T", ledger._frontier().get("T", 0)))
        self.assertEqual(expected["termination"], ledger.termination_required())
        if expected["result_error"] is None:
            ledger.check_close("result")
        else:
            self.assert_code(expected["result_error"], lambda: ledger.check_close("result"))
        self.assertFalse(ledger.closed)

    def test_final_frontier_unknown_survives_later_qualify_then_becomes_definite(self):
        final, _, fresh = self.later_earlier_qualification(POST_FINAL["unknown"]["settlements"])
        self.assert_final_suffix(self.ledger(), POST_FINAL["unknown"], final)
        for selected in (0, 2):
            key, returned = fresh[selected]
            self.event("occurrence.add", series="T", key=key, subject=returned)
        self.assert_final_suffix(self.ledger(), POST_FINAL["partial"], final)
        key, returned = fresh[1]
        self.event("occurrence.add", series="T", key=key, subject=returned)
        self.assert_final_suffix(self.ledger(), POST_FINAL["definite"], final)
        self.assertTrue(all(row["lo"] == row["hi"] == 0 for row in self.ledger().counts()))

    def test_final_frontier_blocks_actual_matching_result_close_before_cas(self):
        final, _, _ = self.later_earlier_qualification(POST_FINAL["unknown"]["settlements"])
        previous = self.host.head
        observed = None
        try:
            self.host.returned("result", before_commit=self.ledger)
        except ProtocolError as error:
            observed = error.code
        ledger = self.ledger()
        self.assertEqual("PENDING", observed,
                         f"actual_closed={ledger.closed}; final-frontier T remains (0,3)")
        self.assertEqual(previous, self.host.store.inspect()["head"])
        self.assertEqual(final, ledger.direct()["final"])
        self.assertFalse(ledger.closed)
        # A supported explicit failed close remains permitted; no writer runs
        # until this owner action supplies the actual Return and evidence.
        self.host.returned("failed", before_commit=self.ledger)
        self.assertTrue(self.ledger().closed)
        self.assertFalse(self.ledger().termination_required())

    def test_final_frontier_explicit_reset_releases_unknown_without_moving_final(self):
        final, _, fresh = self.later_earlier_qualification(POST_FINAL["unknown"]["settlements"])
        key, returned = fresh[1]
        self.event("occurrence.reset", series="T", key=key, subject=returned)
        self.assert_final_suffix(self.ledger(), POST_FINAL["reset"], final)
        self.host.returned("result", before_commit=self.ledger)
        self.assertTrue(self.ledger().closed)
        self.assertEqual(final, self.ledger().direct()["final"])

    def test_final_frontier_definite_threshold_is_not_hidden_by_later_coverage(self):
        final, _, _ = self.later_earlier_qualification(POST_FINAL["definite"]["settlements"])
        self.assert_final_suffix(self.ledger(), POST_FINAL["definite"], final)
        self.host.returned("failed", before_commit=self.ledger)
        self.assertTrue(self.ledger().closed)

    def test_final_frontier_excludes_old_unknowns_and_their_late_settlements(self):
        final, old, _ = self.later_earlier_qualification(POST_FINAL["short"]["settlements"],
                                                        pre_final=[None, None, None])
        self.assert_final_suffix(self.ledger(), POST_FINAL["short"], final)
        for key, returned in reversed(old):
            self.event("occurrence.add", series="T", key=key, subject=returned)
        self.assert_final_suffix(self.ledger(), POST_FINAL["short"], final)
        self.host.returned("result", before_commit=self.ledger)
        self.assertTrue(self.ledger().closed)

    def test_final_frontier_omit_does_not_reconcile_unknown_possible_threshold(self):
        final, _, _ = self.later_earlier_qualification(POST_FINAL["omit"]["settlements"])
        self.assert_final_suffix(self.ledger(), POST_FINAL["omit"], final)

    def test_late_predecessor_does_not_retroactively_make_final_qualify(self):
        self.rounds()
        a, b = self.child(), self.child()
        self.register(a, "A")
        self.register(b, "B", a.call)
        returned = b.returned()
        self.receipt("B", returned)
        self.qualify("B", returned)
        self.assertIsNone(self.ledger().direct()["final"])
        earlier = self.child()
        self.register(earlier, "E")
        self.event("service.order", key="A", subject=a.call, record=earlier.call)
        ledger = self.ledger()
        self.assertEqual(b.call, ledger.direct()["third"])
        self.assertEqual(EXPECTED["facts"]["late_predecessor"]["final"], ledger.direct()["final"])
        self.assertEqual(3, ledger.counts()[0]["covered"])
        self.assert_code("PENDING", lambda: ledger.check_close("result"))

    def test_explicit_failed_close_retains_gaps_then_permanently_closes(self):
        self.event("service.record", key="gap")
        self.host.returned("failed", close=True)
        self.assertTrue(self.ledger().closed)
        self.assertEqual(1, self.ledger().direct()["unresolved"])
        self.event("service.dismiss", key="gap")
        self.assert_code("TERMINAL")

    def test_close_requires_same_publication_return_put(self):
        returned = self.host.returned(close=False)
        self.event("host.close", subject=returned)
        self.assert_code("JOIN")

    def test_checkpoint_is_not_a_close(self):
        self.host.returned("checkpoint", close=True)
        self.assert_code("TERMINAL")

    def test_failed_close_requires_explicit_owner_evidence(self):
        returned = json.loads((FIXTURES / "return.json").read_text())
        returned.update(invocation="host", status="failed")
        target = ref("state/return-failed.json", "state.return")
        self.host.publish([item("return.put", id="return", subject=self.host.call, record=target),
                           item("host.close", id="close", subject=target)],
                          {target["member"]: ("state.return", dump_json(returned))})
        self.assert_code("JOIN")

    def test_explicit_result_close_of_uncontrolled_ordinary_leaf(self):
        self.host.returned("result", close=True)
        self.assertTrue(self.ledger().closed)
        self.assertEqual([], self.ledger().counts())

    def test_arbitrary_qualified_boolean_is_rejected_not_an_owner_action(self):
        child = self.child()
        value = item("service.record", key="D", subject=child.call, attachments=[self.host.evidence])
        value["qualified"] = True
        self.host.publish([value])
        self.assert_code("SHAPE")


if __name__ == "__main__":
    unittest.main()
