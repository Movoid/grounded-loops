"""Actual public command -> immutable prepared candidate -> CAS consumer paths.

These tests stipulate business fulfillment, never infer authority from a Result.
Fixture writes stay in newly allocated repositories below this test workspace.
"""
import copy
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/composable-loops/scripts"
sys.path.insert(0, str(SCRIPTS))
from loopstate import builders as b
from loopstate.cli import run
from loopstate.codec import dump_json, parse_json
from loopstate.gitstore import GitStore
from loopstate.refs import Resolver
from loopstate.engine import Validator
from loopstate import input_control as control
from loopstate.refs import Context
from loopstate.publication import anchor

FIXTURES = ROOT / "tests/fixtures/state-runtime"
BRANCH = "refs/heads/loop-state"
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}


class PublicationObservation:
    """Actual caller observations, not another graph checker or recovery API.

    Every unknown publish stops preparation. Only exact pre-CAS nonpublication
    can be reconciled here for a recorded, different next fixture operation.
    Unknown CAS/reply items never satisfy that boundary.
    """
    def __init__(self, case, workspace, evidence, roots=None):
        self.case, self.workspace = case, Path(workspace)
        self.evidence = Path(evidence)
        self.evidence.mkdir(parents=True, exist_ok=False)
        self.roots = roots or [str(self.workspace)]
        self.number, self.pending, self.next_decision = 0, None, None
        self.payloads = set()
        self.save("fixture.json", dict(case=case.id(), workspace=str(self.workspace),
                                      scripts=str(SCRIPTS), read_roots=self.roots))

    def save(self, path, value):
        target = self.evidence / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(value if isinstance(value, bytes) else dump_json(value))

    def native(self, label):
        store = GitStore(str(self.workspace), BRANCH)
        gitdir = self.workspace / ".git"
        value = dict(head_ref=None, head=None, index_sha256=None, index_entries={},
                     tree={}, objects=[], private_indexes=[], reachable=0)
        if gitdir.exists():
            value["head_ref"], value["head"] = store._head()
            index = (gitdir / "index").read_bytes() if (gitdir / "index").exists() else b""
            value["index_sha256"] = sha256(index).hexdigest()
            self.save(label + "/index.bin", index)
            value["index_entries"] = {k: list(v) for k, v in store._index_entries().items()}
            if value["head"] is not None:
                value["tree"] = {k: list(v) for k, v in store.tree(value["head"]).items()}
                value["reachable"] = int(store._git(["rev-list", "--count", value["head"]]))
            value["objects"] = sorted(p.parent.name + p.name for p in
                (gitdir / "objects").glob("[0-9a-f][0-9a-f]/*") if p.is_file())
            for oid in value["objects"]:
                if oid not in self.payloads:
                    kind = store._git(["cat-file", "-t", oid]).decode().strip()
                    self.save("objects/" + oid + "." + kind, store._git(["cat-file", kind, oid]))
                    self.payloads.add(oid)
            for path in sorted((gitdir / "loopstate").glob("candidate-*/index")):
                relative = path.relative_to(gitdir).as_posix()
                value["private_indexes"].append(relative)
                self.save(label + "/" + relative, path.read_bytes())
        self.save(label + "/native.json", value)
        return value

    def prepare(self):
        self.case.assertIsNone(self.pending, "Unknown writer is stopped; reconcile before preparing a DIFFERENT operation")

    def invoke(self, request):
        return self.invoke_bytes(dump_json(request), request)

    def invoke_bytes(self, data, request=None):
        decision = None
        if request is not None and request["command"] == "publish":
            self.prepare()
            if self.next_decision is not None:
                decision = self.next_decision
                digest = sha256(dump_json({"command": "publish", "arguments": request["arguments"]})).hexdigest()
                self.case.assertNotEqual(digest, decision["rejected_hash"], "Do not replay the rejected operation")
                self.case.assertEqual([i["action"] for i in request["arguments"]["items"]], decision["next_actions"])
                self.case.assertEqual(request["arguments"]["expected_head"], decision["head"])
                self.case.assertEqual(request["arguments"]["seq"], decision["seq"])
                self.case.assertEqual(request["arguments"]["workspace"], decision["workspace"])
                if decision["next_items"] is not None:
                    self.case.assertEqual(request["arguments"]["items"], decision["next_items"])
                self.next_decision = None
        self.number += 1
        label = "%03d" % self.number
        before = self.native(label + "/before")
        argv = [sys.executable, "-I", "-B", str(SCRIPTS / "state.py"), "--workspace", str(self.workspace)]
        for root in self.roots:
            argv += ["--read-root", str(root)]
        self.save(label + "/stdin.json", data)
        process = subprocess.run(argv, input=data, capture_output=True, env=ENV, timeout=60)
        self.save(label + "/stdout.json", process.stdout)
        self.save(label + "/stderr.txt", process.stderr)
        self.save(label + "/process.json", dict(argv=argv, env=ENV, exit=process.returncode,
            stdin_sha256=sha256(data).hexdigest(), stdout_sha256=sha256(process.stdout).hexdigest(),
            stderr_sha256=sha256(process.stderr).hexdigest()))
        after = self.native(label + "/after")
        self.last = dict(label=label, request=request, before=before, after=after)
        self.case.assertEqual(process.stderr, b"")
        self.case.assertEqual(process.stdout.count(b"\n"), 1, process.stdout)
        response = parse_json(process.stdout)
        self.last.update(response=response, exit=process.returncode)
        if request is not None and request["command"] == "publish" and response["status"] == "unknown":
            self.pending = copy.deepcopy(self.last)
        if decision is not None:
            self.save(label + "/actual-different-operation.json", dict(decision=decision,
                request=request, request_hash=digest, exit=process.returncode, response=response))
        return response, process.returncode

    def unchanged(self, observation=None, *, physical=False):
        observation = observation or self.last
        for key in ("head_ref", "head", "index_sha256", "index_entries", "tree", "reachable"):
            self.case.assertEqual(observation["before"][key], observation["after"][key], key)
        if physical:
            self.case.assertEqual(observation["before"], observation["after"])

    def partial(self, response, code, *, cause, field, item):
        self.case.assertEqual((code, response["status"]), (4, "unknown"), response)
        self.case.assertIsNone(response["changed"], response)
        self.case.assertIsNone(response["snapshot"], response)
        self.case.assertEqual(response["diagnostics"], [dict(code=cause, field=field, item=item,
                                                           phase="verify", effects="partial")])
        self.case.assertEqual(response["items"], [dict(id=i["id"], status="not-published", refs=[])
            for i in self.last["request"]["arguments"]["items"]])
        self.unchanged()
        self.case.assertLess(set(self.last["before"]["objects"]), set(self.last["after"]["objects"]))
        self.case.assertLess(set(self.last["before"]["private_indexes"]), set(self.last["after"]["private_indexes"]))
        self.case.assertIsNotNone(self.pending)
        self.case.assertEqual(self.pending["request"], self.last["request"])
        self.case.assertEqual(self.pending["response"], response)
        if item is not None:
            self.case.assertEqual(sum(i["id"] == item for i in self.pending["request"]["arguments"]["items"]), 1)
        with self.case.assertRaises(AssertionError):
            self.prepare()  # Even preparation is held until an explicit decision.

    def known_none(self, response, code, *, exit, cause, field, item=None, phase="preflight"):
        self.case.assertEqual(code, exit, response)
        self.case.assertEqual(response["status"], "invalid" if exit == 2 else "conflict")
        self.case.assertIs(response["changed"], False, response)
        self.case.assertEqual(response["diagnostics"], [dict(code=cause, field=field, item=item,
                                                           phase=phase, effects="none")])
        if self.last["request"] is not None and self.last["request"]["command"] == "publish":
            self.case.assertEqual(response["items"], [dict(id=i["id"], status="not-published", refs=[])
                for i in self.last["request"]["arguments"]["items"]])
            self.case.assertIsNone(response["snapshot"])
        self.unchanged(physical=True)

    def reconcile(self, *, reason, next_actions, next_items=None):
        """Catalog §7.8 inspection plus explicit owner decision, NOT retry.

        Only this fixture owner chooses the next different operation. Partial
        storage residue stays retained; nothing grants semantic authority.
        """
        held = self.pending
        self.case.assertIsNotNone(held)
        response, request = held["response"], held["request"]
        self.case.assertTrue(reason)
        self.case.assertEqual(response["diagnostics"][0]["phase"], "verify")
        self.case.assertEqual(response["diagnostics"][0]["effects"], "partial")
        self.case.assertTrue(all(i["status"] == "not-published" for i in response["items"]))
        self.unchanged(held)
        args = request["arguments"]
        observed, code = self.invoke(b.request("reconcile-head", "workspace.inspect", {"workspace": str(self.workspace)}))
        self.case.assertEqual(code, 0, observed)
        self.case.assertEqual(observed["data"]["head"], args["expected_head"])
        self.case.assertEqual(observed["data"]["head_ref"], args["branch"])
        self.case.assertIsNotNone(args["base"], "Unborn refusal stops; no automatic bootstrap recovery")
        at = args["base"]
        current, code = self.invoke(b.request("reconcile-index", "check", {"at": at}))
        self.case.assertEqual(code, 0, current)
        self.case.assertEqual(current["snapshot"], at)
        absent, code = self.invoke(b.request("reconcile-absence", "read",
            {"at": at, "select": "operation", "seq": args["seq"]}))
        self.known_none(absent, code, exit=3, cause="OBJECT_MISSING", field="seq")
        prior, code = self.invoke(b.request("reconcile-prior", "read",
            {"at": at, "select": "operation", "seq": args["seq"] - 1}))
        self.case.assertEqual(code, 0, prior)
        store = GitStore(str(self.workspace), BRANCH)
        index_bytes = store.read_member(args["expected_head"], "state/index.json")
        self.save(held["label"] + "/reconciled-current-index.json", index_bytes)
        index = parse_json(index_bytes)
        self.case.assertEqual(index["revision"], args["seq"] - 1)
        previous_ref, = prior["data"]["refs"]
        operation_bytes = store.read_member(previous_ref["fullcommit"], previous_ref["member"])
        self.save(held["label"] + "/reconciled-prior-operation.json", operation_bytes)
        operation = parse_json(operation_bytes)
        self.case.assertEqual(operation["seq"], args["seq"] - 1)
        self.case.assertEqual(args["base"]["fullcommit"], args["expected_head"])
        anchored = anchor(index, Context(str(self.workspace), args["expected_head"]), Resolver(self.roots))
        self.case.assertEqual(previous_ref, anchored["operations"][-1])
        self.case.assertEqual(self.last["after"]["index_entries"], self.last["after"]["tree"])
        self.case.assertEqual(self.last["after"], held["after"], "Read-only reconciliation changed native state")
        decision = dict(reason=reason, next_actions=next_actions, next_items=copy.deepcopy(next_items),
            workspace=str(self.workspace), head=args["expected_head"], seq=args["seq"],
            rejected_hash=sha256(dump_json({"command": "publish", "arguments": args})).hexdigest(),
            previous_operation=previous_ref, previous_request_hash=operation["request_hash"],
            held_receipt=held["label"], reconciliation_through=self.last["label"])
        self.save(held["label"] + "/next-different-operation-decision.json", decision)
        self.pending = None
        self.next_decision = decision
        return decision


