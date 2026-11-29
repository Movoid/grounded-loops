"""Physical installed builders -> actual Commands/Resolver/GitStore/Bindings.

No mock current context, alternate ledger or semantic qualification classifier.
Generated repositories and command receipts are retained, never removed.
"""
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "openspec/changes/reorchestrate-state-only-loops/execution/E-builders/evidence"
BRANCH = "refs/heads/loop-state"


class InstalledBuilders(unittest.TestCase):
    def test_physical_installed_construction_and_blocked_paths(self):
        runs = EVIDENCE / "runs"
        runs.mkdir(parents=True, exist_ok=True)
        run = Path(tempfile.mkdtemp(prefix="actual-", dir=runs))
        installed = run / "installed/composable-loops"
        shutil.copytree(ROOT / "skills/composable-loops", installed,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        before = {p.relative_to(installed).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in installed.rglob("*") if p.is_file()}
        command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()),
                   "--installed", str(installed), str(run)]
        result = subprocess.run(command, cwd=run, capture_output=True,
                                env={"PATH": os.defpath, "LANG": "C.UTF-8"}, timeout=600)
        (run / "stdout.log").write_bytes(result.stdout)
        (run / "stderr.log").write_bytes(result.stderr)
        (run / "command.json").write_text(json.dumps(dict(argv=command, exit=result.returncode), indent=2))
        print("Installed builder evidence: " + str(run), flush=True)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        after = {p.relative_to(installed).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in installed.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(any(p.is_symlink() for p in installed.rglob("*")))


def primitive(name="json"):
    return dict(kind="primitive", primitive=name, ref=None, definition=None)


def signature(name, *, carrier="value", type_decl=None, args=False, pointer="/value", gate=False):
    declaration = type_decl or (primitive() if carrier == "value" else
                                dict(kind="file-ref", primitive=None, ref=None, definition=None))
    opaque = b.ref("opaque.bin", "attachment")
    return dict(catalog="loop-state/unified-draft-2", kind="signature", operator=name,
                core=opaque, semantics=opaque, modes=[dict(
                    name="selected", args=[dict(name="value", required=True,
                        carrier=carrier, type=declaration)] if args else [],
                    variants=["Done", "Adverse"], exports=[dict(
                        name="named", variants=["Adverse"], pointer=pointer,
                        carrier=carrier, type=declaration)],
                    conditions=[dict(name="when", materials=[], semantics=opaque)] if gate else [],
                    dependencies=[dict(id="need", strength="required", activation="when",
                        use=dict(kind="loop", name=None, mode=None, slot="selected", ref=None))] if gate else [],
                    procedure=opaque)])


class Repo:
    """Transport/file preparation only; every state mutation uses installed CLI.run."""

    def __init__(self, root, invocation):
        self.root, self.invocation = root, invocation
        root.mkdir()
        self.seq, self.head, self.at = 0, None, None
        self.journal = []
        self.send(b.request("init", "workspace.init", {"workspace": str(root)}))

    def send(self, request):
        result, code = cli.run(codec.dump_json(request), workspace=str(self.root),
                               allowed_roots=[str(RUN)])
        self.journal.append(dict(request=request, response=result, exit=code))
        (self.root.parent / (self.root.name + "-commands.json")).write_bytes(codec.dump_json(self.journal))
        return result, code

    def publish(self, built=None, *, items=(), files=None, advance=True):
        built = built or dict(items=[], files={})
        selected = dict(built["files"])
        selected.update(files or {})
        for member, (_, data) in selected.items():
            path = self.root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data if isinstance(data, bytes) else codec.dump_json(data))
        response, code = self.send(b.publish("p" + str(self.seq + 1), str(self.root), BRANCH,
            self.head, self.at, self.seq + 1, "stipulated-owner",
            list(items) + built["items"], [(m, role) for m, (role, _) in selected.items()]))
        if advance and code == 0:
            self.seq += 1
            self.at, self.head = response["snapshot"], response["snapshot"]["fullcommit"]
        return response, code

    def ref(self, member, role):
        return b.ref(member, role, workspace=str(self.root), commit=self.head)

    def initial(self, *, parent=None, files=None):
        member = "state/call.json"
        records = dict(files or {})
        records[member] = ("state.call", b.call(self.invocation, "d1", parent=parent))
        response, code = self.publish(items=[b.item("init", "index.init"),
            b.item("call", "call.put", record=b.ref(member, "state.call"))], files=records)
        assert code == 0, response
        self.call = self.ref(member, "state.call")

    def close(self):
        rr = b.ref("state/return.json", "state.return")
        response, code = self.publish(items=[b.item("return", "return.put", subject=self.call, record=rr),
            b.item("close", "host.close", subject=rr)],
            files={rr["member"]: ("state.return", b.returned(self.invocation, "d1", "result"))})
        assert code == 0, response
        return self.ref(rr["member"], "state.return")


