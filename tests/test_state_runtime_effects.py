"""Actual public CLI + native storage effects; no alternate validity checker.

Run with --scripts to bind a complete pinned installation and --run-id to give
new, retained evidence/runtime roots. Existing roots are never reused.
"""
import argparse
import copy
from hashlib import sha256
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "openspec/changes/repair-runtime-effects-boundary"
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--scripts", type=Path, default=ROOT / "skills/composable-loops/scripts")
parser.add_argument("--run-id", default="run-" + str(time.time_ns()))
args, unittest_args = parser.parse_known_args()
SCRIPTS = args.scripts.resolve()
if not args.run_id or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in args.run_id):
    raise ValueError("run id must be alphanumeric with dash/underscore")
EVIDENCE = ARTIFACTS / "evidence" / args.run_id
RUNTIME = ARTIFACTS / "runtime" / args.run_id
EVIDENCE.mkdir(parents=True, exist_ok=False)
RUNTIME.mkdir(parents=True, exist_ok=False)
sys.path.insert(0, str(SCRIPTS))
from loopstate import builders as b
from loopstate.codec import dump_json, parse_json
from loopstate.gitstore import GitStore

BRANCH = "refs/heads/loop-state"
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(value if isinstance(value, bytes) else
                     (json.dumps(value, sort_keys=True, indent=2) + "\n").encode())


def source_identity():
    return {str(p.relative_to(SCRIPTS)): dict(sha256=sha256(p.read_bytes()).hexdigest(),
            mode="100755" if p.stat().st_mode & 0o111 else "100644")
            for p in [SCRIPTS / "state.py", *sorted((SCRIPTS / "loopstate").glob("*.py"))]}


IDENTITY = source_identity()
save(EVIDENCE / "sources-before.json", IDENTITY)


