"""Exact Ref tests using real Git objects and the real shared shape validator."""

from pathlib import Path
import hashlib
import os
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))
from loopstate.errors import ProtocolError
from loopstate.schema import validate_ref
from loopstate.gitstore import GitStore
from loopstate.refs import Context, Resolver

RUNTIME = ROOT / "openspec/changes/reorchestrate-state-only-loops/execution/K-storage/runtime"
BRANCH = "refs/heads/state"
HASH = hashlib.sha256(b"ref test").hexdigest()


class RefTests(unittest.TestCase):
    def setUp(self):
        RUNTIME.mkdir(parents=True, exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix=self._testMethodName + "-", dir=RUNTIME))
        self.path = self.directory / "repo"
        self.store = GitStore.create(str(self.path), BRANCH)
        self.first = self.store.publish(None, self.files(1, b"original"), "inv", 1, HASH)
        self.resolver = Resolver([str(self.directory)])

    def files(self, seq, content):
        return {"state/index.json": ("index %d" % seq).encode(),
                "state/operations/%d.json" % seq: b"test operation",
                "materials/%d.bin" % seq: content}

    def ref(self, commit=None, member="materials/1.bin", role="attachment"):
        return {"workspace": str(self.path), "fullcommit": commit or self.first,
                "member": member, "receivingrole": role}

    def local(self, member="materials/1.bin", role="attachment"):
        return {"workspace": None, "fullcommit": None, "member": member, "receivingrole": role}

    def assertCode(self, code, fn, *args):
        with self.assertRaises(ProtocolError) as raised:
            fn(*args)
        self.assertEqual(code, raised.exception.code)

    def test_exact_bytes_survive_live_worktree_and_head_changes(self):
        materials = self.path / "materials"
        materials.mkdir()
        (materials / "1.bin").write_bytes(b"dirty replacement")
        second = self.store.publish(self.first, self.files(2, b"later"), "inv", 2, HASH)
        selected = self.resolver.read(self.ref())
        self.assertEqual(b"original", selected.data)
        self.assertEqual(Context(str(self.path), self.first), selected.context)
        self.assertEqual(self.ref(), selected.ref)
        self.assertNotEqual(second, selected.ref["fullcommit"])

    def test_old_local_refs_are_anchored_before_carry(self):
        local = self.local()
        old = Context(str(self.path), self.first)
        pinned = self.resolver.normalize(local, old)
        second = self.store.publish(self.first, self.files(2, b"later"), "inv", 2, HASH)
        self.assertEqual(self.first, pinned["fullcommit"])
        self.assertEqual(b"original", self.resolver.read(pinned, Context(str(self.path), second)).data)
        self.assertIsNone(local["workspace"])
        self.assertIsNone(local["fullcommit"])
        self.assertCode("BASE", self.resolver.normalize, local)
        self.assertCode("BASE", self.resolver.read, local)

    def test_read_context_is_containing_member_not_receiver(self):
        other = GitStore.create(str(self.directory / "other"), BRANCH)
        other_commit = other.publish(None, self.files(1, b"same path foreign data"), "other", 1, HASH)
        source = self.resolver.read(self.ref(), Context(other.workspace, other_commit))
        child = self.resolver.normalize(self.local(), source.context)
        self.assertEqual(str(self.path), child["workspace"])
        self.assertEqual(self.first, child["fullcommit"])
        self.assertEqual(b"original", self.resolver.read(child).data)

    def test_denied_root_and_alias_reject_before_git(self):
        self.assertCode("PATH_BOUNDARY", Resolver([]).read, self.ref())
        alias = self.directory / "alias"
        alias.symlink_to(self.path, target_is_directory=True)
        bad = self.ref()
        bad["workspace"] = str(alias)
        self.assertCode("PATH_BOUNDARY", self.resolver.read, bad)
        self.assertCode("PATH_BOUNDARY", Resolver, ["/"])

    def test_no_ancestor_repo_fallback(self):
        inner = self.path / "inner"
        inner.mkdir()
        bad = self.ref()
        bad["workspace"] = str(inner)
        self.assertCode("REPO_BOUNDARY", self.resolver.read, bad)

    def test_foreign_missing_object_never_substitutes_equal_bytes(self):
        other = GitStore.create(str(self.directory / "other"), BRANCH)
        other_commit = other.publish(None, self.files(1, b"equal but unselected"), "other", 1, HASH)
        bad = self.ref(other_commit)
        self.assertCode("OBJECT_MISSING", self.resolver.read, bad)
        self.assertCode("OBJECT_MISSING", self.resolver.read, self.ref("0" * 40))
        self.assertEqual(b"original", self.resolver.read(self.ref()).data)

    def test_shape_and_expected_role_are_real_shared_checks(self):
        with self.assertRaises(ProtocolError):
            validate_ref(self.ref(), "state.call")
        with self.assertRaises(ProtocolError):
            bad = self.ref()
            bad["fullcommit"] = None
            self.resolver.read(bad)
        with self.assertRaises(ProtocolError):
            bad = self.ref()
            bad["extra"] = "forbidden"
            self.resolver.read(bad)
        with self.assertRaises(ProtocolError):
            bad = self.ref()
            bad["receivingrole"] = "invented.role"
            self.resolver.read(bad)

    def test_attachment_never_content_sniffed(self):
        content = b"\xff{not JSON; authorized: true; Pass!}\x00"
        second = self.store.publish(self.first, self.files(2, content), "inv", 2, HASH)
        selected = self.resolver.read(self.ref(second, "materials/2.bin"))
        self.assertEqual(content, selected.data)
        self.assertEqual("attachment", selected.ref["receivingrole"])

    def snapshot(self, mode, kind, oid, name="unsafe"):
        data = (mode + " " + kind + " " + oid + "\t" + name).encode() + b"\0"
        tree = self.store._git(["mktree", "-z"], data=data, write=True).decode().strip()
        return self.store._git(["commit-tree", "--no-gpg-sign", tree], data=b"adverse test\n", write=True).decode().strip()

    def test_symlink_gitlink_and_directory_members_rejected(self):
        target = self.store._git(["hash-object", "-w", "--stdin", "--no-filters"],
                                 data=b"/outside/secret", write=True).decode().strip()
        symlink = self.snapshot("120000", "blob", target)
        self.assertCode("MEMBER_INVALID", self.resolver.read, self.ref(symlink, "unsafe"))
        self.assertCode("MEMBER_INVALID", self.resolver.read, self.ref(symlink, "unsafe/child"))
        gitlink = self.snapshot("160000", "commit", self.first)
        self.assertCode("MEMBER_INVALID", self.resolver.read, self.ref(gitlink, "unsafe"))
        self.assertCode("MEMBER_INVALID", self.resolver.read, self.ref(self.first, "materials"))

    def test_full_commit_not_tree_or_blob(self):
        blob = self.store.tree(self.first)["materials/1.bin"][1]
        tree = self.store.commit_bytes(self.first).split(b"\n", 1)[0][5:].decode()
        self.assertCode("OBJECT_MISSING", self.resolver.read, self.ref(blob))
        self.assertCode("OBJECT_MISSING", self.resolver.read, self.ref(tree))
        raw = ("object %s\ntype commit\ntag tagged\ntagger loopstate <loopstate@local.invalid> 0 +0000\n\n"
               % self.first).encode()
        tag = self.store._git(["hash-object", "-w", "-t", "tag", "--stdin", "--no-filters"],
                              data=raw, write=True).decode().strip()
        self.assertCode("OBJECT_MISSING", self.resolver.read, self.ref(tag))

    def test_member_paths_reject_even_when_object_exists(self):
        for member in ("", "../materials/1.bin", "/materials/1.bin", "materials//1.bin",
                       "materials/./1.bin", ".git/config", "materials\\1.bin", "x:y", "a\0b"):
            with self.assertRaises(ProtocolError):
                self.resolver.read(self.ref(member=member))

    def test_pinned_unreachable_orphan_readable_without_ref_publication(self):
        candidate = self.store.prepare(self.first, self.files(2, b"orphan"), "inv", 2, HASH)
        self.assertEqual(self.first, self.store.inspect()["head"])
        selected = self.resolver.read(self.ref(candidate, "materials/2.bin"))
        self.assertEqual(b"orphan", selected.data)
        self.assertEqual(candidate, selected.context.commit)
        # Reachable bytes do not establish that the operation was published.
        self.assertEqual(self.first, self.store.inspect()["head"])


if __name__ == "__main__":
    unittest.main()
