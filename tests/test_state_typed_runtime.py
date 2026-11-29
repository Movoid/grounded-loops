"""Typed public publication/receiver witnesses, not a reviewer or business trial.

Every state graph is published by real Commands -> GitStore.prepare -> Validator
-> commit_prepared. No mocks or private interpreter. Semantic choices/authority
are stipulated; opaque attachments and green exit codes do not establish them.
"""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from loopstate import builders as b
from loopstate.codec import dump_json, parse_json
from loopstate.engine import Validator
from loopstate.bindings import BindingValidator
from loopstate.gitstore import GitStore
from loopstate.publication import anchor
from loopstate.refs import Resolver
from loopstate.schema import CATALOG, validate_result
from loopstate.signatures import pointer
from test_state_runtime import PublicationObservation

FIXTURES = ROOT / "tests/fixtures/state-typed-runtime"
BRANCH = "refs/heads/loop-state"


def primitive(name="json"):
    return dict(kind="primitive", primitive=name, ref=None, definition=None)


def external():
    return dict(kind="external", primitive=None,
                ref=b.ref("types.json", "type.schema"), definition="Value")


def file_type():
    return dict(kind="file-ref", primitive=None, ref=None, definition=None)


def types(kind):
    # This independent expectation uses the declared JSON scalar kind, not
    # Python truthiness (False is not integer zero; null is not omission).
    schema = dict(type=kind, enum=None, properties=[], required=[],
                  additionalProperties=False, items=None)
    return dict(catalog=CATALOG, kind="structural-types",
                definitions=[dict(name="Value", schema=schema)])


def argument(name="value", type_decl=None, carrier="value", required=True):
    return dict(name=name, required=required, carrier=carrier,
                type=type_decl or (file_type() if carrier == "file" else primitive()))


def exported(name="value", at="/payload/a~1b/~0value", type_decl=None, carrier="value"):
    return dict(name=name, variants=["Done", "Adverse"], pointer=at, carrier=carrier,
                type=type_decl or (file_type() if carrier == "file" else primitive()))


def mode(args=(), exports=(), dependencies=(), conditions=()):
    return dict(name="run", args=list(args), variants=["Done", "Adverse"],
                exports=list(exports), conditions=list(conditions),
                dependencies=list(dependencies), procedure=b.ref("procedure.md", "attachment"))


def dependency(name="need", kind="loop", strength="required", activation=None, source=None):
    return dict(id=name, strength=strength, activation=activation, use=dict(
        kind=kind, name=None, mode=None, slot="selected" if source is None else None, ref=source))


def condition(name="gate", materials=()):
    return dict(name=name, materials=list(materials), semantics=b.ref("semantics.md", "attachment"))


def provider(name="need", *, entry=None, binding=None, selection="use"):
    return dict(dependency=name, selection=selection, entry=entry, binding=binding,
                mode="run" if entry is not None and entry["receivingrole"] == "signature" else None)


def input_arg(member, name="value", carrier="value"):
    source = b.ref(member, "data.json" if carrier == "value" else "attachment")
    return dict(name=name, origin="input", source=source, export=None, materialized=source)


def output_arg(source, materialized, name="value", export="value"):
    return dict(name=name, origin="export", source=source, export=export, materialized=materialized)


