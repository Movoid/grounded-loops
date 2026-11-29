"""Source-grounded E1–E4 regressions through actual command/storage consumers.

No checker stubs, historical fixtures or duplicated validation oracle. The one
storage-only constructor represents an already persisted canonical publication
with an invalid selected join; it uses actual derivation, prepare and branch CAS.
Run unchanged against baseline and candidate with unittest discovery.
"""
import copy
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))
from loopstate import builders as b, input_control as control
from loopstate.cli import run
from loopstate.codec import dump_json, parse_json
from loopstate.commands import Commands
from loopstate.gitstore import GitStore
from loopstate.refs import Context, Resolver
from loopstate.publication import snapshot
# Isolated Python omits the script directory; keep the shared TEST helper
# reachable for direct -I -B invocation as well as unittest discovery.
sys.path.insert(0, str(ROOT / "tests"))
from test_state_runtime import PublicationObservation

FIXTURES = ROOT / "tests/fixtures/state-runtime-repairs/runs"
BRANCH = "refs/heads/loop-state"
CATALOG = "loop-state/unified-draft-2"


class Workspace:
    def __init__(self, case, name, parent=None):
        self.case, self.name = case, name
        self.path = case.root / name
        self.path.mkdir()
        self.observation = PublicationObservation(case, self.path, case.root / (name + "-evidence"),
                                                  [str(case.root)])
        self.head = self.at = None
        self.seq = 0
        response, code = self.invoke(b.request("init-" + name, "workspace.init",
                                              {"workspace": str(self.path)}))
        case.assertEqual((code, response["status"]), (0, "ok"), response)
        self.parent = parent

    def invoke(self, request):
        response, code = self.observation.invoke(request)
        self.case.log(dict(workspace=str(self.path), request=request, response=response, exit=code))
        return response, code

    def publish(self, items, records, *, storage_only=False):
        self.observation.prepare()
        for member, (_, value) in records.items():
            target = self.path / member
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(value if isinstance(value, bytes) else dump_json(value))
        request = b.publish(self.name + "-" + str(self.seq + 1), str(self.path),
                            BRANCH, self.head, self.at, self.seq + 1, "stipulated-owner",
                            items, [(m, role) for m, (role, _) in records.items()])
        self.last_request = copy.deepcopy(request)
        if storage_only:
            # This constructs records, not their expected validity. Canonical
            # membership is real; selected recursive validity is the subject.
            args = request["arguments"]
            operation = dict(catalog=CATALOG, kind="operation", invocation=self.name,
                seq=args["seq"], actor=args["actor"], base=args["base"],
                previous_head=args["expected_head"], branch=args["branch"],
                request_hash=sha256(dump_json({"command": "publish", "arguments": args})).hexdigest(),
                items=args["items"], members=args["members"], attachments=args["attachments"])
            commands = Commands(str(self.path), [str(self.case.root)])
            self.case.assertIsNone(self.at)
            index = commands._derive_index(None, None, operation)
            files = {m: (self.path / m).read_bytes() for m in records}
            files.update({"state/index.json": dump_json(index),
                          "state/operations/1.json": dump_json(operation)})
            store = GitStore(str(self.path), BRANCH)
            commit = store.prepare(None, files, self.name, 1, operation["request_hash"],
                                   modes={m["member"]: m["mode"] for m in args["members"]})
            store.commit_prepared(None, commit)
            self.seq, self.head = 1, commit
            self.at = snapshot(Context(str(self.path), commit), "state/index.json", "state.index")
            self.case.log(dict(workspace=str(self.path), storage_only=request, snapshot=self.at))
            return None, None
        response, code = self.invoke(request)
        if code == 0:
            self.seq += 1
            self.at, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
        return response, code

    def thin(self):
        response, code = self.publish([b.item("index", "index.init"),
            b.item("call", "call.put", record=b.ref("state/call.json", "state.call"))],
            {"state/call.json": ("state.call", b.call(self.name, "d1", parent=self.parent))})
        self.case.assertEqual(code, 0, response)
        return self.ref("state/call.json", "state.call")

    def ref(self, member, role, commit=None):
        return b.ref(member, role, workspace=str(self.path), commit=commit or self.head)

    def check(self, at):
        return self.invoke(b.request("check", "check", {"at": at}))

    def counts(self):
        return self.invoke(b.request("counts", "read", {"at": self.at, "select": "counts", "seq": None}))

    def same_tree_copy(self):
        store = GitStore(str(self.path), BRANCH)
        tree = store.commit_bytes(self.head).splitlines()[0].split()[1].decode("ascii")
        copied = store._git(["commit-tree", "--no-gpg-sign", tree, "-p", self.head,
                             "-m", "same bytes without a new Operation"], write=True).decode().strip()
        self.case.assertEqual(store.tree(self.head), store.tree(copied))
        self.case.log(dict(workspace=str(self.path), canonical=self.head, same_tree_copy=copied))
        return copied