class PublicEffects(unittest.TestCase):
    def setUp(self):
        self.case = self.id().split(".")[-1]
        self.path = RUNTIME / self.case
        self.evidence = EVIDENCE / self.case
        self.head = self.base = None
        self.seq = 0
        created, code = self.invoke("create", b.request("create", "workspace.create",
                                                      {"workspace": str(self.path)}))
        self.assertEqual((code, created["status"]), (0, "ok"), created)
        self.write("state/call.json", b.call("effects", "d1"))
        self.write("opaque.bin", b"Opaque evidence, not machine authority.\xff", executable=True)
        self.write("values.json", {"zero": 0, "nothing": None, "flag": False})
        initial = b.publish("initial", str(self.path), BRANCH, None, None, 1, "ordinary-owner",
            [b.item("init", "index.init"), b.item("call", "call.put",
             record=b.ref("state/call.json", "state.call"))],
            [("state/call.json", "state.call"), ("opaque.bin", "attachment"), ("values.json", "data.json")])
        response, code = self.invoke("initial", initial)
        self.assertEqual((code, response["status"]), (0, "ok"), response)
        self.head, self.base, self.seq = response["snapshot"]["fullcommit"], response["snapshot"], 1
        self.call = b.ref("state/call.json", "state.call", workspace=str(self.path), commit=self.head)

    def tearDown(self):
        self.assertEqual(source_identity(), IDENTITY, "selected executable source changed during run")

    def write(self, member, value, executable=False):
        data = value if isinstance(value, bytes) else dump_json(value)
        target = self.path / member
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        target.chmod(0o755 if executable else 0o644)
        save(self.evidence / "prepared-members" / member, data)

    def invoke(self, label, request, *, lock_before_cas=False):
        target = self.evidence / label
        target.mkdir(parents=True, exist_ok=False)
        data = dump_json(request)
        argv = [sys.executable, "-I", "-B", str(SCRIPTS / "state.py"),
                "--workspace", str(self.path), "--read-root", str(RUNTIME)]
        if lock_before_cas:
            argv = [sys.executable, "-I", "-B", str(ROOT / "tests/support/observe_runtime_cli.py"),
                    str(SCRIPTS / "state.py"), str(self.path), str(target / "trace.json"), str(RUNTIME)]
        save(target / "stdin.json", data)
        process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, cwd=ROOT, env=ENV)
        facts = dict(argv=argv, env=ENV, pid=process.pid, parent_pid=os.getpid(),
                     stdin_sha256=sha256(data).hexdigest(), started_ns=time.time_ns())
        if lock_before_cas:
            process.stdin.write(data)
            process.stdin.close()
            process.stdin = None
            waited, status = os.waitpid(process.pid, os.WUNTRACED)
            facts.update(waitpid=waited, wait_status=status)
            self.assertTrue(os.WIFSTOPPED(status), facts)
            self.assertEqual(os.WSTOPSIG(status), signal.SIGSTOP)
            self.native("while-stopped")
            lock = self.path / ".git/index.lock"
            with lock.open("xb") as stream:
                stream.write(b"Owned test race; retained, never removed.\n")
            save(target / "intervention.json", dict(path=str(lock), exclusive=True,
                 parent_pid=os.getpid(), signal=signal.SIGCONT, target=process.pid))
            os.kill(process.pid, signal.SIGCONT)
            out, err = process.communicate(timeout=30)
        else:
            out, err = process.communicate(data, timeout=30)
        facts.update(exit=process.returncode, ended_ns=time.time_ns(),
                     stdout_sha256=sha256(out).hexdigest(), stderr_sha256=sha256(err).hexdigest())
        save(target / "stdout.json", out)
        save(target / "stderr.txt", err)
        save(target / "process.json", facts)
        self.assertFalse(err, facts)
        self.assertTrue(out.endswith(b"\n"), facts)
        self.assertEqual(out.count(b"\n"), 1, facts)
        return parse_json(out), process.returncode

    def native(self, label):
        store = GitStore(str(self.path), BRANCH)
        target = self.evidence / ("native-" + label)
        head_ref, head = store._head()
        index = (self.path / ".git/index").read_bytes()
        objects = sorted(p.parent.name + p.name for p in
                         (self.path / ".git/objects").glob("[0-9a-f][0-9a-f]/*") if p.is_file())
        private = sorted(p.relative_to(self.path / ".git").as_posix() for p in
                         (self.path / ".git/loopstate").glob("candidate-*/index"))
        value = dict(workspace=str(self.path), head_ref=head_ref, head=head,
                     index_sha256=sha256(index).hexdigest(), objects=objects,
                     reachable=int(store._git(["rev-list", "--count", head])), private_indexes=private)
        save(target / "index.bin", index)
        save(target / "commit.bin", store.commit_bytes(head))
        save(target / "tree.bin", store._git(["ls-tree", "-r", "-z", head]))
        for relative in private:
            save(target / relative, (self.path / ".git" / relative).read_bytes())
        for oid in objects:
            kind = store._git(["cat-file", "-t", oid]).decode().strip()
            payload = store._git(["cat-file", kind, oid])
            save(target / "objects" / (oid + "." + kind), payload)
        save(target / "native.json", value)
        return value

    def request(self, label, items, members):
        return b.publish(label, str(self.path), BRANCH, self.head, self.base, self.seq + 1,
                         "ordinary-owner", items, members)

    def checkpoint(self, *, duplicate=False):
        self.write("state/checkpoint-one.json", b.returned("effects", "d1", "checkpoint"))
        items = [b.item("individually-valid", "return.put", subject=self.call,
                        record=b.ref("state/checkpoint-one.json", "state.return"))]
        members = [("state/checkpoint-one.json", "state.return")]
        if duplicate:
            self.write("state/checkpoint-two.json", b.returned("effects", "d1", "checkpoint"))
            items.append(b.item("duplicate-dispatch", "return.put", subject=self.call,
                                record=b.ref("state/checkpoint-two.json", "state.return")))
            members.append(("state/checkpoint-two.json", "state.return"))
        return self.request("mixed" if duplicate else "checkpoint", items, members)

    def assert_formal_unchanged(self, before, after):
        for key in ("head_ref", "head", "index_sha256", "reachable"):
            self.assertEqual(before[key], after[key], key)

    def test_normal_commit_and_known_replay(self):
        before = self.native("before")
        request = self.checkpoint()
        response, code = self.invoke("checkpoint", request)
        after = self.native("after")
        self.assertEqual((code, response["status"], response["changed"]), (0, "ok", True), response)
        self.assertNotEqual(before["head"], after["head"])
        self.assertEqual(after["reachable"], 2)
        self.assertEqual(after["head"], response["snapshot"]["fullcommit"])
        self.assertEqual(GitStore(str(self.path), BRANCH).parents(after["head"]), [before["head"]])
        checked, code = self.invoke("check", b.request("check", "check", {"at": response["snapshot"]}))
        self.assertEqual((code, checked["status"]), (0, "ok"), checked)
        replay = copy.deepcopy(request)
        replay["request_id"] = "known-receipt-replay"
        replayed, code = self.invoke("replay", replay)
        final = self.native("after-replay")
        self.assertEqual((code, replayed["changed"]), (0, False), replayed)
        self.assertEqual(replayed["snapshot"], response["snapshot"])
        self.assertEqual([i["status"] for i in replayed["items"]], ["replayed"])
        self.assertEqual(final, after)

    def test_known_preprepare_rejections_stay_none(self):
        request = self.checkpoint()
        for label, field, expected_code, expected_exit in [("hash", "state/checkpoint-one.json", "CONTENT_CONFLICT", 3),
                ("shape", "$.arguments.seq", "SHAPE", 2), ("stale", "expected_head", "HEAD_CHANGED", 3)]:
            with self.subTest(label=label):
                bad = copy.deepcopy(request)
                if label == "hash":
                    bad["arguments"]["members"][0]["sha256"] = "0" * 64
                elif label == "shape":
                    bad["arguments"]["seq"] = 0
                else:
                    bad["arguments"]["expected_head"] = None
                before = self.native(label + "-before")
                response, code = self.invoke(label, bad)
                after = self.native(label + "-after")
                self.assertEqual(before, after)
                self.assertEqual(code, expected_exit, response)
                diagnostic, = response["diagnostics"]
                self.assertEqual((diagnostic["code"], diagnostic["field"], diagnostic["effects"]),
                                 (expected_code, field, "none"), response)
                self.assertFalse(response["changed"])

    def test_mixed_invalid_items_keep_known_nonpublication_and_partial_effects(self):
        request = self.checkpoint(duplicate=True)
        before = self.native("before")
        response, code = self.invoke("mixed", request)
        after = self.native("after")
        self.assert_formal_unchanged(before, after)
        self.assertGreater(len(after["objects"]), len(before["objects"]))
        self.assertGreater(len(after["private_indexes"]), len(before["private_indexes"]))
        self.assertEqual((code, response["status"], response["changed"]), (4, "unknown", None), response)
        self.assertEqual(response["diagnostics"], [dict(code="JOIN", field="return.call",
            item="duplicate-dispatch", phase="verify", effects="partial")])
        self.assertEqual([i["status"] for i in response["items"]], ["not-published", "not-published"])
        self.assertIsNone(response["snapshot"])
        # Stop this writer: no new seq, replay, lock removal or cleanup.

    def test_unavailable_new_child_has_same_postprepare_effect_boundary(self):
        child = b.ref("state/index.json", "state.index", workspace=str(RUNTIME / "missing-child"), commit="1" * 40)
        request = self.request("child", [b.item("new-child", "child.link", record=child)], [])
        before = self.native("before")
        response, code = self.invoke("child", request)
        after = self.native("after")
        self.assert_formal_unchanged(before, after)
        self.assertGreater(len(after["objects"]), len(before["objects"]))
        self.assertEqual((code, response["status"], response["changed"]), (4, "unknown", None), response)
        self.assertEqual(response["diagnostics"], [dict(code="REPO_BOUNDARY", field="workspace",
            item="new-child", phase="verify", effects="partial")])
        self.assertEqual([i["status"] for i in response["items"]], ["not-published"])

    def test_actual_postprepare_index_lock_remains_unknown_not_retried(self):
        request = self.checkpoint()
        before = self.native("before")
        response, code = self.invoke("lock", request, lock_before_cas=True)
        after = self.native("after")
        self.assert_formal_unchanged(before, after)
        self.assertGreater(len(after["objects"]), len(before["objects"]))
        self.assertTrue((self.path / ".git/index.lock").is_file())
        self.assertEqual((code, response["status"], response["changed"]), (4, "unknown", None), response)
        diagnostic, = response["diagnostics"]
        self.assertEqual((diagnostic["code"], diagnostic["effects"], diagnostic["field"], diagnostic["phase"]),
                         ("INDEX_CONFLICT", "partial", "index", "apply"), response)
        self.assertEqual([i["status"] for i in response["items"]], ["unknown"])


if __name__ == "__main__":
    try:
        unittest.main(argv=[sys.argv[0], *unittest_args], verbosity=2)
    finally:
        save(EVIDENCE / "sources-after.json", source_identity())
        print("retained evidence:", EVIDENCE, file=sys.stderr)