class PublicWorkspace:
    """Fixture builder only: all joins/publication are checked by production.

    The only handcrafted dictionaries are exact catalog inputs: no expected
    state oracle, replacement Resolver, validator, Git writer or mock.
    """
    def __init__(self, case, name, *, cli=False):
        self.case, self.name = case, name
        self.root = case.directory / name
        self.root.mkdir()
        # All current observations use the real isolated CLI. The legacy cli
        # keyword remains accepted by the original fourteen callers.
        self.observer = PublicationObservation(case, self.root,
            case.directory / (name + "-evidence"), [str(case.directory)])
        case.workspaces.append(self)
        self.head = self.snapshot = None
        self.seq = 0
        self.call_ref = self.binding_ref = None
        result, code = self.invoke(b.request("init", "workspace.init", {"workspace": str(self.root)}))
        case.ok(result, code)
        case.assertTrue(result["data"]["local_metadata"], result)

    def invoke(self, request):
        if request["command"] in {"publish", "workspace.create", "workspace.init", "ref.read-exact", "git.diff"}:
            self.observer.prepare()
        response, code = self.observer.invoke(request)
        if response["status"] == "unknown":
            self.observer.pending = copy.deepcopy(self.observer.last)
        validate_result(response)
        with (self.case.directory / "public-transcript.jsonl").open("ab") as stream:
            stream.write(dump_json(dict(workspace=str(self.root), request=request,
                                        result=response, exit=code)) + b"\n")
        return response, code

    def ref(self, member, role, commit=None):
        return b.ref(member, role, workspace=str(self.root), commit=commit or self.head)

    def publish(self, items, records):
        # Hold BEFORE writing even the first prepared fixture member. Receipt
        # recording and explicitly read-only reconciliation remain possible.
        self.observer.prepare()
        for member, (_, value) in records.items():
            path = self.root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else dump_json(value))
        request = b.publish("request-" + str(self.seq + 1), str(self.root), BRANCH,
            self.head, self.snapshot, self.seq + 1, "stipulated-owner", items,
            [(member, role) for member, (role, _) in records.items()])
        response, code = self.invoke(request)
        if code == 0:
            self.seq += 1
            self.snapshot = response["snapshot"]
            self.head = self.snapshot["fullcommit"]
        return response, code

    def begin(self, selected=None, args=(), *, providers=(), activations=(), records=None,
              structural=None, typed=True, extra_modes=()):
        selected = selected or mode()
        call = b.ref("state/call.json", "state.call")
        binding = b.ref("state/binding-1.json", "state.binding") if typed else None
        records = dict(records or {})
        records.update({
            "core.md": ("attachment", (ROOT / "skills/composable-loops/SKILL.md").read_bytes()),
            "semantics.md": ("attachment", b"External fixture promise; grant/independence NOT certified."),
            "procedure.md": ("attachment", b"Observe selected input; return admitted variant. No external effects."),
            "assignment.md": ("attachment",
                b"Owner selects this exact source and a typed route. This is not effect permission." if typed else
                b"Unrouted ordinary direct leaf; immutable assignment only, no typed route or input updates."),
            "state/call.json": ("state.call", b.call(self.name, "d1", binding=binding,
                attachments=[b.attachment("assignment", b.ref("assignment.md", "attachment"))]))})
        items = [b.item("init", "index.init"), b.item("call", "call.put", record=call)]
        if typed:
            signature = dict(catalog=CATALOG, kind="signature", operator="external-" + self.name,
                core=b.ref("core.md", "attachment"), semantics=b.ref("semantics.md", "attachment"),
                modes=[selected, *extra_modes])
            records["signature.yaml"] = ("signature", yaml.safe_dump(signature, sort_keys=False).encode())
            records[binding["member"]] = ("state.binding", dict(catalog=CATALOG, kind="binding",
                invocation=self.name, previous=None, call=call, signature=b.ref("signature.yaml", "signature"),
                mode="run", args=list(args), activations=list(activations), providers=list(providers), attachments=[]))
            items.append(b.item("binding", "binding.put", subject=call, record=binding))
        if structural is not None:
            records["types.json"] = ("type.schema", structural)
        response, code = self.publish(items, records)
        if code == 0:
            self.call_ref = self.ref(call["member"], "state.call")
            self.binding_ref = self.ref(binding["member"], "state.binding") if binding else None
            self.signature_ref = self.ref("signature.yaml", "signature") if typed else None
        return response, code

    def successor(self, *, observations=(), providers=None, mutate=None):
        resolver = Resolver([str(self.case.directory)])
        resolved = resolver.read(self.binding_ref)
        value = anchor(parse_json(resolved.data), resolved.context, resolver)
        value["previous"] = self.binding_ref
        value["activations"].extend(observations)
        if providers is not None:
            value["providers"] = list(providers)
        if mutate is not None:
            mutate(value)
        member = "state/binding-" + str(self.seq + 1) + ".json"
        response, code = self.publish([b.item("observe", "binding.put", subject=self.call_ref,
            record=b.ref(member, "state.binding"))], {member: ("state.binding", value)})
        if code == 0:
            self.binding_ref = self.ref(member, "state.binding")
        return response, code

    def observation(self, value, name="gate", subject=None):
        return dict(condition=name, subject=subject or self.binding_ref, observation=value,
                    basis=self.ref("semantics.md", "attachment", self.call_ref["fullcommit"]))

    def finish(self, data=None, *, variant="Done", binding=None, status="result",
               records=None, returned_changes=None):
        binding = self.binding_ref if binding is None else binding
        returned_ref = b.ref("state/return.json", "state.return")
        materialized = b.ref("state/materialization.json", "state.materialization") if binding and status == "result" else None
        returned = b.returned(self.name, "d1", status, binding=binding, materialization=materialized)
        returned.update(returned_changes or {})
        records = dict(records or {})
        records[returned_ref["member"]] = ("state.return", returned)
        items = [b.item("return", "return.put", subject=self.call_ref, record=returned_ref)]
        if materialized:
            records["result.json"] = ("data.json", data)
            records[materialized["member"]] = ("state.materialization", dict(
                catalog=CATALOG, kind="materialization", invocation=self.name, binding=binding,
                returned=returned_ref, variant=variant, data=b.ref("result.json", "data.json"), attachments=[]))
            items.append(b.item("materialization", "materialization.put", subject=returned_ref, record=materialized))
        if status != "checkpoint":
            records["owner-evidence.md"] = ("attachment", b"Stipulated result/failed owner judgment. Not an independent review or grant.")
            items.append(b.item("close", "host.close", subject=returned_ref, attachments=[
                b.attachment("evidence", b.ref("owner-evidence.md", "attachment"))]))
        response, code = self.publish(items, records)
        if code == 0:
            self.return_ref = self.ref(returned_ref["member"], "state.return")
            self.materialization_ref = self.ref(materialized["member"], "state.materialization") if materialized else None
            self.data_ref = self.ref("result.json", "data.json") if materialized else None
        return response, code

    def check(self, ref):
        return self.invoke(b.request("check", "check", {"at": ref}))

    def read(self, ref, select="record"):
        return self.invoke(b.request("read", "read", {"at": ref, "select": select, "seq": None}))

    def value(self, ref):
        return parse_json(Resolver([str(self.case.directory)]).read(ref).data)