def declaration():
    return dict(kind="primitive", primitive="json", ref=None, definition=None)


def typed_records(workspace, *, source=None, value=0, provider=None, active=None, result=True):
    call_ref, bind_ref = b.ref("state/call.json", "state.call"), b.ref("state/binding.json", "state.binding")
    return_ref, mat_ref = b.ref("state/return.json", "state.return"), b.ref("state/materialization.json", "state.materialization")
    opaque = b.ref("opaque.bin", "attachment")
    args, values, providers, dependencies, conditions, activations = [], [], [], [], [], []
    if source is not None:
        args = [dict(name="value", required=True, carrier="value", type=declaration())]
        values = [dict(name="value", origin="export", source=source, export="value",
                       materialized=b.ref("received.json", "data.json"))]
    if provider is not None:
        providers = [dict(dependency="selected", selection="use", entry=provider[0], mode="run", binding=provider[1])]
        dependencies = [dict(id="selected", strength="required", activation="gate" if active is not None else None,
            use=dict(kind="loop", name=None, mode=None, slot="selected", ref=None))]
        if active is not None:
            conditions = [dict(name="gate", materials=[], semantics=opaque)]
            activations = [dict(condition="gate", subject=bind_ref, observation=active, basis=opaque)]
    mode = dict(name="run", args=args, variants=["Adverse"],
        exports=[dict(name="value", variants=["Adverse"], pointer="/value", carrier="value", type=declaration())],
        conditions=conditions, dependencies=dependencies, procedure=opaque)
    signature = dict(catalog=CATALOG, kind="signature", operator=workspace.name,
                     core=opaque, semantics=opaque, modes=[mode])
    binding = dict(catalog=CATALOG, kind="binding", invocation=workspace.name, previous=None,
        call=call_ref, signature=b.ref("signature.json", "signature"), mode="run", args=values,
        activations=activations, providers=providers, attachments=[])
    records = {"state/call.json": ("state.call", b.call(workspace.name, "d1", parent=workspace.parent, binding=bind_ref)),
               "state/binding.json": ("state.binding", binding),
               "signature.json": ("signature", signature), "opaque.bin": ("attachment", b"not JSON: {authority: true}\xff")}
    items = [b.item("index", "index.init"), b.item("call", "call.put", record=call_ref),
             b.item("bind", "binding.put", subject=call_ref, record=bind_ref)]
    if source is not None:
        records["received.json"] = ("data.json", value)
    if result:
        records.update({"state/return.json": ("state.return", b.returned(workspace.name, "d1", "result", binding=bind_ref, materialization=mat_ref)),
            "state/materialization.json": ("state.materialization", dict(catalog=CATALOG, kind="materialization", invocation=workspace.name,
                binding=bind_ref, returned=return_ref, variant="Adverse", data=b.ref("data.json", "data.json"), attachments=[])),
            "data.json": ("data.json", {"value": value})})
        items += [b.item("returned", "return.put", subject=call_ref, record=return_ref),
                  b.item("materialized", "materialization.put", subject=return_ref, record=mat_ref),
                  b.item("close", "host.close", subject=return_ref)]
    return items, records


