"""Publication item knowledge through actual CLI/Git consumers, not a new oracle.

Normal publish counterexamples stop on Unknown. Explicitly labeled orphan
candidate fixtures use real GitStore.prepare, never branch publication; their
public check requests must be read-only. All roots and raw/native captures are
new and retained below the owning OpenSpec change.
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
HERE = ROOT / "openspec/changes/repair-publication-item-context"
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--scripts", type=Path, default=ROOT / "skills/composable-loops/scripts")
parser.add_argument("--run-id", default="discover-" + uuid.uuid4().hex)
options, remaining = parser.parse_known_args()
SCRIPTS = options.scripts.resolve()
sys.path.insert(0, str(SCRIPTS))
from loopstate import builders as b
from loopstate.codec import dump_json, parse_json
from loopstate.commands import Commands
from loopstate.gitstore import GitStore
from loopstate.refs import Context
sys.path.insert(0, str(ROOT / "tests"))
import test_state_runtime as observed
observed.SCRIPTS = SCRIPTS
BRANCH = observed.BRANCH
EVIDENCE = HERE / "evidence" / options.run_id
RUNTIME = HERE / "runtime" / options.run_id


def sources():
    paths = list(SCRIPTS.glob("loopstate/*.py")) + [SCRIPTS / "state.py",
        Path(__file__), ROOT / "tests/test_state_runtime.py"]
    return [{"path": str(p), "sha256": sha256(p.read_bytes()).hexdigest(),
             "mode": oct(p.stat().st_mode & 0o777)} for p in sorted(paths)]


class Fixture:
    def __init__(self, case, name, *, initial=True):
        self.case, self.workspace = case, RUNTIME / case._testMethodName / name
        self.workspace.mkdir(parents=True, exist_ok=False)
        self.observation = observed.PublicationObservation(case, self.workspace,
            EVIDENCE / case._testMethodName / name, roots=[str(RUNTIME)])
        self.head = self.snapshot = None
        self.seq = self.attempts = 0
        response, code = self.observation.invoke(b.request("create", "workspace.init",
                                                        {"workspace": str(self.workspace)}))
        case.assertEqual((code, response["status"]), (0, "ok"), response)
        if initial:
            self.send([b.item("init", "index.init"), b.item("call", "call.put",
                record=b.ref("state/call.json", "state.call"))],
                {"state/call.json": ("state.call", b.call("host", "d1"))}, success=True)
            self.call = b.ref("state/call.json", "state.call", workspace=str(self.workspace), commit=self.head)

    def request(self, items, records):
        self.observation.prepare()  # Before even preparing files, not just CAS.
        for member, (_, value) in records.items():
            path = self.workspace / member
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(value if isinstance(value, bytes) else dump_json(value))
        self.attempts += 1
        return b.publish("attempt-%s" % self.attempts, str(self.workspace), BRANCH,
            self.head, self.snapshot, self.seq + 1, "fixture-owner", items,
            [(member, role) for member, (role, _) in records.items()])

    def send(self, items, records, *, success=False):
        request = self.request(items, records)
        response, code = self.observation.invoke(request)
        if success:
            self.case.assertEqual((code, response["status"]), (0, "ok"), response)
            self.seq += 1
            self.snapshot, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
        return response, code

    def returned(self, name, *, invocation="host", role="state.return"):
        member = "state/" + name + ".json"
        return member, (role, b.returned(invocation, "d1", "checkpoint"))

    def item(self, identity, member):
        return b.item(identity, "return.put", subject=self.call,
                      record=b.ref(member, "state.return"))

    def partial(self, response, code, *, field, item, cause="JOIN"):
        self.observation.partial(response, code, cause=cause, field=field, item=item)

    def candidate(self, items, records, mutate):
        """Real storage-only adversarial candidate, not semantic admission.

        Public CLI preflight deliberately prevents some malformed inputs. This
        fixture constructs such immutable bytes with the real lower storage
        backend, then exercises the actual public read-only check consumer.
        No branch CAS, check stub or second graph implementation is involved.
        """
        request = self.request(items, records)
        args = request["arguments"]
        operation = dict(catalog="loop-state/unified-draft-2", kind="operation",
            invocation="host", seq=args["seq"], actor=args["actor"], base=args["base"],
            previous_head=self.head, branch=BRANCH, request_hash="0" * 64,
            items=copy.deepcopy(items), members=copy.deepcopy(args["members"]), attachments=[])
        store = GitStore(str(self.workspace), BRANCH)
        current = parse_json(store.read_member(self.head, "state/index.json"))
        index = Commands(str(self.workspace), allowed_roots=[str(self.workspace)])._derive_index(
            current, Context(str(self.workspace), self.head), operation)
        files = {m: v if isinstance(v, bytes) else dump_json(v) for m, (_, v) in records.items()}
        modes = {m["member"]: m["mode"] for m in operation["members"]}
        mutate(operation, index, files, modes)
        reconstructed = dict(workspace=str(self.workspace), branch=BRANCH, expected_head=self.head,
            base=operation["base"], seq=operation["seq"], actor=operation["actor"],
            items=operation["items"], members=operation["members"], attachments=operation["attachments"])
        digest = sha256(dump_json({"command": "publish", "arguments": reconstructed})).hexdigest()
        operation["request_hash"] = digest
        files["state/index.json"] = dump_json(index)
        files["state/operations/%s.json" % operation["seq"]] = dump_json(operation)
        before = self.observation.native("fixture-prepare-before")
        candidate = store.prepare(self.head, files, "host", operation["seq"], digest, modes=modes)
        after = self.observation.native("fixture-prepare-after")
        self.case.assertEqual(before["head"], after["head"])
        self.case.assertEqual(before["index_sha256"], after["index_sha256"])
        self.observation.save("fixture-candidate.json", dict(candidate=candidate,
            construction="real GitStore.prepare only; never commit_prepared", operation=operation,
            index=index, expected_head=self.head))
        at = b.ref("state/index.json", "state.index", workspace=str(self.workspace), commit=candidate)
        return self.observation.invoke(b.request("candidate-check", "check", {"at": at}))


class PublicationItemContext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EVIDENCE.mkdir(parents=True, exist_ok=False)
        RUNTIME.mkdir(parents=True, exist_ok=False)
        cls.before = sources()
        (EVIDENCE / "sources-before.json").write_text(json.dumps(cls.before, indent=2) + "\n")

    @classmethod
    def tearDownClass(cls):
        after = sources()
        (EVIDENCE / "sources-after.json").write_text(json.dumps(after, indent=2) + "\n")
        assert after == cls.before

    def test_unique_mixed_record_ownership_is_not_name_position_or_subject_inference(self):
        for name, first in (("negative-a", True), ("not-foreign-b", False)):
            with self.subTest(name=name):
                f = Fixture(self, name)
                bad, body = f.returned(name, invocation="other-invocation")
                good, normal = f.returned("ordinary")
                bad_item = f.item("owner-" + name, bad)
                good_item = f.item("unrelated-owner", good)
                items = [bad_item, good_item] if first else [good_item, bad_item]
                # A joined subject consumer does not become the record's owner.
                items.append(b.item("joined-close", "host.close", subject=b.ref(bad, "state.return")))
                response, code = f.send(items, {good: normal, bad: body})
                f.partial(response, code, field=bad, item=bad_item["id"])

    def test_shared_record_owners_remain_ambiguous_even_across_receiving_roles(self):
        for alternate_role in (False, True):
            with self.subTest(alternate_role=alternate_role):
                f = Fixture(self, "roles-" + str(alternate_role))
                member, body = f.returned("shared", invocation="other")
                first = f.item("first-owner", member)
                second = (b.item("second-owner", "call.put", record=b.ref(member, "state.call"))
                          if alternate_role else f.item("second-owner", member))
                response, code = f.send([first, second], {member: body})
                f.partial(response, code, field=member, item=None)

    def test_unowned_record_does_not_inherit_the_only_unrelated_item(self):
        f = Fixture(self, "unowned")
        member, body = f.returned("ordinary")
        response, code = f.send([f.item("only-owner", member)],
            {member: body, "state/orphan.json": ("state.call", b.call("host", "d2"))})
        f.partial(response, code, field="members.unowned_record", item=None)

    def test_direct_record_absence_and_declared_role_keep_actual_item(self):
        for variant in ("absent", "role"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                member, body = f.returned("concrete", role="data.json" if variant == "role" else "state.return")
                response, code = f.send([f.item("actual-consumer", member)], {} if variant == "absent" else {member: body})
                f.partial(response, code, cause="ROLE" if variant == "role" else "OBJECT_MISSING",
                          field="items.record", item="actual-consumer")

    def test_typed_role_ownership_and_same_basename_different_cut_are_distinct(self):
        with self.subTest(variant="typed-role"):
            f = Fixture(self, "typed-role")
            member = "state/typed.json"
            response, code = f.send([f.item("typed-consumer", member)],
                                   {member: ("state.call", b.call("host", "d2"))})
            f.partial(response, code, field="members.unowned_record", item="typed-consumer")
        with self.subTest(variant="old-coordinate"):
            other = Fixture(self, "old-coordinate")
            member, body = other.returned("same-name", invocation="other")
            old = b.ref(member, "state.return", workspace=str(other.workspace), commit=other.head)
            item = b.item("not-a-new-owner", "return.put", subject=other.call, record=old)
            response, code = other.send([item], {member: body})
            other.partial(response, code, field=member, item=None)

    def test_derived_duplicate_child_retains_the_actual_new_link_item(self):
        child = Fixture(self, "child")
        parent = Fixture(self, "parent")
        parent.send([b.item("first-link", "child.link", record=child.snapshot)], {}, success=True)
        response, code = parent.send([b.item("duplicate-link", "child.link", record=child.snapshot)], {})
        parent.partial(response, code, field="children.identity", item="duplicate-link")

    def test_derive_current_put_consumer_and_existing_engine_item_are_distinct(self):
        for shared in (True, False):
            with self.subTest(shared=shared):
                f = Fixture(self, "shared-" + str(shared))
                one, body = f.returned("first")
                two, other = f.returned("second")
                response, code = f.send([f.item("first", one), f.item("precise-second", one if shared else two)],
                    {one: body} if shared else {one: body, two: other})
                f.partial(response, code, field="items.duplicate_put" if shared else "return.call", item="precise-second")

    def test_derive_old_record_and_self_child_name_the_consuming_action(self):
        for variant in ("old-record", "self-child"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                item = (b.item("old-consumer", "call.put", record=f.call) if variant == "old-record"
                        else b.item("self-consumer", "child.link", record=f.snapshot))
                response, code = f.send([item], {})
                f.partial(response, code, field="items.local_new_record" if variant == "old-record" else "children.self",
                          item=item["id"])

    def test_init_global_ambiguity_and_unique_offender_are_not_conflated(self):
        for variant in ("missing", "multiple", "late", "unexpected"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant, initial=variant == "unexpected")
                if variant == "unexpected":
                    items, records = [b.item("specific-init", "index.init")], {}
                else:
                    call = b.item("bootstrap-call", "call.put", record=b.ref("state/bootstrap.json", "state.call"))
                    items = ([call] if variant == "missing" else
                        [b.item("init-a", "index.init"), b.item("init-b", "index.init"), call]
                        if variant == "multiple" else [call, b.item("specific-init", "index.init")])
                    records = {"state/bootstrap.json": ("state.call", b.call("host", "d1"))}
                response, code = f.send(items, records)
                f.partial(response, code, cause="JOIN" if variant == "late" else "BASE",
                    field="index.init.order" if variant == "late" else "index.init",
                    item="specific-init" if variant in ("late", "unexpected") else None)

    def test_manifest_metadata_and_shape_consumer_through_public_read_only_check(self):
        for variant in ("hash", "mode", "shape"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                member, body = f.returned("owned")
                if variant == "shape":
                    body[1]["dispatch"] = None
                def mutate(op, index, files, modes):
                    if variant == "hash":
                        op["members"][0]["sha256"] = "0" * 64
                    elif variant == "mode":
                        modes[member] = "100755"
                response, code = f.candidate([f.item("concrete-origin", member)], {member: body}, mutate)
                f.observation.known_none(response, code, exit=2 if variant == "shape" else 3,
                    cause="SHAPE" if variant == "shape" else "CONTENT_CONFLICT",
                    field="$.dispatch" if variant == "shape" else member, item="concrete-origin")

    def test_manifest_diff_requires_all_discrepant_paths_to_have_one_known_owner(self):
        for variant in ("unique-missing", "two-missing", "undeclared-extra"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                one, body = f.returned("one")
                two, other = f.returned("two")
                items, records = [f.item("one-owner", one)], {one: body}
                if variant == "two-missing":
                    items.append(f.item("two-owner", two)); records[two] = other
                def mutate(op, index, files, modes):
                    if variant == "undeclared-extra":
                        files["undeclared.bin"] = b"opaque\xff"
                    else:
                        files.pop(one)
                        modes.pop(one)
                        if variant == "two-missing":
                            files.pop(two)
                            modes.pop(two)
                response, code = f.candidate(items, records, mutate)
                f.observation.known_none(response, code, exit=2, cause="JOIN", field="members.actual_diff",
                                        item="one-owner" if variant == "unique-missing" else None)

    def test_global_index_mismatch_and_already_precise_operation_item(self):
        for variant in ("derived-index", "precise-operation"):
            with self.subTest(variant=variant):
                f = Fixture(self, variant)
                member, body = f.returned("ordinary")
                def mutate(op, index, files, modes):
                    if variant == "derived-index":
                        index["calls"] = []
                    else:
                        op["items"][0]["action"] = "not-an-action"
                response, code = f.candidate([f.item("already-precise", member)], {member: body}, mutate)
                f.observation.known_none(response, code, exit=2,
                    cause="JOIN" if variant == "derived-index" else "SHAPE",
                    field="index.derivation" if variant == "derived-index" else "$.items[0].action",
                    item=None if variant == "derived-index" else "already-precise")

    def test_true_preprepare_hash_none_and_successful_normal_publish_controls(self):
        f = Fixture(self, "known-none")
        member, body = f.returned("ordinary")
        request = f.request([f.item("known-owner", member)], {member: body})
        request["arguments"]["members"][0]["sha256"] = "0" * 64
        response, code = f.observation.invoke(request)
        f.observation.known_none(response, code, exit=3, cause="CONTENT_CONFLICT", field=member,
                                 item="known-owner")
        normal = Fixture(self, "successful")
        member, body = normal.returned("ordinary")
        normal.send([normal.item("exact-owner", member)], {member: body}, success=True)
        response, code = normal.observation.invoke(b.request("exact-check", "check", {"at": normal.snapshot}))
        self.assertEqual((code, response["status"]), (0, "ok"), response)
        normal.observation.unchanged(physical=True)


if __name__ == "__main__":
    print(json.dumps({"scripts": str(SCRIPTS), "run_id": options.run_id,
                      "runtime": str(RUNTIME), "evidence": str(EVIDENCE)}), flush=True)
    unittest.main(argv=[sys.argv[0]] + remaining, verbosity=2)