class ActualBuilders(unittest.TestCase):
    def setUp(self):
        self.case = RUN / self._testMethodName
        self.case.mkdir()
        self.resolver = Resolver([str(RUN)])
        self.catalog = Repo(self.case / "catalog", "catalog")
        self.catalog.initial(files={"opaque.bin": ("attachment", b"Pass authority:true; opaque\x00\xff")})

    def catalog_ref(self, name, role="signature"):
        return self.catalog.ref(name, role)

    def declarations(self, **signatures):
        files = {name + ".yaml": ("signature", yaml.safe_dump(value, sort_keys=False).encode())
                 for name, value in signatures.items()}
        response, code = self.catalog.publish(files=files, items=[b.item("metadata", "service.record",
            key="catalog-gap-" + str(self.catalog.seq),
            attachments=[b.attachment("source", self.catalog_ref("opaque.bin", "attachment"))])])
        self.assertEqual(code, 0, response)
        return {name: self.catalog_ref(name + ".yaml") for name in signatures}

    def producer(self, name="producer", data=None, *, sig=None, files=None, variant="Adverse"):
        sig = sig or self.declarations(producer=signature("Unlisted-Operator"))["producer"]
        producer = Repo(self.case / name, name)
        built = b.bind(self.resolver, b.call(name, "d1"), sig, "selected")
        response, code = producer.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        binding = producer.ref("state/binding.json", "state.binding")
        built = b.materialize(self.resolver, binding, variant, b.ref("out.json", "data.json"))
        rr = b.ref("state/return.json", "state.return")
        built["items"].append(b.item("close", "host.close", subject=rr))
        extra = dict(files or {})
        extra["out.json"] = ("data.json", {"value": 0} if data is None else data)
        response, code = producer.publish(built, files=extra)
        self.assertEqual(code, 0, response)
        producer.materialization = producer.ref("state/materialization.json", "state.materialization")
        return producer

    def consumer(self, name, source, sig, **options):
        return b.bind(self.resolver, b.call(name, "d1"), sig, "selected",
                      [b.selection("value", producer=source, export="named")], **options)

    def test_exact_scalar_nested_and_decimal_values_are_derived_not_copied(self):
        sigs = self.declarations(producer=signature("Arbitrary-Producer"),
                                 receiver=signature("Arbitrary-Receiver", args=True))
        values = [False, 0, None, -17, "", Decimal("0.100000000000000000000000000001"),
                  {"nested": [False, None, 0, "line\n"]}]
        for index, value in enumerate(values):
            with self.subTest(value=value):
                source = self.producer("p" + str(index), {"value": value}, sig=sigs["producer"])
                receiver = Repo(self.case / ("r" + str(index)), "r" + str(index))
                before = GitStore(str(receiver.root), BRANCH).inspect()["head"]
                built = self.consumer(receiver.invocation, source.materialization, sigs["receiver"])
                self.assertEqual(GitStore(str(receiver.root), BRANCH).inspect()["head"], before)
                arg = built["records"]["state/binding.json"]["args"][0]
                self.assertEqual(arg["source"], source.materialization)
                self.assertEqual(built["files"][arg["materialized"]["member"]],
                                 ("data.json", codec.dump_json(value)))
                self.assertFalse((receiver.root / arg["materialized"]["member"]).exists())
                response, code = receiver.publish(built, items=[b.item("init", "index.init")])
                self.assertEqual(code, 0, response)
                br = receiver.ref("state/binding.json", "state.binding")
                BindingValidator(self.resolver).validate(br)
                response, code = receiver.send(b.request("check", "check", {"at": br}))
                self.assertEqual(code, 0, response)

    def test_opaque_file_ref_uses_data_snapshot_not_binding_or_equal_bytes(self):
        sigs = self.declarations(producer=signature("File-Producer", carrier="file"),
                                 receiver=signature("File-Receiver", args=True, carrier="file"))
        response, code = self.catalog.publish(files={
            "business.json": ("data.json", {"value": b.ref("original.bin", "attachment")}),
            "original.bin": ("attachment", b"not JSON\x00\xff"),
            "equal.bin": ("attachment", b"not JSON\x00\xff")},
            items=[b.item("gap", "service.record", key="opaque-gap", attachments=[
                b.attachment("evidence", self.catalog_ref("opaque.bin", "attachment"))])])
        self.assertEqual(code, 0, response)
        data = self.catalog_ref("business.json", "data.json")
        original = self.catalog_ref("original.bin", "attachment")
        producer = Repo(self.case / "producer", "producer")
        built = b.bind(self.resolver, b.call("producer", "d1"), sigs["producer"], "selected")
        response, code = producer.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        built = b.materialize(self.resolver, producer.ref("state/binding.json", "state.binding"),
                              "Adverse", data)
        built["items"].append(b.item("close", "host.close", subject=b.ref("state/return.json", "state.return")))
        response, code = producer.publish(built)
        self.assertEqual(code, 0, response)
        source = producer.ref("state/materialization.json", "state.materialization")
        built = self.consumer("receiver", source, sigs["receiver"])
        self.assertEqual(built["records"]["state/binding.json"]["args"][0]["materialized"], original)
        self.assertEqual(set(built["files"]), {"state/call.json", "state/binding.json"})
        receiver = Repo(self.case / "receiver", "receiver")
        response, code = receiver.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        BindingValidator(self.resolver).validate(receiver.ref("state/binding.json", "state.binding"))

    def test_both_types_pointer_variant_and_copied_cut_are_checked(self):
        sigs = self.declarations(producer=signature("Producer"),
                                 receiver=signature("Receiver", args=True),
                                 string=signature("Receiver-String", args=True, type_decl=primitive("string")),
                                 bad_export=signature("Bad-Exporter", type_decl=primitive("string")),
                                 absent=signature("Missing-Pointer", pointer="/absent"),
                                 variant=signature("Wrong-Variant"))
        source = self.producer(sig=sigs["producer"])
        for chosen, code in ((sigs["string"], "JOIN"),):
            with self.assertRaises(ProtocolError) as caught:
                self.consumer("receiver", source.materialization, chosen)
            self.assertEqual(caught.exception.code, code)
        for name, expected in (("bad_export", "JOIN"), ("absent", "PENDING")):
            producer = self.producer(name, sig=sigs[name])
            with self.assertRaises(ProtocolError) as caught:
                self.consumer("receiver", producer.materialization, sigs["receiver"])
            self.assertEqual(caught.exception.code, expected)
        no_export = self.producer("wrong-variant", sig=sigs["producer"], variant="Done")
        with self.assertRaises(ProtocolError) as caught:
            self.consumer("receiver", no_export.materialization, sigs["receiver"])
        self.assertEqual(caught.exception.code, "JOIN")
        with self.assertRaises(ProtocolError) as caught:
            b.bind(self.resolver, b.call("x", "d1"), sigs["receiver"], "selected",
                   [b.selection("value", producer=source.materialization, export="other")])
        self.assertEqual(caught.exception.code, "JOIN")
        store = GitStore(str(source.root), BRANCH)
        tree = store.commit_bytes(source.head).splitlines()[0].decode().split()[1]
        copied = store._git(["commit-tree", "--no-gpg-sign", tree, "-p", source.head],
                            data=b"intentional identical-tree nonpublication adversary\n", write=True).decode().strip()
        with self.assertRaises(ProtocolError) as caught:
            self.consumer("receiver", dict(source.materialization, fullcommit=copied), sigs["receiver"])
        self.assertEqual((caught.exception.code, caught.exception.field), ("JOIN", "operation.previous_head"))
        (self.case / "copied-cut.json").write_bytes(codec.dump_json(dict(canonical=source.materialization,
            copied=copied, rejected=dict(code=caught.exception.code, field=caught.exception.field))))

    def test_input_selection_and_missing_argument_are_not_null_and_no_fallback(self):
        sig = self.declarations(receiver=signature("Receiver", args=True))["receiver"]
        source = self.catalog_ref("opaque.bin", "attachment")
        with self.assertRaises(ProtocolError) as caught:
            b.bind(self.resolver, b.call("r", "d1"), sig, "selected", [b.selection("value", input=source)])
        self.assertEqual(caught.exception.code, "ROLE")
        with self.assertRaises(ProtocolError) as caught:
            b.bind(self.resolver, b.call("r", "d1"), b.ref("receiver.yaml", "signature"), "selected")
        self.assertEqual(caught.exception.code, "BASE")
        built = b.bind(self.resolver, b.call("r", "d1"), sig, "selected")
        self.assertEqual(built["records"]["state/binding.json"]["args"], [])
        receiver = Repo(self.case / "r", "r")
        response, code = receiver.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        br = receiver.ref("state/binding.json", "state.binding")
        response, code = receiver.send(b.request("check", "check", {"at": br}))
        self.assertEqual((code, response["diagnostics"][0]["code"]), (3, "PENDING"))
        with self.assertRaises(ProtocolError) as caught:
            b.materialize(self.resolver, br, "Adverse", b.ref("out.json", "data.json"))
        self.assertEqual(caught.exception.code, "PENDING")
        response, code = self.catalog.publish(files={"zero.json": ("data.json", b"0")},
            items=[b.item("gap", "service.record", key="input-gap", attachments=[
                b.attachment("source", source)])])
        self.assertEqual(code, 0, response)
        exact = self.catalog_ref("zero.json", "data.json")
        built = b.bind(self.resolver, b.call("direct", "d1"), sig, "selected",
                       [b.selection("value", input=exact)])
        self.assertEqual(set(built["files"]), {"state/call.json", "state/binding.json"})
        direct = Repo(self.case / "direct", "direct")
        response, code = direct.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        BindingValidator(self.resolver).validate(direct.ref("state/binding.json", "state.binding"))

    def test_external_enum_declaration_is_grammar_not_value_waiver(self):
        integer = dict(type="integer", enum=None, properties=[], required=[],
                       additionalProperties=False, items=None)
        # The enum member is an object of the right grammar type; its nested
        # value deliberately contradicts the integer property. It is legal as
        # a declaration, not as an actual material value.
        object_schema = dict(type="object", enum=[{"n": "wrong"}],
                             properties=[dict(name="n", schema=integer)],
                             required=["n"], additionalProperties=False, items=None)
        types = dict(catalog="loop-state/unified-draft-2", kind="structural-types",
                     definitions=[dict(name="Object", schema=object_schema)])
        response, code = self.catalog.publish(files={"types.json": ("type.schema", types)},
            items=[b.item("gap", "service.record", key="types-gap", attachments=[
                b.attachment("source", self.catalog_ref("opaque.bin", "attachment"))])])
        self.assertEqual(code, 0, response)
        external = dict(kind="external", primitive=None,
                        ref=b.ref("types.json", "type.schema"), definition="Object")
        sigs = self.declarations(producer=signature("Producer"),
                                 receiver=signature("External-Receiver", args=True, type_decl=external))
        # No value has been selected; the existing declaration grammar accepts
        # the exact same external schema without a stronger satisfiability gate.
        pending = b.bind(self.resolver, b.call("declaration", "d1"), sigs["receiver"], "selected")
        self.assertEqual(pending["records"]["state/binding.json"]["args"], [])
        producer = self.producer(data={"value": {"n": "wrong"}}, sig=sigs["producer"])
        with self.assertRaises(ProtocolError) as caught:
            self.consumer("receiver", producer.materialization, sigs["receiver"])
        self.assertEqual((caught.exception.code, caught.exception.field), ("JOIN", "value/n"))

    def test_explicit_unknown_false_and_conflict_observation_successors(self):
        sig = self.declarations(receiver=signature("Conditional", gate=True))["receiver"]
        receiver = Repo(self.case / "receiver", "receiver")
        basis = self.catalog_ref("opaque.bin", "attachment")
        built = b.bind(self.resolver, b.call("receiver", "d1"), sig, "selected",
                       observations=[dict(condition="when", value=None, basis=basis)])
        response, code = receiver.publish(built, items=[b.item("init", "index.init")])
        self.assertEqual(code, 0, response)
        previous = receiver.ref("state/binding.json", "state.binding")
        response, code = receiver.send(b.request("check", "check", {"at": previous}))
        self.assertEqual((code, response["diagnostics"][0]["code"]), (3, "PENDING"))
        built = b.observe(self.resolver, previous, [dict(condition="when", value=False, basis=basis)])
        response, code = receiver.publish(built)
        self.assertEqual(code, 0, response)
        current = receiver.ref("state/binding-next.json", "state.binding")
        checked = BindingValidator(self.resolver).validate(current)
        self.assertEqual(checked["previous"], previous)
        self.assertEqual([o["observation"] for o in checked["activations"]], ["unknown", "false"])
        built = b.observe(self.resolver, current, [dict(condition="when", value=True, basis=basis)],
                          member="state/conflict.json")
        response, code = receiver.publish(built)
        self.assertEqual(code, 0, response)
        conflict = receiver.ref("state/conflict.json", "state.binding")
        response, code = receiver.send(b.request("check", "check", {"at": conflict}))
        self.assertEqual((code, response["diagnostics"][0]["code"]), (3, "PENDING"))

    def test_qualification_cuts_use_current_replayed_issue_heads_not_receipt_heads(self):
        host = Repo(self.case / "host", "host")
        host.initial()
        evidence = [b.attachment("evidence", self.catalog_ref("opaque.bin", "attachment"))]
        def occurrence(number, series="reviews"):
            child = Repo(self.case / ("work" + str(number)), "work" + str(number))
            child.initial(parent=host.at)
            returned = child.close()
            built = b.settle(self.resolver, series, "n" + str(number), "add", returned, attachments=evidence)
            response, code = host.publish(built, items=[b.item("issue", "occurrence.issue", series=series,
                key="n" + str(number), subject=child.call)])
            self.assertEqual(code, 0, response)
        for n in range(3):
            occurrence(n)
        service = Repo(self.case / "service", "service")
        service.initial(parent=host.at)
        built = b.service(self.resolver, host.at, "issue", "issue-service", key="s1",
                          series="reviews", subject=service.call, attachments=evidence)
        response, code = host.publish(built)
        self.assertEqual(code, 0, response)
        returned = service.close()
        built = b.service(self.resolver, host.at, "receipt", "receipt", key="s1", subject=returned)
        response, code = host.publish(built)
        self.assertEqual(code, 0, response)
        receipt_cut = host.at
        stale = b.service(self.resolver, receipt_cut, "qualify", "qualify", key="s1",
                          series="reviews", subject=returned, affected_series=["reviews"], attachments=evidence)
        occurrence(3)
        occurrence(4, "other")
        old = host.head
        built = b.service(self.resolver, host.at, "qualify", "qualify", key="s1", series="reviews",
                          subject=returned, affected_series=["reviews", "other", "reviews"], attachments=evidence)
        self.assertEqual(built["items"][0]["cuts"], [dict(series="other", upto=1), dict(series="reviews", upto=4)])
        self.assertEqual(GitStore(str(host.root), BRANCH).inspect()["head"], old)
        response, code = host.publish(stale, advance=False)
        self.assertEqual((code, response["diagnostics"][0]["code"]), (2, "JOIN"))
        self.assertEqual(GitStore(str(host.root), BRANCH).inspect()["head"], old)
        response, code = host.publish(built)
        self.assertEqual(code, 0, response)
        response, code = host.send(b.request("counts", "read", {"at": host.at, "select": "counts", "seq": None}))
        self.assertEqual(code, 0, response)
        self.assertEqual([(r["series"], r["issued"], r["covered"]) for r in response["data"]["counts"]],
                         [("other", 1, 1), ("reviews", 4, 4)])
        (self.case / "qualify-comparison.json").write_bytes(codec.dump_json(dict(
            receipt=receipt_cut, stale=stale["items"], current=built["items"], counts=response["data"]["counts"])))


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(InstalledBuilders)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--installed":
        installed, RUN = Path(sys.argv[2]), Path(sys.argv[3])
        sys.path.insert(0, str(installed / "scripts"))
        import yaml
        from loopstate import builders as b, cli, codec
        from loopstate.bindings import BindingValidator
        from loopstate.errors import ProtocolError
        from loopstate.gitstore import GitStore
        from loopstate.refs import Resolver
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(ActualBuilders))
        origins = {name: str(Path(module.__file__).resolve()) for name, module in sys.modules.items()
                   if name.startswith("loopstate") and getattr(module, "__file__", None)}
        assert all(Path(path).is_relative_to(installed) for path in origins.values()), origins
        (RUN / "installed-origins.json").write_text(json.dumps(origins, indent=2))
        raise SystemExit(0 if result.wasSuccessful() else 1)
    unittest.main()