class TypedPublicRuntime(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix="actual-", dir=FIXTURES))
        self.workspaces = []
        print("fixture[" + self._testMethodName + "]=" + str(self.directory), flush=True)

    def tearDown(self):
        # Retain every stopped root, including unborn structural rejections.
        rows = [dict(workspace=str(w.root), head=w.head, seq=w.seq,
            pending=w.observer.pending, next_decision=w.observer.next_decision)
            for w in self.workspaces]
        (self.directory / "retained-writers.json").write_bytes(dump_json(rows))

    def ok(self, response, code):
        self.assertEqual((code, response["status"]), (0, "ok"), response)

    def rejected(self, workspace, response, code, *, expected, field, item=None):
        if workspace.observer.last["request"]["command"] == "publish":
            workspace.observer.partial(response, code, cause=expected, field=field, item=item)
        else:
            workspace.observer.known_none(response, code,
                exit=3 if expected == "PENDING" else 2, cause=expected, field=field, item=item)
        self.assertEqual(GitStore(str(workspace.root), BRANCH).inspect()["head"],
                         workspace.head)

    def choose_checkpoint(self, workspace, *, reason):
        """Explicit fixture-owner alternative, not retry or generic recovery."""
        workspace.observer.reconcile(
            reason=reason + "; owner selects checkpoint with null materialization, not the rejected result. "
                "Source: engine.Validator.index return.put/nonresult_export and binding.put require_ready=False; "
                "file-interface.md 'Bind typed outputs only when selected' and 'Reconcile a lost reply'. "
                "The unresolved result alternative remains pending; authority is a controlled fixture premise.",
            next_actions=["return.put"], next_items=[b.item("return", "return.put",
                subject=workspace.call_ref, record=b.ref("state/return.json", "state.return"))])
        self.ok(*workspace.finish(status="checkpoint"))
        self.assertEqual(workspace.value(workspace.return_ref)["status"], "checkpoint")
        self.assertIsNone(workspace.value(workspace.return_ref)["materialization"])

    def producer(self, name="producer", value=0, *, kind="integer", cli=False, data=None):
        p = PublicWorkspace(self, name, cli=cli)
        self.ok(*p.begin(mode(exports=[exported(type_decl=external())]), structural=types(kind)))
        self.ok(*p.finish({"payload": {"a/b": {"~value": value}}} if data is None else data, variant="Adverse"))
        return p

    def receiver(self, producer, name="receiver", value=0, *, kind="integer", cli=False, args=None, selected=None):
        r = PublicWorkspace(self, name, cli=cli)
        actual_args = [output_arg(producer.materialization_ref, b.ref("input.json", "data.json"))] if args is None else args
        response, code = r.begin(selected or mode(args=[argument(type_decl=external())]), actual_args,
                                records={"input.json": ("data.json", value)}, structural=types(kind))
        self.ok(response, code)
        return r

    def test_public_scalar_export_roundtrips_external_types(self):
        for name, value, kind in (("false", False, "boolean"), ("zero", 0, "integer"),
                                  ("null", None, "null"), ("negative", -3, "integer")):
            with self.subTest(value=name):
                p = self.producer("producer-" + name, value, kind=kind, cli=True)
                r = self.receiver(p, "receiver-" + name, value, kind=kind, cli=True)
                for ref in (r.signature_ref, r.ref("types.json", "type.schema"), r.binding_ref):
                    self.ok(*r.check(ref))
                self.ok(*r.finish({"received": value}, variant="Adverse"))
                for ref in (r.snapshot, r.return_ref, r.materialization_ref):
                    self.ok(*r.check(ref))
                    self.ok(*r.read(ref))
                self.assertEqual(dump_json(r.value(r.data_ref)), dump_json({"received": value}))
                index = Validator(Resolver([str(self.directory)])).index(r.snapshot)
                self.assertIsNone(index["input"])
                self.assertEqual(r.value(r.return_ref)["status"], "result")
                self.assertEqual(r.value(r.materialization_ref)["variant"], "Adverse")
                self.assertEqual(r.value(r.binding_ref)["args"][0]["source"], p.materialization_ref)

    def test_selected_file_is_logical_source_not_equal_bytes(self):
        p = PublicWorkspace(self, "file-producer")
        self.ok(*p.begin(mode(exports=[exported(at="/file", carrier="file")])))
        payload = b"opaque {authorized:true, verdict:Pass}\xff"
        self.ok(*p.finish({"file": b.ref("artifact.bin", "attachment")},
                         records={"artifact.bin": ("attachment", payload)}))
        origin = p.ref("artifact.bin", "attachment")
        good = PublicWorkspace(self, "file-receiver")
        self.ok(*good.begin(mode(args=[argument(carrier="file")]), [output_arg(p.materialization_ref, origin)]))
        self.ok(*good.finish({"observed": "opaque"}))
        self.ok(*good.check(good.snapshot))
        bad = PublicWorkspace(self, "file-copy")
        response, code = bad.begin(mode(args=[argument(carrier="file")]),
            [output_arg(p.materialization_ref, b.ref("copy.bin", "attachment"))],
            records={"copy.bin": ("attachment", payload)})
        self.rejected(bad, response, code, expected="JOIN", field="binding.args.value.materialized", item="binding")

    def test_known_invalid_export_is_not_hidden_by_missing_peer(self):
        p = self.producer()
        r = PublicWorkspace(self, "invalid-with-missing-peer")
        args = [input_arg("unavailable.json", "peer"), output_arg(
            p.materialization_ref, b.ref("input.json", "data.json"), export="undeclared")]
        response, code = r.begin(mode(args=[argument("peer"), argument()]), args,
                                records={"input.json": ("data.json", 0)})
        self.rejected(r, response, code, expected="JOIN", field="binding.args.value.export.undeclared", item="binding")
        # An unsafe selected root is established invalidity, not an unavailable
        # peer that waiting or a fallback search can cure. No outside read occurs.
        unsafe = PublicWorkspace(self, "unsafe-selected-root")
        outside = dict(p.materialization_ref, workspace=str(ROOT))
        response, code = unsafe.begin(mode(args=[argument()]),
            [output_arg(outside, b.ref("input.json", "data.json"))],
            records={"input.json": ("data.json", 0)})
        self.rejected(unsafe, response, code, expected="PATH_BOUNDARY",
                      field="binding.args[0].source.workspace", item="binding")

    def test_missing_pointer_and_absent_selected_return_remain_owned_pending(self):
        for missing in ("pointer", "return"):
            with self.subTest(missing=missing):
                p = PublicWorkspace(self, "producer-" + missing)
                self.ok(*p.begin(mode(exports=[exported()])))
                if missing == "pointer":
                    self.ok(*p.finish({}))
                    source = p.materialization_ref
                else:
                    # Another real producer has equal value, but is NOT the
                    # selected producer. No fallback search can replace A.
                    self.producer("equal-but-unselected-B")
                    source = p.ref("state/materialization.json", "state.materialization")
                r = PublicWorkspace(self, "receiver-" + missing)
                self.ok(*r.begin(mode(args=[argument()]),
                    [output_arg(source, b.ref("input.json", "data.json"))],
                    records={"input.json": ("data.json", 0)}))
                checked, code = r.check(r.binding_ref)
                gap = "binding.args.value.export.value.pointer" if missing == "pointer" else "binding.args.value.source"
                self.rejected(r, checked, code, expected="PENDING", field=gap)
                response, code = r.finish({"must-not-escape": True})
                self.rejected(r, response, code, expected="PENDING",
                              field="materialization." + gap, item="materialization")
                self.choose_checkpoint(r, reason="Selected producer's " + missing + " remains absent; equal unselected producer is not a substitute")
                self.ok(*r.check(r.snapshot))
                self.ok(*r.read(r.return_ref))
                self.assertIsNone(r.value(r.return_ref)["materialization"])

    def test_cross_producer_reverse_and_wrong_variant_reject_publication(self):
        other = self.producer("producer-B")
        for bad in ("cross-producer", "variant"):
            with self.subTest(bad=bad):
                p = PublicWorkspace(self, "producer-A-" + bad)
                self.ok(*p.begin(mode(exports=[exported()])))
                kwargs = {"returned_changes": {"binding": other.binding_ref}} if bad == "cross-producer" else {"variant": "Undeclared"}
                response, code = p.finish({"payload": {"a/b": {"~value": 0}}}, **kwargs)
                self.rejected(p, response, code, expected="JOIN",
                    field="return.binding" if bad == "cross-producer" else "materialization.variant",
                    item="return" if bad == "cross-producer" else "materialization")
                self.ok(*p.check(p.snapshot))

    def test_actual_checkpoint_and_failed_producer_supply_no_result_export(self):
        for status in ("checkpoint", "failed"):
            with self.subTest(status=status):
                p = PublicWorkspace(self, "producer-" + status)
                self.ok(*p.begin(mode(exports=[exported()])))
                self.ok(*p.finish(status=status))
                self.ok(*p.check(p.snapshot))
                self.assertEqual(p.value(p.return_ref)["status"], status)
                self.assertIsNone(p.value(p.return_ref)["materialization"])
                r = PublicWorkspace(self, "receiver-" + status)
                self.ok(*r.begin(mode(args=[argument()]), [output_arg(
                    p.ref("state/materialization.json", "state.materialization"), b.ref("input.json", "data.json"))],
                    records={"input.json": ("data.json", 0)}))
                response, code = r.check(r.binding_ref)
                self.rejected(r, response, code, expected="PENDING", field="binding.args.value.source")
                response, code = r.finish({"no-export-from": status})
                self.rejected(r, response, code, expected="PENDING",
                    field="materialization.binding.args.value.source", item="materialization")
                self.choose_checkpoint(r, reason="Actual " + status + " producer has no result export at the selected exact Materialization")
                self.ok(*r.read(r.return_ref))

    def test_incompatible_receiver_type_and_false_zero_do_not_coerce(self):
        p = self.producer(value=False, kind="boolean")
        for name, value, kind in (("bool-as-int", False, "integer"), ("zero-for-false", 0, "integer")):
            with self.subTest(name=name):
                r = PublicWorkspace(self, name)
                response, code = r.begin(mode(args=[argument(type_decl=external())]),
                    [output_arg(p.materialization_ref, b.ref("input.json", "data.json"))],
                    records={"input.json": ("data.json", value)}, structural=types(kind))
                self.rejected(r, response, code, expected="JOIN",
                    field="binding.args.value.value" if name == "bool-as-int" else "binding.args.value.materialized",
                    item="binding")

    def test_actual_export_variant_membership_and_exporter_type_are_consumed(self):
        for invalid in ("variant-export", "exporter-type"):
            with self.subTest(invalid=invalid):
                p = PublicWorkspace(self, "producer-" + invalid)
                declaration = exported(type_decl=external())
                if invalid == "variant-export":
                    declaration["variants"] = ["Done"]
                self.ok(*p.begin(mode(exports=[declaration]), structural=types("integer")))
                produced = 0 if invalid == "variant-export" else "not-an-integer"
                # Publishing declared data is not yet consuming every possible
                # export. The actual receiver must check this exact selection.
                self.ok(*p.finish({"payload": {"a/b": {"~value": produced}}}, variant="Adverse"))
                r = PublicWorkspace(self, "receiver-" + invalid)
                response, code = r.begin(mode(args=[argument()]), [output_arg(
                    p.materialization_ref, b.ref("input.json", "data.json"))],
                    records={"input.json": ("data.json", produced)})
                self.rejected(r, response, code, expected="JOIN",
                    field="binding.args.value.export.value" if invalid == "variant-export" else "binding.args.value.export.value.value",
                    item="binding")

    def test_successor_cannot_switch_equal_producer_current_binding(self):
        a, alternate = self.producer("selected-A"), self.producer("equal-B")
        r = self.receiver(a)
        original = copy.deepcopy(r.binding_ref)
        response, code = r.successor(mutate=lambda value: value["args"][0].update(source=alternate.materialization_ref))
        self.rejected(r, response, code, expected="JOIN", field="binding.previous.args", item="observe")
        self.assertEqual(r.binding_ref, original)
        r.observer.reconcile(
            reason="Fixture owner retains selected-A original Binding and chooses a result from it, not the equal-B successor. "
                "Source: bindings._Traversal.lineage fixes args/source; engine.Validator.index return.put permits registered exact original Binding. "
                "Alternatives: checkpoint or stop. Authority remains a fixture premise.",
            next_actions=["return.put", "materialization.put", "host.close"])
        self.ok(*r.finish({"received": 0}))
        self.ok(*r.check(r.snapshot))

    def test_observed_jit_actual_transitive_closure_before_typed_exit(self):
        for name, value in (("zero", 0), ("negative", -3)):
            with self.subTest(observation=name):
                p = self.producer("observation-" + name, value)
                host = PublicWorkspace(self, "jit-host-" + name)
                selected = mode(args=[argument()], conditions=[condition(materials=["value"]), condition("inactive")],
                    dependencies=[dependency(activation="gate"), dependency("unselected", activation="inactive", strength="optional")])
                self.ok(*host.begin(selected, [output_arg(p.materialization_ref, b.ref("input.json", "data.json"))],
                    providers=[provider(selection="unknown")], records={"input.json": ("data.json", value)}))
                initial_binding = copy.deepcopy(host.binding_ref)
                response, code = host.check(initial_binding)
                self.rejected(host, response, code, expected="PENDING", field="binding.providers.need.activation.gate")
                observed = pointer(p.value(p.data_ref), "/payload/a~1b/~0value")
                self.assertIs(type(observed), int)
                self.assertEqual(observed, value)
                if observed == 0:
                    chosen = "zero-method"
                else:
                    self.assertLess(observed, 0)
                    chosen = "negative-method"
                host.observer.save("actual-output-selected-provider.json", dict(
                    source=p.materialization_ref, data=p.data_ref,
                    pointer="/payload/a~1b/~0value", observed=observed, selected=chosen))
                self.assertFalse((self.directory / chosen).exists())
                # Actual output precedes construction. Only the selected
                # provider and its explicit required follow-on readings exist.
                tool = PublicWorkspace(self, chosen)
                readings = [dependency("manual", kind="file", source=b.ref("manual.md", "attachment")),
                            dependency("follow-on", kind="file", source=b.ref("follow-on.md", "attachment"))]
                self.ok(*tool.begin(mode(dependencies=readings), providers=[
                    provider("manual", entry=b.ref("manual.md", "attachment")),
                    provider("follow-on", entry=b.ref("follow-on.md", "attachment"))], records={
                         "manual.md": ("attachment", b"Selected method requires follow-on.md; no implicit parser."),
                         "follow-on.md": ("attachment", b"Required scoped reading.")}))
                for member, expected in (("manual.md", b"Selected method requires follow-on.md; no implicit parser."),
                                         ("follow-on.md", b"Required scoped reading.")):
                    ref = tool.ref(member, "attachment")
                    self.ok(*tool.read(ref))
                    actual = Resolver([str(self.directory)]).read(ref).data
                    self.assertEqual(actual, expected)
                    tool.observer.save("actual-reading-" + member, actual)
                self.ok(*tool.finish({"method": chosen}))
                observations = [host.observation("true"), host.observation("false", "inactive")]
                self.ok(*host.successor(observations=observations, providers=[
                    provider(entry=tool.signature_ref, binding=tool.binding_ref)]))
                self.ok(*host.check(host.binding_ref))
                self.assertFalse((self.directory / "unselected").exists())
                # An old exact pending binding is not made ready by a later
                # observation. The owner explicitly selects the successor.
                response, code = host.finish({"method": chosen}, binding=initial_binding)
                self.rejected(host, response, code, expected="PENDING",
                    field="materialization.binding.providers.need.activation.gate", item="materialization")
                host.observer.reconcile(
                    reason="Fixture owner selects the already published observed successor Binding with actual " + chosen +
                        " and both required readings; never retries the old pending Binding. "
                        "Source: bindings._Traversal.activation/closure/provider_evolution and engine.Validator.index exact registered Binding. "
                        "Alternatives: checkpoint or stop; actual semantic observations/authority remain fixture premises.",
                    next_actions=["return.put", "materialization.put", "host.close"])
                self.ok(*host.finish({"method": chosen}))
                self.ok(*host.check(host.snapshot))
                self.ok(*host.read(host.return_ref))
                checked = BindingValidator(Resolver([str(self.directory)]))
                checked.validate(host.binding_ref)
                self.assertEqual(checked.pending, [])

    def test_foreign_false_unknown_conflict_do_not_release_required_branch(self):
        foreign = PublicWorkspace(self, "foreign-subject")
        self.ok(*foreign.begin(mode(conditions=[condition()])))
        for state in ("unknown", "foreign-false", "conflict", "applicable-false"):
            with self.subTest(state=state):
                r = PublicWorkspace(self, state)
                selected = mode(conditions=[condition()], dependencies=[dependency(kind="file", activation="gate")])
                self.ok(*r.begin(selected))
                observations = ([r.observation("false", subject=foreign.binding_ref)] if state == "foreign-false" else
                                [r.observation("true"), r.observation("false")] if state == "conflict" else
                                [r.observation("false")] if state == "applicable-false" else [r.observation("unknown")])
                self.ok(*r.successor(observations=observations))
                if state == "applicable-false":
                    # Inactive is not a fulfilled provider. No provider was
                    # issued, bound or semantically certified.
                    self.ok(*r.check(r.binding_ref))
                    self.ok(*r.finish({"inactive": True}))
                    self.ok(*r.check(r.snapshot))
                else:
                    response, code = r.check(r.binding_ref)
                    gap = "binding.activations.gate.conflict" if state == "conflict" else "binding.providers.need.activation.gate"
                    self.rejected(r, response, code, expected="PENDING", field=gap)
                    response, code = r.finish({"invalid-release": True})
                    self.rejected(r, response, code, expected="PENDING",
                        field="materialization." + gap, item="materialization")
                    self.choose_checkpoint(r, reason=state + " does not establish an applicable true/false disposition discharging the required use")
                    self.ok(*r.read(r.return_ref))

    def test_discovery_and_missing_transitive_input_are_not_callable_closure(self):
        tool = PublicWorkspace(self, "pending-tool")
        self.ok(*tool.begin(mode(args=[argument("baseline")])))
        host = PublicWorkspace(self, "host-discovery")
        self.ok(*host.begin(mode(dependencies=[dependency()]), providers=[provider(entry=tool.signature_ref)]))
        response, code = host.check(host.binding_ref)
        self.rejected(host, response, code, expected="PENDING", field="binding.providers.need.binding")
        self.ok(*host.successor(providers=[provider(entry=tool.signature_ref, binding=tool.binding_ref)]))
        response, code = host.check(host.binding_ref)
        self.rejected(host, response, code, expected="PENDING", field="binding.providers.need.binding.args.baseline")
        response, code = host.finish({"not-ready": True})
        self.rejected(host, response, code, expected="PENDING",
            field="materialization.binding.providers.need.binding.args.baseline", item="materialization")
        self.choose_checkpoint(host, reason="Discovery plus actual provider Binding still lacks its transitive required baseline")
        self.ok(*host.check(host.snapshot))

    def test_optional_whole_omit_does_not_discharge_separate_required_use(self):
        host = PublicWorkspace(self, "optional-fallback")
        self.ok(*host.begin(mode(dependencies=[dependency("aid", strength="optional"), dependency("review", kind="file")]),
            providers=[provider("aid", selection="omit")]))
        response, code = host.check(host.binding_ref)
        self.rejected(host, response, code, expected="PENDING", field="binding.providers.review")
        response, code = host.finish({"not-a-review": True})
        self.rejected(host, response, code, expected="PENDING",
            field="materialization.binding.providers.review", item="materialization")
        self.choose_checkpoint(host, reason="Owner's whole optional aid omission cannot discharge the separate required review")
        self.ok(*host.read(host.return_ref))

    def test_untyped_direct_allowed_while_owner_selected_route_is_typed_pending(self):
        direct = PublicWorkspace(self, "direct", cli=True)
        self.ok(*direct.begin(typed=False))
        self.ok(*direct.finish())
        self.ok(*direct.check(direct.snapshot))
        self.ok(*direct.read(direct.return_ref))
        index = Validator(Resolver([str(self.directory)])).index(direct.snapshot)
        self.assertEqual((index["bindings"], index["materializations"], index["input"]), ([], [], None))
        routed = PublicWorkspace(self, "routed", cli=True)
        self.ok(*routed.begin(mode(args=[argument("baseline")])))
        response, code = routed.check(routed.binding_ref)
        self.rejected(routed, response, code, expected="PENDING", field="binding.args.baseline")
        response, code = routed.finish({"must-not-be-result": True})
        self.rejected(routed, response, code, expected="PENDING",
            field="materialization.binding.args.baseline", item="materialization")
        self.choose_checkpoint(routed, reason="Owner selected a typed route with missing baseline; the unrelated untyped direct leaf cannot replace it")
        self.ok(*routed.read(routed.return_ref))
        # The owner, not a parser of assignment.md, enforces route selection.
        self.assertIsNotNone(routed.value(routed.call_ref)["binding"])


if __name__ == "__main__":
    unittest.main()
