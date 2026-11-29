"""Explicit uploaded-member knowledge through fresh real CLI/Git publications.

No stub/oracle/recovery. A held Unknown prevents even the next fixture write.
Bootstrap and established cases exercise the same source-derived properties.
"""
import argparse
import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "openspec/changes/repair-command-member-context"
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--scripts", type=Path, default=ROOT / "skills/composable-loops/scripts")
parser.add_argument("--run-id", default="discover-" + uuid.uuid4().hex)
options, remaining = parser.parse_known_args()
SCRIPTS = options.scripts.resolve()
sys.path.insert(0, str(SCRIPTS))
from loopstate import builders as b
from loopstate.codec import dump_json, parse_json
from loopstate.gitstore import GitStore
sys.path.insert(0, str(ROOT / "tests"))
import test_state_runtime as observed
observed.SCRIPTS = SCRIPTS
BRANCH = observed.BRANCH
RUNTIME = HERE / "runtime" / options.run_id
EVIDENCE = HERE / "evidence" / options.run_id


def sources():
    paths = list(SCRIPTS.glob("loopstate/*.py")) + [SCRIPTS / "state.py",
        Path(__file__), ROOT / "tests/test_state_runtime.py"]
    return [dict(path=str(p), sha256=sha256(p.read_bytes()).hexdigest(),
                 mode=oct(p.stat().st_mode & 0o777)) for p in sorted(paths)]


class Fixture:
    def __init__(self, case, name, *, bootstrap=False):
        self.case, self.bootstrap = case, bootstrap
        self.workspace = RUNTIME / case._testMethodName / name
        self.workspace.mkdir(parents=True, exist_ok=False)
        self.obs = observed.PublicationObservation(case, self.workspace,
            EVIDENCE / case._testMethodName / name, roots=[str(RUNTIME)])
        self.head = self.snapshot = None
        self.seq = self.attempts = 0
        response, code = self.obs.invoke(b.request("init", "workspace.init", {"workspace": str(self.workspace)}))
        case.assertEqual((code, response["status"]), (0, "ok"), response)
        if not bootstrap:
            self.send([b.item("init", "index.init"), b.item("original-call", "call.put",
                record=b.ref("state/call.json", "state.call"))],
                {"state/call.json": ("state.call", b.call("host", "d1")),
                 "opaque.bin": ("attachment", b"\xffopaque\x00")}, success=True)

    def write(self, member, raw, *, exclusive=True):
        self.obs.prepare()  # BEFORE mkdir/write/chmod, not merely before CLI.
        path = self.workspace / member
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb" if exclusive else "wb") as stream:
            stream.write(raw if isinstance(raw, bytes) else dump_json(raw))

    def request(self, items, records):
        self.obs.prepare()
        for member, (_, value) in records.items():
            self.write(member, value)
        self.attempts += 1
        return b.publish("attempt-" + str(self.attempts), str(self.workspace), BRANCH,
            self.head, self.snapshot, self.seq + 1, "fixture-owner", items,
            [(member, role) for member, (role, _) in records.items()])

    def send(self, items, records, *, success=False):
        response, code = self.obs.invoke(self.request(items, records))
        if success:
            self.case.assertEqual((code, response["status"]), (0, "ok"), response)
            self.seq += 1
            self.snapshot, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
        return response, code

    def mixed(self, *, identity="checkpoint", first=False, ownership="unique"):
        member = "state/selected.json"
        record = b.ref(member, "state.return")
        call = b.ref("state/call.json", "state.call", workspace=None if self.bootstrap else str(self.workspace),
                     commit=self.head)
        owner = b.item(identity, "return.put", subject=call, record=record)
        if self.bootstrap:
            unrelated = b.item("good-call", "call.put", record=call)
            records = {"state/call.json": ("state.call", b.call("host", "d1"))}
            prefix = [b.item("init", "index.init")]
        else:
            evidence = b.attachment("evidence", b.ref("opaque.bin", "attachment",
                workspace=str(self.workspace), commit=self.head))
            unrelated = b.item("good-note", "service.record", key="opaque", attachments=[evidence])
            records, prefix = {}, []
        records[member] = ("state.return", b.returned("host", "d1", "checkpoint"))
        items = prefix + ([owner, unrelated] if first else [unrelated, owner])
        if ownership.startswith("shared"):
            second = copy.deepcopy(owner)
            second["id"] = "second-explicit-owner"
            if ownership == "shared-role":
                second = b.item(second["id"], "call.put", record=b.ref(member, "state.call"))
            items.append(second)
        elif ownership == "unowned":
            items.remove(owner)
        return self.request(items, records), member

    def fault(self, request, member, kind):
        row = next(m for m in request["arguments"]["members"] if m["member"] == member)
        if kind == "hash":
            row["sha256"] = "0" * 64
        elif kind == "mode":
            row["mode"] = "100755"
        elif kind == "parse":
            self.write(member, b'{"catalog":', exclusive=False)
            row["sha256"] = sha256((self.workspace / member).read_bytes()).hexdigest()
        elif kind == "shape":
            value = parse_json((self.workspace / member).read_bytes())
            value["dispatch"] = 42
            self.write(member, value, exclusive=False)
            row["sha256"] = sha256((self.workspace / member).read_bytes()).hexdigest()
        else:
            raise AssertionError(kind)

    def refusal(self, request, *, kind, member, item):
        response, code = self.obs.invoke(request)
        self.obs.unchanged(physical=True)  # Preserve native proof even on old missing-ID reds.
        exit_code = 3 if kind in ("hash", "mode") else 2
        field = member if kind in ("hash", "mode") else "$" if kind == "parse" else "$.dispatch"
        expected = dict(version=1, request_id=request["request_id"], command="publish",
            status="conflict" if exit_code == 3 else "invalid", changed=False, snapshot=None,
            items=[dict(id=i["id"], status="not-published", refs=[]) for i in request["arguments"]["items"]],
            data=None, diagnostics=[dict(item=item, code="CONTENT_CONFLICT" if exit_code == 3 else "SHAPE",
                field=field, phase="preflight", effects="none")])
        self.case.assertEqual((code, response), (exit_code, expected))
        self.case.assertIsNone(self.obs.pending)


