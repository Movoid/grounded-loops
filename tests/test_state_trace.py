"""Actual public runtime evidence plus separate bounded algorithm contrasts.

The local reader below reads only exact regular blobs in explicit test roots.
It is not a production Resolver, schema or publication validator. Test records
are prevalidated graph-algorithm inputs; green does not claim catalog/engine
integration. PublicTraceRuntime below instead creates canonical publications
through the delivered Commands and uses real Resolver/publication validation.
No fake shared modules are installed into sys.modules.
"""
import importlib.util
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "composable-loops" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from loopstate.trace import _Loaded, _Problem, _walk, walk


CATALOG = "loop-state/unified-draft-2"
MEMBER = "state/index.json"


def local(member, role="attachment"):
    return dict(workspace=None, fullcommit=None, member=member, receivingrole=role)


def snapshot(root, commit, member=MEMBER, role="state.index"):
    return dict(workspace=str(root), fullcommit=commit, member=member, receivingrole=role)


def index(invocation, revision=1, previous=None, children=(), attachments=()):
    return dict(catalog=CATALOG, kind="index", invocation=invocation,
                revision=revision, previous=previous, calls=[], returns=[],
                bindings=[], materializations=[], operations=[], input=None,
                children=list(children), attachments=list(attachments))


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True).stdout


class ExactGraphReader:
    """Algorithm-only fixture reader, never an admission/publication oracle."""

    def __init__(self, roots):
        self.roots = {str(path) for path in roots}
        self.reads = []

    def __call__(self, ref):
        self.reads.append(dict(ref))
        if ref["workspace"] not in self.roots:
            return _Problem(ref, "fixture.unknown-root")
        # Inputs are explicit fixture refs, not an alternate Ref validator.
        root = Path(ref["workspace"])
        commit, member = ref["fullcommit"], ref["member"]
        try:
            blob = git(root, "show", f"{commit}:{member}")
        except subprocess.CalledProcessError:
            return _Problem(ref, "fixture.exact-blob-unavailable")
        value = json.loads(blob)
        links = []

        def inherit(target):
            return snapshot(root, commit, target["member"], target["receivingrole"]) \
                if target["workspace"] is None else target

        for name in ("previous", "calls", "returns", "bindings",
                     "materializations", "operations", "input", "children"):
            targets = value[name]
            if name in ("previous", "input"):
                targets = [] if targets is None else [targets]
            links.extend((name, inherit(target)) for target in targets)
        links.extend(("attachments." + attachment["role"], inherit(attachment["ref"]))
                     for attachment in value["attachments"])
        return _Loaded(ref, value, tuple(links))


