"""Source-grounded closed-catalog tests; no legacy/pending-change fixture scan.

Run: python3 -I -B -m unittest discover -s tests -p test_state_schema.py -v
Source locators are maintained in fixtures/state-schema/source-map.md.
"""

from copy import deepcopy
from decimal import Decimal, localcontext
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/composable-loops/scripts"))
from loopstate import ProtocolError
from loopstate.errors import CODES
from loopstate.codec import parse_json, dump_json
from loopstate.schema import (CATALOG, ROLES, ACTIONS, COMMANDS, validate_record,
                              validate_ref, validate_item, validate_request,
                              validate_result, validate_types, validate_member, validate_workspace)

FIXTURES = parse_json((ROOT / "tests/fixtures/state-schema/catalog.json").read_bytes())
COMMIT = "a" * 40


def ref(role="attachment", member="material.bin", pinned=False):
    return {"workspace": "/workspace/alpha" if pinned else None,
            "fullcommit": COMMIT if pinned else None, "member": member, "receivingrole": role}


def attachment(role="evidence"):
    return {"role": role, "ref": ref()}


def event(pinned=False):
    return {"operation": ref("state.operation", "operation.json", pinned), "item": "decision"}


def primitive(name="json"):
    return {"kind": "primitive", "primitive": name, "ref": None, "definition": None}


def schema(kind="string", **updates):
    value = {"type": kind, "enum": None, "properties": [], "required": [],
             "additionalProperties": False, "items": None}
    value.update(updates)
    return value


def types(value):
    return {"catalog": CATALOG, "kind": "structural-types", "definitions": [{"name": "T", "schema": value}]}


def signature(operator="implementation"):
    return {"catalog": CATALOG, "kind": "signature", "operator": operator,
            "core": ref(), "semantics": ref(), "modes": [{
                "name": "custom-mode", "args": [{"name": "input", "required": False,
                    "carrier": "value", "type": primitive()}],
                "variants": ["zero", "no"], "exports": [{"name": "out", "variants": ["zero"],
                    "pointer": "/x~1y/~0", "carrier": "value", "type": primitive("number")}],
                "conditions": [{"name": "need", "materials": ["input"], "semantics": ref()}],
                "dependencies": [{"id": "reviewer", "strength": "required", "activation": "need",
                    "use": {"kind": "loop", "name": "review", "mode": "whole", "slot": None, "ref": None}}],
                "procedure": ref()}]}


def populated():
    records = deepcopy(FIXTURES)
    records["state.call"].update(parent=ref("state.index", pinned=True),
        continuation={"relation": "resume", "call": ref("state.call", pinned=True)},
        binding=ref("state.binding"), attachments=[attachment("assignment")])
    records["state.return"].update(input=ref("state.input"), binding=ref("state.binding"),
                                   materialization=ref("state.materialization"), attachments=[attachment()])
    records["state.index"].update(previous=ref("state.index", pinned=True),
        calls=[ref("state.call")], returns=[ref("state.return")], bindings=[ref("state.binding")],
        materializations=[ref("state.materialization")], operations=[ref("state.operation")],
        input=ref("state.input"), children=[ref("state.index", pinned=True)], attachments=[attachment()])
    records["state.input"].update(previous=ref("state.input"),
        execution={"actor": "executor", "call": ref("state.call"), "frame": "frame", "state": "boundary"},
        binding={"state": "accepted", "revision": 1, "material": ref()},
        requests=[{"id": "update", "base": ref("state.input"), "source": ref(), "candidate": ref(),
                   "disposition": "accepted", "decision": ref(), "ack": event()}],
        barriers=[event()], attachments=[attachment()])
    records["state.binding"].update(previous=ref("state.binding"),
        args=[{"name": "zero", "origin": "input", "source": ref("data.json"), "export": None,
               "materialized": ref("data.json")},
              {"name": "exported", "origin": "export", "source": ref("state.materialization"),
               "export": "out", "materialized": ref("data.json")}],
        activations=[{"condition": "need", "subject": ref("state.binding"), "observation": "false", "basis": ref()}],
        providers=[{"dependency": "reviewer", "selection": "use", "entry": ref("signature"),
                    "mode": "whole", "binding": ref("state.binding")}], attachments=[attachment()])
    records["state.materialization"]["attachments"] = [attachment()]
    records["state.operation"].update(base=ref("state.index", pinned=True), previous_head=COMMIT,
        items=[item("service.qualify")], members=[member_write()], attachments=[attachment()])
    records["signature"] = signature()
    records["type.schema"] = types(schema("object", properties=[{"name": "", "schema": schema("array", items=schema("number", enum=[0, Decimal("0.1")]))}], required=[""], additionalProperties=True))
    return records


