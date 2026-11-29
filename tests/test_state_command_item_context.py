"""Source-derived command/action contrasts through the actual public CLI.

Every fixture is independent and new. Unknown writers stay held: no reconcile,
new-hash continuation, cleanup, mocked reader or alternative validity checker.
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
HERE = ROOT / "openspec/changes/repair-command-item-context"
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
EVIDENCE = HERE / "evidence" / options.run_id
RUNTIME = HERE / "runtime" / options.run_id


def sources():
    paths = list(SCRIPTS.glob("loopstate/*.py")) + [SCRIPTS / "state.py",
        Path(__file__), ROOT / "tests/test_state_runtime.py"]
    return [dict(path=str(p), sha256=sha256(p.read_bytes()).hexdigest(),
                 mode=oct(p.stat().st_mode & 0o777)) for p in sorted(paths)]


class Fixture:
    def __init__(self, case, name):
        self.case, self.workspace = case, RUNTIME / case._testMethodName / name
        self.workspace.mkdir(parents=True, exist_ok=False)
        self.obs = observed.PublicationObservation(case, self.workspace,
            EVIDENCE / case._testMethodName / name, roots=[str(RUNTIME)])
        self.head = self.snapshot = None
        self.seq = self.attempts = 0
        response, code = self.obs.invoke(b.request("create", "workspace.init", {"workspace": str(self.workspace)}))
        case.assertEqual((code, response["status"]), (0, "ok"), response)
        self.send([b.item("init", "index.init"), b.item("call", "call.put",
            record=b.ref("state/call.json", "state.call"))],
            {"state/call.json": ("state.call", b.call("host", "d1")),
             "opaque.bin": ("attachment", b"\xffopaque\x00")}, success=True)
        self.call = b.ref("state/call.json", "state.call", workspace=str(self.workspace), commit=self.head)
        self.evidence = [b.attachment("evidence", b.ref("opaque.bin", "attachment",
            workspace=str(self.workspace), commit=self.head))]

    def request(self, items, records):
        self.obs.prepare()
        for member, (_, value) in records.items():
            path = self.workspace / member
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                out.write(value if isinstance(value, bytes) else dump_json(value))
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

    def note(self):
        return b.item("unrelated-note", "service.record", key="opaque", attachments=self.evidence)

    def unavailable(self):
        return b.ref("state/index.json", "state.index", workspace=str(self.workspace.parent / "unavailable"), commit="1" * 40)

    def absent(self, response, code, identity):
        self.obs.known_none(response, code, exit=3, cause="BASE", field="child.link.subject", item=identity)
        self.case.assertIsNone(self.obs.pending)


class CommandItemContext(unittest.TestCase):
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

    def test_mixed_absent_subject_keeps_renamed_visited_action_not_item_order(self):
        for first, identity in [(False, "exact-replacement"), (True, "renamed-action")]:
            with self.subTest(first=first, identity=identity):
                f = Fixture(self, identity)
                action = b.item(identity, "child.link", subject=f.snapshot, record=f.unavailable())
                items = [action, f.note()] if first else [f.note(), action]
                response, code = f.send(items, {})
                f.absent(response, code, identity)

    def test_multiple_bad_actions_reports_first_actual_consumer_not_global_guess(self):
        for order in [("alpha", "beta"), ("beta", "alpha")]:
            with self.subTest(order=order):
                f = Fixture(self, "-".join(order))
                items = [b.item(identity, "child.link", subject=f.snapshot, record=f.unavailable()) for identity in order]
                response, code = f.send([f.note(), *items], {})
                f.absent(response, code, order[0])

    def test_same_workspace_different_cut_is_not_the_exact_old_subject(self):
        child = Fixture(self, "child")
        old = copy.deepcopy(child.snapshot)
        child.send([child.note()], {}, success=True)
        f = Fixture(self, "parent")
        f.send([b.item("original-link", "child.link", record=old)], {}, success=True)
        response, code = f.send([f.note(), b.item("wrong-cut", "child.link",
            subject=child.snapshot, record=f.unavailable())], {})
        f.absent(response, code, "wrong-cut")

    def test_valid_exact_replacement_publishes_actual_new_child_cut(self):
        child = Fixture(self, "child")
        old = copy.deepcopy(child.snapshot)
        f = Fixture(self, "parent")
        f.send([b.item("original-link", "child.link", record=old)], {}, success=True)
        child.send([child.note()], {}, success=True)
        previous = f.head
        response, code = f.send([f.note(), b.item("valid-replacement", "child.link",
            subject=old, record=child.snapshot)], {}, success=True)
        store = GitStore(str(f.workspace), BRANCH)
        self.assertEqual(store.parents(f.head), [previous])
        index = parse_json(store.read_member(f.head, "state/index.json"))
        self.assertEqual(index["children"], [child.snapshot])
        self.assertEqual([i["status"] for i in response["items"]], ["published", "published"])
        check, exit = f.obs.invoke(b.request("exact-check", "check", {"at": f.snapshot}))
        self.assertEqual((exit, check["snapshot"]), (0, f.snapshot))
        f.obs.unchanged(physical=True)

    def test_absent_old_subject_precedes_unavailable_new_target(self):
        child = Fixture(self, "child")
        before = Fixture(self, "absent")
        response, code = before.send([b.item("absent-old", "child.link",
            subject=child.snapshot, record=before.unavailable())], {})
        before.absent(response, code, "absent-old")

    def test_known_old_subject_prepares_before_checking_unavailable_target(self):
        child = Fixture(self, "child")
        after = Fixture(self, "existing")
        after.send([b.item("link", "child.link", record=child.snapshot)], {}, success=True)
        # Same child workspace, unavailable exact commit: legal replacement shape.
        unavailable = dict(child.snapshot, fullcommit="a" * 40)
        response, code = after.send([after.note(), b.item("new-target", "child.link",
            subject=child.snapshot, record=unavailable)], {})
        after.obs.partial(response, code, cause="OBJECT_MISSING", field="fullcommit", item="new-target")

    def test_global_base_and_head_errors_do_not_inherit_a_present_action(self):
        for variant in ["head", "base"]:
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                request = f.request([f.note(), b.item("not-visited", "child.link",
                    subject=f.snapshot, record=f.unavailable())], {})
                request["arguments"]["expected_head" if variant == "head" else "base"] = (
                    "0" * 40 if variant == "head" else None)
                response, code = f.obs.invoke(request)
                f.obs.known_none(response, code, exit=3, cause="HEAD_CHANGED" if variant == "head" else "BASE",
                    field="expected_head" if variant == "head" else "base", item=None)

    def test_shared_manifest_ownership_and_global_init_remain_unattributed(self):
        shared = Fixture(self, "shared")
        member = "state/foreign.json"
        record = b.ref(member, "state.return")
        response, code = shared.send([b.item(identity, "return.put", subject=shared.call, record=record)
            for identity in ["owner-one", "owner-two"]],
            {member: ("state.return", b.returned("foreign", "d1", "checkpoint"))})
        shared.obs.partial(response, code, cause="JOIN", field=member, item=None)
        global_case = Fixture(self, "global")
        response, code = global_case.send([b.item("init-a", "index.init"), b.item("init-b", "index.init")], {})
        global_case.obs.partial(response, code, cause="BASE", field="index.init", item=None)

    def test_downstream_precise_engine_item_is_not_replaced_by_other_action(self):
        f = Fixture(self, "engine")
        records = {"state/one.json": ("state.return", b.returned("host", "d1", "checkpoint")),
                   "state/two.json": ("state.return", b.returned("host", "d1", "checkpoint"))}
        items = [f.note()] + [b.item(identity, "return.put", subject=f.call,
            record=b.ref(member, "state.return")) for identity, member in
            [("first-return", "state/one.json"), ("precise-second", "state/two.json")]]
        response, code = f.send(items, records)
        f.obs.partial(response, code, cause="JOIN", field="return.call", item="precise-second")


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], *remaining], verbosity=2)
