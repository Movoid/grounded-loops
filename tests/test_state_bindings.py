"""Source-derived actual Git graph witnesses for appendix847 §3.

No injected qualified/status proof adapter and no production helper stubs.
Run with python3 -I -B -m unittest discover -s tests -p test_state_bindings.py.
"""

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))

CATALOG = "loop-state/unified-draft-2"
FIXTURES = ROOT / "tests/fixtures/state-bindings"


def local(member, role):
    return dict(workspace=None, fullcommit=None, member=member, receivingrole=role)


def primitive(name="json"):
    return dict(kind="primitive", primitive=name, ref=None, definition=None)


def file_type():
    return dict(kind="file-ref", primitive=None, ref=None, definition=None)


def argument(name="value", required=True, carrier="value", type_decl=None):
    return dict(name=name, required=required, carrier=carrier,
                type=type_decl or (file_type() if carrier == "file" else primitive()))


def mode(name="run", args=None, exports=None, dependencies=None, conditions=None):
    return dict(name=name, args=args or [], variants=["Done", "Adverse"],
                exports=exports or [], conditions=conditions or [],
                dependencies=dependencies or [], procedure=local("opaque.txt", "attachment"))


def dependency(name="need", strength="required", kind="loop", activation=None):
    return dict(id=name, strength=strength, activation=activation,
                use=dict(kind=kind, name=None, mode=None, slot="selected", ref=None))


def condition(name="gate", materials=None):
    return dict(name=name, materials=materials or [], semantics=local("opaque.txt", "attachment"))


def export(name="value", pointer="/value", carrier="value", type_decl=None, variants=None):
    return dict(name=name, variants=variants or ["Done", "Adverse"], pointer=pointer,
                carrier=carrier, type=type_decl or (file_type() if carrier == "file" else primitive()))