class PublicRuntime(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.workspace = Path(tempfile.mkdtemp(prefix="actual-", dir=FIXTURES))
        self.observation = PublicationObservation(self, self.workspace,
            self.workspace.parent / (self.workspace.name + "-evidence"))
        self.head = self.snapshot = None
        self.seq = self.attempts = 0
        created, code = self.invoke(b.request("init", "workspace.init",
                                            {"workspace": str(self.workspace)}))
        self.assertEqual((code, created["status"]), (0, "ok"), created)

    def invoke(self, request):
        return self.observation.invoke(request)

    def write(self, member, value):
        path = self.workspace / member
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value if isinstance(value, bytes) else dump_json(value))

    def publish(self, items, records, *, advance=True):
        self.observation.prepare()
        for member, (_, value) in records.items():
            self.write(member, value)
        self.attempts += 1
        request = b.publish("request-%s-attempt-%s" % (self.seq + 1, self.attempts), str(self.workspace),
                            BRANCH, self.head, self.snapshot, self.seq + 1,
                            "stipulated-owner", items,
                            [(member, role) for member, (role, _) in records.items()])
        response, code = self.invoke(request)
        if advance and code == 0:
            self.seq += 1
            self.snapshot = response["snapshot"]
            self.head = self.snapshot["fullcommit"]
        return request, response, code

    def initial(self):
        request, response, code = self.publish(
            [b.item("init", "index.init"),
             b.item("call", "call.put", record=b.ref("state/call.json", "state.call"))],
            {"state/call.json": ("state.call", b.call("host", "d1"))})
        self.assertEqual((code, response["status"]), (0, "ok"), response)
        self.call_ref = b.ref("state/call.json", "state.call",
                              workspace=str(self.workspace), commit=self.head)
        return request, response

    def close(self, status="result", *, input=None):
        returned = b.ref("state/return.json", "state.return")
        evidence = b.attachment("evidence", b.ref("owner.md", "attachment"))
        records = {"state/return.json": ("state.return", b.returned("host", "d1", status, input=input)),
                   "owner.md": ("attachment", b"Stipulated owner judgment; NOT machine authority.\xff")}
        return self.publish(
            [b.item("return", "return.put", subject=self.call_ref, record=returned),
             b.item("close", "host.close", subject=returned, attachments=[evidence])], records)

    def test_initial_publish_is_actual_readable_snapshot_and_carried_ref_anchor(self):
        self.initial()
        observed, code = self.invoke(b.request("read", "read",
            {"at": self.snapshot, "select": "refs", "seq": None}))
        self.assertEqual(code, 0, observed)
        self.assertIn(self.call_ref, observed["data"]["refs"])
        self.assertEqual(Validator(Resolver([str(self.workspace)])).index(self.snapshot)["revision"], 1)

    def test_direct_complete_leaf_can_close_result_without_input_or_controller(self):
        self.initial()
        old_call = copy.deepcopy(self.call_ref)
        _, response, code = self.close()
        self.assertEqual((code, response["status"]), (0, "ok"), response)
        index = Validator(Resolver([str(self.workspace)])).index(self.snapshot)
        self.assertIsNone(index["input"])
        self.assertEqual(index["calls"], [old_call])

    def test_explicit_failed_close_is_not_automatic_or_success(self):
        self.initial()
        _, response, code = self.close("failed")
        self.assertEqual((code, response["status"]), (0, "ok"), response)
        checked, exit_code = self.invoke(b.request("check", "check", {"at": self.snapshot}))
        self.assertEqual(exit_code, 0, checked)
        actual = parse_json(Resolver([str(self.workspace)]).read(
            b.ref("state/return.json", "state.return", workspace=str(self.workspace), commit=self.head)).data)
        self.assertEqual(actual["status"], "failed")

    def test_lost_reply_exact_request_replays_before_stale_base_and_does_not_write(self):
        request, response = self.initial()
        replayed, code = self.invoke(request)
        self.assertEqual(code, 0, replayed)
        self.assertIs(replayed["changed"], False)
        self.assertEqual(response["snapshot"], replayed["snapshot"])
        self.assertTrue(all(i["status"] == "replayed" for i in replayed["items"]))
        changed = copy.deepcopy(request)
        changed["arguments"]["actor"] = "different-content"
        conflict, code = self.invoke(changed)
        self.assertEqual(code, 3, conflict)
        self.assertEqual(conflict["diagnostics"][0]["code"], "REPLAY")
        self.observation.known_none(conflict, code, exit=3, cause="REPLAY", field="seq")
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], self.head)

    def test_bad_member_in_bulk_has_no_partial_publication(self):
        self.initial()
        old_head = self.head
        returned = b.ref("state/bad.json", "state.return")
        request, response, code = self.publish(
            [b.item("valid-link", "call.put", record=b.ref("state/new-call.json", "state.call")),
             b.item("wrong-return", "return.put", subject=self.call_ref, record=returned)],
            {"state/new-call.json": ("state.call", b.call("host", "d2")),
             "state/bad.json": ("state.return", b.returned("foreign", "d1", "checkpoint"))},
            advance=False)
        # The explicit local record has exactly this owning action. The earlier
        # manifest failure retains its member field and now that known ID.
        owners = [i for i in request["arguments"]["items"] if i["record"] == returned]
        self.assertEqual([i["id"] for i in owners], ["wrong-return"])
        self.observation.partial(response, code, cause="JOIN", field="state/bad.json", item="wrong-return")
        self.assertEqual([i["id"] for i in response["items"]], ["valid-link", "wrong-return"])
        self.assertTrue(all(i["status"] == "not-published" for i in response["items"]))
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], old_head)

    def control_current(self):
        resolver = Resolver([str(self.workspace)])
        context = Context(str(self.workspace), self.head)
        index = Validator(resolver).index(self.snapshot)
        ref = resolver.normalize(index["input"], context)
        resolved = resolver.read(ref)
        return anchor(parse_json(resolved.data), resolved.context, resolver), ref, context, resolver

    def control_start(self, state="never", execution="boundary"):
        evidence = b.ref("control-evidence.bin", "attachment")
        initial = control.input_init("host", "owner-frame",
            {"actor": "stipulated-owner", "delegation": evidence},
            {"actor": "business-executor", "call": self.call_ref,
             "frame": "owner-frame", "state": execution}, state, evidence)
        ref = b.ref("state/input-init.json", "state.input")
        _, response, code = self.publish(
            [b.item("input-init", "input.init", record=ref,
                    attachments=[b.attachment("evidence", evidence)])],
            {ref["member"]: ("state.input", initial),
             evidence["member"]: ("attachment", b"Opaque registration permission, NOT certified.\xff"),
             "candidate.md": ("attachment", b"Caller proposal; actual acceptance is separate.")})
        self.assertEqual(code, 0, response)
        return self.control_current()

    def control_step(self, action, value, *, key=None, subject=None, evidence=None):
        old, old_ref, _, _ = self.control_current()
        member = "state/input-%s.json" % (self.seq + 1)
        if subject is None:
            subject = old_ref
        if evidence is None:
            evidence = old["registrant"]["delegation"]
        return self.publish([b.item("control", action, key=key, subject=subject,
            record=b.ref(member, "state.input"),
            attachments=[b.attachment("evidence", evidence)])],
            {member: ("state.input", value)})

    def register_request(self):
        old, old_ref, context, resolver = self.control_current()
        proposal = b.ref("candidate.md", "attachment", workspace=str(self.workspace), commit=self.head)
        value = control.input_request(old, old_ref, "r1", old_ref,
            old["registrant"]["delegation"], proposal, context, resolver)
        _, response, code = self.control_step("input.request", value, key="r1")
        self.assertEqual(code, 0, response)
        return self.control_current()

    def decide_request(self, disposition):
        old, old_ref, context, resolver = self.control_current()
        decision = old["registrant"]["delegation"]
        event_op = b.ref("state/operations/%s.json" % (self.seq + 1), "state.operation")
        value = control.input_decide(old, old_ref, "r1", disposition, decision,
                                    event_op, "control", context, resolver)
        _, response, code = self.control_step("input.decide", value, key="r1", evidence=decision)
        self.assertEqual(code, 0, response)
        return self.control_current()

    def test_controlled_never_can_close_complete_original_call(self):
        self.initial()
        current, ref, _, _ = self.control_start()
        self.assertEqual(current["binding"]["state"], "never")
        _, response, code = self.close(input=ref)
        self.assertEqual(code, 0, response)

    def test_unknown_control_blocks_result_but_preserves_explicit_failed_exit(self):
        self.initial()
        _, ref, _, _ = self.control_start("unknown")
        head = self.head
        _, blocked, code = self.close(input=ref)
        self.observation.partial(blocked, code, cause="PENDING", field="input.current_success", item="close")
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], head)
        self.observation.reconcile(reason="Fixture owner chooses explicit failed close retaining unknown Input; no result claim",
                                   next_actions=["return.put", "host.close"])
        _, response, code = self.close("failed", input=ref)
        self.assertEqual(code, 0, response)

    def test_pending_update_blocks_success_and_rejection_needs_no_business_boundary(self):
        self.initial()
        self.control_start(execution="running")
        _, pending, _, _ = self.register_request()
        _, blocked, code = self.close(input=pending)
        self.observation.partial(blocked, code, cause="PENDING", field="input.current_success", item="close")
        self.observation.reconcile(reason="Fixture registrant chooses rejected disposition for pending r1 while execution remains running",
                                   next_actions=["input.decide"])
        current, ref, _, _ = self.decide_request("rejected")
        self.assertEqual(current["execution"]["state"], "running")
        self.assertEqual(current["binding"]["state"], "never")
        _, response, code = self.close(input=ref)
        self.assertEqual(code, 0, response)

    def test_first_acceptance_barrier_historical_ack_and_exact_release(self):
        self.initial()
        self.control_start()
        self.register_request()
        current, ref, context, resolver = self.decide_request("accepted")
        self.assertEqual((current["binding"]["state"], current["binding"]["revision"]), ("accepted", 1))
        event = current["requests"][0]["ack"]
        historical = control.read_ack(event, context, resolver)
        self.assertEqual(historical, current)
        _, blocked, code = self.close(input=ref)
        self.observation.partial(blocked, code, cause="PENDING", field="input.current_success", item="close")
        self.observation.reconcile(reason="Fixture registrant explicitly resolves the accepted event barrier via input.release, not result replay",
                                   next_actions=["input.release"])
        value = control.input_release(current, ref, event, current["registrant"]["delegation"], context, resolver)
        _, response, code = self.control_step("input.release", value, key=event["item"], subject=event["operation"])
        self.assertEqual(code, 0, response)
        released, final_ref, context, resolver = self.control_current()
        self.assertEqual(released["barriers"], [])
        self.assertEqual(control.read_ack(event, context, resolver), historical)
        self.assertEqual(released["binding"]["revision"], 1)
        _, response, code = self.close(input=final_ref)
        self.assertEqual(code, 0, response)

    def test_checkpoint_same_invocation_resume_does_not_reopen_terminal(self):
        self.initial()
        checkpoint = b.ref("state/checkpoint.json", "state.return")
        _, response, code = self.publish(
            [b.item("checkpoint", "return.put", subject=self.call_ref, record=checkpoint)],
            {checkpoint["member"]: ("state.return", b.returned("host", "d1", "checkpoint"))})
        self.assertEqual(code, 0, response)
        call2 = b.ref("state/call2.json", "state.call")
        _, response, code = self.publish([b.item("resume", "call.put", record=call2)],
            {call2["member"]: ("state.call", b.call("host", "d2",
                continuation={"relation": "resume", "call": self.call_ref}))})
        self.assertEqual(code, 0, response)
        actual_call = b.ref(call2["member"], "state.call", workspace=str(self.workspace), commit=self.head)
        result = b.ref("state/result2.json", "state.return")
        _, response, code = self.publish(
            [b.item("result", "return.put", subject=actual_call, record=result),
             b.item("close", "host.close", subject=result)],
            {result["member"]: ("state.return", b.returned("host", "d2", "result"))})
        self.assertEqual(code, 0, response)
        head = self.head
        later = b.ref("state/call3.json", "state.call")
        _, refused, code = self.publish([b.item("revive", "call.put", record=later)],
            {later["member"]: ("state.call", b.call("host", "d3",
                continuation={"relation": "resume", "call": actual_call}))}, advance=False)
        self.observation.partial(refused, code, cause="TERMINAL", field="operation", item=None)
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], head)

    def test_cli_actual_json_stdin_stdout(self):
        request = b.request("inspection", "workspace.inspect", {"workspace": str(self.workspace)})
        observed, code = self.invoke(request)
        self.assertEqual(code, 0, observed)
        self.assertEqual((observed["request_id"], observed["status"]), ("inspection", "ok"))

    def child_snapshot(self):
        child = self.workspace / "nested-child"
        child.mkdir()
        observed = PublicationObservation(self, child, self.observation.evidence / "child", [str(self.workspace)])
        response, code = observed.invoke(b.request("child-init", "workspace.init", {"workspace": str(child)}))
        self.assertEqual(code, 0, response)
        self.assertEqual(response["status"], "ok", response)
        member = "state/call.json"
        path = child / member
        path.parent.mkdir()
        path.write_bytes(dump_json(b.call("child", "d1", parent=self.snapshot)))
        response, code = observed.invoke(b.publish("child-call", str(child), BRANCH, None, None, 1,
            "fixture-child", [b.item("init", "index.init"),
                b.item("call", "call.put", record=b.ref(member, "state.call"))], [(member, "state.call")]))
        self.assertEqual(response["status"], "ok", response)
        self.assertEqual(code, 0, response)
        return child, response["snapshot"]

    def test_unavailable_historical_child_does_not_block_unrelated_parent_success(self):
        from loopstate.engine import validate_index_publication
        from loopstate.errors import ProtocolError
        from loopstate.trace import walk
        self.initial()
        child, at = self.child_snapshot()
        _, response, code = self.publish([b.item("link", "child.link", record=at)], {})
        self.assertEqual(code, 0, response)
        parent_ref = copy.deepcopy(self.snapshot)
        resolver = Resolver([str(self.workspace)])
        resolved = resolver.read(parent_ref)
        raw = parse_json(resolved.data)
        moved = self.workspace / "unavailable-child"
        child.rename(moved)
        try:
            validate_index_publication(raw, resolved, resolver)
            steps = list(walk(parent_ref, resolver))
            self.assertTrue(any(s.kind == "index" and s.ref == parent_ref for s in steps))
            self.assertTrue(any(s.kind == "gap" and s.ref == at and s.code == "REPO_BOUNDARY" for s in steps))
            with self.assertRaises(ProtocolError) as raised:
                resolver.read(at)
            self.assertEqual(raised.exception.code, "REPO_BOUNDARY")
            # This is an unrelated direct leaf completion, not a claim that
            # the inaccessible child fulfilled any dependency or review gate.
            _, response, code = self.close()
            self.assertEqual(code, 0, response)
        finally:
            moved.rename(child)

    def test_new_child_edges_still_require_actual_sources_and_exact_replacement(self):
        self.initial()
        child, at = self.child_snapshot()
        _, response, code = self.publish([b.item("link", "child.link", record=at)], {})
        self.assertEqual(code, 0, response)
        original = self.head
        duplicate, response, code = self.publish([b.item("duplicate", "child.link", record=at)], {}, advance=False)
        self.observation.partial(response, code, cause="JOIN", field="children.identity", item="duplicate")
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], original)
        held = copy.deepcopy(self.observation.pending)
        missing = dict(at, fullcommit="a" * 40)
        replacement_items = [b.item("replace", "child.link", subject=at, record=missing)]
        decision = self.observation.reconcile(
            reason="Fixture owner selects a DIFFERENT exact replacement with a missing commit to contrast new-edge admission",
            next_actions=["child.link"], next_items=replacement_items)
        self.assertEqual(decision["workspace"], str(self.workspace))
        self.assertEqual(decision["held_receipt"], held["label"])
        replacement, response, code = self.publish(replacement_items, {}, advance=False)
        self.observation.partial(response, code, cause="OBJECT_MISSING", field="fullcommit", item="replace")
        self.assertEqual(replacement["arguments"]["workspace"], duplicate["arguments"]["workspace"])
        for key in ("seq", "expected_head", "base"):
            self.assertEqual(replacement["arguments"][key], duplicate["arguments"][key])
        self.assertEqual(self.observation.pending["request"], replacement)
        self.assertEqual(held["request"], duplicate)  # Preserve the original refusal.
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], original)