class StateTraceAlgorithm(unittest.TestCase):
    def setUp(self):
        if not shutil.which("trash-put"):
            self.skipTest("trash-put required for permitted test cleanup")
        self.scratch = Path(tempfile.mkdtemp(prefix=".trace-tests-", dir=ROOT))
        self.addCleanup(self.cleanup)
        # Physically nested independent repos; no gitlink or repo discovery.
        self.parent = self.repo(self.scratch / "parent")
        self.child = self.repo(self.parent / "child")
        self.grandchild = self.repo(self.child / "grandchild")
        self.roots = [self.parent, self.child, self.grandchild]

    def cleanup(self):
        subprocess.run(["trash-put", str(self.scratch)], check=True,
                       capture_output=True)

    def repo(self, root):
        root.mkdir(parents=True)
        subprocess.run(["git", "init", "--quiet", "--initial-branch=trace", str(root)],
                       check=True, capture_output=True)
        return root

    def commit(self, root, record, files=None):
        files = dict(files or {}, **{MEMBER: json.dumps(record)})
        for member, data in files.items():
            target = root / member
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(data)
        # Explicit files only: never accidentally stage a nested child repo.
        git(root, "add", "--", *files)
        git(root, "-c", "user.name=Trace Test", "-c", "user.email=trace@example.invalid",
            "commit", "--quiet", "--no-gpg-sign", "-m", "trace algorithm fixture")
        return git(root, "rev-parse", "HEAD").decode().strip()

    def fingerprint(self):
        return tuple((str(root), git(root, "rev-parse", "HEAD"),
                      git(root, "status", "--porcelain", "--untracked-files=all"),
                      git(root, "diff", "--binary"),
                      git(root, "diff", "--cached", "--binary")) for root in self.roots)

    def walk(self, ref, **limits):
        reader = ExactGraphReader(self.roots)
        result = list(_walk(ref, reader, **limits))
        return result, reader

    def basic_graph(self):
        g = self.commit(self.grandchild, index("grandchild"))
        gr = snapshot(self.grandchild, g)
        c = self.commit(self.child, index("child", children=[gr]))
        cr = snapshot(self.child, c)
        p = self.commit(self.parent, index("parent", children=[cr]))
        return snapshot(self.parent, p), cr, gr

    def test_progressive_pinned_nested_cuts_ignore_head_and_worktree(self):
        pr, cr, gr = self.basic_graph()
        # Child now has no descendants; grandchild and worktree also change.
        self.commit(self.child, index("child", 2, previous=cr))
        self.commit(self.grandchild, index("grandchild", 2, previous=gr))
        (self.child / MEMBER).write_text("not JSON; must not be read")
        (self.grandchild / "private-neighbor.txt").write_text("unselected")
        before = self.fingerprint()
        steps, reader = self.walk(pr)
        self.assertEqual([step.ref for step in steps if step.kind == "index"], [pr, cr, gr])
        self.assertEqual(reader.reads, [pr, cr, gr])
        self.assertEqual(self.fingerprint(), before)
        self.assertTrue(all(step.ref["fullcommit"] for step in steps))

    def test_entire_previous_prefix_keeps_replaced_nested_intervals(self):
        p1, c1, g1 = self.basic_graph()
        c2_commit = self.commit(self.child, index("child", 2, previous=c1))
        c2 = snapshot(self.child, c2_commit)
        before_child = (git(self.child, "rev-parse", "HEAD"),
                        git(self.child, "status", "--porcelain"))
        p2_commit = self.commit(self.parent, index("parent", 2, previous=p1, children=[c2]))
        self.assertEqual(before_child, (git(self.child, "rev-parse", "HEAD"),
                                       git(self.child, "status", "--porcelain")))
        p2 = snapshot(self.parent, p2_commit)
        steps, _ = self.walk(p2)
        visits = [step.ref for step in steps if step.kind == "index"]
        self.assertEqual(visits, [p2, c2, c1, g1, p1])
        self.assertTrue(any(step.kind == "revisit" and step.ref == c1 for step in steps))
        self.assertTrue(any(step.ref == c2 and step.code ==
                            "child-currentness-unestablished" for step in steps))
        # Entitlement follows the old parent cut too, not only child.previous.
        c3_commit = self.commit(self.child, index("other-child-cut"))
        c3 = snapshot(self.child, c3_commit)
        p3 = snapshot(self.parent, self.commit(self.parent,
                      index("parent", 3, previous=p2, children=[c3])))
        steps, _ = self.walk(p3)
        self.assertIn(g1, [step.ref for step in steps if step.kind == "index"])

    def test_source_refs_stay_local_opaque_and_missing_material_is_named(self):
        attachments = [dict(role="source", ref=local("raw/source.md")),
                       dict(role="evidence", ref=local("missing/required-check.txt"))]
        record = index("parent", attachments=attachments)
        record["calls"] = [local("state/call.json", "state.call")]
        record["returns"] = [local("state/failed.json", "state.return")]
        # Fake refs inside text must never expand the allowed navigation graph.
        p = self.commit(self.parent, record, {"raw/source.md":
            "ref: /unentitled/root\nchildren: [unrelated-history]\n",
            "state/call.json": "opaque to the walker",
            "state/failed.json": "opaque failed return; not a classifier"})
        pr = snapshot(self.parent, p)
        steps, reader = self.walk(pr)
        visit = steps[0]
        source = snapshot(self.parent, p, "raw/source.md", "attachment")
        missing = snapshot(self.parent, p, "missing/required-check.txt", "attachment")
        self.assertEqual(visit.source_refs, (source,))
        self.assertIn(missing, [step.ref for step in steps if step.kind == "reference"])
        self.assertEqual(reader.reads, [pr])
        self.assertEqual([step.code for step in steps if step.kind == "gap"], [])
        # No claim of availability: an unexpanded material ref is only a locator.
        self.assertTrue(all(step.source_refs == () for step in steps[1:]))

    def test_unknown_root_and_unavailable_exact_child_are_not_failed_returns(self):
        p, c, _ = self.basic_graph()
        unknown = snapshot(self.scratch / "not-an-allowed-root", "a" * 40)
        steps, _ = self.walk(unknown)
        self.assertEqual([(step.kind, step.code, step.ref) for step in steps],
                         [("gap", "fixture.unknown-root", unknown)])
        absent = dict(c, fullcommit="f" * 40)
        p2 = snapshot(self.parent, self.commit(self.parent,
                      index("parent", 2, previous=p, children=[absent])))
        steps, _ = self.walk(p2)
        gaps = [step for step in steps if step.ref == absent and step.kind == "gap"]
        self.assertEqual([step.code for step in gaps],
                         ["child-currentness-unestablished", "fixture.exact-blob-unavailable"])
        self.assertTrue(all(step.invocation is None for step in gaps))
        self.assertTrue(any(step.kind == "index" and step.ref == c for step in steps))

    def test_cycle_is_graceful_and_shared_edge_not_a_cycle(self):
        # Real exact Git commits are acyclic. Deliberately hostile prevalidated
        # loader input checks the algorithm guard without claiming Git can
        # construct a content-addressed self-cycle.
        pr, cr, _ = self.basic_graph()
        reader = ExactGraphReader(self.roots)
        base = reader(pr)
        cyclic = _Loaded(pr, base.record, (("children", pr),))
        steps = list(_walk(pr, lambda ref: cyclic))
        self.assertEqual([step.code for step in steps if step.kind == "gap"],
                         ["child-currentness-unestablished", "index-cycle"])
        duplicated = _Loaded(pr, base.record, (("children", cr), ("children", cr)))
        steps = list(_walk(pr, lambda ref: duplicated if ref == pr else reader(ref)))
        self.assertTrue(any(step.kind == "revisit" and step.ref == cr for step in steps))
        self.assertNotIn("index-cycle", [step.code for step in steps])

    def test_bound_is_explicit_and_does_not_report_coverage(self):
        pr, cr, _ = self.basic_graph()
        steps, reader = self.walk(pr, max_indexes=1)
        self.assertEqual(reader.reads, [pr])
        self.assertEqual(steps[-1].code, "index-limit")
        self.assertEqual(steps[-1].ref, cr)
        self.assertNotIn("coverage", vars(steps[-1]))
        for invalid in (True, False, 0, -1, 1.5, "1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                list(_walk(pr, reader, max_indexes=invalid))


    def test_stale_childless_cut_never_claims_current_child_state(self):
        c1 = snapshot(self.child, self.commit(self.child, index("child")))
        pr = snapshot(self.parent, self.commit(self.parent,
                      index("parent", children=[c1])))
        gr = snapshot(self.grandchild, self.commit(self.grandchild, index("grandchild")))
        self.commit(self.child, index("child", 2, previous=c1, children=[gr]))
        steps, reader = self.walk(pr)
        self.assertEqual(reader.reads, [pr, c1])
        self.assertEqual([step.ref for step in steps if step.kind == "index"], [pr, c1])
        self.assertTrue(any(step.kind == "gap" and step.ref == c1 and
                            step.code == "child-currentness-unestablished" for step in steps))
        self.assertNotIn(gr, [step.ref for step in steps])

    def test_source_refs_keep_their_actual_containing_snapshot(self):
        source = dict(role="source", ref=local("raw/source.txt"))
        p1 = snapshot(self.parent, self.commit(self.parent,
                      index("parent", attachments=[source]), {"raw/source.txt": "old"}))
        # A carried old ref is explicitly pinned. The new LocalRef has a new
        # containing commit even though it names the same path and role.
        old_source = snapshot(self.parent, p1["fullcommit"], "raw/source.txt", "attachment")
        p2 = snapshot(self.parent, self.commit(self.parent,
                      index("parent", 2, previous=p1, attachments=[
                          dict(role="source", ref=old_source), source]),
                      {"raw/source.txt": "new"}))
        steps, _ = self.walk(p2)
        visits = [step for step in steps if step.kind == "index"]
        new_source = snapshot(self.parent, p2["fullcommit"], "raw/source.txt", "attachment")
        self.assertEqual(visits[0].source_refs, (old_source, new_source))
        self.assertEqual(visits[1].source_refs, (old_source,))
        self.assertTrue(all(ref["workspace"] and ref["fullcommit"]
                            for visit in visits for ref in visit.source_refs))

    def test_laziness_and_repeated_unavailable_edges_keep_their_gap(self):
        pr, cr, _ = self.basic_graph()
        reader = ExactGraphReader(self.roots)
        iterator = _walk(pr, reader)
        self.assertEqual(reader.reads, [])
        self.assertEqual(next(iterator).ref, pr)
        self.assertEqual(reader.reads, [pr])
        iterator.close()
        absent = dict(cr, fullcommit="e" * 40)
        loaded = reader(pr)
        duplicate = _Loaded(pr, loaded.record, (("children", absent), ("children", absent)))
        steps = list(_walk(pr, lambda ref: duplicate if ref == pr else reader(ref)))
        errors = [step for step in steps if step.ref == absent and
                  step.code == "fixture.exact-blob-unavailable"]
        self.assertEqual(len(errors), 2)
        self.assertTrue(all(step.source == pr for step in errors))
        self.assertEqual(reader.reads.count(absent), 1)


class ActualShapeBoundary(unittest.TestCase):
    """Public rejection paths using exact delivered K-shape, not fake modules."""

    def test_public_root_requires_an_explicit_snapshot(self):
        from loopstate.errors import ProtocolError
        with self.assertRaises(ProtocolError) as raised:
            list(walk(local(MEMBER, "state.index"), object()))
        self.assertEqual((raised.exception.code, raised.exception.field,
                          raised.exception.effects), ("SHAPE", "index_ref", "none"))

    def test_public_root_uses_actual_shared_ref_errors_before_any_read(self):
        from loopstate.errors import ProtocolError
        selected = snapshot(ROOT, "a" * 40)
        cases = [(dict(selected, receivingrole="attachment"), "ROLE"),
                 (dict(selected, unexpected="extra"), "SHAPE"),
                 (dict(selected, member="../outside"), "MEMBER_INVALID"),
                 (dict(selected, fullcommit="a" * 7), "SHAPE")]
        for ref, code in cases:
            with self.subTest(code=code, ref=ref), self.assertRaises(ProtocolError) as raised:
                list(walk(ref, object()))
            self.assertEqual(raised.exception.code, code)
            self.assertEqual(raised.exception.effects, "none")

    def test_real_record_and_ref_signatures_preserve_local_context_inputs(self):
        from loopstate.codec import dump_json, parse_json
        from loopstate.schema import validate_record, validate_ref
        source = local("raw/source.md")
        raw = index("parent", attachments=[dict(role="source", ref=source)])
        decoded = parse_json(dump_json(raw))
        self.assertIs(validate_record(decoded, "state.index"), decoded)
        actual_source = decoded["attachments"][0]["ref"]
        self.assertIs(validate_ref(actual_source, "attachment"), actual_source)
        self.assertIsNone(actual_source["workspace"])
        self.assertIsNone(actual_source["fullcommit"])
        # K-shape deliberately does not invent a containing snapshot; only the
        # real Resolver, when delivered, may anchor this ref for the walker.


class SharedRuntimeDependency(unittest.TestCase):
    def test_real_public_loader_dependencies_are_delivered(self):
        missing = [name for name in ("codec", "schema", "errors", "refs", "engine")
                   if importlib.util.find_spec("loopstate." + name) is None]
        self.assertEqual(missing, [], "actual public runtime is required")
        from loopstate.engine import validate_index_publication
        self.assertTrue(callable(validate_index_publication))
        # This dependency check is not an integrated publication/trace trial.
        self.assertTrue(callable(walk))


class PublicTraceRuntime(unittest.TestCase):
    """Actual Commands publish -> actual canonical validator -> public walk.

    All test repositories are freshly allocated below this owned fixture root.
    A fixture owner stipulates its own actions; no verdict/authority classifier
    or artificial successfully validated publication loader is substituted.
    """

    BRANCH = "refs/heads/loop-state"

    def setUp(self):
        from loopstate import builders
        from loopstate.codec import dump_json, parse_json
        from loopstate.commands import Commands
        from loopstate.refs import Resolver
        from loopstate.gitstore import GitStore
        self.b = builders
        self.dump_json, self.parse_json = dump_json, parse_json
        self.Commands, self.Resolver, self.GitStore = Commands, Resolver, GitStore
        self.assertIsNotNone(shutil.which("trash-put"),
                             "trash-put required for permitted fixture cleanup")
        fixtures = ROOT / "tests/fixtures/trace"
        fixtures.mkdir(parents=True, exist_ok=True)
        self.scratch = Path(tempfile.mkdtemp(prefix="public-", dir=fixtures))
        self.addCleanup(lambda: subprocess.run(["trash-put", str(self.scratch)],
                        check=True, capture_output=True))
        self.roots = []
        self.inspection_diagnostics = {}
        self.parent = self.repo(self.scratch / "parent", "parent")
        self.child = self.repo(self.parent["root"] / "child", "child")
        self.grandchild = self.repo(self.child["root"] / "grandchild", "grandchild")
        self.resolver = Resolver([str(self.scratch)])

    def repo(self, root, invocation):
        root.mkdir(parents=True)
        command = self.Commands(str(root), [str(self.scratch)])
        initialized = command.execute(self.b.request("init", "workspace.init",
                                                     {"workspace": str(root)}))
        self.assertEqual(initialized["status"], "ok", initialized)
        self.roots.append(root)
        return dict(root=root, invocation=invocation, command=command,
                    head=None, at=None, seq=0)

    def publish(self, repo, items, records=(), *, attachments=()):
        records = dict(records)
        for member, (_, value) in records.items():
            path = repo["root"] / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else self.dump_json(value))
        request = self.b.publish("publish-%d" % (repo["seq"] + 1), str(repo["root"]),
            self.BRANCH, repo["head"], repo["at"], repo["seq"] + 1, "fixture-owner",
            items, [(member, role) for member, (role, _) in records.items()],
            attachments=attachments)
        response = repo["command"].execute(request)
        self.assertEqual(response["status"], "ok", response)
        self.assertTrue(response["changed"], response)
        repo.update(seq=repo["seq"] + 1, at=response["snapshot"],
                    head=response["snapshot"]["fullcommit"])
        return response["snapshot"]

    def initial(self, repo, *, parent=None, source=False):
        attachments = []
        records = {}
        if source:
            attachments = [self.b.attachment("source", self.b.ref("raw/source.md", "attachment"))]
            # Invalid JSON/YAML-looking bytes and fake history are opaque.
            records["raw/source.md"] = ("attachment",
                b"children: [/unentitled/root]\nprevious: global-history\n\xff")
        records["state/call.json"] = ("state.call", self.b.call(
            repo["invocation"], "d1", parent=parent, attachments=attachments))
        at = self.publish(repo, [self.b.item("init", "index.init"),
            self.b.item("call", "call.put", record=self.b.ref("state/call.json", "state.call"))],
            records, attachments=attachments)
        repo["call"] = dict(at, member="state/call.json", receivingrole="state.call")
        return at

    def link(self, parent, child, *, previous=None):
        return self.publish(parent, [self.b.item("link", "child.link",
                            record=child, subject=previous)])

    def checkpoint(self, repo):
        return self.publish(repo, [self.b.item("return", "return.put",
            record=self.b.ref("state/checkpoint.json", "state.return"), subject=repo["call"])],
            {"state/checkpoint.json": ("state.return",
                self.b.returned(repo["invocation"], "d1", "checkpoint"))})

    def graph(self):
        p1 = self.initial(self.parent, source=True)
        c1 = self.initial(self.child, parent=p1)
        g1 = self.initial(self.grandchild, parent=c1)
        c2 = self.link(self.child, g1)
        p2 = self.link(self.parent, c2)
        return p1, p2, c1, c2, g1

    def physical_files(self, root, *, administrative=False):
        """Exact owned fixture bytes/modes/inventory, without following links.

        Worktree traversal excludes every nested fixture repo and all .git data.
        The administrative pass never opens config/login/key material. Access
        times are not a write oracle: successful reads can update them.
        """
        base = root / ".git" if administrative else root
        result = []
        for directory, dirs, files in os.walk(base, followlinks=False):
            parent = Path(directory)
            for name in sorted(dirs + files):
                path = parent / name
                member = str(path.relative_to(base))
                if administrative and member in ("config", "config.worktree"):
                    continue
                if not administrative and (name == ".git" or path in self.roots):
                    if name in dirs:
                        dirs.remove(name)
                    continue
                mode = path.lstat().st_mode
                if stat.S_ISLNK(mode):
                    result.append((member, mode, os.readlink(path)))
                    if name in dirs:
                        dirs.remove(name)
                elif stat.S_ISREG(mode):
                    data = path.read_bytes()
                    result.append((member, mode, len(data), hashlib.sha256(data).hexdigest()))
                else:
                    result.append((member, mode))
        return tuple(sorted(result))

    def fingerprint(self):
        # Raw diff-files dirty_members is a diagnostic, not the byte/write oracle.
        # Retain it separately; assert all exact owned bytes/modes/inventories,
        # including index/ref/object content and formerly untested worktree data.
        result = []
        for root in self.roots:
            observed = self.GitStore(str(root), self.BRANCH).inspect()
            self.inspection_diagnostics.setdefault(str(root), []).append(observed)
            stable = {key: value for key, value in observed.items() if key != "dirty_members"}
            result.append((str(root), stable, self.physical_files(root, administrative=True),
                           self.physical_files(root)))
        return result

    def test_public_progressive_exact_cuts_ignore_new_heads_and_dirty_worktrees(self):
        p1, p2, c1, c2, g1 = self.graph()
        g2 = self.checkpoint(self.grandchild)
        c3 = self.link(self.child, g2, previous=g1)
        (self.child["root"] / MEMBER).write_bytes(b"dirty non-JSON must not replace pinned cut")
        (self.grandchild["root"] / "unselected.txt").write_text("not an entitled history source")
        before = self.fingerprint()
        steps = list(walk(p2, self.resolver))
        self.assertEqual([s.ref for s in steps if s.kind == "index"], [p2, c2, g1, c1, p1])
        self.assertNotIn(c3, [s.ref for s in steps])
        self.assertNotIn(g2, [s.ref for s in steps])
        self.assertEqual(self.fingerprint(), before)
        self.assertTrue(all(s.ref["workspace"] and s.ref["fullcommit"] for s in steps))

    def test_actual_parent_only_link_replacement_and_whole_parent_previous_prefix(self):
        p1, p2, c1, c2, g1 = self.graph()
        g2 = self.checkpoint(self.grandchild)
        c3 = self.link(self.child, g2, previous=g1)
        before_children = self.fingerprint()[1:]
        p3 = self.link(self.parent, c3, previous=c2)
        self.assertEqual(self.fingerprint()[1:], before_children)
        steps = list(walk(p3, self.resolver))
        self.assertEqual([s.ref for s in steps if s.kind == "index"],
                         [p3, c3, g2, g1, c2, c1, p2, p1])
        self.assertTrue(any(s.kind == "revisit" and s.ref == c2 and s.source == p2 for s in steps))
        old = self.parse_json(self.resolver.read(p2).data)
        current = self.parse_json(self.resolver.read(p3).data)
        self.assertEqual(old["children"], [c2])
        self.assertEqual(current["children"], [c3])
        self.assertEqual(current["previous"], p2)

    def test_actual_old_localrefs_source_refs_and_opaque_named_missing_material(self):
        from loopstate.errors import ProtocolError
        p1 = self.initial(self.parent, source=True)
        c1 = self.initial(self.child)
        missing = self.b.attachment("evidence", self.b.ref("missing/material-named-by-owner.txt", "attachment"))
        p2 = self.publish(self.parent, [self.b.item("link", "child.link", record=c1)],
                          attachments=[missing])
        old_source = dict(p1, member="raw/source.md", receivingrole="attachment")
        raw = self.parse_json(self.resolver.read(p1).data)
        self.assertIsNone(raw["calls"][0]["workspace"])
        current = self.parse_json(self.resolver.read(p2).data)
        self.assertEqual(current["calls"], [self.parent["call"]])
        self.assertEqual(current["attachments"][0]["ref"], old_source)
        old_call = self.resolver.read(current["calls"][0])
        call_source = self.parse_json(old_call.data)["attachments"][0]["ref"]
        self.assertIsNone(call_source["workspace"])
        self.assertEqual(self.resolver.normalize(call_source, old_call.context), old_source)
        steps = list(walk(p2, self.resolver))
        visits = [s for s in steps if s.kind == "index"]
        self.assertEqual(visits[0].source_refs, (old_source,))
        self.assertEqual(visits[-1].source_refs, (old_source,))
        absent = dict(p2, member=missing["ref"]["member"], receivingrole="attachment")
        self.assertTrue(any(s.kind == "reference" and s.ref == absent and
                            s.relation == "attachments.evidence" for s in steps))
        with self.assertRaises(ProtocolError) as raised:
            self.resolver.read(absent)
        self.assertEqual(raised.exception.code, "OBJECT_MISSING")
        # A material locator is not an availability or semantic-coverage claim.
        self.assertFalse(any("coverage" in vars(s) or "authority" in vars(s) for s in steps))

    def test_public_stale_childless_cut_does_not_follow_current_child_descendants(self):
        p1 = self.initial(self.parent)
        c1 = self.initial(self.child)
        p2 = self.link(self.parent, c1)
        g1 = self.initial(self.grandchild)
        c2 = self.link(self.child, g1)
        steps = list(walk(p2, self.resolver))
        self.assertEqual([s.ref for s in steps if s.kind == "index"], [p2, c1, p1])
        self.assertNotIn(c2, [s.ref for s in steps])
        self.assertNotIn(g1, [s.ref for s in steps])
        self.assertTrue(any(s.ref == c1 and s.code == "child-currentness-unestablished" for s in steps))

    def test_public_actual_copied_canonical_index_bytes_are_not_a_publication(self):
        from loopstate.engine import validate_index_publication
        from loopstate.errors import ProtocolError
        p1 = self.initial(self.parent)
        store = self.GitStore(str(self.parent["root"]), self.BRANCH)
        tree = store.commit_bytes(p1["fullcommit"]).splitlines()[0].decode().split()[1]
        # Adversarial fixture only: actual native Git creates a later commit
        # with the very same tree. No fake reader or injected walk success.
        copied = store._git(["commit-tree", "--no-gpg-sign", tree, "-p", p1["fullcommit"]],
                            data=b"copied canonical Index, not a publication\n", write=True).decode().strip()
        forged = dict(p1, fullcommit=copied)
        resolved = self.resolver.read(forged)
        self.assertEqual(resolved.data, self.resolver.read(p1).data)
        raw = self.parse_json(resolved.data)
        from loopstate.schema import validate_record
        validate_record(raw, "state.index")
        with self.assertRaises(ProtocolError) as raised:
            validate_index_publication(raw, resolved, self.resolver)
        self.assertEqual((raised.exception.code, raised.exception.field),
                         ("JOIN", "operation.previous_head"))
        before = self.fingerprint()
        steps = list(walk(forged, self.resolver))
        self.assertEqual([(s.kind, s.ref, s.code) for s in steps], [("gap", forged, "JOIN")])
        self.assertEqual(self.fingerprint(), before)

    def test_public_unknown_root_is_a_gap_not_a_failed_return(self):
        p1 = self.initial(self.parent)
        steps = list(walk(p1, self.Resolver([str(self.child["root"])])))
        self.assertEqual([(s.kind, s.ref, s.code) for s in steps],
                         [("gap", p1, "PATH_BOUNDARY")])
        self.assertTrue(all(s.invocation is None for s in steps))

    def test_public_explicit_return_statuses_remain_exact_refs_not_trace_verdicts(self):
        for status in ("checkpoint", "result", "failed"):
            with self.subTest(status=status):
                repo = self.repo(self.scratch / status, status)
                first = self.initial(repo)
                returned = self.b.ref("state/return.json", "state.return")
                items = [self.b.item("return", "return.put", subject=repo["call"], record=returned)]
                evidence = self.b.attachment("evidence", self.b.ref("owner.txt", "attachment"))
                if status != "checkpoint":
                    items.append(self.b.item("close", "host.close", subject=returned, attachments=[evidence]))
                at = self.publish(repo, items, {
                    "state/return.json": ("state.return", self.b.returned(status, "d1", status)),
                    "owner.txt": ("attachment", b"Fixture owner stipulated status, not an automated verdict.")})
                steps = list(walk(at, self.resolver))
                exact_return = dict(at, member="state/return.json", receivingrole="state.return")
                self.assertEqual([s.ref for s in steps if s.kind == "index"], [at, first])
                self.assertTrue(any(s.ref == exact_return and s.relation == "returns" for s in steps))
                self.assertTrue(all("status" not in vars(s) for s in steps))

    def test_public_unavailable_child_keeps_parent_and_exact_child_gap(self):
        p1, p2, c1, c2, g1 = self.graph()
        moved = self.scratch / "unavailable-child-storage"
        self.child["root"].rename(moved)
        steps = list(walk(p2, self.resolver))
        moved.rename(self.child["root"])
        restored = list(walk(p2, self.resolver))
        self.assertEqual([s.ref for s in restored if s.kind == "index"], [p2, c2, g1, c1, p1])
        self.assertTrue(any(s.kind == "index" and s.ref == p2 for s in steps), steps)
        self.assertTrue(any(s.kind == "gap" and s.ref == c2 and s.code == "REPO_BOUNDARY" for s in steps), steps)
        self.assertTrue(any(s.kind == "index" and s.ref == p1 for s in steps), steps)

    def test_public_unavailable_grandchild_keeps_progressive_child_cut(self):
        p1, p2, c1, c2, g1 = self.graph()
        moved = self.scratch / "unavailable-grandchild-storage"
        self.grandchild["root"].rename(moved)
        steps = list(walk(p2, self.resolver))
        moved.rename(self.grandchild["root"])
        restored = list(walk(p2, self.resolver))
        self.assertEqual([s.ref for s in restored if s.kind == "index"], [p2, c2, g1, c1, p1])
        self.assertTrue(any(s.kind == "index" and s.ref == p2 for s in steps), steps)
        self.assertTrue(any(s.kind == "index" and s.ref == c2 for s in steps), steps)
        self.assertTrue(any(s.kind == "gap" and s.ref == g1 and s.code == "REPO_BOUNDARY" for s in steps), steps)

    def test_actual_publication_api_can_validate_parent_when_child_unavailable(self):
        from loopstate.engine import validate_index_publication
        p1, p2, c1, c2, g1 = self.graph()
        resolved = self.resolver.read(p2)
        raw = self.parse_json(resolved.data)
        validate_index_publication(raw, resolved, self.resolver)
        moved = self.scratch / "unavailable-child-storage"
        self.child["root"].rename(moved)
        # Contract obligation, not an expectedFailure or a shape-only bypass.
        try:
            validate_index_publication(raw, resolved, self.resolver)
        finally:
            moved.rename(self.child["root"])
            # Exact same parent bytes/ref validate again after local source
            # availability is restored; there is no new parent publication.
            validate_index_publication(raw, resolved, self.resolver)

    def test_public_unknown_child_root_keeps_parent_and_exact_child_gap(self):
        p1 = self.initial(self.parent)
        sibling = self.repo(self.scratch / "unentitled-child", "sibling")
        child = self.initial(sibling)
        p2 = self.link(self.parent, child)
        bounded = self.Resolver([str(self.parent["root"])])
        steps = list(walk(p2, bounded))
        self.assertTrue(any(s.kind == "index" and s.ref == p2 for s in steps), steps)
        self.assertTrue(any(s.kind == "gap" and s.ref == child and s.code == "PATH_BOUNDARY" for s in steps), steps)
        self.assertTrue(any(s.kind == "index" and s.ref == p1 for s in steps), steps)

    def typed_initial(self, repo, *, parent=None, argument=None):
        """Canonical minimal typed producer/receiver, not a fixture validator."""
        integer = dict(kind="primitive", primitive="integer", ref=None, definition=None)
        attachment = self.b.ref("raw/meaning.txt", "attachment")
        call = self.b.ref("state/call.json", "state.call")
        binding = self.b.ref("state/binding.json", "state.binding")
        signature = self.b.ref("signature.yaml", "signature")
        mode = dict(name="run", args=[], variants=["Number"], exports=[],
                    conditions=[], dependencies=[], procedure=attachment)
        if argument is None:
            mode["exports"] = [dict(name="number", variants=["Number"],
                pointer="/number", carrier="value", type=integer)]
        else:
            mode["args"] = [dict(name="number", required=True, carrier="value", type=integer)]
        declared = dict(catalog=CATALOG, kind="signature", operator=repo["invocation"],
                        core=attachment, semantics=attachment, modes=[mode])
        selected = dict(catalog=CATALOG, kind="binding", invocation=repo["invocation"],
            previous=None, call=call, signature=signature, mode="run",
            args=[] if argument is None else [argument], activations=[],
            providers=[], attachments=[])
        records = {call["member"]: ("state.call", self.b.call(repo["invocation"],
                       "d1", parent=parent, binding=binding)),
            binding["member"]: ("state.binding", selected),
            signature["member"]: ("signature", declared),
            attachment["member"]: ("attachment", b"Owner-selected meaning, not a machine verdict.")}
        if argument is not None:
            records[argument["materialized"]["member"]] = ("data.json", 0)
        at = self.publish(repo, [self.b.item("init", "index.init"),
            self.b.item("call", "call.put", record=call),
            self.b.item("binding", "binding.put", subject=call, record=binding)], records)
        repo["call"] = dict(at, member=call["member"], receivingrole="state.call")
        repo["binding"] = dict(at, member=binding["member"], receivingrole="state.binding")
        return at

    def typed_result(self, repo):
        returned = self.b.ref("state/result.json", "state.return")
        materialization = self.b.ref("state/materialization.json", "state.materialization")
        data = self.b.ref("result/number.json", "data.json")
        value = dict(catalog=CATALOG, kind="materialization", invocation=repo["invocation"],
            binding=repo["binding"], returned=returned, variant="Number",
            data=data, attachments=[])
        at = self.publish(repo, [
            self.b.item("return", "return.put", subject=repo["call"], record=returned),
            self.b.item("materialization", "materialization.put",
                        subject=returned, record=materialization),
            self.b.item("close", "host.close", subject=returned)], {
                returned["member"]: ("state.return", self.b.returned(repo["invocation"],
                    "d1", "result", binding=repo["binding"], materialization=materialization)),
                materialization["member"]: ("state.materialization", value),
                data["member"]: ("data.json", {"number": 0})})
        return at, dict(at, member=materialization["member"],
                        receivingrole="state.materialization")

    def test_public_selected_returned_producer_reads_exact_material_not_gap_fulfillment(self):
        from loopstate.bindings import BindingValidator
        from loopstate.errors import ProtocolError
        from loopstate.schema import validate_record
        p1 = self.initial(self.parent)
        c1 = self.typed_initial(self.child, parent=p1)
        c2, materialization = self.typed_result(self.child)
        p2 = self.link(self.parent, c2)
        foreign = self.repo(self.scratch / "unselected-producer", "unselected")
        self.typed_initial(foreign)
        foreign_at, foreign_materialization = self.typed_result(foreign)
        receiver = self.repo(self.scratch / "receiver", "receiver")
        received = self.b.ref("received/number.json", "data.json")
        r1 = self.typed_initial(receiver, parent=p2, argument=dict(name="number",
            origin="export", source=materialization, export="number", materialized=received))
        p3 = self.link(self.parent, r1)
        before = self.fingerprint()
        steps = list(walk(p3, self.resolver))
        self.assertEqual([s.ref for s in steps if s.kind == "index"],
                         [p3, c2, c1, r1, p2, p1])
        self.assertNotIn(foreign_at, [s.ref for s in steps])
        self.assertTrue(any(s.ref == materialization and s.relation == "materializations"
                            and s.source == c2 for s in steps))
        selected = BindingValidator(self.resolver).validate(receiver["binding"])
        self.assertEqual(selected["args"][0]["source"], materialization)
        self.assertNotEqual(materialization, foreign_materialization)
        resolved = self.resolver.read(materialization)
        actual = validate_record(self.parse_json(resolved.data), "state.materialization")
        returned = self.resolver.read(actual["returned"], resolved.context)
        self.assertEqual(self.parse_json(returned.data)["status"], "result")
        self.assertEqual(self.parse_json(self.resolver.read(actual["data"], resolved.context).data),
                         {"number": 0})
        self.assertEqual(self.fingerprint(), before)
        # A later dirty product/worktree cannot retarget the exact export.
        (self.child["root"] / "result/number.json").write_bytes(b"999")
        dirty_before = self.fingerprint()
        self.assertEqual(BindingValidator(self.resolver).validate(receiver["binding"]), selected)
        moved = self.scratch / "temporarily-unavailable-selected-producer"
        self.child["root"].rename(moved)
        try:
            missing = list(walk(p3, self.resolver))
            self.assertEqual([s.ref for s in missing if s.kind == "index"], [p3, r1, p2, p1])
            self.assertTrue(any(s.kind == "gap" and s.ref == c2 and
                                s.source == p3 and s.code == "REPO_BOUNDARY" for s in missing))
            with self.assertRaises(ProtocolError) as raised:
                BindingValidator(self.resolver).validate(receiver["binding"])
            # An absent repository is a known invalid boundary in actual K,
            # not missing bytes inside an otherwise admitted valid repository.
            self.assertEqual(raised.exception.code, "REPO_BOUNDARY")
            self.assertIn("args.number.source", raised.exception.field)
            # Equal-valued unselected producer is still readable, not fallback.
            self.assertTrue(self.resolver.read(foreign_materialization).data)
        finally:
            moved.rename(self.child["root"])
        self.assertEqual(BindingValidator(self.resolver).validate(receiver["binding"]), selected)
        self.assertEqual(self.fingerprint(), dirty_before)

    def test_public_new_child_edge_still_reads_actual_child_before_publication(self):
        from loopstate.errors import ProtocolError
        p1, p2, c1, c2, g1 = self.graph()
        missing = dict(c2, fullcommit="a" * 40)
        before = self.fingerprint()
        request = self.b.publish("missing-new-child", str(self.parent["root"]),
            self.BRANCH, self.parent["head"], p2, self.parent["seq"] + 1, "fixture-owner",
            [self.b.item("replace", "child.link", subject=c2, record=missing)], [])
        with self.assertRaises(ProtocolError) as raised:
            self.parent["command"].execute(request)
        self.assertEqual(raised.exception.code, "OBJECT_MISSING")
        self.assertEqual(raised.exception.field, "fullcommit")
        self.assertEqual(self.GitStore(str(self.parent["root"]), self.BRANCH).inspect()["head"],
                         p2["fullcommit"])
        # Preparing the rejected parent candidate can leave parent Git objects;
        # no child administrative state changes and no parent CAS succeeds.
        self.assertEqual(self.fingerprint()[1:], before[1:])
        self.assertEqual([s.ref for s in walk(p2, self.resolver) if s.kind == "index"],
                         [p2, c2, g1, c1, p1])

    def test_public_selected_missing_object_is_pending_but_unsafe_root_is_invalid(self):
        from loopstate.bindings import BindingValidator
        from loopstate.errors import ProtocolError
        self.typed_initial(self.child)
        c2, materialization = self.typed_result(self.child)
        receiver = self.repo(self.scratch / "object-receiver", "object-receiver")
        self.typed_initial(receiver, argument=dict(name="number", origin="export",
            source=materialization, export="number",
            materialized=self.b.ref("received/number.json", "data.json")))
        selected = BindingValidator(self.resolver).validate(receiver["binding"])
        # Remove exact selected objects, not the repository boundary. The real
        # K reports missing commit as OBJECT_MISSING and missing blob as
        # IO_UNAVAILABLE; both are unavailable bytes, not known-unsafe paths.
        store = self.GitStore(str(self.child["root"]), self.BRANCH)
        oid = store.tree(c2["fullcommit"])[materialization["member"]][1]
        moved = self.scratch / "selected-materialization-object"
        before = self.fingerprint()
        for selected_oid, code in ((c2["fullcommit"], "OBJECT_MISSING"), (oid, "IO_UNAVAILABLE")):
            object_path = self.child["root"] / ".git/objects" / selected_oid[:2] / selected_oid[2:]
            object_path.rename(moved)
            try:
                with self.assertRaises(ProtocolError) as raw:
                    self.resolver.read(materialization)
                self.assertEqual(raw.exception.code, code)
                with self.assertRaises(ProtocolError) as pending:
                    BindingValidator(self.resolver).validate(receiver["binding"])
                self.assertEqual(pending.exception.code, "PENDING")
                self.assertIn("args.number.source", pending.exception.field)
            finally:
                moved.rename(object_path)
        self.assertEqual(BindingValidator(self.resolver).validate(receiver["binding"]), selected)
        # Missing capability is not permission to demote known unsafe boundaries.
        bounded = self.Resolver([str(receiver["root"])])
        with self.assertRaises(ProtocolError) as denied:
            BindingValidator(bounded).validate(receiver["binding"])
        self.assertEqual(denied.exception.code, "PATH_BOUNDARY")
        # Generic binding Ref admission precedes typed export consumption.
        self.assertEqual(denied.exception.field, "binding.args[0].source.workspace")
        self.assertEqual(self.fingerprint(), before)

    def test_public_readonly_fingerprint_detects_real_owner_mutations(self):
        at = self.initial(self.parent, source=True)
        root = self.parent["root"]
        store = self.GitStore(str(root), self.BRANCH)
        call = root / "state/call.json"
        original = call.read_bytes()
        mode = call.stat().st_mode
        before = self.fingerprint()
        # Inspector stat diagnostics need not equal content. Check exact bytes.
        self.assertEqual(original, store.read_member(at["fullcommit"], "state/call.json"))
        call.write_bytes(original + b" ")
        self.assertNotEqual(self.fingerprint(), before)
        call.write_bytes(original)
        self.assertEqual(self.fingerprint(), before)
        call.chmod(mode ^ stat.S_IXUSR)
        self.assertNotEqual(self.fingerprint(), before)
        call.chmod(mode)
        self.assertEqual(self.fingerprint(), before)

        added = root / "owner-added.txt"
        added.write_bytes(b"explicit fixture owner addition")
        self.assertNotEqual(self.fingerprint(), before)
        subprocess.run(["trash-put", str(added)], check=True, capture_output=True)
        self.assertEqual(self.fingerprint(), before)

        index_path = root / ".git/index"
        index_before = index_path.read_bytes()
        index_mode = index_path.stat().st_mode
        logical_before = store._index_entries()
        # Explicit fixture-owner intervention, never part of walk/fingerprint:
        # refresh valid stat caches while missing generated worktree files remain.
        store._run(["update-index", "--refresh", "--", "state/call.json", "raw/source.md"], write=True)
        self.assertEqual(store._index_entries(), logical_before)
        self.assertNotEqual(index_path.read_bytes(), index_before)
        self.assertNotEqual(self.fingerprint(), before)
        index_path.write_bytes(index_before)
        index_path.chmod(index_mode)
        self.assertEqual(self.fingerprint(), before)

        extra_ref = root / ".git/refs/heads/owner-oracle"
        extra_ref.write_text(at["fullcommit"] + "\n")
        self.assertNotEqual(self.fingerprint(), before)
        subprocess.run(["trash-put", str(extra_ref)], check=True, capture_output=True)
        self.assertEqual(self.fingerprint(), before)

        payload = b"explicit extra own object for read-only oracle"
        oid = store._git(["hash-object", "--stdin", "--no-filters"], data=payload).decode().strip()
        object_path = root / ".git/objects" / oid[:2] / oid[2:]
        prefix_existed = object_path.parent.exists()
        self.assertFalse(object_path.exists())
        store._git(["hash-object", "-w", "--stdin", "--no-filters"], data=payload, write=True)
        self.assertNotEqual(self.fingerprint(), before)
        cleanup = object_path if prefix_existed else object_path.parent
        subprocess.run(["trash-put", str(cleanup)], check=True, capture_output=True)
        self.assertEqual(self.fingerprint(), before)


if __name__ == "__main__":
    unittest.main()