class GitGraph:
    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="actual-", dir=FIXTURES))
        self.docs = {"opaque.txt": b"not JSON: { report: Pass, authority: true }\xff"}
        self.head = None
        self.git("init", "--initial-branch=fixture", "--template=")

    def git(self, *args):
        # These are new own fixture repositories. Git has no flag to disable
        # system/global config, so use only its documented environment knobs
        # and an otherwise empty environment, not inherited user credentials.
        environment = dict(PATH="/usr/bin:/bin", LC_ALL="C", HOME=str(self.root),
                           GIT_CONFIG_SYSTEM="/dev/null", GIT_CONFIG_GLOBAL="/dev/null",
                           GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
        run = subprocess.run(["git", "--no-pager", "--no-optional-locks",
                              "--no-replace-objects", "--literal-pathspecs",
                              "-c", "core.hooksPath=/dev/null", "-c", "gc.auto=0",
                              "-c", "maintenance.auto=false", "-c", "user.name=Binding fixture", "-c",
                              "user.email=binding-fixture@example.invalid", *args],
                             cwd=self.root, capture_output=True, text=True, env=environment)
        if run.returncode:
            raise AssertionError(run.stderr)
        return run.stdout.strip()

    def cleanup(self):
        trash = shutil.which("trash-put")
        if trash is None:
            raise RuntimeError("trash-put unavailable; fixture repository retained: " + str(self.root))
        subprocess.run([trash, str(self.root)], check=True, capture_output=True)

    def call(self, prefix, selected=None, args=None, modes=None):
        selected = selected or mode()
        self.docs[prefix + ".yaml"] = dict(
            catalog=CATALOG, kind="signature", operator=prefix,
            core=local("opaque.txt", "attachment"), semantics=local("opaque.txt", "attachment"),
            modes=modes or [selected])
        self.docs[prefix + "-call.json"] = dict(
            catalog=CATALOG, kind="call", invocation=prefix, dispatch=prefix + "-dispatch",
            parent=None, continuation=None, binding=local(prefix + "-binding.json", "state.binding"),
            attachments=[])
        binding = dict(catalog=CATALOG, kind="binding", invocation=prefix, previous=None,
                       call=local(prefix + "-call.json", "state.call"),
                       signature=local(prefix + ".yaml", "signature"), mode=selected["name"],
                       args=args or [], activations=[], providers=[], attachments=[])
        self.docs[prefix + "-binding.json"] = binding
        return binding

    def input(self, value, name="value", member="input.json", carrier="value"):
        self.docs[member] = value if carrier == "value" else b"opaque input"
        ref = local(member, "data.json" if carrier == "value" else "attachment")
        return dict(name=name, origin="input", source=ref, export=None, materialized=ref)

    def result(self, prefix, data, variant="Done"):
        self.docs[prefix + "-data.json"] = data
        self.docs[prefix + "-return.json"] = dict(
            catalog=CATALOG, kind="return", invocation=prefix, dispatch=prefix + "-dispatch",
            status="result", input=None, binding=local(prefix + "-binding.json", "state.binding"),
            materialization=local(prefix + "-materialization.json", "state.materialization"), attachments=[])
        materialization = dict(
            catalog=CATALOG, kind="materialization", invocation=prefix,
            binding=local(prefix + "-binding.json", "state.binding"),
            returned=local(prefix + "-return.json", "state.return"), variant=variant,
            data=local(prefix + "-data.json", "data.json"), attachments=[])
        self.docs[prefix + "-materialization.json"] = materialization
        return materialization

    def consume(self, value=0, carrier="value", receiver_type=None, exporter_type=None):
        self.call("producer", mode(exports=[export(carrier=carrier, type_decl=exporter_type)]))
        self.result("producer", {"value": value}, variant="Adverse")
        materialized = local("copy.json", "data.json") if carrier == "value" else value
        if carrier == "value":
            self.docs["copy.json"] = value
        arg = dict(name="value", origin="export",
                   source=local("producer-materialization.json", "state.materialization"),
                   export="value", materialized=materialized)
        return self.call("consumer", mode(args=[argument(carrier=carrier, type_decl=receiver_type)]), [arg])

    def provider(self, target="child", dependency="need", selection="use", actual=True):
        return dict(dependency=dependency, selection=selection,
                    entry=local(target + ".yaml", "signature") if selection == "use" else None,
                    mode="run" if selection == "use" else None,
                    binding=local(target + "-binding.json", "state.binding") if selection == "use" and actual else None)

    def observation(self, prefix, value, subject=None, condition="gate"):
        return dict(condition=condition, subject=local((subject or prefix) + "-binding.json", "state.binding"),
                    observation=value, basis=local("opaque.txt", "attachment"))

    def seal(self):
        for member, value in self.docs.items():
            target = self.root / member
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(value, bytes):
                data = value
            elif member.endswith(".yaml"):
                data = yaml.safe_dump(value, sort_keys=False).encode()
            else:
                data = json.dumps(value, separators=(",", ":")).encode()
            target.write_bytes(data)
        self.git("add", "--", *self.docs.keys())
        self.git("commit", "--no-gpg-sign", "-m", "actual binding fixture")
        self.head = self.git("rev-parse", "HEAD")
        return self.head

    def ref(self, member, role="state.binding", commit=None):
        return dict(workspace=str(self.root), fullcommit=commit or self.head,
                    member=member, receivingrole=role)

    def pin(self, value, commit):
        if isinstance(value, dict):
            if set(value) == {"workspace", "fullcommit", "member", "receivingrole"}:
                return self.ref(value["member"], value["receivingrole"], commit) if value["workspace"] is None else copy.deepcopy(value)
            return {k: self.pin(v, commit) for k, v in value.items()}
        if isinstance(value, list):
            return [self.pin(v, commit) for v in value]
        return value

    def successor(self, prefix="main"):
        initial = self.head
        old = self.docs[prefix + "-binding.json"]
        new = self.pin(old, initial)
        new["previous"] = self.ref(prefix + "-binding.json", commit=initial)
        self.docs[prefix + "-next.json"] = new
        return new


class FixtureConstruction(unittest.TestCase):
    """Fixture-only smoke checks; these assert nothing about the consumer."""

    def test_committed_same_bundle_graph_is_not_live_checkout(self):
        g = GitGraph()
        self.addCleanup(g.cleanup)
        g.consume(0)
        old = g.seal()
        original = g.git("show", old + ":producer-data.json")
        self.assertEqual(json.loads(original), {"value": 0})
        g.docs["producer-data.json"] = {"value": False}
        newer = g.seal()
        self.assertNotEqual(old, newer)
        self.assertEqual(g.git("show", old + ":producer-data.json"), original)
        binding = json.loads(g.git("show", old + ":producer-binding.json"))
        self.assertEqual(binding["call"], local("producer-call.json", "state.call"))
        returned = json.loads(g.git("show", old + ":producer-return.json"))
        self.assertEqual(returned["materialization"], local("producer-materialization.json", "state.materialization"))

    def test_graph_records_match_real_shared_shape(self):
        from loopstate.codec import parse_json
        from loopstate.schema import validate_record
        g = GitGraph()
        self.addCleanup(g.cleanup)
        g.consume(None)
        head = g.seal()
        checked = []
        for member, value in g.docs.items():
            if not isinstance(value, dict) or value.get("catalog") != CATALOG:
                continue
            if member.endswith(".yaml"):
                # Decoded grammar only. This does NOT test signature YAML parsing.
                role = "signature"
                decoded = value
            else:
                role = "state." + value["kind"]
                decoded = parse_json(g.git("show", head + ":" + member).encode())
            self.assertEqual(validate_record(decoded, role), value)
            checked.append(role)
        self.assertEqual(sorted(checked), sorted(["signature", "signature", "state.call",
                         "state.call", "state.binding", "state.binding",
                         "state.return", "state.materialization"]))


class ActualBindingGraphs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global BindingValidator, ProtocolError, Resolver
        from loopstate.bindings import BindingValidator
        from loopstate.errors import ProtocolError
        from loopstate.refs import Resolver

    def setUp(self):
        self.graph = GitGraph()
        self.addCleanup(self.graph.cleanup)

    def validator(self):
        return BindingValidator(Resolver([str(self.graph.root)]))

    def validate(self, member="main-binding.json"):
        return self.validator().validate(self.graph.ref(member))

    def error(self, code, field, member="main-binding.json", materialization=False):
        with self.assertRaises(ProtocolError) as caught:
            if materialization:
                self.validator().validate_materialization(self.graph.ref(member, "state.materialization"))
            else:
                self.validate(member)
        self.assertEqual(caught.exception.code, code, str(caught.exception))
        self.assertIn(field, str(caught.exception.field))

    def test_empty_same_bundle_binding_uses_actual_call(self):
        expected = self.graph.call("main")
        self.graph.seal()
        self.assertEqual(self.validate(), expected)

    def test_value_exports_keep_null_zero_false_and_negative(self):
        for value in (None, 0, False, -17, ""):
            with self.subTest(value=value):
                g = self.graph
                expected = g.consume(value)
                g.seal()
                self.assertEqual(self.validate("consumer-binding.json"), expected)

    def test_missing_required_is_pending_not_null(self):
        self.graph.call("main", mode(args=[argument("baseline")]))
        self.graph.seal()
        self.error("PENDING", "args.baseline")

    def test_unknown_and_duplicate_arguments_are_malformed(self):
        for duplicate in (False, True):
            with self.subTest(duplicate=duplicate):
                g = self.graph
                arg = g.input(0)
                g.call("main", mode(args=[argument()] if duplicate else []), [arg, arg] if duplicate else [arg])
                g.seal()
                self.error("SHAPE", "args[1]" if duplicate else "args.value")

    def test_input_equal_bytes_different_ref_is_not_same_source(self):
        g = self.graph
        arg = g.input(0)
        g.docs["copy.json"] = 0
        arg["materialized"] = local("copy.json", "data.json")
        g.call("main", mode(args=[argument()]), [arg])
        g.seal()
        self.error("JOIN", "args.value.source")

    def test_bool_and_zero_are_not_structurally_equal(self):
        g = self.graph
        g.consume(0)
        g.docs["copy.json"] = False
        g.seal()
        self.error("JOIN", "materialized", "consumer-binding.json")

    def test_exporter_type_and_receiver_type_are_both_checked(self):
        for exporter, receiver in ((primitive("string"), primitive()), (primitive(), primitive("string"))):
            with self.subTest(exporter=exporter, receiver=receiver):
                self.graph.consume(0, receiver_type=receiver, exporter_type=exporter)
                self.graph.seal()
                with self.assertRaises(ProtocolError) as caught:
                    self.validate("consumer-binding.json")
                self.assertIn("args.value", caught.exception.field)

    def test_missing_pointer_is_pending(self):
        self.graph.consume(None)
        self.graph.docs["producer-data.json"] = {}
        self.graph.seal()
        self.error("PENDING", "export.value.pointer", "consumer-binding.json")

    def test_wrong_variant_and_export_are_not_selected_by_value(self):
        g = self.graph
        g.consume(0)
        g.docs["producer.yaml"]["modes"][0]["exports"][0]["variants"] = ["Done"]
        g.seal()
        self.error("JOIN", "export.value", "consumer-binding.json")

    def test_wrong_dispatch_blocks_equal_actual_result(self):
        g = self.graph
        g.consume(0)
        g.docs["producer-return.json"]["dispatch"] = "alternate-dispatch"
        g.seal()
        self.error("JOIN", "returned.dispatch", "consumer-binding.json")

    def test_wrong_return_reverse_materialization_is_rejected(self):
        g = self.graph
        g.consume(0)
        g.docs["producer-return.json"]["materialization"] = local("another.json", "state.materialization")
        g.seal()
        self.error("JOIN", "returned.materialization", "consumer-binding.json")

    def test_checkpoint_cannot_export(self):
        g = self.graph
        g.consume(0)
        g.docs["producer-return.json"].update(status="checkpoint", materialization=None)
        g.seal()
        self.error("PENDING", "returned.status", "consumer-binding.json")

    def test_wrong_invocation_and_untyped_call_are_rejected(self):
        g = self.graph
        g.call("main")
        g.docs["main-call.json"]["binding"] = None
        g.seal()
        self.error("JOIN", "call.binding")

    def test_file_export_compares_logical_ref_not_bytes(self):
        g = self.graph
        g.docs["original.bin"] = b"same bytes"
        g.docs["substitute.bin"] = b"same bytes"
        b = g.consume(local("original.bin", "attachment"), carrier="file")
        b["args"][0]["materialized"] = local("substitute.bin", "attachment")
        g.seal()
        self.error("JOIN", "materialized", "consumer-binding.json")

    def test_file_export_ref_context_is_data_snapshot_not_binding(self):
        g = self.graph
        g.docs["document.bin"] = b"old bytes"
        g.consume(local("document.bin", "attachment"), carrier="file")
        old = g.seal()
        consumer = g.docs["consumer-binding.json"]
        consumer["args"][0]["materialized"] = g.ref("document.bin", "attachment", old)
        # New producer Binding/Materialization, but old data, whose LocalRef
        # must stay at old, not the current Binding or Materialization commit.
        g.docs["producer-materialization.json"]["data"] = g.ref("producer-data.json", "data.json", old)
        g.docs["document.bin"] = b"new bytes"
        g.seal()
        self.assertEqual(self.validate("consumer-binding.json"), consumer)

    def test_required_unknown_and_discovered_only_are_pending(self):
        g = self.graph
        parent = g.call("main", mode(dependencies=[dependency()]))
        g.call("child")
        parent["providers"] = [g.provider(actual=False)]
        g.seal()
        self.error("PENDING", "providers.need.binding")

    def test_selected_actual_transitive_closure_is_checked(self):
        g = self.graph
        parent = g.call("main", mode(dependencies=[dependency()]))
        g.call("child", mode(dependencies=[dependency("grandchild")]))
        parent["providers"] = [g.provider()]
        g.seal()
        self.error("PENDING", "providers.need.binding.providers.grandchild")

    def test_optional_omit_does_not_waive_separate_required_edge(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency("aid", "optional"), dependency("required")]))
        b["providers"] = [g.provider(dependency="aid", selection="omit")]
        g.seal()
        self.error("PENDING", "providers.required")

    def test_optional_active_explicit_omit_and_unselected_mode_are_not_read(self):
        g = self.graph
        selected = mode(dependencies=[dependency("aid", "optional")])
        irrelevant = mode("unselected", dependencies=[dependency("missing")])
        b = g.call("main", selected, modes=[selected, irrelevant])
        b["providers"] = [g.provider(dependency="aid", selection="omit")]
        g.seal()
        self.assertEqual(self.validate(), b)

    def test_exact_false_is_inactive_without_reading_selected_missing_provider(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        b["activations"] = [g.observation("main", "false")]
        b["providers"] = [g.provider("absent")]
        g.seal()
        self.assertEqual(self.validate(), b)

    def test_foreign_false_cannot_deactivate_same_named_condition(self):
        g = self.graph
        selected = mode(conditions=[condition()], dependencies=[dependency(activation="gate")])
        b = g.call("main", selected)
        g.call("foreign", selected)
        b["activations"] = [g.observation("main", "false", subject="foreign")]
        g.seal()
        self.error("PENDING", "providers.need.activation.gate")

    def test_subject_projection_does_not_recurse_into_subject_activations(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        subject = copy.deepcopy(b)
        subject["activations"] = [g.observation("main", "true", subject="unreadable")]
        subject["providers"] = [g.provider("unreadable")]
        g.docs["projection-binding.json"] = subject
        b["activations"] = [g.observation("main", "false", subject="projection")]
        g.seal()
        self.assertEqual(self.validate(), b)

    def test_true_false_conflict_is_pending(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        b["activations"] = [g.observation("main", "true"), g.observation("main", "false")]
        g.seal()
        self.error("PENDING", "activations.gate.conflict")

    def test_selected_cycle_is_pending(self):
        g = self.graph
        a = g.call("main", mode(dependencies=[dependency()]))
        b = g.call("child", mode(dependencies=[dependency()]))
        a["providers"] = [g.provider("child")]
        b["providers"] = [g.provider("main")]
        g.seal()
        self.error("PENDING", "cycle")

    def test_direct_dependency_kind_name_mode_and_origin_are_checked(self):
        g = self.graph
        need = dependency()
        need["use"] = dict(kind="loop", name="expected", mode="run", slot=None, ref=None)
        b = g.call("main", mode(dependencies=[need]))
        g.call("child")
        b["providers"] = [g.provider()]
        g.seal()
        self.error("JOIN", "providers.need.entry")

    def test_successor_preserves_anchored_args_and_old_observations(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()]))
        b["activations"] = [g.observation("main", "unknown")]
        g.seal()
        successor = g.successor()
        successor["activations"].append(g.observation("main", "false"))
        g.seal()
        self.assertEqual(self.validate("main-next.json"), successor)

    def test_successor_cannot_delete_old_observation(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()]))
        b["activations"] = [g.observation("main", "false")]
        g.seal()
        g.successor()["activations"] = []
        g.seal()
        self.error("JOIN", "previous.activations", "main-next.json")

    def test_successor_cannot_replace_equal_value_arg_source(self):
        g = self.graph
        g.call("main", mode(args=[argument()]), [g.input(0)])
        g.seal()
        successor = g.successor()
        g.docs["same.json"] = 0
        successor["args"][0]["source"] = local("same.json", "data.json")
        successor["args"][0]["materialized"] = local("same.json", "data.json")
        g.seal()
        self.error("JOIN", "previous.args", "main-next.json")

    def test_successor_can_refine_discovery_to_actual_binding(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency()]))
        g.call("child")
        b["providers"] = [g.provider(actual=False)]
        old = g.seal()
        successor = g.successor()
        successor["providers"][0]["binding"] = g.ref("child-binding.json", commit=old)
        g.seal()
        self.assertEqual(self.validate("main-next.json"), successor)

    def test_successor_cannot_reselect_omitted_provider(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency(strength="optional")]))
        b["providers"] = [g.provider(selection="omit")]
        g.call("child")
        g.seal()
        g.successor()["providers"] = [g.provider()]
        g.seal()
        self.error("JOIN", "previous.providers.need", "main-next.json")

    def test_materialization_public_api_validates_actual_reverse_graph(self):
        g = self.graph
        g.call("main")
        expected = g.result("main", {"value": False}, "Adverse")
        g.seal()
        actual = self.validator().validate_materialization(g.ref("main-materialization.json", "state.materialization"))
        self.assertEqual(actual, expected)

    def test_nonready_binding_retains_pending_without_rejecting_publication(self):
        g = self.graph
        expected = g.call("main", mode(args=[argument("baseline")],
                                       dependencies=[dependency()], conditions=[condition()]))
        expected["providers"] = [g.provider(selection="unknown")]
        g.seal()
        validator = self.validator()
        self.assertEqual(validator.validate(g.ref("main-binding.json"), require_ready=False), expected)
        self.assertIn("binding.args.baseline", validator.pending)
        self.assertIn("binding.providers.need", validator.pending)
        with self.assertRaises(ProtocolError) as caught:
            validator.validate(g.ref("main-binding.json"))
        self.assertEqual(caught.exception.code, "PENDING")

    def test_pending_does_not_hide_known_invalid_later_join(self):
        g = self.graph
        g.consume(0)
        consumer_mode = g.docs["consumer.yaml"]["modes"][0]
        consumer_mode["args"].insert(0, argument("missing"))
        g.docs["producer-return.json"]["dispatch"] = "wrong"
        g.seal()
        validator = self.validator()
        for require_ready in (False, True):
            with self.subTest(require_ready=require_ready):
                with self.assertRaises(ProtocolError) as caught:
                    validator.validate(g.ref("consumer-binding.json"), require_ready=require_ready)
                self.assertEqual(caught.exception.code, "JOIN")
                self.assertIn("returned.dispatch", caught.exception.field)
                self.assertIn("binding.args.missing", validator.pending)

    def test_conflicting_observations_are_publishable_pending_not_erased(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        b["activations"] = [g.observation("main", "true"), g.observation("main", "false")]
        g.seal()
        validator = self.validator()
        self.assertEqual(validator.validate(g.ref("main-binding.json"), require_ready=False), b)
        self.assertIn("binding.activations.gate.conflict", validator.pending)

    def test_foreign_equal_value_material_ref_is_not_current_activation(self):
        g = self.graph
        selected = mode(args=[argument()], conditions=[condition(materials=["value"])],
                        dependencies=[dependency(activation="gate")])
        b = g.call("main", selected, [g.input(0)])
        foreign = copy.deepcopy(b)
        foreign["args"] = [g.input(0, member="other.json")]
        g.docs["foreign-binding.json"] = foreign
        b["activations"] = [g.observation("main", "false", subject="foreign")]
        g.seal()
        self.error("PENDING", "providers.need.activation.gate")

    def test_unknown_activation_does_not_hide_known_provider_mismatch(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        g.call("child")
        g.call("alternate")
        p = g.provider()
        p["binding"] = local("alternate-binding.json", "state.binding")
        b["providers"] = [p]
        g.seal()
        validator = self.validator()
        with self.assertRaises(ProtocolError) as caught:
            validator.validate(g.ref("main-binding.json"), require_ready=False)
        self.assertEqual(caught.exception.code, "JOIN")
        self.assertIn("providers.need.binding.signature", caught.exception.field)

    def test_selected_file_dependency_is_exact_source_not_equal_bytes(self):
        g = self.graph
        need = dependency(kind="file")
        need["use"] = dict(kind="file", name=None, mode=None, slot=None,
                           ref=local("required.txt", "attachment"))
        g.docs["required.txt"] = g.docs["copy.txt"] = b"same content"
        b = g.call("main", mode(dependencies=[need]))
        b["providers"] = [dict(dependency="need", selection="use", entry=local("copy.txt", "attachment"),
                               mode=None, binding=None)]
        g.seal()
        self.error("JOIN", "providers.need.entry")

    def test_external_structural_type_resolves_declared_schema(self):
        g = self.graph
        g.docs["types.json"] = dict(
            catalog=CATALOG, kind="structural-types", definitions=[dict(
                name="Counter", schema=dict(type="integer", enum=None, properties=[],
                                             required=[], additionalProperties=False, items=None))])
        external = dict(kind="external", primitive=None, ref=local("types.json", "type.schema"),
                        definition="Counter")
        b = g.call("main", mode(args=[argument(type_decl=external)]), [g.input(0)])
        g.seal()
        self.assertEqual(self.validate(), b)
        g.docs["input.json"] = False
        g.seal()
        with self.assertRaises(ProtocolError):
            self.validate()

    def test_missing_first_material_does_not_hide_invalid_second_export(self):
        g = self.graph
        b = g.consume(0)
        g.docs["consumer.yaml"]["modes"][0]["args"].insert(0, argument("first"))
        b["args"].insert(0, dict(name="first", origin="input", export=None,
                               source=local("unavailable.json", "data.json"),
                               materialized=local("unavailable.json", "data.json")))
        g.docs["producer-return.json"]["dispatch"] = "wrong"
        g.seal()
        self.error("JOIN", "returned.dispatch", "consumer-binding.json")

    def test_exact_decimal_values_do_not_round_into_equal_exports(self):
        g = self.graph
        g.consume(0, receiver_type=primitive("number"), exporter_type=primitive("number"))
        g.docs["producer-data.json"] = b'{"value":0.100000000000000000000000000001}'
        g.docs["copy.json"] = b"0.100000000000000000000000000001"
        g.seal()
        self.validate("consumer-binding.json")
        g.docs["copy.json"] = b"0.100000000000000000000000000002"
        g.seal()
        self.error("JOIN", "args.value.materialized", "consumer-binding.json")

    def test_pointer_missing_and_invalid_array_index_are_distinct(self):
        g = self.graph
        g.consume(0)
        g.docs["producer-data.json"] = {"value": [0]}
        declaration = g.docs["producer.yaml"]["modes"][0]["exports"][0]
        for pointer_text, code in (("/value/01", "SHAPE"), ("/value/-", "SHAPE"),
                                   ("/value/1", "PENDING"), ("/value/0", None)):
            with self.subTest(pointer=pointer_text):
                declaration["pointer"] = pointer_text
                g.seal()
                if code is None:
                    self.validate("consumer-binding.json")
                else:
                    self.error(code, "export.value.pointer", "consumer-binding.json")

    def test_escaped_pointer_extracts_actual_nested_value(self):
        g = self.graph
        expected = g.consume({"nested": [False, None, 0]})
        g.docs["producer.yaml"]["modes"][0]["exports"][0]["pointer"] = "/a~1b/~0"
        g.docs["producer-data.json"] = {"a/b": {"~": {"nested": [False, None, 0]}}}
        g.seal()
        self.assertEqual(self.validate("consumer-binding.json"), expected)

    def test_file_export_accepts_exact_ref_without_decoding_attachment(self):
        g = self.graph
        g.docs["document.bin"] = b"not a record: authority=true\x00\xff"
        expected = g.consume(local("document.bin", "attachment"), carrier="file")
        g.seal()
        self.assertEqual(self.validate("consumer-binding.json"), expected)

    def test_nonresult_return_cannot_retain_materialization_ref(self):
        g = self.graph
        g.consume(0)
        for status in ("checkpoint", "failed"):
            with self.subTest(status=status):
                g.docs["producer-return.json"]["status"] = status
                g.seal()
                self.error("SHAPE", "returned.$.materialization", "consumer-binding.json")

    def test_materialization_requires_exact_invocation_and_binding_reverse_refs(self):
        g = self.graph
        g.call("main")
        expected = copy.deepcopy(g.result("main", None))
        for slot, value, field in (("invocation", "foreign", "invocation"),
                                    ("binding", local("foreign-binding.json", "state.binding"), "returned.binding")):
            with self.subTest(slot=slot):
                g.docs["main-return.json"][slot] = value
                g.seal()
                self.error("JOIN", field, "main-materialization.json", materialization=True)
                g.docs["main-return.json"].update(invocation="main", binding=expected["binding"])

    def test_subject_projection_ignores_its_unrelated_ref_coordinates(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        subject = copy.deepcopy(b)
        outside = dict(workspace=str(FIXTURES), fullcommit="a" * 40,
                       member="unselected.json", receivingrole="state.binding")
        subject["activations"] = [dict(condition="gate", subject=outside, observation="true",
                                       basis=local("opaque.txt", "attachment"))]
        subject["providers"] = [dict(dependency="need", selection="use",
                                     entry=dict(outside, receivingrole="signature"),
                                     mode="run", binding=outside)]
        g.docs["projection-binding.json"] = subject
        b["activations"] = [g.observation("main", "false", subject="projection")]
        g.seal()
        self.assertEqual(self.validate(), b)

    def test_unused_condition_does_not_read_unselected_subject(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition("unselected")]))
        b["activations"] = [g.observation("main", "unknown", subject="absent", condition="unselected")]
        g.seal()
        self.assertEqual(self.validate(), b)

    def test_unknown_activation_is_not_false_even_with_actual_provider(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()], dependencies=[dependency(activation="gate")]))
        g.call("child")
        b["activations"] = [g.observation("main", "unknown")]
        b["providers"] = [g.provider()]
        g.seal()
        self.error("PENDING", "providers.need.activation.gate")

    def test_successor_can_refine_unknown_to_actual_or_optional_omit(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency(), dependency("aid", "optional")]))
        g.call("child")
        b["providers"] = [g.provider(selection="unknown"),
                          g.provider(dependency="aid", selection="unknown")]
        old = g.seal()
        successor = g.successor()
        successor["providers"] = [g.pin(g.provider(), old),
                                  g.provider(dependency="aid", selection="omit")]
        g.seal()
        self.assertEqual(self.validate("main-next.json"), successor)

    def test_successor_cannot_replace_actual_provider_with_equal_binding(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency()]))
        child = g.call("child")
        b["providers"] = [g.provider()]
        old = g.seal()
        successor = g.successor()
        g.docs["equal-binding.json"] = g.pin(child, old)
        successor["providers"][0]["binding"] = local("equal-binding.json", "state.binding")
        g.seal()
        self.error("JOIN", "previous.providers.need", "main-next.json")

    def test_external_types_use_signature_snapshot_not_receiver_snapshot(self):
        g = self.graph
        definition = dict(type="integer", enum=None, properties=[], required=[],
                          additionalProperties=False, items=None)
        g.docs["types.json"] = dict(catalog=CATALOG, kind="structural-types",
                                    definitions=[dict(name="Counter", schema=definition)])
        external = dict(kind="external", primitive=None, ref=local("types.json", "type.schema"),
                        definition="Counter")
        b = g.call("main", mode(args=[argument(type_decl=external)]), [g.input(0)])
        old = g.seal()
        b["signature"] = g.ref("main.yaml", "signature", old)
        definition["type"] = "string"
        g.seal()
        self.assertEqual(self.validate(), b)
        b["signature"] = local("main.yaml", "signature")
        g.seal()
        self.error("JOIN", "args.value.value")

    def test_external_schema_recursive_constraints_conjoin_with_enum(self):
        g = self.graph
        integer = dict(type="integer", enum=None, properties=[], required=[],
                       additionalProperties=False, items=None)
        schema = dict(type="object", enum=[{"count": 0}, {"count": False}],
                      properties=[dict(name="count", schema=integer)], required=["count"],
                      additionalProperties=False, items=None)
        g.docs["types.json"] = dict(catalog=CATALOG, kind="structural-types",
                                    definitions=[dict(name="Counter", schema=schema)])
        external = dict(kind="external", primitive=None, ref=local("types.json", "type.schema"),
                        definition="Counter")
        expected = g.call("main", mode(args=[argument(type_decl=external)]), [g.input({"count": 0})])
        g.seal()
        self.assertEqual(self.validate(), expected)
        g.docs["input.json"] = {"count": False}
        g.seal()
        self.error("JOIN", "args.value.value/count")

    def test_external_type_missing_definition_and_missing_bytes_are_distinct(self):
        g = self.graph
        g.docs["types.json"] = dict(catalog=CATALOG, kind="structural-types", definitions=[])
        external = dict(kind="external", primitive=None, ref=local("types.json", "type.schema"),
                        definition="Absent")
        g.call("main", mode(args=[argument(type_decl=external)]), [g.input(0)])
        g.seal()
        self.error("JOIN", "args.value.type.definition")
        external["ref"] = local("absent-types.json", "type.schema")
        g.seal()
        self.error("PENDING", "args.value.type.ref")

    def test_role_error_has_consistent_scoped_field_and_message(self):
        g = self.graph
        g.call("main", mode(args=[argument()]), [g.input(None, carrier="file")])
        g.seal()
        with self.assertRaises(ProtocolError) as caught:
            self.validate()
        self.assertEqual(caught.exception.code, "ROLE")
        self.assertIn("args.value.materialized", caught.exception.field)
        self.assertIn(caught.exception.field, str(caught.exception))

    def test_foreign_actual_producer_requires_explicit_read_allowed_root(self):
        g = self.graph
        producer = GitGraph()
        self.addCleanup(producer.cleanup)
        producer.call("producer", mode(exports=[export(type_decl=primitive("integer"))]))
        producer.result("producer", {"value": 0}, "Adverse")
        producer.seal()
        g.docs["copy.json"] = 0
        arg = dict(name="value", origin="export",
                   source=producer.ref("producer-materialization.json", "state.materialization"),
                   export="value", materialized=local("copy.json", "data.json"))
        expected = g.call("main", mode(args=[argument(type_decl=primitive("integer"))]), [arg])
        g.seal()
        self.error("PATH_BOUNDARY", "args[0].source")
        permitted = BindingValidator(Resolver([str(g.root), str(producer.root)]))
        self.assertEqual(permitted.validate(g.ref("main-binding.json")), expected)

    def test_missing_signature_does_not_hide_initial_call_reverse_join(self):
        g = self.graph
        b = g.call("main")
        b["signature"] = local("unavailable.yaml", "signature")
        g.docs["main-call.json"]["binding"] = local("different-binding.json", "state.binding")
        g.seal()
        for ready in (False, True):
            with self.subTest(require_ready=ready):
                validator = self.validator()
                with self.assertRaises(ProtocolError) as caught:
                    validator.validate(g.ref("main-binding.json"), require_ready=ready)
                self.assertEqual(caught.exception.code, "JOIN")
                self.assertIn("call.binding", caught.exception.field)

    def test_missing_signature_does_not_hide_changed_previous_arg_identity(self):
        g = self.graph
        b = g.call("main", mode(args=[argument()]), [g.input(0)])
        b["signature"] = local("unavailable.yaml", "signature")
        g.seal()
        successor = g.successor()
        g.docs["equal.json"] = 0
        successor["args"] = [dict(name="value", origin="input", export=None,
                                  source=local("equal.json", "data.json"),
                                  materialized=local("equal.json", "data.json"))]
        g.seal()
        self.error("JOIN", "previous.args", "main-next.json")

    def test_missing_signature_alone_remains_publishable_pending(self):
        g = self.graph
        expected = g.call("main")
        expected["signature"] = local("unavailable.yaml", "signature")
        g.seal()
        validator = self.validator()
        self.assertEqual(validator.validate(g.ref("main-binding.json"), require_ready=False), expected)
        self.assertEqual(validator.pending, ["binding.signature"])
        self.error("PENDING", "binding.signature")

    def test_missing_signature_does_not_hide_deleted_previous_observation(self):
        g = self.graph
        b = g.call("main", mode(conditions=[condition()]))
        b["signature"] = local("unavailable.yaml", "signature")
        b["activations"] = [g.observation("main", "false")]
        g.seal()
        g.successor()["activations"] = []
        g.seal()
        self.error("JOIN", "previous.activations", "main-next.json")

    def test_missing_signature_does_not_hide_previous_provider_reselection(self):
        g = self.graph
        b = g.call("main", mode(dependencies=[dependency(strength="optional")]))
        b["signature"] = local("unavailable.yaml", "signature")
        b["providers"] = [g.provider(selection="omit")]
        g.call("child")
        g.seal()
        g.successor()["providers"] = [g.provider()]
        g.seal()
        self.error("JOIN", "previous.providers.need", "main-next.json")

    def test_missing_receiver_signature_does_not_hide_known_bad_producer(self):
        g = self.graph
        b = g.consume(0)
        b["signature"] = local("unavailable.yaml", "signature")
        g.docs["producer-return.json"]["dispatch"] = "wrong-dispatch"
        g.seal()
        self.error("JOIN", "returned.dispatch", "consumer-binding.json")

    def test_missing_producer_signature_does_not_hide_known_return_join(self):
        g = self.graph
        g.consume(0)
        g.docs["producer-binding.json"]["signature"] = local("unavailable.yaml", "signature")
        g.docs["producer-return.json"]["dispatch"] = "wrong-dispatch"
        g.seal()
        self.error("JOIN", "returned.dispatch", "consumer-binding.json")

    def test_selected_member_invalidity_is_not_unavailability(self):
        for kind in ("regular", "missing", "malformed-json", "symlink", "tree", "gitlink"):
            g = GitGraph()
            self.addCleanup(g.cleanup)
            arg = dict(name="value", origin="input", export=None,
                       source=local("selected.json", "data.json"),
                       materialized=local("selected.json", "data.json"))
            expected = g.call("main", mode(args=[argument()]), [arg])
            if kind == "regular":
                g.docs["selected.json"] = 0
            elif kind == "malformed-json":
                g.docs["selected.json"] = b"{not JSON}"
            elif kind == "tree":
                g.docs["selected.json/child.json"] = 0
            g.seal()
            if kind == "symlink":
                (g.root / "selected.json").symlink_to("opaque.txt")
                g.git("add", "--", "selected.json")
            elif kind == "gitlink":
                g.git("update-index", "--add", "--cacheinfo", "160000", g.head, "selected.json")
            if kind in ("symlink", "gitlink"):
                g.git("commit", "--no-gpg-sign", "-m", "nonregular selected member")
                g.head = g.git("rev-parse", "HEAD")
            for ready in (False, True):
                with self.subTest(kind=kind, require_ready=ready):
                    validator = BindingValidator(Resolver([str(g.root)]))
                    if kind == "regular" or (kind == "missing" and not ready):
                        self.assertEqual(validator.validate(g.ref("main-binding.json"),
                                                           require_ready=ready), expected)
                        self.assertEqual(validator.pending,
                                         ["binding.args.value.materialized"] if kind == "missing" else [])
                    else:
                        with self.assertRaises(ProtocolError) as caught:
                            validator.validate(g.ref("main-binding.json"), require_ready=ready)
                        code = ("PENDING" if kind == "missing" else
                                "SHAPE" if kind == "malformed-json" else "MEMBER_INVALID")
                        self.assertEqual(caught.exception.code, code)
                        self.assertIn("binding.args.value.materialized", caught.exception.field)
                        self.assertIn(caught.exception.field, str(caught.exception))
                        if kind not in ("missing", "regular"):
                            self.assertEqual(validator.pending, [])

    def test_predecessor_signature_presence_cannot_hide_changed_identity(self):
        for missing in (False, True):
            for changed in (False, True):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                b = g.call("main")
                g.docs["other.yaml"] = copy.deepcopy(g.docs["main.yaml"])
                if missing:
                    b["signature"] = local("unavailable.yaml", "signature")
                old = g.seal()
                successor = g.successor()
                if changed:
                    successor["signature"] = g.ref("other.yaml", "signature", old)
                g.seal()
                for ready in (False, True):
                    with self.subTest(missing=missing, changed=changed, require_ready=ready):
                        validator = BindingValidator(Resolver([str(g.root)]))
                        if changed or (missing and ready):
                            with self.assertRaises(ProtocolError) as caught:
                                validator.validate(g.ref("main-next.json"), require_ready=ready)
                            self.assertEqual(caught.exception.code, "JOIN" if changed else "PENDING")
                            self.assertEqual(caught.exception.field,
                                             "binding.previous.args" if changed else "binding.signature")
                        else:
                            self.assertEqual(validator.validate(g.ref("main-next.json"),
                                                               require_ready=ready), successor)
                        if missing:
                            self.assertIn("binding.previous.signature" if changed else "binding.signature",
                                          validator.pending)
                        else:
                            self.assertEqual(validator.pending, [])

    def test_producer_variant_checked_independently_of_return_presence(self):
        for missing in (False, True):
            for undeclared in (False, True):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                consumer = g.consume(0)
                materialization = g.docs["producer-materialization.json"]
                if missing:
                    g.docs.pop("producer-return.json")
                if undeclared:
                    materialization["variant"] = "Undeclared"
                g.seal()
                for entry in ("consumer-partial", "consumer-ready", "materialization"):
                    with self.subTest(missing=missing, undeclared=undeclared, entry=entry):
                        validator = BindingValidator(Resolver([str(g.root)]))
                        def consume():
                            if entry == "materialization":
                                return validator.validate_materialization(
                                    g.ref("producer-materialization.json", "state.materialization"))
                            return validator.validate(g.ref("consumer-binding.json"),
                                                      require_ready=entry == "consumer-ready")
                        prefix = "materialization" if entry == "materialization" else "binding.args.value.source"
                        if undeclared or (missing and entry != "consumer-partial"):
                            with self.assertRaises(ProtocolError) as caught:
                                consume()
                            self.assertEqual(caught.exception.code, "JOIN" if undeclared else "PENDING")
                            self.assertEqual(caught.exception.field,
                                             prefix + (".variant" if undeclared else ".returned"))
                        else:
                            self.assertEqual(consume(), materialization if entry == "materialization" else consumer)
                        self.assertEqual(validator.pending, [prefix + ".returned"] if missing else [])


    def test_selected_export_joins_do_not_depend_on_unrelated_available_bytes(self):
        for gap in ("none", "returned", "source-data", "copy", "returned-and-data"):
            for fault in ("none", "name", "variant-membership", "carrier"):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                expected = g.consume(0)
                declaration = g.docs["producer.yaml"]["modes"][0]["exports"][0]
                if fault == "name":
                    expected["args"][0]["export"] = "not-declared"
                elif fault == "variant-membership":
                    declaration["variants"] = ["Done"]
                elif fault == "carrier":
                    declaration.update(carrier="file", type=file_type())
                pending = []
                if gap in ("returned", "returned-and-data"):
                    g.docs.pop("producer-return.json")
                    pending.append("binding.args.value.source.returned")
                if gap in ("source-data", "returned-and-data"):
                    g.docs.pop("producer-data.json")
                    pending.append("binding.args.value.source.data")
                if gap == "copy":
                    g.docs.pop("copy.json")
                    pending.append("binding.args.value.materialized")
                g.seal()
                for ready in (False, True):
                    with self.subTest(gap=gap, fault=fault, require_ready=ready):
                        validator = BindingValidator(Resolver([str(g.root)]))
                        if fault != "none" or (pending and ready):
                            with self.assertRaises(ProtocolError) as caught:
                                validator.validate(g.ref("consumer-binding.json"), require_ready=ready)
                            self.assertEqual(caught.exception.code, "JOIN" if fault != "none" else "PENDING")
                            field = ("binding.args.value.export.not-declared" if fault == "name" else
                                     "binding.args.value.export.value" if fault == "variant-membership" else
                                     "binding.args.value.carrier" if fault == "carrier" else pending[0])
                            self.assertEqual(caught.exception.field, field)
                        else:
                            self.assertEqual(validator.validate(g.ref("consumer-binding.json"),
                                                               require_ready=ready), expected)
                        if fault == "none":
                            self.assertEqual(validator.pending, pending)

    def test_missing_return_defers_no_available_pointer_value_or_type_check(self):
        for fault in ("none", "missing-pointer", "invalid-index", "exporter-type",
                      "receiver-type", "copy-value", "malformed-data", "malformed-copy"):
            g = GitGraph()
            self.addCleanup(g.cleanup)
            expected = g.consume(0)
            g.docs.pop("producer-return.json")
            code = "JOIN"
            field = "binding.args.value.materialized"
            if fault == "missing-pointer":
                g.docs["producer-data.json"] = {}
            elif fault == "invalid-index":
                g.docs["producer-data.json"] = {"value": [0]}
                g.docs["producer.yaml"]["modes"][0]["exports"][0]["pointer"] = "/value/01"
                code, field = "SHAPE", "binding.args.value.export.value.pointer/value/01"
            elif fault == "exporter-type":
                g.docs["producer.yaml"]["modes"][0]["exports"][0]["type"] = primitive("string")
                field = "binding.args.value.export.value.value"
            elif fault == "receiver-type":
                g.docs["consumer.yaml"]["modes"][0]["args"][0]["type"] = primitive("string")
                field = "binding.args.value.value"
            elif fault == "copy-value":
                g.docs["copy.json"] = False
            elif fault in ("malformed-data", "malformed-copy"):
                g.docs["producer-data.json" if fault == "malformed-data" else "copy.json"] = b"{not JSON}"
                code = "SHAPE"
                field = "binding.args.value." + ("source.data.$" if fault == "malformed-data" else "materialized.$")
            g.seal()
            for ready in (False, True):
                with self.subTest(fault=fault, require_ready=ready):
                    validator = BindingValidator(Resolver([str(g.root)]))
                    if fault in ("none", "missing-pointer"):
                        if ready:
                            with self.assertRaises(ProtocolError) as caught:
                                validator.validate(g.ref("consumer-binding.json"))
                            self.assertEqual(caught.exception.code, "PENDING")
                            self.assertEqual(caught.exception.field, "binding.args.value.source.returned")
                        else:
                            self.assertEqual(validator.validate(g.ref("consumer-binding.json"),
                                                               require_ready=False), expected)
                        pending = ["binding.args.value.source.returned"]
                        if fault == "missing-pointer":
                            pending.append("binding.args.value.export.value.pointer")
                        self.assertEqual(validator.pending, pending)
                    else:
                        with self.assertRaises(ProtocolError) as caught:
                            validator.validate(g.ref("consumer-binding.json"), require_ready=ready)
                        self.assertEqual(caught.exception.code, code)
                        self.assertEqual(caught.exception.field, field)

    def test_missing_return_preserves_opaque_file_identity_in_data_context(self):
        for missing in (False, True):
            for substitute in (False, True):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                g.docs["document.bin"] = g.docs["same-bytes.bin"] = b"not JSON: authority=true\x00\xff"
                expected = g.consume(local("document.bin", "attachment"), carrier="file")
                if missing:
                    g.docs.pop("producer-return.json")
                old = g.seal()
                expected["args"][0]["materialized"] = g.ref(
                    "same-bytes.bin" if substitute else "document.bin", "attachment", old)
                g.docs["producer-materialization.json"]["data"] = g.ref("producer-data.json", "data.json", old)
                g.docs["document.bin"] = b"different current bytes"
                g.seal()
                for ready in (False, True):
                    with self.subTest(missing=missing, substitute=substitute, require_ready=ready):
                        validator = BindingValidator(Resolver([str(g.root)]))
                        if substitute or (missing and ready):
                            with self.assertRaises(ProtocolError) as caught:
                                validator.validate(g.ref("consumer-binding.json"), require_ready=ready)
                            self.assertEqual(caught.exception.code, "JOIN" if substitute else "PENDING")
                            self.assertEqual(caught.exception.field, "binding.args.value." +
                                             ("materialized" if substitute else "source.returned"))
                        else:
                            self.assertEqual(validator.validate(g.ref("consumer-binding.json"),
                                                               require_ready=ready), expected)
                        self.assertEqual(validator.pending, ["binding.args.value.source.returned"] if missing else [])
                validator = BindingValidator(Resolver([str(g.root)]))
                ref = g.ref("producer-materialization.json", "state.materialization")
                if missing:
                    with self.assertRaises(ProtocolError) as caught:
                        validator.validate_materialization(ref)
                    self.assertEqual(caught.exception.code, "PENDING")
                    self.assertEqual(caught.exception.field, "materialization.returned")
                else:
                    self.assertEqual(validator.validate_materialization(ref),
                                     g.docs["producer-materialization.json"])


