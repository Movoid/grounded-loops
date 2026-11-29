#!/usr/bin/env python3
"""Runnable public CLI/Builder examples; not a runtime API or semantic scheduler.

Only --destination is written. Existing destinations/symlink ancestors refuse.
The package is co-installed beside examples/, or selected by --package-root.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

BRANCH = "refs/heads/loop-state"


def fresh_destination(text):
    path = Path(text)
    if (not path.is_absolute() or str(path) != text or ".." in path.parts
            or path == Path("/")):
        raise ValueError("destination must be canonical absolute non-root path")
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError("destination and ancestors must not be symlinks")
    if os.path.lexists(path):
        raise ValueError("destination already exists; choose a new absent path")
    if not path.parent.is_dir() or path.resolve() != path:
        raise ValueError("destination needs an existing canonical real parent")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", required=True, help="absent canonical absolute directory; parent must exist")
    parser.add_argument("--package-root", type=Path,
                        help="explicit composable-loops directory; default co-installed parent of examples/")
    options = parser.parse_args()
    try:
        destination = fresh_destination(options.destination)
        package = options.package_root or Path(__file__).resolve().parent.parent
        package = package.resolve(strict=True)
        for member in ("scripts/state.py", "scripts/loopstate/builders.py", "scripts/loopstate/gitstore.py"):
            if not (package / member).is_file():
                raise ValueError("selected package missing " + member)
        sys.path.insert(0, str(package / "scripts"))
        from loopstate import builders, codec
        from loopstate.gitstore import GitStore
        from loopstate.refs import Resolver
        from loopstate.errors import ProtocolError
    except (OSError, ValueError, ImportError) as exc:
        print(json.dumps(dict(example_version=1, example_outcome="refused", error=str(exc))))
        return 2
    # Exclusive mkdir is the first write; a racing existing path is never reused.
    try:
        destination.mkdir()
    except OSError as exc:
        print(json.dumps(dict(example_version=1, example_outcome="refused", error=str(exc))))
        return 2
    demo = Example(package, destination, builders, codec, GitStore, Resolver, ProtocolError)
    try:
        summary = demo.run()
    except BaseException as exc:
        (destination / "example-failure.log").write_text(traceback.format_exc())
        print(json.dumps(dict(example_version=1, example_outcome="incomplete", error=str(exc),
                              retained_destination=str(destination))))
        return 1
    print(json.dumps(summary, sort_keys=True))
    return 0


class Example:
    """Example-local byte transport/fact caching, NOT a shipped session guarantee."""

    def __init__(self, package, destination, builders, codec, store, resolver, error):
        self.package, self.destination = package, destination
        self.b, self.codec, self.Store, self.Error = builders, codec, store, error
        self.resolver = resolver([str(destination)])
        self.receipts = destination / "receipts"
        self.receipts.mkdir()
        self.events = []

    def save(self, path, value):
        path.write_bytes(self.codec.dump_json(value) + b"\n")

    def event(self, value):
        self.events.append(value)
        self.save(self.receipts / "journal.json", self.events)

    def cli(self, root, label, request):
        prefix = str(len(self.events) + 1).zfill(3) + "-" + label
        raw = self.codec.dump_json(request) + b"\n"
        (self.receipts / (prefix + ".request.json")).write_bytes(raw)
        argv = [sys.executable, "-I", "-B", str(self.package / "scripts/state.py"),
                "--workspace", str(root), "--read-root", str(self.destination)]
        result = subprocess.run(argv, input=raw, capture_output=True, cwd=self.package,
                                env={"PATH": os.defpath, "LANG": "C.UTF-8"}, timeout=180)
        (self.receipts / (prefix + ".stdout.json")).write_bytes(result.stdout)
        (self.receipts / (prefix + ".stderr.txt")).write_bytes(result.stderr)
        response = self.codec.parse_json(result.stdout)
        self.event(dict(kind="cli", label=label, argv=argv, request=request,
                        response=response, exit=result.returncode))
        return response, result.returncode

    def bundle(self, label, arguments, action):
        try:
            built = action()
        except self.Error as exc:
            self.event(dict(kind="builder", label=label, arguments=arguments, blocked=True,
                            diagnostic=dict(code=exc.code, field=exc.field, effects=exc.effects)))
            return None
        self.save(self.receipts / (label + ".bundle.json"), dict(items=built["items"], records=built["records"],
            files={m: dict(receivingrole=role, base64=base64.b64encode(data).decode(),
                           sha256=hashlib.sha256(data).hexdigest()) for m, (role, data) in built["files"].items()}))
        self.event(dict(kind="builder", label=label, arguments=arguments, blocked=False,
                        bundle=label + ".bundle.json"))
        return built

    def assets(self, root, files):
        """One explicit ordinary asset commit in this fresh unborn own repository.

        No public artifact-only commit helper exists. The native masked runner
        is used for these named asset objects, never fabricated protocol state.
        """
        store = self.Store(str(root), BRANCH)
        if store.inspect()["head"] is not None:
            raise ValueError("asset example requires its fresh unborn repository")
        index = store._runtime() / "example-assets.index"
        store._git(["read-tree", "--empty"], index=index, write=True)
        rows = []
        for member, data in sorted(files.items()):
            (root / member).write_bytes(data)
            oid = store._git(["hash-object", "-w", "--stdin", "--no-filters"], data=data, write=True).decode().strip()
            rows.append(("100644 " + oid + "\t" + member).encode() + b"\0")
        stream = b"".join(rows)
        store._git(["update-index", "-z", "--index-info"], data=stream, index=index, write=True)
        tree = store._git(["write-tree"], index=index, write=True).decode().strip()
        commit = store._git(["commit-tree", "--no-gpg-sign", tree],
                            data=b"explicit constructed example declarations\n", write=True).decode().strip()
        store._git(["update-ref", "--no-deref", BRANCH, commit, "0" * 40], write=True)
        self.event(dict(kind="asset-commit", workspace=str(root), fullcommit=commit,
                        members={m: hashlib.sha256(d).hexdigest() for m, d in files.items()},
                        method="native config-masked GitStore; commit-tree --no-gpg-sign; CAS"))
        return commit

    def signature(self, receiver=False, gate=False):
        b = self.b
        opaque = b.ref("semantics.md", "attachment")
        integer = dict(kind="primitive", primitive="integer", ref=None, definition=None)
        return dict(catalog="loop-state/unified-draft-2", kind="signature", operator="example-consumer" if receiver else "example-source",
            core=opaque, semantics=opaque, modes=[dict(name="increment" if receiver else "count",
            args=[dict(name="count", required=True, carrier="value", type=integer)] if receiver else [],
            variants=["Ready"] if receiver else ["Zero"],
            exports=[] if receiver else [dict(name="count", variants=["Zero"], pointer="/count", carrier="value", type=integer)],
            conditions=[dict(name="need-verification", materials=[], semantics=opaque)] if gate else [],
            dependencies=[dict(id="verification", strength="required", activation="need-verification",
                use=dict(kind="loop", name=None, mode=None, slot="verifier", ref=None))] if gate else [], procedure=opaque)])

    def read_argument(self, consumer, built, binding_member):
        member = built["records"][binding_member]["args"][0]["materialized"]["member"]
        source = consumer.ref(member, "data.json")
        raw = self.resolver.read(source).data
        value = self.codec.parse_json(raw)
        self.event(dict(kind="business-read", source=source, value=value, sha256=hashlib.sha256(raw).hexdigest(),
                        procedure="seen=count; incremented=count+1"))
        return value

    def run(self):
        b, resolver = self.b, self.resolver
        self.save(self.receipts / "environment.json", dict(package=str(self.package), python=sys.version,
            module_origins={n: m.__file__ for n, m in sys.modules.items() if n == "loopstate" or n.startswith("loopstate.")},
            authority="constructed local semantic choices; native success proves no grant or whole Pass"))
        direct = Consumer(self, "direct")
        cr, rr = b.ref("state/call.json", "state.call"), b.ref("state/return.json", "state.return")
        assignment = b.attachment("assignment", b.ref("inputs/assignment.md", "attachment"))
        response, code, _ = direct.publish("direct-call", items=[b.item("init", "index.init"), b.item("call", "call.put", record=cr)], files={
            cr["member"]: ("state.call", b.call("direct", "d1", attachments=[assignment])),
            "inputs/assignment.md": ("attachment", b"Count records in exact empty.txt; local bounded observation, no external effects, review or authority claim.\n"),
            "inputs/empty.txt": ("attachment", b"")})
        require(code == 0, response)
        old_call = direct.ref(cr["member"], "state.call")
        count = len((direct.root / "inputs/empty.txt").read_bytes().splitlines())
        report = ("Observed " + str(count) + " physical text records in exact empty bytes; no whole assurance.\n").encode()
        final_files = {rr["member"]: ("state.return", b.returned("direct", "d1", "result", attachments=[
            b.attachment("report", b.ref("reports/count.md", "attachment"))])), "reports/count.md": ("attachment", report)}
        old_head = direct.head
        response, code, _ = direct.publish("direct-missing-close", items=[b.item("return", "return.put", subject=old_call, record=rr)], files=final_files)
        require(code == 2 and not response["changed"] and direct.head == old_head, response)
        response, code, original = direct.publish("direct-complete", items=[b.item("return", "return.put", subject=old_call, record=rr),
            b.item("close", "host.close", subject=rr)], files=final_files)
        require(code == 0, response)
        # Only the application reply is withheld, NOT process/crash durability.
        response, code = self.cli(direct.root, "reconcile-inspect", b.request("inspect", "workspace.inspect", {"workspace": str(direct.root)}))
        require(code == 0, response)
        selected = b.ref("state/index.json", "state.index", workspace=str(direct.root), commit=response["data"]["head"])
        response, code = self.cli(direct.root, "reconcile-operation", b.request("operation", "read", {"at": selected, "select": "operation", "seq": 2}))
        require(code == 0, response)
        (direct.root / "received").mkdir()
        operation_ref = response["data"]["refs"][0]
        response, code = self.cli(direct.root, "receive-operation", b.request("receive-operation", "ref.read-exact", {
            "source": operation_ref, "destination": "received/operation-2.json"}))
        require(code == 0, response)
        (self.receipts / "reconciled-operation.json").write_bytes((direct.root / "received/operation-2.json").read_bytes())
        before = direct.head
        response, code = self.cli(direct.root, "same-operation-replay", original)
        require(code == 0 and not response["changed"] and response["snapshot"]["fullcommit"] == before, response)
        source = direct.ref("reports/count.md", "attachment")
        response, code = self.cli(direct.root, "missing-exact-source", b.request("missing", "ref.read-exact", {
            "source": dict(source, fullcommit="f" * 40), "destination": "received/missing.md"}))
        require(code == 3 and not (direct.root / "received/missing.md").exists(), response)
        response, code = self.cli(direct.root, "receive-report", b.request("report", "ref.read-exact", {
            "source": source, "destination": "received/count.md"}))
        require(code == 0, response)

        catalog = Consumer(self, "declarations")
        assets = {"source.yaml": self.codec.dump_json(self.signature()),
                  "receiver.yaml": self.codec.dump_json(self.signature(True, True)),
                  "simple.yaml": self.codec.dump_json(self.signature(True)),
                  "semantics.md": b"Constructed local example: source counts empty bytes; receiver reads its received integer and increments once. Caller explicitly stipulates whether verification is needed for each separate assignment. Unknown holds. The receiver assignment stipulates false; the separate required assignment stipulates true and checkpoints without a provider, increment or fulfillment. No external effects, semantic grant or whole assurance.\n"}
        catalog.head = self.assets(catalog.root, assets)
        source_sig, receiver_sig, simple_sig = [catalog.ref(n, "signature") for n in ("source.yaml", "receiver.yaml", "simple.yaml")]
        basis = catalog.ref("semantics.md", "attachment")
        producer = Consumer(self, "producer")
        built = self.bundle("producer-bind", dict(call=b.call("producer", "d1"), signature=source_sig, mode="count"),
                            lambda: b.bind(resolver, b.call("producer", "d1"), source_sig, "count"))
        response, code, _ = producer.publish("producer-call", built, items=[b.item("init", "index.init")])
        require(code == 0, response)
        binding = producer.ref("state/binding.json", "state.binding")
        built = self.bundle("producer-materialize", dict(binding=binding, variant="Zero", data=b.ref("out/data.json", "data.json")),
                            lambda: b.materialize(resolver, binding, "Zero", b.ref("out/data.json", "data.json")))
        response, code, _ = producer.publish("producer-result", built, after_items=[b.item("close", "host.close", subject=rr)],
                                             files={"out/data.json": ("data.json", {"count": count})})
        require(code == 0, response)
        materialized = producer.ref("state/materialization.json", "state.materialization")
        selections = [b.selection("count", producer=materialized, export="count")]
        receiver = Consumer(self, "receiver")
        observations = [dict(condition="need-verification", value=None, basis=basis)]
        built = self.bundle("receiver-bind", dict(call=b.call("receiver", "d1"), signature=receiver_sig, mode="increment", selections=selections, observations=observations),
            lambda: b.bind(resolver, b.call("receiver", "d1"), receiver_sig, "increment", selections, observations=observations))
        response, code, _ = receiver.publish("receiver-call", built, items=[b.item("init", "index.init")])
        require(code == 0, response)
        value = self.read_argument(receiver, built, "state/binding.json")
        binding = receiver.ref("state/binding.json", "state.binding")
        response, code = receiver.check("receiver-unknown", binding)
        require(code == 3, response)
        blocked = self.bundle("receiver-blocked-materialize", dict(binding=binding, variant="Ready", data=b.ref("out/data.json", "data.json")),
                             lambda: b.materialize(resolver, binding, "Ready", b.ref("out/data.json", "data.json")))
        require(blocked is None, "unknown observation must hold")
        observations = [dict(condition="need-verification", value=False, basis=basis)]
        built = self.bundle("receiver-observe-false", dict(binding=binding, observations=observations),
                            lambda: b.observe(resolver, binding, observations))
        response, code, _ = receiver.publish("receiver-observe", built)
        require(code == 0, response)
        binding = receiver.ref("state/binding-next.json", "state.binding")
        response, code = receiver.check("receiver-inactive", binding)
        require(code == 0, response)
        self.finish(receiver, binding, value)

        # A separate tuple with true requires real fulfillment, never auto-pass.
        required = Consumer(self, "required")
        observations = [dict(condition="need-verification", value=True, basis=basis)]
        built = self.bundle("required-bind", dict(call=b.call("required", "d1"), signature=receiver_sig, mode="increment",
            selections=selections, observations=observations), lambda: b.bind(resolver, b.call("required", "d1"),
            receiver_sig, "increment", selections, observations=observations))
        response, code, _ = required.publish("required-call", built, items=[b.item("init", "index.init")])
        require(code == 0, response)
        binding = required.ref("state/binding.json", "state.binding")
        response, code = required.check("required-unfulfilled", binding)
        require(code == 3, response)
        required_checkpoint = b.ref("state/checkpoint.json", "state.return")
        response, code, _ = required.publish("required-checkpoint", items=[b.item("checkpoint", "return.put",
            subject=required.ref("state/call.json", "state.call"), record=required_checkpoint)], files={
            required_checkpoint["member"]: ("state.return", b.returned("required", "d1", "checkpoint", binding=binding, attachments=[
                b.attachment("report", b.ref("reports/checkpoint.md", "attachment"))])),
            "reports/checkpoint.md": ("attachment", b"Caller stipulates verification required for this separate local assignment; no provider selected or performed. Hold at checkpoint: no result, business increment or host.close, no external effects. Supply actual verification or revise the assignment explicitly.\n")})
        require(code == 0, response)
        required_checkpoint = required.ref(required_checkpoint["member"], "state.return")

        missing = Consumer(self, "missing")
        built = self.bundle("missing-bind", dict(call=b.call("missing", "d1"), signature=simple_sig, mode="increment", selections=[]),
                            lambda: b.bind(resolver, b.call("missing", "d1"), simple_sig, "increment"))
        response, code, _ = missing.publish("missing-call", built, items=[b.item("init", "index.init")])
        require(code == 0, response)
        old_call, binding = missing.ref("state/call.json", "state.call"), missing.ref("state/binding.json", "state.binding")
        response, code = missing.check("missing-argument", binding)
        require(code == 3, response)
        checkpoint = b.ref("state/checkpoint.json", "state.return")
        response, code, _ = missing.publish("missing-checkpoint", items=[b.item("checkpoint", "return.put", subject=old_call, record=checkpoint)], files={
            checkpoint["member"]: ("state.return", b.returned("missing", "d1", "checkpoint", binding=binding, attachments=[
                b.attachment("report", b.ref("reports/checkpoint.md", "attachment"))])),
            "reports/checkpoint.md": ("attachment", b"Required count missing, no null substitute. Local creation/publication only; no external effects/holds. Caller can supply exact source then resume same invocation with new dispatch.\n")})
        require(code == 0, response)
        call = b.call("missing", "d2", continuation=dict(relation="resume", call=old_call))
        built = self.bundle("resume-bind", dict(call=call, signature=simple_sig, mode="increment", selections=selections,
            call_member="state/call-2.json", binding_member="state/binding-2.json"), lambda: b.bind(resolver, call, simple_sig, "increment", selections,
            call_member="state/call-2.json", binding_member="state/binding-2.json"))
        response, code, _ = missing.publish("missing-resume", built)
        require(code == 0, response)
        value = self.read_argument(missing, built, "state/binding-2.json")
        self.finish(missing, missing.ref("state/binding-2.json", "state.binding"), value)
        for consumer in (direct, producer, receiver, missing):
            response, code = consumer.check(consumer.name + "-final", consumer.at)
            require(code == 0, response)
        summary = dict(example_version=1, example_outcome="complete", destination=str(self.destination),
            snapshots={c.name: c.at for c in (direct, producer, receiver, missing)},
            direct_count=count, receiver_output={"seen": value, "incremented": value + 1},
            intentionally_pending_checkpoint=required_checkpoint,
            receipts=str(self.receipts), limits="constructed local examples; no semantic grant, whole Pass, process-crash durability or causal benefit claim")
        self.save(self.destination / "summary.json", summary)
        return summary

    def finish(self, consumer, binding, value):
        b = self.b
        data = b.ref("out/data.json", "data.json")
        built = self.bundle(consumer.name + "-materialize", dict(binding=binding, variant="Ready", data=data),
                            lambda: b.materialize(self.resolver, binding, "Ready", data))
        response, code, _ = consumer.publish(consumer.name + "-result", built,
            after_items=[b.item("close", "host.close", subject=b.ref("state/return.json", "state.return"))],
            files={"out/data.json": ("data.json", {"seen": value, "incremented": value + 1})})
        require(code == 0, response)


class Consumer:
    def __init__(self, example, name):
        self.e, self.name = example, name
        self.root = example.destination / name
        self.head, self.at, self.seq = None, None, 0
        response, code = example.cli(self.root, name + "-create", example.b.request(name + "-create", "workspace.create", {"workspace": str(self.root)}))
        require(code == 0, response)

    def ref(self, member, role):
        return self.e.b.ref(member, role, workspace=str(self.root), commit=self.head)

    def check(self, label, source):
        return self.e.cli(self.root, label, self.e.b.request(label, "check", {"at": source}))

    def publish(self, label, built=None, *, items=(), after_items=(), files=None):
        built = built or dict(items=[], files={})
        selected = dict(built["files"])
        selected.update(files or {})
        for member, (_, value) in selected.items():
            path = self.root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            data = value if isinstance(value, bytes) else self.e.codec.dump_json(value)
            if path.exists() and path.read_bytes() != data:
                raise ValueError("example refuses distinct prepared file overwrite")
            path.write_bytes(data)
        request = self.e.b.publish(self.name + "-p" + str(self.seq + 1), str(self.root), BRANCH,
            self.head, self.at, self.seq + 1, "explicit-local-example-owner", list(items) + built["items"] + list(after_items),
            [(m, role) for m, (role, _) in selected.items()])
        response, code = self.e.cli(self.root, label, request)
        if code == 0 and response["changed"]:
            self.at, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
            self.seq += 1
        return response, code, request


def require(condition, detail):
    if not condition:
        raise RuntimeError(str(detail))


if __name__ == "__main__":
    raise SystemExit(main())
