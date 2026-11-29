"""Fixture-only observations/holds, derived from the current public safety helper.

No state interpreter or recovery API: the real public CLI performs every join.
Only native files in these newly owned repositories are inspected. Config bodies
are never read. A recorded fixture-owner choice is not product authority.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from loopstate import builders as b
from loopstate.codec import dump_json, parse_json
from loopstate.gitstore import GitStore
from loopstate.publication import anchor
from loopstate.refs import Context, Resolver
from loopstate.schema import validate_result

BRANCH = "refs/heads/loop-state"
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
MUTATING = {"publish", "workspace.create", "workspace.init", "git.diff", "ref.read-exact"}


class PublicationObservation:
    def __init__(self, case, workspace, evidence, scripts):
        self.case, self.workspace = case, Path(workspace)
        self.evidence, self.scripts = Path(evidence), Path(scripts)
        self.evidence.mkdir(exist_ok=False)
        self.roots = [str(case.directory)]
        self.number, self.pending, self.next_decision = 0, None, None
        self.payloads = set()
        self.save("fixture.json", dict(case=case.id(), workspace=str(workspace),
            scripts=str(scripts), roots=self.roots))

    def save(self, member, value):
        target = self.evidence / member
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(value if isinstance(value, bytes) else dump_json(value))

    def native(self, label):
        store, gitdir = GitStore(str(self.workspace), BRANCH), self.workspace / ".git"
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

    def prepare(self, items=None):
        self.case.assertIsNone(self.pending,
            "Unknown workspace is held BEFORE writer and fixture file staging")
        if items is not None and self.next_decision is not None:
            self.case.assertEqual([i["action"] for i in items], self.next_decision["next_actions"])
            self.case.assertEqual(items, self.next_decision["next_items"])

    def _held_read(self, request):
        """Only the held operation's selected head/base/sequence can be inspected."""
        held = self.pending["request"]
        self.case.assertIsNotNone(held, "Missing request identity cannot be dispositioned")
        args = held["arguments"]
        if request["command"] == "workspace.inspect":
            self.case.assertEqual(request["arguments"], {"workspace": str(self.workspace)})
        else:
            self.case.assertIn(request["command"], {"check", "read"})
            self.case.assertEqual(request["arguments"]["at"], args["base"])
            if request["command"] == "read":
                self.case.assertEqual(request["arguments"]["select"], "operation")
                self.case.assertIn(request["arguments"]["seq"], {args["seq"], args["seq"] - 1})

    def invoke(self, request):
        command, decision = request["command"], None
        if command in MUTATING:
            self.prepare(request["arguments"]["items"] if command == "publish" else None)
        elif self.pending is not None:
            self._held_read(request)
        if self.next_decision is not None and command in MUTATING:
            self.case.assertEqual(command, "publish")
            decision = self.next_decision
            args = request["arguments"]
            digest = sha256(dump_json({"command": command, "arguments": args})).hexdigest()
            self.case.assertNotEqual(digest, decision["rejected_hash"], "Never retry Unknown")
            self.case.assertEqual((args["expected_head"], args["seq"], args["workspace"]),
                (decision["head"], decision["seq"], decision["workspace"]))
            self.next_decision = None
        self.number += 1
        label = "%03d" % self.number
        before = self.native(label + "/before")
        data = dump_json(request)
        self.save(label + "/stdin.json", data)
        argv = [sys.executable, "-I", "-B", str(self.scripts / "state.py"),
            "--workspace", str(self.workspace), "--read-root", str(self.case.directory)]
        # A transport failure/contradictory reply must leave the writer held even
        # if parsing or an assertion fails before a structured Result is known.
        provisional = dict(label=label, request=deepcopy(request), before=before,
            response=None, state="unconfirmed transport")
        was_pending = self.pending
        if command in MUTATING:
            self.pending = provisional
        try:
            process = subprocess.run(argv, input=data, capture_output=True, env=ENV, timeout=60)
        except subprocess.TimeoutExpired as error:
            self.pending = provisional
            self.save(label + "/stdout.partial", error.stdout or b"")
            self.save(label + "/stderr.partial", error.stderr or b"")
            self.save(label + "/timeout.json", dict(argv=argv, seconds=60))
            self.native(label + "/after-timeout")
            raise
        self.save(label + "/stdout.json", process.stdout)
        self.save(label + "/stderr.txt", process.stderr)
        self.save(label + "/process.json", dict(argv=argv, env=ENV, exit=process.returncode,
            stdin_sha256=sha256(data).hexdigest(), stdout_sha256=sha256(process.stdout).hexdigest(),
            stderr_sha256=sha256(process.stderr).hexdigest()))
        after = self.native(label + "/after")
        self.last = dict(label=label, request=deepcopy(request), before=before, after=after)
        self.case.assertEqual(process.stderr, b"")
        self.case.assertEqual(process.stdout.count(b"\n"), 1, process.stdout)
        response = parse_json(process.stdout)
        validate_result(response)
        self.last.update(response=response, exit=process.returncode)
        uncertain = response["status"] == "unknown" or response["changed"] is None or any(
            d["effects"] in {"partial", "unknown"} for d in response["diagnostics"])
        self.pending = deepcopy(self.last) if uncertain else was_pending
        if decision is not None:
            self.save(label + "/actual-different-operation.json", dict(decision=decision,
                request=request, request_hash=digest, response=response, exit=process.returncode))
        with (self.case.directory / "public-transcript.jsonl").open("ab") as stream:
            stream.write(dump_json(dict(workspace=str(self.workspace), request=request,
                result=response, exit=process.returncode, transport="isolated CLI")) + b"\n")
        return response, process.returncode

    def unchanged(self, observation=None, *, physical=False):
        observation = observation or self.last
        for key in ("head_ref", "head", "index_sha256", "index_entries", "tree", "reachable"):
            self.case.assertEqual(observation["before"][key], observation["after"][key], key)
        if physical:
            self.case.assertEqual(observation["before"], observation["after"])

    def refusal(self, response, code, *, cause, field, item):
        self.case.assertEqual((code, response["status"], response["changed"], response["snapshot"]),
            (4, "unknown", None, None), response)
        self.case.assertEqual(response["diagnostics"], [dict(code=cause, field=field, item=item,
            phase="verify", effects="partial")])
        self.case.assertEqual(response["items"], [dict(id=i["id"], status="not-published", refs=[])
            for i in self.last["request"]["arguments"]["items"]])
        self.unchanged()
        self.case.assertLess(set(self.last["before"]["objects"]), set(self.last["after"]["objects"]))
        self.case.assertLess(set(self.last["before"]["private_indexes"]),
            set(self.last["after"]["private_indexes"]))
        self.case.assertEqual(self.pending["response"], response)

    def reconcile(self, *, reason, next_items):
        """Known verify-only refusal + exact absence, then owner DIFFERENT work."""
        held = self.pending
        self.case.assertIsNotNone(held)
        response, request = held["response"], held["request"]
        self.case.assertIsNotNone(response, "Apply/reply/transport Unknown stays held")
        self.case.assertEqual(request["command"], "publish")
        self.case.assertEqual(response["diagnostics"][0]["phase"], "verify")
        self.case.assertEqual(response["diagnostics"][0]["effects"], "partial")
        self.case.assertTrue(all(i["status"] == "not-published" for i in response["items"]))
        self.unchanged(held)
        args = request["arguments"]
        self.case.assertIsNotNone(args["base"], "Unborn Unknown cannot continue")
        self.case.assertTrue(reason)
        self.case.assertNotEqual(next_items, args["items"], "Choose genuinely DIFFERENT work")
        observed, code = self.invoke(b.request("same-op-head", "workspace.inspect",
            {"workspace": str(self.workspace)}))
        self.case.assertEqual(code, 0, observed)
        self.case.assertEqual((observed["data"]["head"], observed["data"]["head_ref"]),
            (args["expected_head"], args["branch"]))
        at = args["base"]
        current, code = self.invoke(b.request("same-op-index", "check", {"at": at}))
        self.case.assertEqual((code, current["snapshot"]), (0, at))
        absent, code = self.invoke(b.request("same-op-absence", "read",
            {"at": at, "select": "operation", "seq": args["seq"]}))
        self.case.assertEqual((code, absent["status"], absent["changed"]), (3, "conflict", False))
        self.case.assertEqual(absent["diagnostics"], [dict(item=None, code="OBJECT_MISSING",
            phase="preflight", field="seq", effects="none")])
        self.unchanged(physical=True)
        prior, code = self.invoke(b.request("same-op-prior", "read",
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
        self.case.assertEqual(self.last["after"], held["after"], "Reconciliation must be read-only")
        decision = dict(reason=reason, next_items=deepcopy(next_items),
            next_actions=[i["action"] for i in next_items], workspace=str(self.workspace),
            head=args["expected_head"], seq=args["seq"], rejected_request=request,
            rejected_hash=sha256(dump_json({"command": "publish", "arguments": args})).hexdigest(),
            previous_operation=previous_ref, previous_request_hash=operation["request_hash"],
            held_receipt=held["label"], reconciliation_through=self.last["label"])
        self.save(held["label"] + "/owner-different-operation-decision.json", decision)
        self.pending, self.next_decision = None, decision
        return decision