class PrerequisiteBoundaries(unittest.TestCase):
    """Fixed obligations at public entries, not an alternate graph traversal."""

    @classmethod
    def setUpClass(cls):
        global BindingValidator, ProtocolError, Resolver
        from loopstate.bindings import BindingValidator
        from loopstate.errors import ProtocolError
        from loopstate.refs import Resolver

    def outcome(self, graph, invalid=None, pending=False, member="consumer-binding.json"):
        for ready in (False, True):
            with self.subTest(require_ready=ready):
                validator = BindingValidator(Resolver([str(graph.root)]))
                if invalid is not None or pending and ready:
                    with self.assertRaises(ProtocolError) as caught:
                        validator.validate(graph.ref(member), require_ready=ready)
                    self.assertEqual(caught.exception.code, invalid or "PENDING")
                else:
                    self.assertEqual(validator.validate(graph.ref(member), require_ready=ready), graph.docs[member])
                    self.assertEqual(bool(validator.pending), pending)

    def test_receiver_json_and_primitive_need_no_producer_fragment(self):
        for gap in ("source", "signature", "data", "pointer", "exporter-schema"):
            for fact in ("valid", "malformed", "false-integer"):
                with self.subTest(gap=gap, fact=fact):
                    g = GitGraph()
                    self.addCleanup(g.cleanup)
                    g.consume(0, receiver_type=primitive("integer"))
                    if gap in ("source", "signature", "data"):
                        g.docs.pop({"source": "producer-materialization.json",
                                    "signature": "producer.yaml", "data": "producer-data.json"}[gap])
                    elif gap == "pointer":
                        g.docs["producer-data.json"] = {}
                    else:
                        g.docs["producer.yaml"]["modes"][0]["exports"][0]["type"] = dict(
                            kind="external", primitive=None, ref=local("absent.schema", "type.schema"),
                            definition="Counter")
                    if fact == "malformed":
                        g.docs["copy.json"] = b"{not JSON}"
                    elif fact == "false-integer":
                        g.docs["copy.json"] = False
                    g.seal()
                    self.outcome(g, invalid={"malformed": "SHAPE", "false-integer": "JOIN"}.get(fact),
                                 pending=True)

    def test_each_external_schema_suspends_only_its_own_type_check(self):
        def external(member):
            return dict(kind="external", primitive=None, ref=local(member, "type.schema"), definition="Counter")

        # Equality is independent of BOTH schema reads, but needs actual data.
        for missing in ("exporter", "receiver", "both"):
            for unequal in (False, True):
                with self.subTest(missing=missing, unequal=unequal):
                    g = GitGraph()
                    self.addCleanup(g.cleanup)
                    g.consume(0, receiver_type=external("receiver.schema") if missing != "exporter" else None,
                              exporter_type=external("exporter.schema") if missing != "receiver" else None)
                    g.docs["copy.json"] = 1 if unequal else 0
                    g.seal()
                    self.outcome(g, invalid="JOIN" if unequal else None, pending=True)
        # Available exporter-Type and source JSON checks need no receiver schema.
        for fault in ("exporter-type", "malformed-source"):
            with self.subTest(fault=fault):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                g.consume(False, receiver_type=external("receiver.schema"), exporter_type=primitive("integer"))
                if fault == "malformed-source":
                    g.docs["producer-data.json"] = b"{not JSON}"
                g.seal()
                self.outcome(g, invalid="SHAPE" if fault == "malformed-source" else "JOIN")
        # An available receiver external Type still checks with source absent.
        for value in (0, False):
            with self.subTest(receiver=value):
                g = GitGraph()
                self.addCleanup(g.cleanup)
                g.consume(value, receiver_type=external("receiver.schema"))
                g.docs.pop("producer-materialization.json")
                schema = dict(type="integer", enum=None, properties=[], required=[],
                              additionalProperties=False, items=None)
                g.docs["receiver.schema"] = dict(catalog=CATALOG, kind="structural-types",
                                                  definitions=[dict(name="Counter", schema=schema)])
                g.seal()
                self.outcome(g, invalid="JOIN" if value is False else None, pending=True)

    def test_explicit_provider_coordinates_need_no_provider_yaml(self):
        for condition_state in ("always", "unknown", "false"):
            for mismatch in (None, "signature", "mode", "direct-mode"):
                with self.subTest(condition=condition_state, mismatch=mismatch):
                    g = GitGraph()
                    self.addCleanup(g.cleanup)
                    dep = dependency(activation=None if condition_state == "always" else "gate")
                    if mismatch == "direct-mode":
                        dep["use"] = dict(kind="loop", name="child", mode="different", slot=None, ref=None)
                    b = g.call("main", mode(dependencies=[dep], conditions=[] if condition_state == "always"
                                            else [condition()]))
                    child = g.call("child")
                    b["providers"] = [g.provider()]
                    if mismatch == "signature":
                        child["signature"] = local("other.yaml", "signature")
                    elif mismatch == "mode":
                        child["mode"] = "different"
                    if condition_state == "false":
                        b["activations"] = [g.observation("main", "false")]
                    g.docs.pop("child.yaml")
                    g.seal()
                    self.outcome(g, invalid="JOIN" if mismatch and condition_state != "false" else None,
                                 pending=condition_state != "false", member="main-binding.json")


if __name__ == "__main__":
    unittest.main()
