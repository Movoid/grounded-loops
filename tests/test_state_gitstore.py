"""Real local Git boundary tests; no private protocol/shape stubs.

Repositories/evidence remain in the owned OpenSpec runtime. K-shape is an
actual import dependency. Test blobs deliberately do not claim semantic graph
validity: parent engine must perform that separate pre-CAS check.
"""

from pathlib import Path
import hashlib
import multiprocessing
import os
import signal
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))
from loopstate.gitstore import GitStore

RUNTIME = ROOT / "openspec/changes/reorchestrate-state-only-loops/execution/K-storage/runtime"
BRANCH = "refs/heads/state"
HASH = hashlib.sha256(b"same request").hexdigest()


def files(seq, value=b"opaque source"):
    return {"state/index.json": ("index %d" % seq).encode(),
            "state/operations/%d.json" % seq: ("operation %d" % seq).encode(),
            "attachments/%d.txt" % seq: value}


def race_worker(store, candidate, barrier, results):
    from loopstate.errors import ProtocolError
    barrier.wait(timeout=20)
    try:
        results.put(("published", store.commit_prepared(None, candidate)))
    except ProtocolError as exc:
        results.put((exc.code, exc.effects))


def native_race_worker(store, candidate, barrier, results):
    """Independently test Git CAS, without substituting the absent errors API."""
    barrier.wait(timeout=20)
    transaction = ("start\noption no-deref\nupdate %s %s %s\nprepare\n"
                   % (BRANCH, candidate, "0" * 40)).encode()
    result = store._run(["update-ref", "--stdin"], data=transaction, write=True,
                        prepare_check=lambda: None)
    results.put((result.returncode, candidate))


def crash_worker(path, boundary, connection):
    class Interrupt(GitStore):
        def _run(self, args, **kwargs):
            if args[0] == "update-ref" and boundary == "before":
                connection.send("before")
                os.kill(os.getpid(), signal.SIGKILL)
            result = super()._run(args, **kwargs)
            if args[0] == "update-ref" and boundary == "after":
                connection.send("after")
                os.kill(os.getpid(), signal.SIGKILL)
            return result
    store = Interrupt(path, BRANCH)
    candidate = store.prepare(None, files(1), "invocation", 1, HASH)
    connection.send(candidate)
    if boundary == "prepared":
        os.kill(os.getpid(), signal.SIGKILL)
    store.commit_prepared(None, candidate)