class RuntimeRepairs(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=FIXTURES))
        self.events = []
        (self.root / "fixture.json").write_bytes(dump_json({"case": self.id(), "workspace": str(self.root)}))

    def log(self, event):
        self.events.append(event)
        (self.root / "journal.json").write_bytes(dump_json(self.events))

    def workspace(self, name="host", parent=None):
        return Workspace(self, name, parent)

    def producer(self):
        producer = self.workspace("producer")
        response, code = producer.publish(*typed_records(producer))
        self.assertEqual(code, 0, response)
        return producer

    def prepared_rejected(self, response, code, workspace, *, field, item, cause="JOIN"):
        workspace.observation.partial(response, code, cause=cause, field=field, item=item)
        self.assertEqual(workspace.observation.pending["request"], workspace.last_request)
        self.assertEqual(GitStore(str(workspace.path), BRANCH).inspect()["head"], workspace.head)

    def test_canonical_zero_adverse_selected_producer_and_exact_replay(self):
        producer = self.producer()
        source = producer.ref("state/materialization.json", "state.materialization")
        self.assertEqual(producer.check(source)[1], 0)
        receiver = self.workspace("receiver")
        response, code = receiver.publish(*typed_records(receiver, source=source))
        self.assertEqual(code, 0, response)
        self.assertEqual(receiver.check(receiver.at)[1], 0)
        replayed, code = receiver.invoke(receiver.last_request)
        self.assertEqual((code, replayed["changed"], replayed["snapshot"]), (0, False, receiver.at), replayed)

    def test_same_tree_producer_rejected_before_consumer_cas(self):
        producer = self.producer()
        copied = producer.same_tree_copy()
        source = producer.ref("state/materialization.json", "state.materialization", copied)
        direct, code = producer.check(source)
        producer.observation.known_none(direct, code, exit=2, cause="JOIN", field="operation.previous_head")
        receiver = self.workspace("receiver")
        response, code = receiver.publish(*typed_records(receiver, source=source))
        self.prepared_rejected(response, code, receiver, field="binding.args.value.source.operation.previous_head", item="bind")

    def test_persisted_consumer_checks_reject_recursive_copy_behind_binding_and_materialization(self):
        producer = self.producer()
        source = producer.ref("state/materialization.json", "state.materialization", producer.same_tree_copy())
        receiver = self.workspace("receiver")
        receiver.publish(*typed_records(receiver, source=source), storage_only=True)
        for at in [receiver.ref("state/binding.json", "state.binding"),
                   receiver.ref("state/materialization.json", "state.materialization"), receiver.at]:
            with self.subTest(role=at["receivingrole"]):
                response, code = receiver.check(at)
                prefix = {"state.binding": "binding.args.value.source.",
                          "state.materialization": "materialization.binding.args.value.source.",
                          "state.index": "binding.args.value.source."}[at["receivingrole"]]
                receiver.observation.known_none(response, code, exit=2, cause="JOIN",
                    field=prefix + "operation.previous_head", item="bind" if at["receivingrole"] == "state.index" else None)

    def test_selected_provider_canonical_membership_is_recursive_but_inactive_edge_is_not_consumed(self):
        provider = self.workspace("provider")
        response, code = provider.publish(*typed_records(provider, result=False))
        self.assertEqual(code, 0, response)
        copied = provider.same_tree_copy()
        selected = (provider.ref("signature.json", "signature", copied),
                    provider.ref("state/binding.json", "state.binding", copied))
        inactive = self.workspace("inactive")
        response, code = inactive.publish(*typed_records(inactive, provider=selected, active="false"))
        self.assertEqual(code, 0, response)
        self.assertEqual(inactive.check(inactive.at)[1], 0)
        active = self.workspace("active")
        response, code = active.publish(*typed_records(active, provider=selected, active="true"))
        self.prepared_rejected(response, code, active, field="binding.providers.selected.binding.operation.previous_head", item="bind")

    def test_wrong_selected_value_still_rejects_without_coercing_zero(self):
        producer = self.producer()
        receiver = self.workspace("receiver")
        response, code = receiver.publish(*typed_records(receiver,
            source=producer.ref("state/materialization.json", "state.materialization"), value=1))
        self.prepared_rejected(response, code, receiver, field="binding.args.value.materialized", item="bind")

    def test_local_index_read_check_counts_and_replay_do_not_reopen_historical_child(self):
        parent = self.workspace()
        call = parent.thin()
        child = self.workspace("child", parent.at)
        child.thin()
        response, code = parent.publish([b.item("link", "child.link", record=child.at)], {})
        self.assertEqual(code, 0, response)
        linked, request = copy.deepcopy(parent.at), copy.deepcopy(parent.last_request)
        moved = self.root / "child-unavailable"
        child.path.rename(moved)
        try:
            for query in [b.request("refs", "read", {"at": linked, "select": "refs", "seq": None}),
                          b.request("check", "check", {"at": linked}),
                          b.request("counts", "read", {"at": linked, "select": "counts", "seq": None}), request]:
                response, code = parent.invoke(query)
                self.assertEqual((code, response["changed"]), (0, False), response)
            missing = dict(child.at, fullcommit="a" * 40)
            response, code = parent.publish([b.item("replace", "child.link", subject=child.at, record=missing)], {})
            self.prepared_rejected(response, code, parent, cause="REPO_BOUNDARY", field="workspace", item="replace")
            returned = b.ref("state/return.json", "state.return")
            completion_items = [b.item("returned", "return.put", subject=call, record=returned),
                                b.item("close", "host.close", subject=returned)]
            parent.observation.reconcile(reason="Fixture owner chooses unrelated direct leaf completion; it makes no child fulfillment claim",
                                         next_actions=["return.put", "host.close"], next_items=completion_items)
            response, code = parent.publish(completion_items,
                {returned["member"]: ("state.return", b.returned("host", "d1", "result"))})
            self.assertEqual(code, 0, response)
            self.assertEqual(parent.check(linked)[1], 0)
        finally:
            moved.rename(child.path)

    def test_new_child_edge_still_requires_a_canonical_actual_cut(self):
        parent = self.workspace()
        parent.thin()
        child = self.workspace("child", parent.at)
        child.thin()
        bad = dict(child.at, fullcommit=child.same_tree_copy())
        response, code = parent.publish([b.item("bad-link", "child.link", record=bad)], {})
        self.prepared_rejected(response, code, parent, field="operation.previous_head", item="bad-link")

    def evidence(self, member="evidence.bin"):
        return [b.attachment("evidence", b.ref(member, "attachment"))]

    def test_incomplete_counts_retain_data_and_snapshot_with_pending_in_command_and_cli(self):
        host = self.workspace()
        host.thin()
        self.assertEqual(host.counts()[1], 0)
        response, code = host.publish([b.item("gap", "service.record", key="unknown-issue", attachments=self.evidence())],
                                      {"evidence.bin": ("attachment", b"Unknown actual identity, not a failed service.\xff")})
        self.assertEqual(code, 0, response)
        request = b.request("counts", "read", {"at": host.at, "select": "counts", "seq": None})
        expected = dict(known=0, occupied=0, excess=0, unresolved=1, order="unknown", third=None, final=None)
        direct = Commands(str(host.path), [str(self.root)]).execute(request)
        response, code = host.invoke(request)
        self.assertEqual(response, direct)
        self.assertEqual((code, response["status"]), (3, "conflict"), response)
        self.assertEqual(response["data"]["direct"], expected)
        self.assertEqual(response["data"]["counts"], [])
        self.assertEqual(response["snapshot"], host.at)
        self.assertEqual(response["diagnostics"][0]["code"], "PENDING")
        self.assertIs(response["changed"], False)
        cli, code = host.invoke(request)
        self.assertEqual(code, 3, cli)
        self.assertEqual(cli, response)
        self.assertEqual(GitStore(str(host.path), BRANCH).inspect()["head"], host.head)
        response, code = host.publish([b.item("dismiss", "service.dismiss", key="unknown-issue", attachments=self.evidence())], {})
        self.assertEqual(code, 0, response)
        response, code = host.counts()
        self.assertEqual((code, response["status"], response["data"]["direct"]["order"]), (0, "ok", "known"), response)

    def test_ambiguous_known_service_order_counts_are_pending_until_actual_order_record(self):
        host = self.workspace()
        host.thin()
        first, second = self.workspace("first", host.at), self.workspace("second", host.at)
        first_call, second_call = first.thin(), second.thin()
        response, code = host.publish([
            b.item("a", "service.record", key="a", subject=first_call, attachments=self.evidence()),
            b.item("b", "service.record", key="b", subject=second_call, attachments=self.evidence())],
            {"evidence.bin": ("attachment", b"Actual independent issues; order not yet established.")})
        self.assertEqual(code, 0, response)
        response, code = host.counts()
        self.assertEqual((code, response["status"]), (3, "conflict"), response)
        self.assertEqual(response["data"]["direct"], dict(known=2, occupied=2, excess=0, unresolved=0, order="unknown", third=None, final=None))
        self.assertEqual(response["diagnostics"][0]["code"], "PENDING")
        response, code = host.publish([b.item("order", "service.order", key="b", subject=second_call, record=first_call, attachments=self.evidence())], {})
        self.assertEqual(code, 0, response)
        response, code = host.counts()
        self.assertEqual((code, response["data"]["direct"]["known"], response["data"]["direct"]["order"]), (0, 2, "known"), response)

    def input_records(self, host, call, state="never"):
        evidence = b.ref("input-evidence.bin", "attachment")
        value = control.input_init(host.name, "owner-frame",
            {"actor": "stipulated-owner", "delegation": evidence},
            {"actor": "business-executor", "call": call, "frame": "owner-frame", "state": "boundary"},
            state, evidence)
        ref = b.ref("state/input.json", "state.input")
        item = b.item("input-init", "input.init", record=ref, attachments=[b.attachment("evidence", evidence)])
        return ref, item, {ref["member"]: ("state.input", value), evidence["member"]: ("attachment", b"Owner supplied registration, not machine authority.")}

    def test_deferred_return_input_mismatch_keeps_return_item(self):
        host = self.workspace()
        call = host.thin()
        _, item, records = self.input_records(host, call)
        self.assertEqual(host.publish([item], records)[1], 0)
        returned = b.ref("state/checkpoint.json", "state.return")
        response, code = host.publish([b.item("bad-input", "return.put", subject=call, record=returned)],
            {returned["member"]: ("state.return", b.returned("host", "d1", "checkpoint"))})
        self.prepared_rejected(response, code, host, field="return.input", item="bad-input")

    def test_same_bundle_forward_input_ref_remains_valid(self):
        host = self.workspace()
        call = host.thin()
        input_ref, item, records = self.input_records(host, call)
        returned = b.ref("state/checkpoint.json", "state.return")
        records[returned["member"]] = ("state.return", b.returned("host", "d1", "checkpoint", input=input_ref))
        response, code = host.publish([b.item("forward", "return.put", subject=call, record=returned), item], records)
        self.assertEqual(code, 0, response)
        self.assertEqual(host.check(host.at)[1], 0)

    def test_deferred_missing_registered_binding_keeps_call_item(self):
        host = self.workspace()
        ref = b.ref("state/call.json", "state.call")
        response, code = host.publish([b.item("index", "index.init"), b.item("unjoined-call", "call.put", record=ref)],
            {ref["member"]: ("state.call", b.call("host", "d1", binding=b.ref("state/absent.json", "state.binding")))})
        self.prepared_rejected(response, code, host, field="call.registered_binding", item="unjoined-call")

    def test_deferred_missing_registered_materialization_keeps_return_item(self):
        host = self.workspace()
        self.assertEqual(host.publish(*typed_records(host, result=False))[1], 0)
        returned = b.ref("state/return.json", "state.return")
        response, code = host.publish([b.item("unjoined-return", "return.put", subject=host.ref("state/call.json", "state.call"), record=returned),
            b.item("close", "host.close", subject=returned)], {returned["member"]: ("state.return", b.returned("host", "d1", "result",
                binding=host.ref("state/binding.json", "state.binding"), materialization=b.ref("state/absent.json", "state.materialization")))})
        self.prepared_rejected(response, code, host, field="return.registered_materialization", item="unjoined-return")

    def test_final_return_without_close_keeps_originating_return_item(self):
        host = self.workspace()
        call = host.thin()
        returned = b.ref("state/return.json", "state.return")
        response, code = host.publish([b.item("final-without-close", "return.put", subject=call, record=returned)],
            {returned["member"]: ("state.return", b.returned("host", "d1", "failed"))})
        self.prepared_rejected(response, code, host, field="return.final_close", item="final-without-close")

    def test_current_input_success_guard_keeps_close_item(self):
        host = self.workspace()
        call = host.thin()
        _, item, records = self.input_records(host, call, "unknown")
        self.assertEqual(host.publish([item], records)[1], 0)
        returned = b.ref("state/return.json", "state.return")
        response, code = host.publish([b.item("returned", "return.put", subject=call, record=returned),
            b.item("held-close", "host.close", subject=returned)],
            {returned["member"]: ("state.return", b.returned("host", "d1", "result", input=host.ref("state/input.json", "state.input")))})
        self.prepared_rejected(response, code, host, cause="PENDING", field="input.current_success", item="held-close")


if __name__ == "__main__":
    unittest.main()