# Independent transcription of section 4/5 action table, not implementation introspection.
SLOTS = {
    "index.init": {}, "call.put": {"record": "state.call"},
    "return.put": {"subject": "state.call", "record": "state.return"},
    "child.link": {"record": "state.index"},
    "binding.put": {"subject": "state.call", "record": "state.binding"},
    "materialization.put": {"subject": "state.return", "record": "state.materialization"},
    "occurrence.issue": {"series": "S", "key": "O", "subject": "state.call"},
    "occurrence.add": {"series": "S", "key": "O", "subject": "state.return"},
    "occurrence.reset": {"series": "S", "key": "O", "subject": "state.return"},
    "occurrence.omit": {"series": "S", "key": "O", "subject": "state.return"},
    "service.record": {"key": "D"},
    "service.order": {"key": "D", "subject": "state.call", "record": "state.call"},
    "service.dismiss": {"key": "D"},
    "service.issue": {"series": "S", "key": "D", "subject": "state.call"},
    "service.receipt": {"key": "D", "subject": "state.return"},
    "service.qualify": {"series": "S", "key": "D", "subject": "state.return"},
    "host.close": {"subject": "state.return"}, "input.init": {"record": "state.input"},
    "input.delegate": {"subject": "state.input", "record": "state.input"},
    "input.focus": {"subject": "state.input", "record": "state.input"},
    "input.request": {"key": "request", "subject": "state.input", "record": "state.input"},
    "input.decide": {"key": "request", "subject": "state.input", "record": "state.input"},
    "input.release": {"key": "decision", "subject": "state.operation", "record": "state.input"}}


def item(action):
    value = {"id": "stable", "action": action, "series": None, "key": None, "subject": None,
             "record": None, "cuts": [], "attachments": [attachment()]}
    for key, val in SLOTS[action].items():
        value[key] = ref(val, pinned=action == "child.link") if key in ("subject", "record") else val
    if action == "service.qualify":
        value["cuts"] = [{"series": "S", "upto": 0}]
    return value


def member_write():
    return {"member": "value.json", "receivingrole": "data.json", "sha256": "f" * 64, "mode": "100644"}


def request(command, arguments):
    return {"version": 1, "request_id": "correlation", "command": command, "arguments": arguments}


def requests():
    op = FIXTURES["state.operation"]
    args = {k: deepcopy(op[k]) for k in ("branch", "base", "seq", "actor", "items", "members", "attachments")}
    args.update(workspace="/workspace/alpha", expected_head=None)
    return [request("publish", args),
            request("read", {"at": ref("state.index", pinned=True), "select": "counts", "seq": None}),
            request("check", {"at": ref("signature", pinned=True)}),
            *(request(c, {"workspace": "/workspace/alpha"}) for c in ("workspace.create", "workspace.init", "workspace.inspect")),
            request("ref.read-exact", {"source": ref(pinned=True), "destination": "copy.bin"}),
            request("git.diff", {"workspace": "/workspace/alpha", "from": COMMIT, "to": "b" * 64,
                                 "members": ["a.json"], "destination": "changes.diff"})]


def result():
    return {"version": 1, "request_id": "correlation", "command": "publish", "status": "ok", "changed": False,
            "snapshot": ref("state.index", pinned=True),
            "items": [{"id": "stable", "status": "replayed", "refs": [ref("state.call", pinned=True)]}],
            "data": {"workspace": "/workspace/alpha", "repository": "ready", "gitdir": "/workspace/alpha/.git",
                     "common_dir": None, "object_dir": None, "object_format": "sha1", "head_ref": "refs/heads/main",
                     "head": COMMIT, "local_metadata": False, "dirty_members": ["a.json"],
                     "refs": [ref("signature", pinned=True)], "counts": [{"series": "S", "issued": 0, "covered": 0, "lo": 0, "hi": 0}],
                     "direct": None, "artifact": "diff.txt", "artifact_sha256": "f" * 64},
            "diagnostics": [{"item": None, "code": "PENDING", "phase": "reply", "field": None, "effects": "none"}]}