class GitStoreTests(unittest.TestCase):
    def setUp(self):
        RUNTIME.mkdir(parents=True, exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=RUNTIME))
        self.path = self.directory / "repo"
        self.store = GitStore.create(str(self.path), BRANCH)

    def assertCode(self, code, fn, *args, **kwargs):
        from loopstate.errors import ProtocolError
        with self.assertRaises(ProtocolError) as raised:
            fn(*args, **kwargs)
        self.assertEqual(code, raised.exception.code)
        return raised.exception

    def publish(self, seq=1, base=None, value=b"opaque source"):
        return self.store.publish(base, files(seq, value), "invocation", seq, HASH)

    def test_create_inspect_and_init_no_reinitialization(self):
        data = self.store.inspect()
        self.assertEqual("unborn", data["repository"])
        self.assertTrue(data["local_metadata"])
        self.assertEqual(str(self.path / ".git"), data["gitdir"])
        self.assertEqual("sha1", data["object_format"])
        self.assertEqual(BRANCH, data["head_ref"])
        self.assertIsNone(data["head"])
        self.assertEqual({"workspace", "repository", "gitdir", "common_dir", "object_dir",
                          "object_format", "head_ref", "head", "local_metadata", "dirty_members",
                          "refs", "counts", "direct", "artifact", "artifact_sha256"}, set(data))
        before = (self.path / ".git/config").stat().st_mtime_ns
        GitStore.init(str(self.path), BRANCH)
        self.assertEqual(before, (self.path / ".git/config").stat().st_mtime_ns)
        self.assertCode("EXISTS", GitStore.create, str(self.path), BRANCH)

    def test_absent_does_not_discover_ancestor_repo(self):
        nested = self.path / "nested"
        nested.mkdir()
        data = GitStore(str(nested), BRANCH).inspect()
        self.assertEqual("absent", data["repository"])
        self.assertIsNone(data["gitdir"])
        self.assertCode("REPO_BOUNDARY", GitStore(str(nested), BRANCH).read_member, "1" * 40, "x")

    def test_nonempty_init_does_not_adopt(self):
        path = self.directory / "nonempty"
        path.mkdir()
        (path / "business.txt").write_bytes(b"retained")
        self.assertCode("NOT_EMPTY", GitStore.init, str(path), BRANCH)
        self.assertFalse((path / ".git").exists())

    def test_prepare_real_candidate_then_publish_two_revisions(self):
        candidate = self.store.prepare(None, files(1), "invocation", 1, HASH)
        self.assertIsNone(self.store.inspect()["head"])
        self.assertEqual([], self.store.parents(candidate))
        self.assertEqual(files(1)["state/index.json"], self.store.read_member(candidate, "state/index.json"))
        first = self.store.commit_prepared(None, candidate)
        second = self.publish(2, first)
        self.assertEqual([first], self.store.parents(second))
        self.assertEqual(files(1)["attachments/1.txt"], self.store.read_member(second, "attachments/1.txt"))
        self.assertEqual(second, self.store.inspect()["head"])
        self.assertEqual(self.store.tree(second), self.store._index_entries())
        self.assertNotIn(b"gpgsig", self.store.commit_bytes(second).split(b"\n\n", 1)[0])
        changes = self.store.describe_commit(second)
        self.assertEqual([first], changes["parents"])
        self.assertEqual({"state/index.json", "state/operations/2.json", "attachments/2.txt"},
                         {item["member"] for item in changes["changed"]})
        self.assertTrue(all(set(item) == {"member", "old_mode", "old_oid", "new_mode", "new_oid"}
                            for item in changes["changed"]))

    def test_unrelated_dirty_bytes_not_included(self):
        base = self.publish()
        dirty = self.path / "not-requested.txt"
        dirty.write_bytes(b"do not stage")
        index = self.path / ".git/index"
        prepared = self.store.prepare(base, files(2), "invocation", 2, HASH)
        original_index = index.read_bytes()
        self.assertNotIn("not-requested.txt", self.store.tree(prepared))
        self.assertEqual(original_index, index.read_bytes())
        self.store.commit_prepared(base, prepared)
        self.assertEqual(b"do not stage", dirty.read_bytes())
        self.assertIn("not-requested.txt", self.store.inspect()["dirty_members"])

    def test_requested_mode_is_explicit_never_dirty_mode(self):
        (self.path / "attachments").mkdir()
        target = self.path / "attachments/1.txt"
        target.write_bytes(b"dirty bytes")
        target.chmod(0o755)
        first = self.publish()
        self.assertEqual("100644", self.store.tree(first)["attachments/1.txt"][0])
        second = self.store.publish(first, files(2), "invocation", 2, HASH,
                                    modes={"attachments/2.txt": "100755"})
        self.assertEqual("100755", self.store.tree(second)["attachments/2.txt"][0])
        self.assertEqual(b"dirty bytes", target.read_bytes())

    def test_native_prepared_transaction_holds_head_and_branch_locks(self):
        class ObservedStore(GitStore):
            seen = []
            def _run(self, args, **kwargs):
                check = kwargs.get("prepare_check")
                if check is not None:
                    def wrapped():
                        self.seen.append((self.gitdir / "HEAD.lock").is_file())
                        self.seen.append((self.gitdir / (self.branch + ".lock")).is_file())
                        check()
                    kwargs["prepare_check"] = wrapped
                return super()._run(args, **kwargs)
        store = ObservedStore(str(self.path), BRANCH)
        commit = store.publish(None, files(1), "invocation", 1, HASH)
        self.assertEqual([True, True], store.seen)
        self.assertEqual(commit, store.inspect()["head"])

    def test_actual_sha256_commit_read_and_publish(self):
        path = self.directory / "sha256"
        path.mkdir()
        store = GitStore(str(path), BRANCH)
        store._git(["init", "--template=", "--object-format=sha256", "--ref-format=files",
                    "--initial-branch=state"], write=True, object_format="sha256", init=True)
        runtime = path / ".git/loopstate"
        runtime.mkdir()
        (runtime / "object-format").write_bytes(b"sha256\n")
        head = store.publish(None, files(1), "invocation", 1, HASH)
        self.assertEqual(64, len(head))
        self.assertEqual("sha256", store.inspect()["object_format"])
        self.assertEqual(b"opaque source", store.read_member(head, "attachments/1.txt"))
        self.assertEqual([], store.describe_commit(head)["parents"])

    def test_existing_staging_conflict_preserved(self):
        base = self.publish()
        blob = self.store._git(["hash-object", "-w", "--stdin", "--no-filters"], data=b"user staging", write=True).strip()
        self.store._git(["update-index", "--add", "--cacheinfo", "100644," + blob.decode() + ",staged.txt"], write=True)
        index_before = (self.path / ".git/index").read_bytes()
        self.assertCode("INDEX_CONFLICT", self.store.prepare, base, files(2), "invocation", 2, HASH)
        self.assertEqual(index_before, (self.path / ".git/index").read_bytes())
        self.assertEqual(base, self.store.inspect()["head"])

    def test_staging_arrives_after_prepare_preserved(self):
        base = self.publish()
        candidate = self.store.prepare(base, files(2), "invocation", 2, HASH)
        self.store._git(["update-index", "--force-remove", "attachments/1.txt"], write=True)
        before = (self.path / ".git/index").read_bytes()
        self.assertCode("INDEX_CONFLICT", self.store.commit_prepared, base, candidate)
        self.assertEqual(before, (self.path / ".git/index").read_bytes())
        self.assertEqual(base, self.store.inspect()["head"])

    def test_preexisting_index_lock_never_moved(self):
        candidate = self.store.prepare(None, files(1), "invocation", 1, HASH)
        lock = self.path / ".git/index.lock"
        lock.write_bytes(b"someone else owns this")
        self.assertCode("INDEX_CONFLICT", self.store.commit_prepared, None, candidate)
        self.assertEqual(b"someone else owns this", lock.read_bytes())

    def test_unknown_candidate_cannot_bypass_named_files(self):
        base = self.publish()
        self.assertCode("BASE", GitStore(str(self.path), BRANCH).commit_prepared, None, base)
        self.assertCode("BASE", self.store.commit_prepared, None, "f" * 40)

    def test_base_and_immutable_member_conflicts(self):
        base = self.publish()
        self.assertCode("HEAD_CHANGED", self.store.prepare, None, files(2), "invocation", 2, HASH)
        update = files(2)
        update["attachments/1.txt"] = b"overwrite not allowed"
        self.assertCode("CONTENT_CONFLICT", self.store.prepare, base, update, "invocation", 2, HASH)
        self.assertEqual(base, self.store.inspect()["head"])

    def test_bad_path_no_shell_glob_or_tree_path(self):
        for name in ("../escape", "a//b", "a/./b", "/rooted", "x\\y", "x:y", ".git/config", "a/../b", "a\0b"):
            update = files(1)
            update[name] = b"bad"
            self.assertCode("MEMBER_INVALID", self.store.prepare, None, update, "invocation", 1, HASH)
        update = files(1)
        update["a\nline * [x].txt"] = b"literal path"
        head = self.store.publish(None, update, "invocation", 1, HASH)
        self.assertEqual(b"literal path", self.store.read_member(head, "a\nline * [x].txt"))

    def test_hooks_filters_and_includes_not_opened(self):
        # Only generated test config, no user configuration is inspected. A
        # forbidden include must remain unopened, not merely overridden later.
        sentinel = self.path / "executed"
        hook = self.path / ".git/hooks/reference-transaction"
        hook.parent.mkdir()
        hook.write_text("#!/bin/sh\necho bad > " + str(sentinel) + "\n")
        hook.chmod(0o755)
        poison = self.path / "poison-config"
        poison.write_bytes(b"[malformed and must not be parsed\n")
        (self.path / ".git/config").write_text(
            "[include]\npath = " + str(poison) + "\n"
            "[core]\nhooksPath = " + str(hook.parent) + "\n"
            "[filter \"evil\"]\nclean = sh -c \"echo filter > " + str(sentinel) + "\"\n"
            "[commit]\ngpgSign = true\n[gpg]\nprogram = /not/a/signer\n")
        (self.path / ".gitattributes").write_text("* filter=evil\n")
        head = self.publish()
        self.assertEqual(head, self.store.inspect()["head"])
        self.assertFalse(sentinel.exists())
        self.assertEqual(b"opaque source", self.store.read_member(head, "attachments/1.txt"))

    def test_exact_read_rejects_oid_expressions_and_missing(self):
        head = self.publish()
        for commit in ("HEAD", head[:12], head + "^{commit}", head.upper(), "0" * 40):
            self.assertCode("OBJECT_MISSING", self.store.read_member, commit, "state/index.json")
        self.assertCode("OBJECT_MISSING", self.store.read_member, head, "no-such-member")
        self.assertCode("MEMBER_INVALID", self.store.read_member, head, "state")

    def test_exact_binary_diff_is_member_limited_and_has_no_head_fallback(self):
        base = self.publish()
        data = files(2, b"\0binary\xff\n")
        data["line\nname.txt"] = b"newline filename"
        head = self.store.publish(base, data, "invocation", 2, HASH)
        diff = self.store.diff(base, head, ["attachments/2.txt"])
        self.assertIn(b"GIT binary patch", diff)
        self.assertNotIn(b"state/index.json", diff)
        self.assertNotIn(b"line", diff)
        changed = self.store.describe_commit(head)["changed"]
        self.assertIn("line\nname.txt", [item["member"] for item in changed])
        self.assertCode("SHAPE", self.store.diff, base, head, [])
        self.assertCode("SHAPE", self.store.diff, base, head, ["state/index.json", "state/index.json"])
        self.assertCode("OBJECT_MISSING", self.store.diff, "HEAD", head, ["state/index.json"])
        self.assertCode("OBJECT_MISSING", self.store.diff, base, head, ["not-there"])
        self.assertCode("MEMBER_INVALID", self.store.diff, base, head, ["state"])

    def test_branch_change_after_prepare_fails_without_publication(self):
        base = self.publish()
        candidate = self.store.prepare(base, files(2), "invocation", 2, HASH)
        (self.path / ".git/HEAD").write_text(base + "\n")
        self.assertCode("HEAD_CHANGED", self.store.commit_prepared, base, candidate)
        self.assertEqual(base, self.store._ref_value(BRANCH))

    def test_local_info_symlink_is_not_followed(self):
        info = self.path / ".git/info"
        info.mkdir(exist_ok=True)
        (info / "attributes").symlink_to("/deliberately-not-opened")
        self.assertCode("REPO_BOUNDARY", self.store.inspect)

    def test_nested_business_repository_not_adopted_for_members(self):
        nested = self.path / "nested"
        GitStore.create(str(nested), BRANCH)
        update = files(1)
        update["nested/value.bin"] = b"foreign business"
        self.assertCode("REPO_BOUNDARY", self.store.prepare, None, update, "invocation", 1, HASH)
        self.assertIsNone(self.store.inspect()["head"])

    def test_local_metadata_rejects_gitfile_alternates_and_symlink(self):
        other = self.directory / "gitfile"
        other.mkdir()
        (other / ".git").write_text("gitdir: " + str(self.path / ".git") + "\n")
        self.assertCode("REPO_BOUNDARY", GitStore(str(other), BRANCH).inspect)
        alternate = self.path / ".git/objects/info/alternates"
        alternate.parent.mkdir(exist_ok=True)
        alternate.write_text("/some/foreign/objects\n")
        self.assertCode("REPO_BOUNDARY", self.store.inspect)
        alias = self.directory / "alias"
        alias.symlink_to(self.path, target_is_directory=True)
        self.assertCode("PATH_BOUNDARY", GitStore, str(alias), BRANCH)

    def test_real_two_process_equal_base_race(self):
        context = multiprocessing.get_context("fork")
        barrier = context.Barrier(2)
        results = context.Queue()
        stores = [GitStore(str(self.path), BRANCH), GitStore(str(self.path), BRANCH)]
        candidates = [store.prepare(None, files(1, value), "invocation", 1, HASH)
                      for store, value in zip(stores, (b"one", b"two"))]
        workers = [context.Process(target=race_worker, args=(store, candidate, barrier, results))
                   for store, candidate in zip(stores, candidates)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=30)
            self.assertEqual(0, worker.exitcode)
        outcomes = [results.get(timeout=3), results.get(timeout=3)]
        self.assertEqual(1, sum(item[0] == "published" for item in outcomes))
        self.assertTrue(any(item[0] in ("HEAD_CHANGED", "INDEX_CONFLICT") for item in outcomes))
        head = self.store.inspect()["head"]
        self.assertIn(self.store.read_member(head, "attachments/1.txt"), (b"one", b"two"))
        self.assertEqual([], self.store.parents(head))

    def test_native_two_process_real_cas_independent_of_shared_errors(self):
        context = multiprocessing.get_context("fork")
        barrier = context.Barrier(2)
        results = context.Queue()
        stores = [GitStore(str(self.path), BRANCH), GitStore(str(self.path), BRANCH)]
        candidates = [store.prepare(None, files(1, value), "invocation", 1, HASH)
                      for store, value in zip(stores, (b"one", b"two"))]
        workers = [context.Process(target=native_race_worker, args=(store, candidate, barrier, results))
                   for store, candidate in zip(stores, candidates)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=30)
            self.assertEqual(0, worker.exitcode)
        outcomes = [results.get(timeout=3), results.get(timeout=3)]
        self.assertEqual(1, sum(code == 0 for code, candidate in outcomes))
        winner = next(candidate for code, candidate in outcomes if code == 0)
        self.assertEqual(winner, self.store.inspect()["head"])
        self.assertEqual([], self.store.parents(winner))

    def test_process_interruption_boundaries(self):
        context = multiprocessing.get_context("fork")
        for boundary in ("prepared", "before", "after"):
            path = self.directory / ("crash-" + boundary)
            store = GitStore.create(str(path), BRANCH)
            receive, send = context.Pipe(duplex=False)
            worker = context.Process(target=crash_worker, args=(str(path), boundary, send))
            worker.start()
            candidate = receive.recv()
            worker.join(timeout=30)
            self.assertEqual(-signal.SIGKILL, worker.exitcode)
            observed = store.inspect()["head"]
            self.assertEqual(candidate if boundary == "after" else None, observed)
            self.assertEqual(files(1)["state/index.json"], store.read_member(candidate, "state/index.json"))
            self.assertEqual(boundary != "prepared", (path / ".git/index.lock").exists())
            if boundary == "after":
                self.assertEqual(files(1)["state/operations/1.json"],
                                 store.read_member(observed, "state/operations/1.json"))

    def test_lost_reply_inspection_is_not_automatic_replay(self):
        # Simulate receipt loss after commit_prepared has returned internally.
        candidate = self.store.prepare(None, files(1), "invocation", 1, HASH)
        self.store.commit_prepared(None, candidate)
        recovered = GitStore(str(self.path), BRANCH)
        self.assertEqual(candidate, recovered.inspect()["head"])
        self.assertEqual(files(1)["state/operations/1.json"], recovered.read_member(candidate, "state/operations/1.json"))
        self.assertCode("HEAD_CHANGED", recovered.prepare, None, files(1), "invocation", 1, HASH)
        # Semantic same-seq/hash replay must be decided by parent from real Op.
        self.assertEqual(candidate, recovered.inspect()["head"])

    def test_nonzero_receipt_after_actual_cas_is_unknown_and_retains_lock(self):
        class LostReply(GitStore):
            def _run(self, args, **kwargs):
                result = super()._run(args, **kwargs)
                if args[0] == "update-ref" and result.returncode == 0:
                    return subprocess.CompletedProcess(args, 1, result.stdout, b"lost reply")
                return result
        store = LostReply(str(self.path), BRANCH)
        candidate = store.prepare(None, files(1), "invocation", 1, HASH)
        error = self.assertCode("RECEIPT_UNKNOWN", store.commit_prepared, None, candidate)
        self.assertEqual("unknown", error.effects)
        self.assertEqual(candidate, self.store.inspect()["head"])
        self.assertTrue((self.path / ".git/index.lock").is_file())


if __name__ == "__main__":
    unittest.main()
