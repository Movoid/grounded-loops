"""Source-grounded joins across public accounting, Input, builders and CAS.

All fixture owner judgments are stipulated inputs. There is no semantic
classifier, replacement ledger, mocked resolver or direct Git state writer.
Runtime repositories and every public request/response are retained.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/public-lifecycle-consumers"
# Exact auxiliary copy from the current commission; installed source is untouched.
SCRIPTS = FIXTURES / "current-source/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(FIXTURES))
from loopstate import builders as b
from loopstate import input_control as control
from loopstate.codec import dump_json, parse_json
from loopstate.engine import Validator
from loopstate.publication import anchor
from loopstate.refs import Context, Resolver
from loopstate.schema import validate_result
from publication_observation import PublicationObservation

BRANCH = "refs/heads/loop-state"
OWNER = "stipulated-owner"
CATALOG = "loop-state/unified-draft-2"


class PublicRepository:
    """Only file preparation and public transport; production owns all joins."""

    def __init__(self, case, name):
        self.case, self.name = case, name
        self.root = case.directory / name
        self.root.mkdir()
        self.seq, self.head, self.at = 0, None, None
        self.call = self.binding = None
        self.observer = PublicationObservation(case, self.root,
            case.directory / (name + "-evidence"), SCRIPTS)
        case.workspaces.append(self)
        case.ok(*self.send(b.request("init", "workspace.init", {"workspace": str(self.root)})))

    def send(self, request, *, cli=False):
        # Both historical transport choices now use the same actual isolated CLI.
        return self.observer.invoke(request)

    def ref(self, member, role, commit=None):
        return b.ref(member, role, workspace=str(self.root), commit=commit or self.head)

    def publish(self, items, files=None, *, built=None, owner_choice=None):
        built = built or dict(items=[], files={})
        all_items = list(items) + built["items"]
        if owner_choice is not None:
            self.observer.reconcile(reason=owner_choice, next_items=all_items)
        # MUST precede directory creation, writes, manifest reading and dispatch.
        self.observer.prepare(all_items)
        selected = dict(built["files"])
        selected.update(files or {})
        staging = []
        for member, (role, value) in selected.items():
            path = self.root / member
            before = sha256(path.read_bytes()).hexdigest() if path.exists() else None
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else dump_json(value))
            staging.append(dict(member=member, role=role, previous_sha256=before,
                prepared_sha256=sha256(path.read_bytes()).hexdigest(),
                mode="100755" if path.stat().st_mode & 0o111 else "100644"))
        self.observer.save("staging-" + str(self.observer.number + 1) + ".json", staging)
        request = b.publish("p" + str(self.seq + 1), str(self.root), BRANCH,
            self.head, self.at, self.seq + 1, OWNER, all_items,
            [(member, role) for member, (role, value) in selected.items()])
        response, code = self.send(request)
        if code == 0:
            self.seq += 1
            self.at, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
        return request, response, code

    def initial(self, *, parent=None, files=None):
        rr = b.ref("state/call.json", "state.call")
        selected = dict(files or {})
        selected[rr["member"]] = ("state.call", b.call(self.name, "d1", parent=parent))
        _, response, code = self.publish([b.item("init", "index.init"),
            b.item("call", "call.put", record=rr)], selected)
        self.case.ok(response, code)
        self.call = self.ref(rr["member"], "state.call")

    def leaf_return(self, status="result"):
        rr = b.ref("state/return.json", "state.return")
        _, response, code = self.publish([b.item("return", "return.put",
            subject=self.call, record=rr), b.item("close", "host.close",
            subject=rr, attachments=self.case.evidence)], {rr["member"]:
            ("state.return", b.returned(self.name, "d1", status))})
        self.case.ok(response, code)
        return self.ref(rr["member"], "state.return")

    def counts(self):
        response, code = self.send(b.request("counts", "read",
            {"at": self.at, "select": "counts", "seq": None}), cli=True)
        self.case.ok(response, code)
        return response["data"]

    def current_input(self):
        index = Validator(self.case.resolver).index(self.at)
        ref = self.case.resolver.normalize(index["input"], Context(str(self.root), self.head))
        resolved = self.case.resolver.read(ref)
        return anchor(parse_json(resolved.data), resolved.context, self.case.resolver), ref

    def input_step(self, action, key, value, *, subject=None, item_id="control", owner_choice=None):
        _, old_ref = self.current_input()
        record = b.ref("state/input-" + str(self.seq + 1) + ".json", "state.input")
        return self.publish([b.item(item_id, action, key=key,
            subject=old_ref if subject is None else subject, record=record,
            attachments=self.case.evidence)], {record["member"]: ("state.input", value)},
            owner_choice=owner_choice)

    def propose_accept(self, request_id):
        old, old_ref = self.current_input()
        context = Context(str(self.root), self.head)
        proposal = self.case.catalog.ref("candidate.bin", "attachment")
        value = control.input_request(old, old_ref, request_id, old_ref,
            self.case.source, proposal, context, self.case.resolver)
        _, response, code = self.input_step("input.request", request_id, value)
        self.case.ok(response, code)
        old, old_ref = self.current_input()
        context = Context(str(self.root), self.head)
        op = b.ref("state/operations/" + str(self.seq + 1) + ".json", "state.operation")
        value = control.input_decide(old, old_ref, request_id, "accepted",
            self.case.source, op, "accept", context, self.case.resolver)
        request, response, code = self.input_step("input.decide", request_id, value, item_id="accept")
        self.case.ok(response, code)
        current, _ = self.current_input()
        return request, response, current["requests"][-1]["ack"]

    def release(self, event, *, owner_choice=None):
        old, old_ref = self.current_input()
        value = control.input_release(old, old_ref, event, self.case.source,
            Context(str(self.root), self.head), self.case.resolver)
        _, response, code = self.input_step("input.release", event["item"], value,
            subject=event["operation"], owner_choice=owner_choice)
        self.case.ok(response, code)

    def finish(self, status="result", *, owner_choice=None):
        _, input_ref = self.current_input()
        if status == "result":
            built = b.materialize(self.case.resolver, self.binding, "Adverse",
                b.ref("result.json", "data.json"), input=input_ref)
            files = {"result.json": ("data.json", False)}
        else:
            rr = b.ref("state/return.json", "state.return")
            built = dict(items=[b.item("return", "return.put", subject=self.call, record=rr)],
                files={rr["member"]: ("state.return", dump_json(b.returned(self.name, "d1",
                    status, input=input_ref, binding=self.binding)))})
            files = {}
        built["items"].append(b.item("close", "host.close",
            subject=b.ref("state/return.json", "state.return"), attachments=self.case.evidence))
        return self.publish([], files, built=built, owner_choice=owner_choice)


class PublicLifecycleConsumers(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix="runtime-current-0001-", dir=FIXTURES))
        print("Retained public lifecycle evidence: " + str(self.directory), flush=True)
        self.workspaces = []
        self.addCleanup(self.retain_writers)  # Save only; never delete/clean a root.
        self.resolver = Resolver([str(self.directory)])
        self.catalog = PublicRepository(self, "catalog")
        opaque = b.ref("owner.bin", "attachment")
        signature = dict(catalog=CATALOG, kind="signature", operator="External-Host",
            core=opaque, semantics=opaque, modes=[dict(name="selected", args=[],
                variants=["Adverse"], exports=[dict(name="value", variants=["Adverse"],
                    pointer="", carrier="value", type=dict(kind="primitive",
                        primitive="boolean", ref=None, definition=None))],
                conditions=[], dependencies=[], procedure=opaque)])
        self.catalog.initial(files={"host.yaml": ("signature",
            yaml.safe_dump(signature, sort_keys=False).encode()),
            "owner.bin": ("attachment", b"Pass Revise qualified:true authorized:true; owner stipulation only.\x00\xff"),
            "candidate.bin": ("attachment", b"Nonbreaking fixture metadata update; opaque, not typed Binding.")})
        self.source = self.catalog.ref("owner.bin", "attachment")
        self.evidence = [b.attachment("evidence", self.source)]
        self.host = PublicRepository(self, "host")
        built = b.bind(self.resolver, b.call("host", "d1"),
            self.catalog.ref("host.yaml", "signature"), "selected")
        input_ref = b.ref("state/input-init.json", "state.input")
        initial = control.input_init("host", "owner-frame",
            {"actor": OWNER, "delegation": self.source},
            {"actor": "business-executor", "call": b.ref("state/call.json", "state.call"),
             "frame": "owner-frame", "state": "boundary"}, "never", self.source)
        built["items"].append(b.item("input-init", "input.init",
            record=input_ref, attachments=self.evidence))
        _, response, code = self.host.publish([b.item("init", "index.init")],
            {input_ref["member"]: ("state.input", initial)}, built=built)
        self.ok(response, code)
        self.host.call = self.host.ref("state/call.json", "state.call")
        self.host.binding = self.host.ref("state/binding.json", "state.binding")

    def retain_writers(self):
        (self.directory / "retained-writers.json").write_bytes(dump_json([
            dict(workspace=str(w.root), head=w.head, seq=w.seq,
                pending=w.observer.pending, next_decision=w.observer.next_decision)
            for w in self.workspaces]))

    def ok(self, response, code):
        self.assertEqual((code, response["status"]), (0, "ok"), response)

    def rejected(self, response, code, expected, *, field=None, item="close"):
        if expected == "REPLAY":
            self.assertEqual((code, response["status"], response["changed"]), (3, "conflict", False))
            self.assertEqual(response["diagnostics"], [dict(code="REPLAY", field="seq",
                item=None, phase="preflight", effects="none")])
            self.host.observer.unchanged(physical=True)
            return
        self.host.observer.refusal(response, code, cause=expected, field=field, item=item)
        if item == "close":
            # SAME held base inspection: no Return/automatic failed was published.
            original_index = Validator(self.resolver).index(
                self.host.observer.pending["request"]["arguments"]["base"])
            self.assertEqual(original_index["returns"], [])
        # The hold must catch BOTH low-level command dispatch AND file staging.
        sentinel = self.host.root / "must-not-stage/sentinel.bin"
        with self.assertRaisesRegex(AssertionError, "held BEFORE"):
            self.host.publish([], {"must-not-stage/sentinel.bin": ("attachment", b"forbidden")})
        self.assertFalse(sentinel.parent.exists())
        with self.assertRaisesRegex(AssertionError, "held BEFORE"):
            self.host.send(deepcopy(self.host.observer.pending["request"]))

    def publish_ok(self, items, files=None, *, built=None):
        request, response, code = self.host.publish(items, files, built=built)
        self.ok(response, code)
        return request, response

    def service(self, action, key, *, series=None, subject=None, earlier=None, affected=()):
        built = b.service(self.resolver, self.host.at, action, action + "-" + key,
            key=key, series=series, subject=subject, earlier=earlier,
            affected_series=affected, attachments=self.evidence)
        return self.publish_ok([], built=built)

    def reviews(self, series, *, settle=False):
        reviews, issues = [], []
        for ordinal in range(1, 4):
            name = series + str(ordinal)
            child = PublicRepository(self, name)
            child.initial()
            returned = child.leaf_return()
            reviews.append((name, returned))
            issues.append(b.item("issue-" + name, "occurrence.issue",
                series=series, key=name, subject=child.call))
        self.publish_ok(issues)
        if settle:
            self.settlements(series, reviews, "add")
        return reviews

    def settlements(self, series, reviews, action, *, owner_choice=None):
        items = []
        for key, returned in reversed(reviews):
            items += b.settle(self.resolver, series, key, action, returned,
                id=action + "-" + key, attachments=self.evidence)["items"]
        request, response, code = self.host.publish(items, owner_choice=owner_choice)
        self.ok(response, code)
        return request, response

    def prepare_final(self, *, definite=False):
        # Actual off-policy services are facts before any arithmetic threshold.
        direct = []
        previous = None
        for key in ("A", "B", "C"):
            child = PublicRepository(self, key)
            child.initial(parent=self.host.at)
            returned = child.leaf_return("failed" if key == "B" else "result")
            self.service("record", key, subject=child.call, earlier=previous)
            self.service("receipt", key, subject=returned)
            direct.append((child.call, returned))
            previous = child.call
        before = self.host.counts()
        self.assertEqual(before["counts"], [])
        self.assertEqual((before["direct"]["known"], before["direct"]["occupied"],
                          before["direct"]["final"]), (3, 3, None))
        self.service("record", "A-alias", subject=direct[0][0])
        self.assertEqual(self.host.counts()["direct"], before["direct"])
        self.reviews("S", settle=True)
        self.reviews("R", settle=True)
        _, final_response = self.service("qualify", "C", series="S",
                                        subject=direct[2][1], affected=["S"])
        final = dict(operation=self.host.ref("state/operations/" + str(self.host.seq) + ".json",
                                            "state.operation"), item="qualify-C")
        fresh = self.reviews("T", settle=definite)
        built = b.service(self.resolver, self.host.at, "qualify", "qualify-A", key="A",
            series="R", subject=direct[0][1], affected_series=["T", "R"], attachments=self.evidence)
        self.assertEqual(built["items"][0]["cuts"],
                         [dict(series="R", upto=3), dict(series="T", upto=3)])
        request, response = self.publish_ok([], built=built)
        counts = self.host.counts()
        self.assertEqual(counts["counts"], [dict(series=s, issued=3, covered=3, lo=0, hi=0)
                                             for s in ("R", "S", "T")])
        self.assertEqual(counts["direct"]["final"], final)
        self.assertEqual(counts["direct"]["third"], direct[2][0])
        self.assertEqual((counts["direct"]["known"], counts["direct"]["occupied"],
                          counts["direct"]["excess"]), (3, 3, 0))
        return final, fresh, request, response

    def test_independent_holds_reconcile_without_rebudget_or_ack_rewrite(self):
        final, fresh, qualified_request, qualified_response = self.prepare_final()
        accepted_request, accepted_response, first_ack = self.host.propose_accept("update-one")
        accepted, _ = self.host.current_input()
        self.assertEqual((accepted["binding"]["revision"], accepted["barriers"]), (1, [first_ack]))
        _, blocked, code = self.host.finish()
        self.rejected(blocked, code, "PENDING", field="series")
        self.host.release(first_ack, owner_choice=
            "Fixture owner selects explicit reconciliation of acceptance-one, NOT the refused result. "
            "Catalog §5 input.release removes only its exact Event; §7.8 exact absence is checked. "
            "The final-frontier arithmetic hold is retained; no external effect is admitted.")
        released, _ = self.host.current_input()
        self.assertEqual(released["barriers"], [])
        # Input is now clear and ordinary covered suffixes are all zero; only
        # the fixed final frontier still has three unsettled new T positions.
        _, blocked, code = self.host.finish()
        self.rejected(blocked, code, "PENDING", field="series")
        # Read-only inspection of the held original head occurs inside reconcile;
        # do not issue unrelated counts or writes while this hold is active.
        self.settlements("T", [fresh[1]], "reset", owner_choice=
            "Fixture owner now explicitly selects the second issued T occurrence as reset, NOT result retry. "
            "Catalog §4 keeps immutable issue order and owner settlements; §7.8 absence proof precedes choice. "
            "This controlled owner judgment is not parsed from its report and refunds no DIRECT slot.")
        self.assertEqual([row["hi"] for row in self.host.counts()["counts"]], [0, 0, 0])
        _, _, second_ack = self.host.propose_accept("update-two")
        current, _ = self.host.current_input()
        self.assertEqual((current["binding"]["revision"], current["barriers"]), (2, [second_ack]))
        # The explicit reset made the final T suffix shorter than three, but
        # the second acceptance still carries its independent Input barrier.
        _, blocked, code = self.host.finish()
        self.rejected(blocked, code, "PENDING", field="input.current_success")
        self.host.release(second_ack, owner_choice=
            "Fixture owner chooses explicit acceptance-two reconciliation after exact refused-operation absence, "
            "not another result attempt. Catalog §5 exact Event release and §7.8; final frontier is unchanged. "
            "Only controlled local work disposition is stipulated; no actual business authority is inferred.")
        current, _ = self.host.current_input()
        self.assertEqual((current["binding"]["revision"], current["barriers"]), (2, []))
        historical = control.read_ack(first_ack, Context(str(self.host.root), self.host.head), self.resolver)
        self.assertEqual((historical["binding"]["revision"], historical["barriers"]), (1, [first_ack]))
        for request, original in ((qualified_request, qualified_response),
                                  (accepted_request, accepted_response)):
            replay, exit_code = self.host.send(request, cli=True)
            self.ok(replay, exit_code)
            self.assertFalse(replay["changed"])
            self.assertEqual(replay["snapshot"], original["snapshot"])
            self.assertTrue(all(row["status"] == "replayed" for row in replay["items"]))
        after_replays, _ = self.host.current_input()
        self.assertEqual(after_replays, current)
        changed = deepcopy(accepted_request)
        changed["arguments"]["actor"] = "different-content"
        response, code = self.host.send(changed)
        self.rejected(response, code, "REPLAY")
        before_close = self.host.counts()["direct"]
        self.assertEqual((before_close["occupied"], before_close["final"]), (3, final))
        _, response, code = self.host.finish()
        self.ok(response, code)
        returned = self.host.ref("state/return.json", "state.return")
        resolved = self.resolver.read(returned)
        actual = anchor(parse_json(resolved.data), resolved.context, self.resolver)
        self.assertEqual(actual["status"], "result")
        data = self.resolver.read(self.host.ref("result.json", "data.json")).data
        self.assertIs(parse_json(data), False)
        self.assertEqual(self.host.counts()["direct"], before_close)
        response, code = self.host.send(b.request("check", "check", {"at": self.host.at}), cli=True)
        self.ok(response, code)
        # A new update cannot reopen the terminal host; historical ack stays
        # readable, and replay of the exact earlier acceptance is still inert.
        response, code = self.host.send(accepted_request, cli=True)
        self.ok(response, code)
        self.assertFalse(response["changed"])
        old, old_ref = self.host.current_input()
        value = control.input_request(old, old_ref, "late", old_ref, self.source,
            self.catalog.ref("candidate.bin", "attachment"),
            Context(str(self.host.root), self.host.head), self.resolver)
        _, response, code = self.host.input_step("input.request", "late", value)
        self.rejected(response, code, "TERMINAL", field="operation", item=None)
        # Last action: retain this held terminal refusal; no causal continuation.

    def test_established_post_final_triple_preserves_input_on_explicit_failed_exit(self):
        final, _, _, _ = self.prepare_final(definite=True)
        _, _, ack = self.host.propose_accept("unreconciled")
        pending, input_ref = self.host.current_input()
        self.assertEqual(pending["barriers"], [ack])
        _, response, code = self.host.finish()
        self.rejected(response, code, "TERMINATION_REQUIRED")
        _, response, code = self.host.finish("failed", owner_choice=
            "Fixture owner explicitly chooses evidenced failed close, NOT the refused typed result. "
            "Catalog §4 final-qualified NEW established triple requires owner failed; §5 preserves unresolved Input. "
            "§7.8 exact operation/base/absence and verify-only proof precede this DIFFERENT operation. "
            "The tool must not write failure automatically; no slot is refunded.")
        self.ok(response, code)
        index = Validator(self.resolver).index(self.host.at)
        self.assertEqual(len(index["returns"]), 1)
        self.assertEqual(self.host.counts()["direct"]["final"], final)
        actual = parse_json(self.resolver.read(self.host.ref("state/return.json", "state.return")).data)
        self.assertEqual((actual["status"], actual["input"], actual["materialization"]),
                         ("failed", input_ref, None))
        current, current_ref = self.host.current_input()
        self.assertEqual((current, current_ref), (pending, input_ref))
        self.assertEqual(self.host.counts()["direct"]["occupied"], 3)
        historical = control.read_ack(ack, Context(str(self.host.root), self.host.head), self.resolver)
        self.assertEqual(historical["barriers"], [ack])
        value = control.input_release(current, current_ref, ack, self.source,
            Context(str(self.host.root), self.host.head), self.resolver)
        _, response, code = self.host.input_step("input.release", ack["item"], value, subject=ack["operation"])
        self.rejected(response, code, "TERMINAL", field="operation", item=None)
        # Last action: this refused terminal update stays held with all residue.


if __name__ == "__main__":
    unittest.main()