def object_paths(value, path=()):
    if type(value) is dict:
        yield path
        for key, child in value.items():
            yield from object_paths(child, path + (key,))
    elif type(value) is list:
        for n, child in enumerate(value):
            yield from object_paths(child, path + (n,))


def at(value, path):
    for key in path:
        value = value[key]
    return value


class RejectMixin:
    def rejects(self, fn, value, code=None):
        with self.assertRaises(ProtocolError) as caught:
            fn(value)
        if code is not None:
            self.assertEqual(code, caught.exception.code)
        self.assertIsNotNone(caught.exception.field)
        self.assertEqual("none", caught.exception.effects)
        return caught.exception


class CodecTests(RejectMixin, unittest.TestCase):
    def test_protocol_error_codes_and_shared_attributes(self):
        for code in CODES:
            error = ProtocolError(code, field="$.field", item="stable", effects="partial")
            self.assertEqual((code, "$.field", "stable", "partial"),
                             (error.code, error.field, error.item, error.effects))
        for bad in ("CUSTOM", "", None, 1, [], "shape"):
            with self.assertRaisesRegex(ValueError, "unknown protocol diagnostic code"):
                ProtocolError(bad)

    def test_controls_all_six_character_lowercase(self):
        text = "".join(chr(i) for i in range(32))
        expected = ('"' + ''.join(chr(92) + f'u00{i:02x}' for i in range(32)) + '"').encode()
        self.assertEqual(expected, dump_json(text))
        self.assertEqual(text, parse_json(expected))
        self.assertEqual(b'"a\\\"b\\\\c"', dump_json('a"b\\c'))

    def test_unicode_codepoint_sort_not_utf16_or_ascii_escapes(self):
        value = {"\U00010000": 3, "\ue000": 2, "a": 1, "é": 0}
        self.assertEqual('{"a":1,"é":0,"\ue000":2,"\U00010000":3}'.encode(), dump_json(value))
        self.assertEqual('"\u2028\u2029é"'.encode(), dump_json("\u2028\u2029é"))

    def test_exact_decimal_roundtrip_independent_of_context(self):
        raw = b'[0.10000000000000000001,9007199254740993,1e-1000,-0.00]'
        with localcontext() as context:
            context.prec = 2
            value = parse_json(raw)
            self.assertEqual(Decimal("0.10000000000000000001"), value[0])
            self.assertNotEqual(Decimal("0.1"), value[0])
            self.assertEqual(9007199254740993, value[1])
            self.assertEqual(value, parse_json(dump_json(value)))
        self.assertEqual(b'[1,1,0,10,0.000001,1e-7]', dump_json([1, Decimal("1.000"), Decimal("-0"), Decimal("1E1"), Decimal(".000001"), Decimal(".0000001")]))

    def test_duplicate_escaped_and_nested_keys_rejected(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":1,"\\u0078":2}', b'{"a":[{"x":0,"x":false}]}'):
            with self.subTest(raw=raw):
                self.rejects(parse_json, raw, "SHAPE")

    def test_large_exact_integer_without_process_config_changes(self):
        # No float path or sys.set_int_max_str_digits workaround; Nat has no
        # implicit 53-bit/64-bit or Python-default decimal-digit bound.
        raw = b"9" * 5000
        value = parse_json(raw)
        self.assertIs(type(value), int)
        self.assertEqual(raw, dump_json(value))
        self.assertEqual(b"-" + raw, dump_json(parse_json(b"-" + raw)))

    def test_nonfinite_bad_syntax_encoding_and_surrogates(self):
        for raw in (b'NaN', b'Infinity', b'-Infinity', b'1e', b'01', b'1 2', b'\xff', b'"\\ud800"',
                    b'"\\udfff"', b'\xef\xbb\xbf{}', b'{', b'[1,]', b'"\n"',
                    b'1e999999999999999999999999999999999999999999999'):
            with self.subTest(raw=raw):
                self.rejects(parse_json, raw)
        self.assertEqual("😀", parse_json(b'"\\ud83d\\ude00"'))
        for value in (float("nan"), float("inf"), 0.1, Decimal("NaN"), Decimal("Infinity"),
                      {1: "key"}, "\ud800", (1, 2), b'bytes'):
            with self.subTest(value=repr(value)):
                self.rejects(dump_json, value)

    def test_cycles_rejected_but_shared_values_preserved(self):
        value = []
        value.append(value)
        self.rejects(dump_json, value)
        shared = {"x": False}
        self.assertEqual(b'[{"x":false},{"x":false}]', dump_json([shared, shared]))

    def test_zero_false_empty_and_null_are_values(self):
        for value in (0, False, "", None, [], {}):
            self.assertIs(validate_record(value, "data.json"), value)
            self.assertEqual(value, parse_json(dump_json(value)))


class CatalogTests(RejectMixin, unittest.TestCase):
    def test_all_seven_minimal_and_populated_states(self):
        self.assertEqual(7, len(FIXTURES))
        for role, value in {**FIXTURES, **populated()}.items():
            with self.subTest(role=role):
                self.assertIs(value, validate_record(value, role))
                self.assertEqual(value, parse_json(dump_json(value)))

    def test_same_family_across_open_operator_names(self):
        shapes = []
        for operator in ("review", "brand-new-operator.2031"):
            self.assertIsNotNone(validate_record(signature(operator), "signature"))
            value = deepcopy(FIXTURES["state.call"])
            value["attachments"] = [{"role": "assignment", "ref": ref(member=operator + ".md")}]
            validate_record(value, "state.call")
            shapes.append(set(value))
        self.assertEqual(shapes[0], shapes[1])
        value["operator"] = operator
        self.rejects(lambda x: validate_record(x, "state.call"), value)

    def test_opaque_attachment_never_probed_or_promoted(self):
        for raw in (b'\xff\x00not JSON', b'{"authorized":true,"status":"Pass"}', b'broken yaml: ['):
            self.assertIs(raw, validate_record(raw, "attachment"))
        ordinary = {"workspace": None, "fullcommit": None, "member": "../escape", "receivingrole": "authority"}
        self.assertIs(ordinary, validate_record(ordinary, "data.json"))
        self.rejects(validate_ref, ordinary)

    def test_role_kind_mismatch_and_no_role_inference(self):
        for role, value in FIXTURES.items():
            wrong = "state.call" if role != "state.call" else "state.return"
            self.rejects(lambda x: validate_record(x, wrong), value, "ROLE")
        for role in ("request", "result", "policy", "state.unknown"):
            self.rejects(lambda x: validate_record(x, role), {}, "ROLE")
        value = deepcopy(FIXTURES["state.call"])
        value["catalog"] = "loop-state/unified-draft-1"
        self.rejects(lambda x: validate_record(x, "state.call"), value)

    def test_unknown_and_missing_keys_at_every_populated_object_layer(self):
        # Mutation coverage includes nested refs, Input/Binding, signature/type,
        # operations/items/cuts/member manifests; no self-generated field list.
        for role, value in populated().items():
            for path in object_paths(value):
                check = lambda x, r=role: validate_record(x, r)
                extra = deepcopy(value)
                at(extra, path)["unknown"] = "Pass"
                with self.subTest(role=role, path=path, mutation="extra"):
                    self.rejects(check, extra)
                for key in at(value, path):
                    missing = deepcopy(value)
                    del at(missing, path)[key]
                    with self.subTest(role=role, path=path, mutation="missing", key=key):
                        self.rejects(check, missing)

    def test_ref_lexical_and_exact_roles(self):
        self.assertEqual(11, len(ROLES))
        for role in ROLES:
            for pinned in (False, True):
                value = ref(role, pinned=pinned)
                self.assertIs(value, validate_ref(value, role))
        for member in ("", "/x", "a/", "a//b", ".", "a/../b", "a/./b", "a\\b", "x:y", ".git/x", "a/.git/b", "x\0y"):
            self.rejects(validate_member, member, "MEMBER_INVALID")
        for workspace in ("/", "relative", "/x/", "/x//y", "/x/../y", "/x/./y", "/x\\y", "/x\0"):
            self.rejects(validate_workspace, workspace, "PATH_BOUNDARY")
        for commit in ("a" * 39, "A" * 40, "HEAD", "a" * 63, "g" * 64):
            value = ref(pinned=True)
            value["fullcommit"] = commit
            self.rejects(validate_ref, value)
        for key in ("workspace", "fullcommit"):
            value = ref(pinned=True)
            value[key] = None
            self.rejects(validate_ref, value)
        self.rejects(lambda x: validate_ref(x, "state.call"), ref(), "ROLE")

    def test_pinned_slots_no_live_head_context(self):
        cases = [("state.call", "parent", ref("state.index")),
                 ("state.call", "continuation", {"relation": "retry", "call": ref("state.call")}),
                 ("state.index", "previous", ref("state.index")),
                 ("state.index", "children", [ref("state.index")])]
        for role, key, replacement in cases:
            value = deepcopy(FIXTURES[role])
            value[key] = replacement
            self.rejects(lambda x: validate_record(x, role), value)

    def test_exact_nat_no_boolean_decimal_or_negative(self):
        for role, key in (("state.index", "revision"), ("state.input", "version"), ("state.operation", "seq")):
            for bad in (0, -1, True, False, Decimal("1"), 1.0, "1", None):
                value = deepcopy(FIXTURES[role])
                value[key] = bad
                self.rejects(lambda x: validate_record(x, role), value)
        value = item("service.qualify")
        self.assertIs(value, validate_item(value))  # upto=0 admitted
        for bad in (False, -1, Decimal("0")):
            value["cuts"][0]["upto"] = bad
            self.rejects(validate_item, value)

    def test_input_null_and_disposition_matrix(self):
        for state in ("never", "unknown", "accepted"):
            value = deepcopy(FIXTURES["state.input"])
            value["binding"] = {"state": state, "revision": 1 if state == "accepted" else None,
                                "material": ref() if state == "accepted" else None}
            validate_record(value, "state.input")
            value["binding"]["revision"] = 0 if state == "accepted" else 1
            self.rejects(lambda x: validate_record(x, "state.input"), value)
        for disposition in ("pending", "deferred", "accepted", "rejected"):
            value = populated()["state.input"]
            req = value["requests"][0]
            req.update(disposition=disposition, decision=None if disposition == "pending" else ref(),
                       ack=event() if disposition in ("accepted", "rejected") else None)
            validate_record(value, "state.input")
            req["ack"] = None if req["ack"] is not None else event()
            self.rejects(lambda x: validate_record(x, "state.input"), value)
        value = deepcopy(FIXTURES["state.input"])
        value["execution"]["actor"] = "not-null"
        self.rejects(lambda x: validate_record(x, "state.input"), value)
        for state in ("running", "boundary"):
            value = populated()["state.input"]
            value["execution"]["state"] = state
            validate_record(value, "state.input")
            value["execution"]["call"] = None
            self.rejects(lambda x: validate_record(x, "state.input"), value)

    def test_binding_exclusive_slots_and_string_observations(self):
        value = populated()["state.binding"]
        for observation in ("true", "false", "unknown"):
            value["activations"][0]["observation"] = observation
            validate_record(value, "state.binding")
        value["activations"][0]["observation"] = False
        self.rejects(lambda x: validate_record(x, "state.binding"), value)
        for selection in ("unknown", "omit", "use"):
            for entry_role in ("signature", "attachment"):
                value = populated()["state.binding"]
                p = value["providers"][0]
                p.update(selection=selection, entry=ref(entry_role) if selection == "use" else None,
                         mode="whole" if selection == "use" and entry_role == "signature" else None, binding=None)
                validate_record(value, "state.binding")
                p["mode"] = None if p["mode"] else "bad"
                self.rejects(lambda x: validate_record(x, "state.binding"), value)
        for key, replacement in (("origin", "other"), ("export", "forbidden"), ("source", ref("signature"))):
            value = populated()["state.binding"]
            value["args"][0][key] = replacement
            self.rejects(lambda x: validate_record(x, "state.binding"), value)

    def test_return_materialization_branch_shape(self):
        for status in ("checkpoint", "failed"):
            value = populated()["state.return"]
            value["status"] = status
            self.rejects(lambda x: validate_record(x, "state.return"), value)
            value["materialization"] = None
            validate_record(value, "state.return")
        for key in ("binding", "materialization"):
            value = populated()["state.return"]
            value[key] = None
            self.rejects(lambda x: validate_record(x, "state.return"), value)


class ActionTests(RejectMixin, unittest.TestCase):
    def test_all_23_actions_and_forbidden_unused_slots(self):
        self.assertEqual(set(SLOTS), ACTIONS)
        self.assertEqual(23, len(ACTIONS))
        for action in SLOTS:
            value = item(action)
            self.assertIs(value, validate_item(value))
            for key in ("series", "key", "subject", "record"):
                if key in SLOTS[action] or (action, key) in (("child.link", "subject"),
                    ("service.record", "subject"), ("service.record", "record"), ("service.issue", "record")):
                    continue
                bad = deepcopy(value)
                bad[key] = ref() if key in ("subject", "record") else "not-null"
                self.rejects(validate_item, bad)
            for key in SLOTS[action]:
                bad = deepcopy(value)
                bad[key] = None
                error = self.rejects(validate_item, bad)
                self.assertEqual("stable", error.item)

    def test_required_evidence_is_address_not_prose_judgment(self):
        required = ("occurrence.add", "occurrence.reset", "occurrence.omit", "service.record",
                    "service.order", "service.dismiss", "service.issue", "service.qualify", "input.init", "input.decide", "input.release")
        for action in required:
            value = item(action)
            value["attachments"] = []
            self.rejects(validate_item, value)
            value["attachments"] = [attachment("plan")]
            self.rejects(validate_item, value)
            value["attachments"] = [attachment("report" if action.startswith("occurrence.") else "source" if action == "service.record" else "evidence")]
            validate_item(value)

    def test_optional_slots_and_sorted_unique_cut_shape(self):
        value = item("service.record")
        value["record"] = ref("state.call")
        self.rejects(validate_item, value)
        value["subject"] = ref("state.call")
        validate_item(value)
        value = item("child.link")
        value["subject"] = ref("state.index", pinned=True)
        validate_item(value)
        value["record"] = ref("state.index")
        self.rejects(validate_item, value)
        for cuts in ([], [{"series": "T", "upto": 0}], [{"series": "S", "upto": 0}] * 2,
                     [{"series": "T", "upto": 0}, {"series": "S", "upto": 0}]):
            value = item("service.qualify")
            value["cuts"] = cuts
            self.rejects(validate_item, value)
        value = item("call.put")
        value["cuts"] = [{"series": "S", "upto": 0}]
        self.rejects(validate_item, value)

    def test_nonempty_unique_ids_and_closed_action(self):
        for items in ([], [item("index.init")] * 2):
            value = deepcopy(FIXTURES["state.operation"])
            value["items"] = items
            self.rejects(lambda x: validate_record(x, "state.operation"), value)
        value = item("index.init")
        value["action"] = "custom.action"
        self.rejects(validate_item, value)


class SignatureTypeTests(RejectMixin, unittest.TestCase):
    def test_explicit_types_api_is_same_shared_grammar(self):
        value = types(schema("null", enum=[None]))
        self.assertIs(value, validate_types(value))
        self.assertIs(value, validate_record(value, "type.schema"))
        value["policy_refs"] = []
        self.rejects(validate_types, value)

    def test_enum_exact_numeric_equality_and_boolean_distinction(self):
        # Decimal scientific notation and int plain notation are different
        # encoding spellings but the SAME exact numeric enum member.
        for s in (schema("number", enum=[10 ** 21, Decimal("1e21")]),
                  schema("object", enum=[{"x": [10 ** 21]}, {"x": [Decimal("1e21")]}]),
                  schema("object", enum=[{"x": 0, "y": 1}, {"y": Decimal("1.0"), "x": Decimal("-0.0")}])):
            self.rejects(validate_types, types(s))
        value = types(schema("object", enum=[{"x": 0}, {"x": False}, {"x": None}]))
        self.assertIs(value, validate_types(value))

    def test_namespace_and_membership_not_an_operator_registry(self):
        base = signature()
        mutations = [lambda m: m["args"].append(deepcopy(m["args"][0])),
                     lambda m: m["variants"].append("zero"),
                     lambda m: m["exports"][0].update(variants=["foreign"]),
                     lambda m: m["conditions"][0].update(materials=["foreign"]),
                     lambda m: m["dependencies"][0].update(activation="foreign"),
                     lambda m: m["args"][0].update(required=0),
                     lambda m: m["exports"][0].update(pointer="/~2"),
                     lambda m: m["exports"][0].update(pointer="bad")]
        for mutate in mutations:
            value = deepcopy(base)
            mutate(value["modes"][0])
            self.rejects(lambda x: validate_record(x, "signature"), value)

    def test_type_and_use_branch_exclusivity(self):
        for kind in ("primitive", "external", "file-ref"):
            value = signature()
            arg = value["modes"][0]["args"][0]
            arg["type"] = primitive()
            if kind == "external":
                arg["type"] = {"kind": kind, "primitive": None, "ref": ref("type.schema"), "definition": "T"}
            elif kind == "file-ref":
                arg.update(carrier="file", type={"kind": kind, "primitive": None, "ref": None, "definition": None})
            validate_record(value, "signature")
            arg["type"]["primitive"] = None if kind == "primitive" else "json"
            self.rejects(lambda x: validate_record(x, "signature"), value)
        for kind in ("loop", "skill", "file"):
            for dynamic in (False, True):
                value = signature()
                use = value["modes"][0]["dependencies"][0]["use"]
                use.update(kind=kind, name=None, mode=None, slot="runtime" if dynamic else None, ref=None)
                if not dynamic:
                    use.update(name="open" if kind == "loop" else None,
                               mode="mode" if kind == "loop" else None,
                               ref=ref() if kind != "loop" else None)
                validate_record(value, "signature")
                use["ref"] = ref("signature")
                self.rejects(lambda x: validate_record(x, "signature"), value)

    def test_recursive_structural_type_shapes_and_enums(self):
        admitted = [("null", [None]), ("boolean", [False, True]), ("integer", [0, Decimal("1.0")]),
                    ("number", [Decimal(".10000000000000000001"), 0]), ("string", ["", "x"]),
                    ("object", [{"authorized": True}]), ("array", [[0, False, None]])]
        for kind, values in admitted:
            s = schema(kind, enum=values, items=schema() if kind == "array" else None)
            validate_record(types(s), "type.schema")
            bad = deepcopy(s)
            bad["enum"] = []
            self.rejects(lambda x: validate_record(x, "type.schema"), types(bad))
        for kind, values in (("integer", [False]), ("number", [True]), ("integer", [Decimal(".1")]),
                             ("number", [1, Decimal("1.00")]), ("number", [Decimal("NaN")])):
            self.rejects(lambda x: validate_record(x, "type.schema"), types(schema(kind, enum=values)))
        for updates in ({"required": ["missing"]}, {"properties": [{"name": "x", "schema": schema()}] * 2}):
            self.rejects(lambda x: validate_record(x, "type.schema"), types(schema("object", **updates)))
        for kind in ("string", "number", "null", "boolean", "integer", "array"):
            s = schema(kind, additionalProperties=True, items=schema() if kind == "array" else None)
            self.rejects(lambda x: validate_record(x, "type.schema"), types(s))
        self.rejects(lambda x: validate_record(x, "type.schema"), types(schema("array")))
        self.rejects(lambda x: validate_record(x, "type.schema"), types(schema("string", items=schema())))


class EnvelopeTests(RejectMixin, unittest.TestCase):
    def test_all_commands_and_exact_keys_at_all_layers(self):
        self.assertEqual(COMMANDS, {x["command"] for x in requests()})
        for value in requests():
            self.assertIs(value, validate_request(value))
        outputs = [result()]
        read = result()
        read.update(command="read", items=[])
        read["data"]["direct"] = {"known": 0, "occupied": 0, "excess": 0, "unresolved": 0,
                                  "order": "unknown", "third": ref("state.call", pinned=True), "final": event(True)}
        outputs.append(read)
        for check, values in ((validate_request, requests()), (validate_result, outputs)):
            for value in values:
                self.assertIs(value, check(value))
                for path in object_paths(value):
                    extra = deepcopy(value)
                    at(extra, path)["unknown"] = None
                    self.rejects(check, extra)
                    for key in at(value, path):
                        missing = deepcopy(value)
                        del at(missing, path)[key]
                        self.rejects(check, missing)

    def test_read_operation_select_and_contextless_refs(self):
        for select in ("record", "refs", "counts", "operation"):
            value = request("read", {"at": ref("state.index", pinned=True), "select": select,
                                     "seq": 1 if select == "operation" else None})
            validate_request(value)
            value["arguments"]["seq"] = None if select == "operation" else 1
            self.rejects(validate_request, value)
        self.rejects(validate_request, request("read", {"at": ref("state.call", pinned=True), "select": "operation", "seq": 1}))
        for command, args in (("check", {"at": ref()}), ("ref.read-exact", {"source": ref(), "destination": "x"})):
            self.rejects(validate_request, request(command, args))

    def test_request_exact_integers_and_generated_member_exclusion(self):
        for bad in (True, Decimal("1"), 1.0, "1"):
            value = requests()[0]
            value["version"] = bad
            self.rejects(validate_request, value)
            value = requests()[0]
            value["arguments"]["seq"] = bad
            self.rejects(validate_request, value)
        for role in ("state.operation", "state.index"):
            value = requests()[0]
            m = member_write()
            m["receivingrole"] = role
            value["arguments"]["members"] = [m]
            self.rejects(validate_request, value, "ROLE")
        for member in ("state/index.json", "state/operations/2.json"):
            value = requests()[0]
            m = member_write()
            m["member"] = member
            value["arguments"]["members"] = [m]
            self.rejects(validate_request, value)

    def test_result_unknown_changed_null_zero_false_retained(self):
        value = result()
        self.assertIs(value, validate_result(value))
        self.assertIs(value["changed"], False)
        self.assertIs(value["data"]["local_metadata"], False)
        self.assertEqual(0, value["data"]["counts"][0]["lo"])
        value.update(status="unknown", changed=None)
        validate_result(value)
        value["changed"] = False
        self.rejects(validate_result, value)
        value = result()
        value.update(request_id=None, command=None, items=[], data=None, snapshot=None, changed=None)
        validate_result(value)

    def test_transient_refs_always_pinned_at_all_ref_layers(self):
        value = result()
        value.update(command="read", items=[])
        value["data"]["direct"] = {"known": 3, "occupied": 3, "excess": 0, "unresolved": 0,
                                  "order": "known", "third": ref("state.call", pinned=True), "final": event(True)}
        for path in object_paths(value):
            if "receivingrole" in at(value, path):
                bad = deepcopy(value)
                at(bad, path).update(workspace=None, fullcommit=None)
                self.rejects(validate_result, bad)
        bad = result()
        bad["items"][0]["refs"] = [ref()]
        self.rejects(validate_result, bad)

    def test_closed_enums_scalars_and_no_boolean_integer_coercion(self):
        paths_values = [(('status',), "maybe"), (('changed',), 0), (('version',), True),
                        (('diagnostics', 0, 'code'), "FREE_TEXT"), (('diagnostics', 0, 'effects'), "done"),
                        (('diagnostics', 0, 'phase'), "business"), (('data', 'repository'), "normal"),
                        (('data', 'object_format'), "md5"), (('data', 'local_metadata'), 0),
                        (('data', 'counts', 0, 'lo'), False), (('items', 0, 'status'), "ok")]
        for path, replacement in paths_values:
            value = result()
            at(value, path[:-1])[path[-1]] = replacement
            self.rejects(validate_result, value)

    def test_concrete_branch_full_hash_and_manifest_types(self):
        for branch in ("HEAD", "main", "refs/heads/", "refs/heads/x..y", "refs/heads/x.lock", "refs/heads/a/.b", "refs/heads/a b", "refs/heads/a@{b"):
            value = requests()[0]
            value["arguments"]["branch"] = branch
            self.rejects(validate_request, value)
        for key, bad in (("sha256", "A" * 64), ("mode", 100644), ("receivingrole", "unknown")):
            value = requests()[0]
            m = member_write()
            m[key] = bad
            value["arguments"]["members"] = [m]
            self.rejects(validate_request, value)


if __name__ == "__main__":
    unittest.main()