class CommandSurface(unittest.TestCase):
    """Exercise the same eight-command transport, not a shell-specific wire."""
    setUp = PublicRuntime.setUp
    invoke = PublicRuntime.invoke
    write = PublicRuntime.write
    publish = PublicRuntime.publish
    initial = PublicRuntime.initial
    close = PublicRuntime.close

    def test_command_surface_create_init_inspect_are_explicit_and_metadata_local(self):
        target = self.workspace / "new-owned-workspace"
        observation = PublicationObservation(self, target, self.observation.evidence / "create-target")
        def send(command):
            return observation.invoke(b.request(command, command, {"workspace": str(target)}))
        created, code = send("workspace.create")
        self.assertEqual((code, created["changed"], created["data"]["repository"]), (0, True, "unborn"), created)
        self.assertEqual(created["data"]["gitdir"], str(target / ".git"))
        for command in ("workspace.init", "workspace.inspect"):
            observed, code = send(command)
            self.assertEqual((code, observed["changed"], observed["data"]["head"]), (0, False, None), observed)
        repeated, code = send("workspace.create")
        self.assertEqual((code, repeated["diagnostics"][0]["code"]), (3, "EXISTS"), repeated)
        observation.known_none(repeated, code, exit=3, cause="EXISTS", field="workspace")

    def test_command_surface_exact_read_replay_conflict_and_destination_boundary(self):
        self.initial()
        request = b.request("extract", "ref.read-exact", {"source": self.call_ref, "destination": "observed.json"})
        observed, code = self.invoke(request)
        self.assertEqual((code, observed["changed"]), (0, True), observed)
        self.assertEqual(parse_json((self.workspace / "observed.json").read_bytes()), b.call("host", "d1"))
        replayed, code = self.invoke(request)
        self.assertEqual((code, replayed["changed"]), (0, False), replayed)
        (self.workspace / "observed.json").write_bytes(b"retain conflicting owner file")
        rejected, code = self.invoke(request)
        self.assertEqual((code, rejected["diagnostics"][0]["code"]), (3, "CONTENT_CONFLICT"), rejected)
        self.observation.known_none(rejected, code, exit=3, cause="CONTENT_CONFLICT", field="destination")
        self.assertEqual((self.workspace / "observed.json").read_bytes(), b"retain conflicting owner file")
        (self.workspace / "unsafe").symlink_to(self.workspace, target_is_directory=True)
        request["arguments"]["destination"] = "unsafe/new.json"
        rejected, code = self.invoke(request)
        self.assertEqual((code, rejected["diagnostics"][0]["code"]), (2, "PATH_BOUNDARY"), rejected)
        self.observation.known_none(rejected, code, exit=2, cause="PATH_BOUNDARY", field="destination")
        self.assertFalse((self.workspace / "new.json").exists())
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], self.head)

    def test_command_surface_diff_operation_query_counts_and_readonly_checks(self):
        self.initial()
        first = self.head
        _, returned, code = self.close()
        self.assertEqual(code, 0, returned)
        for select, seq in (("operation", 1), ("counts", None), ("refs", None)):
            observed, code = self.invoke(b.request(select, "read", {"at": self.snapshot, "select": select, "seq": seq}))
            self.assertEqual((code, observed["changed"]), (0, False), observed)
            if select == "operation":
                self.assertEqual(observed["data"]["refs"][0]["fullcommit"], first)
            if select == "counts":
                self.assertEqual(observed["data"]["counts"], [])
                self.assertEqual(observed["data"]["direct"]["occupied"], 0)
        difference = b.request("difference", "git.diff", {"workspace": str(self.workspace),
            "from": first, "to": self.head, "members": ["state/return.json"], "destination": "changes.patch"})
        actual, code = self.invoke(difference)
        self.assertEqual((code, actual["changed"]), (0, True), actual)
        self.assertIn(b"state/return.json", (self.workspace / "changes.patch").read_bytes())
        again, code = self.invoke(difference)
        self.assertEqual((code, again["changed"]), (0, False), again)
        self.assertEqual(GitStore(str(self.workspace), BRANCH).inspect()["head"], self.head)

    def test_command_surface_decode_error_is_structured_not_a_business_failure(self):
        for payload in (b"{", b"{}", b'{"version":1,"version":1}'):
            observed, code = self.observation.invoke_bytes(payload)
            self.assertEqual((code, observed["status"], observed["changed"]), (2, "invalid", False), observed)
            self.assertEqual(observed["diagnostics"][0]["effects"], "none")
            self.assertEqual(observed["items"], [])
            self.assertIsNone(GitStore(str(self.workspace), BRANCH).inspect()["head"])


if __name__ == "__main__":
    unittest.main()