class CommandMemberContext(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        EVIDENCE.mkdir(parents=True, exist_ok=False)
        RUNTIME.mkdir(parents=True, exist_ok=False)
        (EVIDENCE / "sources-before.json").write_text(json.dumps(sources(), indent=2) + "\n")

    @classmethod
    def tearDownClass(cls):
        after = sources()
        (EVIDENCE / "sources-after.json").write_text(json.dumps(after, indent=2) + "\n")
        assert after == json.loads((EVIDENCE / "sources-before.json").read_bytes())

    def unique(self, bootstrap):
        for kind in ("hash", "mode", "parse", "shape"):
            for first, identity in [(False, "checkpoint"), (True, "renamed-record-owner")]:
                with self.subTest(kind=kind, first=first, bootstrap=bootstrap):
                    f = Fixture(self, kind + "-" + identity, bootstrap=bootstrap)
                    request, member = f.mixed(identity=identity, first=first)
                    f.fault(request, member, kind)
                    f.refusal(request, kind=kind, member=member, item=identity)

    def test_established_unique_hash_mode_parse_schema_and_renamed_reordered(self):
        self.unique(False)

    def test_bootstrap_unique_hash_mode_parse_schema_and_renamed_reordered(self):
        self.unique(True)

    def test_shared_physical_member_including_different_roles_is_not_unique(self):
        for bootstrap in (False, True):
            for ownership in ("shared", "shared-role"):
                for kind in ("hash", "shape"):
                    with self.subTest(bootstrap=bootstrap, ownership=ownership, kind=kind):
                        f = Fixture(self, str(bootstrap) + ownership + kind, bootstrap=bootstrap)
                        request, member = f.mixed(ownership=ownership)
                        f.fault(request, member, kind)
                        f.refusal(request, kind=kind, member=member, item=None)

    def test_unowned_state_and_opaque_uploads_do_not_borrow_nearby_owner(self):
        for bootstrap in (False, True):
            for kind in ("hash", "mode", "parse", "shape"):
                with self.subTest(bootstrap=bootstrap, kind=kind):
                    f = Fixture(self, str(bootstrap) + kind, bootstrap=bootstrap)
                    request, member = f.mixed(ownership="unowned")
                    if kind in ("hash", "mode"):
                        row = next(m for m in request["arguments"]["members"] if m["member"] == member)
                        row["receivingrole"] = "attachment"
                    f.fault(request, member, kind)
                    f.refusal(request, kind=kind, member=member, item=None)

    def test_snapshot_record_subject_and_attachment_locators_are_not_new_owners(self):
        for bootstrap in (False, True):
            for relation in ("snapshot-record", "subject", "attachment"):
                with self.subTest(bootstrap=bootstrap, relation=relation):
                    f = Fixture(self, str(bootstrap) + relation, bootstrap=bootstrap)
                    request, member = f.mixed(ownership="unowned")
                    if relation == "snapshot-record":
                        foreign = b.ref(member, "state.return", workspace=str(f.workspace), commit=f.head or "a" * 40)
                        request["arguments"]["items"].append(b.item("historical-not-new", "return.put",
                            subject=b.ref("state/call.json", "state.call"), record=foreign))
                    elif relation == "subject":
                        # Only a subject points at the bad upload; record is another member.
                        request["arguments"]["items"].append(b.item("subject-not-owner", "return.put",
                            subject=b.ref(member, "state.call"), record=b.ref("state/other.json", "state.return")))
                    else:
                        request["arguments"]["attachments"] = [b.attachment("evidence", b.ref(member, "attachment"))]
                    f.fault(request, member, "hash")
                    f.refusal(request, kind="hash", member=member, item=None)

    def test_bootstrap_invocation_aggregation_is_global_not_last_member_owner(self):
        f = Fixture(self, "ambiguous", bootstrap=True)
        request, member = f.mixed()
        value = parse_json((f.workspace / member).read_bytes())
        value["invocation"] = "foreign"
        f.write(member, value, exclusive=False)
        request["arguments"]["members"][-1]["sha256"] = sha256(dump_json(value)).hexdigest()
        response, code = f.obs.invoke(request)
        f.obs.known_none(response, code, exit=2, cause="JOIN", field="invocation", item=None)
        self.assertIsNone(response["data"])

    def test_global_head_base_and_request_shape_do_not_inherit_member_owner(self):
        for kind in ("head", "base", "item-shape"):
            with self.subTest(kind=kind):
                f = Fixture(self, kind)
                request, member = f.mixed()
                if kind == "head":
                    request["arguments"]["expected_head"] = "0" * 40
                elif kind == "base":
                    request["arguments"]["base"] = None
                else:
                    request["arguments"]["items"][-1]["action"] = "not-an-action"
                response, code = f.obs.invoke(request)
                if kind == "item-shape":
                    # CLI decoding has no accepted Request or per-item receipt;
                    # schema's precise item survives even in that envelope.
                    self.assertEqual((code, response), (2, dict(version=1,
                        request_id=None, command=None, status="invalid", changed=False,
                        snapshot=None, items=[], data=None, diagnostics=[dict(item="checkpoint",
                            code="SHAPE", field="$.arguments.items[1].action", phase="decode", effects="none")])))
                    f.obs.unchanged(physical=True)
                else:
                    f.obs.known_none(response, code, exit=3,
                        cause="HEAD_CHANGED" if kind == "head" else "BASE",
                        field="expected_head" if kind == "head" else "base", item=None)

    def test_bootstrap_parse_keeps_first_cause_before_bad_advertised_hash(self):
        f = Fixture(self, "first-cause", bootstrap=True)
        request, member = f.mixed(identity="early-parser")
        f.fault(request, member, "parse")
        request["arguments"]["members"][-1]["sha256"] = "0" * 64
        f.refusal(request, kind="parse", member=member, item="early-parser")

    def test_deeper_publication_and_engine_items_keep_partial_physical_effects(self):
        for foreign in (False, True):
            with self.subTest(foreign=foreign):
                f = Fixture(self, str(foreign))
                request, member = f.mixed(identity="foreign-owner" if foreign else "first-return")
                if foreign:
                    value = b.returned("foreign", "d1", "checkpoint")
                    f.write(member, value, exclusive=False)
                    request["arguments"]["members"][-1]["sha256"] = sha256(dump_json(value)).hexdigest()
                else:
                    other = "state/another.json"
                    f.write(other, b.returned("host", "d1", "checkpoint"))
                    request["arguments"]["members"].append(dict(member=other, receivingrole="state.return",
                        sha256=sha256((f.workspace / other).read_bytes()).hexdigest(), mode="100644"))
                    request["arguments"]["items"].append(b.item("already-deeper", "return.put",
                        subject=b.ref("state/call.json", "state.call", workspace=str(f.workspace), commit=f.head),
                        record=b.ref(other, "state.return")))
                response, code = f.obs.invoke(request)
                f.obs.partial(response, code, cause="JOIN", field=member if foreign else "return.call",
                    item="foreign-owner" if foreign else "already-deeper")
                self.assertIsNone(response["data"])
                with self.assertRaises(AssertionError):
                    f.write("must-not-exist.bin", b"held")
                self.assertFalse((f.workspace / "must-not-exist.bin").exists())

    def test_normal_mixed_bootstrap_established_and_known_replay_remain_exact(self):
        for bootstrap in (False, True):
            with self.subTest(bootstrap=bootstrap):
                f = Fixture(self, str(bootstrap), bootstrap=bootstrap)
                request, member = f.mixed(identity="valid-owner")
                response, code = f.obs.invoke(request)
                self.assertEqual((code, response["status"], response["changed"]), (0, "ok", True), response)
                store = GitStore(str(f.workspace), BRANCH)
                head = response["snapshot"]["fullcommit"]
                self.assertEqual(store.parents(head), [] if bootstrap else [f.head])
                self.assertEqual([i["status"] for i in response["items"]], ["published"] * len(response["items"]))
                replay = copy.deepcopy(request); replay["request_id"] = "known-success-replay"
                again, code = f.obs.invoke(replay)
                self.assertEqual((code, again["status"], again["changed"], again["snapshot"]),
                    (0, "ok", False, response["snapshot"]), again)
                self.assertEqual([i["status"] for i in again["items"]], ["replayed"] * len(response["items"]))
                f.obs.unchanged(physical=True)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], *remaining], verbosity=2)
