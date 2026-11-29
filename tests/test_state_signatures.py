"""Owned I-signature tests; real shared APIs only, no replacement validators."""

import ast
import copy
from decimal import Decimal, localcontext
from pathlib import Path
import sys
import unittest

import yaml

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "signatures"
sys.path.insert(0, str(ROOT / "skills" / "composable-loops" / "scripts"))
SHARED_IMPORT_ERROR = None
try:
    from loopstate import signatures
    from loopstate.codec import dump_json, parse_json
    from loopstate.errors import CODES, ProtocolError
except ModuleNotFoundError as exc:
    if exc.name not in {"loopstate", "loopstate.codec", "loopstate.errors", "loopstate.schema"}:
        raise
    SHARED_IMPORT_ERROR = exc


def primitive(name):
    return {"kind": "primitive", "primitive": name, "ref": None, "definition": None}


def schema(kind, **changes):
    value = {"type": kind, "enum": None, "properties": [], "required": [],
             "additionalProperties": False, "items": None}
    value.update(changes)
    return value


def types_document(declaration):
    return {"catalog": "loop-state/unified-draft-2", "kind": "structural-types",
            "definitions": [{"name": "Payload", "schema": declaration}]}


class SharedKernelAvailability(unittest.TestCase):
    def test_required_actual_shared_interfaces_exist(self):
        self.assertIsNone(SHARED_IMPORT_ERROR,
                          f"BLOCKED: actual K-shape shared API unavailable: {SHARED_IMPORT_ERROR}")


class HistoricalMergeWitness(unittest.TestCase):
    def test_old_loader_counterexample_is_not_the_selected_decoder(self):
        # Execute only the maintained, frozen historical fixture, never import
        # check_entry as the current decoder or scan a pending change.
        source = (FIXTURES / "legacy-loader.py.txt").read_text()
        namespace = {}
        exec(compile(source, "historical-loader-witness", "exec"), namespace)
        old = namespace["Loader"]
        self.assertEqual(yaml.load("value: {<<: [{out: first}, {out: second}]}", Loader=old),
                         {"value": {"out": "second"}})
        self.assertEqual(yaml.load("value: {<<: {out: inherited}, out: explicit}", Loader=old),
                         {"value": {"out": "explicit"}})
        self.assertEqual(yaml.load("value: 0.12345678901234567890123456789", Loader=old)["value"],
                         Decimal("0.12345678901234567890123456789"))

    def test_owned_production_source_compiles_without_writing_caches(self):
        source = ROOT / "skills" / "composable-loops" / "scripts" / "loopstate" / "signatures.py"
        ast.parse(source.read_text(), filename=str(source))


class KernelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if SHARED_IMPORT_ERROR is not None:
            raise unittest.SkipTest(f"BLOCKED by actual shared API: {SHARED_IMPORT_ERROR}")

    def assert_protocol(self, function, *args, code=None):
        with self.assertRaises(ProtocolError) as caught:
            function(*args)
        self.assertIn(caught.exception.code, CODES)
        self.assertEqual(caught.exception.effects, "none")
        if code is not None:
            self.assertEqual(caught.exception.code, code)
        return caught.exception

    def signature(self):
        return signatures.parse_signature((FIXTURES / "standalone.yaml").read_bytes())

    def encoded_signature(self, value):
        return yaml.safe_dump(value, sort_keys=False).encode()

    def external(self):
        return self.signature()["modes"][0]["args"][3]["type"]


class CatalogCodeClosureTests(KernelTests):
    def test_local_diagnostics_are_actual_shared_catalog_codes(self):
        source = ROOT / "skills" / "composable-loops" / "scripts" / "loopstate" / "signatures.py"
        emitted = set()
        for node in ast.walk(ast.parse(source.read_text())):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in {"_fail", "ProtocolError"}
                    and isinstance(node.args[0], ast.Constant)):
                code = node.args[0].value
                self.assertIn(code, CODES)
                self.assertEqual(ProtocolError(code).code, code)
                emitted.add(code)
        self.assertEqual(emitted, {"SHAPE", "JOIN", "PENDING"})


class YamlSignatureTests(KernelTests):
    def test_standalone_open_names_and_opaque_attachments(self):
        value = self.signature()
        self.assertEqual(value["operator"], "unfamiliar-operator.v73")
        self.assertEqual(value["modes"][0]["name"], "inspect-new-domain")
        # The referenced core.md/types.json need not exist to parse a signature.
        self.assertEqual(value["core"]["member"], "core.md")
        self.assertEqual(value["semantics"], value["core"])

    def test_safe_alias_merge_precedence_nested_and_decimal_exactness(self):
        with localcontext() as context:
            context.prec = 1
            value = signatures._load_yaml((FIXTURES / "merges.yaml").read_bytes())
        self.assertEqual(value["sequence"]["out"], "first")
        self.assertEqual(value["override"]["out"], "explicit")
        self.assertEqual(value["nested"], {"out": "first", "inherited": True, "nested": True})
        self.assertIs(value["alias"], value["first"])
        self.assertEqual(value["numbers"], [Decimal("0.123456789012345678901234567890123456789"),
                                            Decimal("1e-40"),
                                            Decimal("-45296.12345678901234567890123456789")])

    def test_valid_signature_merges_preserve_explicit_override(self):
        data = (FIXTURES / "standalone.yaml").read_bytes()
        data = data.replace(b"semantics: *attachment",
                            b"semantics: {<<: *attachment, member: semantics.md}")
        value = signatures.parse_signature(data)
        self.assertEqual(value["semantics"]["member"], "semantics.md")
        self.assertEqual(value["core"]["member"], "core.md")

    def test_explicit_duplicates_are_rejected_before_nested_merge_flattening(self):
        examples = [b"x: 1\nx: 2", b"x: {<<: {a: 1, a: 2}, a: 3}",
                    b"x: &source {a: 1, a: 2}\ny: {<<: *source}",
                    b"x: {<<: {a: 1}, <<: {b: 2}}",
                    (FIXTURES / "duplicate-merge-source.yaml").read_bytes()]
        for data in examples:
            with self.subTest(data=data):
                error = self.assert_protocol(signatures._load_yaml, data, code="SHAPE")
                self.assertEqual(error.field, "signature.yaml.duplicate")

    def test_nonfinite_cycles_unsafe_tags_nonstring_keys_bad_merge(self):
        examples = [b"x: .inf", b"x: -.Inf", b"x: .NaN", b"x: !!float NaN",
                    b"x: &x [*x]", b"x: &x {self: *x}",
                    b"x: &x {<<: *x}", b"x: !custom value",
                    b"x: !!python/object/apply:os.system [echo forbidden]",
                    b"x: !!set {a: null}", b"x: !!binary YQ==",
                    b"x: !!bool nonsense", b"x: !!int nonsense", b"x: !!float nonsense",
                    b"x: 2026-11-28", b"1: numeric-key",
                    b"x: {<<: 1}", b"x: {<<: [{a: 1}, 7]}"]
        for data in examples:
            with self.subTest(data=data):
                self.assert_protocol(signatures._load_yaml, data, code="SHAPE")

    def test_utf8_single_document_and_non_markdown_boundary(self):
        for data in [b"", b"\xff", b"---\n{}\n---\n{}", b"## Call signature\n```yaml\n{}\n```",
                     b"null", b"false", b"0", b"[]", b"x: ["]:
            with self.subTest(data=data):
                self.assert_protocol(signatures.parse_signature, data)
        self.assert_protocol(signatures.parse_signature, "not bytes")

    def test_bad_metadata_extensions_names_and_catalog(self):
        for field, bad in [("catalog", "loop-state/unified-draft-1"), ("kind", "call"),
                           ("operator", False), ("operator", 0), ("operator", None),
                           ("operator", "name with space"), ("operator", "éclair"),
                           ("operator", "_bad"), ("operator", "")]:
            value = self.signature()
            value[field] = bad
            with self.subTest(field=field, bad=bad):
                self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))
        for field in ["policy_refs", "authorized", "metadata"]:
            value = self.signature()
            value[field] = True
            self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))
        for field in list(self.signature()):
            value = self.signature()
            del value[field]
            self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_wrong_required_boolean_never_coerces(self):
        for bad in ["true", "false", 0, 1, None, [], {}]:
            value = self.signature()
            value["modes"][0]["args"][0]["required"] = bad
            with self.subTest(bad=bad):
                self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_all_declaration_namespaces_are_unique(self):
        for namespace in ["args", "exports", "conditions", "dependencies", "variants"]:
            value = self.signature()
            values = value["modes"][0][namespace]
            values.append(copy.deepcopy(values[0]))
            with self.subTest(namespace=namespace):
                self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))
        value = self.signature()
        value["modes"].append(copy.deepcopy(value["modes"][0]))
        self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_variant_material_activation_memberships_and_pointer_syntax(self):
        for namespace, field, bad in [("exports", "variants", ["not-declared"]),
                                      ("conditions", "materials", ["not-declared"]),
                                      ("dependencies", "activation", "not-declared"),
                                      ("exports", "pointer", "/~2")]:
            value = self.signature()
            value["modes"][0][namespace][0][field] = bad
            with self.subTest(namespace=namespace, field=field):
                error = self.assert_protocol(signatures.parse_signature, self.encoded_signature(value), code="SHAPE")
                if field == "pointer":
                    self.assertEqual(error.field, "signature.modes[0].exports[0].pointer")
        for namespace, field, bad in [("exports", "variants", ["success", "success"]),
                                      ("conditions", "materials", ["count", "count"])]:
            value = self.signature()
            value["modes"][0][namespace][0][field] = bad
            self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_exact_keys_on_every_declaration(self):
        paths = [("modes", 0), ("modes", 0, "args", 0),
                 ("modes", 0, "exports", 0), ("modes", 0, "conditions", 0),
                 ("modes", 0, "dependencies", 0),
                 ("modes", 0, "dependencies", 0, "use"),
                 ("modes", 0, "args", 0, "type")]
        for path in paths:
            original = self.signature()
            target = original
            for part in path:
                target = target[part]
            for key in [None, *target]:
                value = copy.deepcopy(original)
                changed = value
                for part in path:
                    changed = changed[part]
                if key is None:
                    changed["extension"] = None
                else:
                    del changed[key]
                with self.subTest(path=path, key=key):
                    self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_type_slot_constraints_and_carrier(self):
        bad_types = [primitive("object"), primitive(True),
                     dict(primitive("integer"), ref=self.external()["ref"]),
                     dict(self.external(), primitive="json"),
                     dict(self.external(), definition=None),
                     dict(self.external(), ref=None),
                     {"kind": "file-ref", "primitive": "json", "ref": None, "definition": None},
                     {"kind": "custom", "primitive": None, "ref": None, "definition": None}]
        for bad in bad_types:
            value = self.signature()
            value["modes"][0]["args"][0]["type"] = bad
            with self.subTest(bad=bad):
                self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))
        for carrier, type_decl in [("value", {"kind": "file-ref", "primitive": None, "ref": None, "definition": None}),
                                   ("unknown", primitive("json")), (False, primitive("json"))]:
            value = self.signature()
            value["modes"][0]["exports"][0].update(carrier=carrier, type=type_decl)
            self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_uses_direct_loop_skill_file_and_all_slots(self):
        attachment = self.signature()["core"]
        for kind in ["loop", "skill", "file"]:
            for slot in [None, "provider-slot"]:
                use = {"kind": kind, "name": None, "mode": None, "slot": slot, "ref": None}
                if slot is None:
                    if kind == "loop":
                        use.update(name="new-operator", mode="new-mode")
                    else:
                        use["ref"] = attachment
                value = self.signature()
                value["modes"][0]["dependencies"][0]["use"] = use
                with self.subTest(kind=kind, slot=slot):
                    signatures.parse_signature(self.encoded_signature(value))
                for field in ["name", "mode", "ref"]:
                    broken = copy.deepcopy(value)
                    bad = broken["modes"][0]["dependencies"][0]["use"]
                    bad[field] = (attachment if field == "ref" else "extra") if bad[field] is None else None
                    self.assert_protocol(signatures.parse_signature, self.encoded_signature(broken))

    def test_reference_roles_use_shared_validation(self):
        for path in [("core",), ("modes", 0, "procedure"),
                     ("modes", 0, "conditions", 0, "semantics"),
                     ("modes", 0, "args", 3, "type", "ref")]:
            value = self.signature()
            target = value
            for part in path:
                target = target[part]
            target["receivingrole"] = "state.call"
            self.assert_protocol(signatures.parse_signature, self.encoded_signature(value))

    def test_empty_declaration_lists_are_not_fictitious_missing_arguments(self):
        value = self.signature()
        mode = value["modes"][0]
        for field in ["args", "variants", "exports", "conditions", "dependencies"]:
            mode[field] = []
        self.assertEqual(signatures.parse_signature(self.encoded_signature(value))["modes"][0]["args"], [])


class PointerAndValueTests(KernelTests):
    def test_rfc6901_examples_and_exact_adverse_scalars(self):
        value = parse_json((FIXTURES / "exact-data.json").read_bytes())
        self.assertIs(signatures.pointer(value, ""), value)
        for name in value:
            self.assertEqual(signatures.pointer(value, "/" + name), value[name])
            self.assertIs(type(signatures.pointer(value, "/" + name)), type(value[name]))
        escaped = {"": {"a/b": {"m~n": [False, None, -1]}}}
        self.assertIs(signatures.pointer(escaped, "//a~1b/m~0n/0"), False)
        self.assertIsNone(signatures.pointer(escaped, "//a~1b/m~0n/1"))
        self.assertEqual(signatures.pointer({"~1": 7}, "/~01"), 7)
        self.assertEqual(signatures.pointer({"01": 7, "-": 8}, "/01"), 7)
        self.assertEqual(signatures.pointer({"-": 8}, "/-"), 8)

    def test_pointer_absence_not_null_and_no_array_index_coercion(self):
        for value, text in [({}, "/missing"), ([], "/0"), ([None], "/1"), ([0], "/" + "9" * 5000)]:
            self.assert_protocol(signatures.pointer, value, text, code="PENDING")
        for text in ["a", "/~", "/~2", "/~10~x", None, 0]:
            error = self.assert_protocol(signatures.pointer, {}, text, code="SHAPE")
            self.assertEqual(error.field, "pointer")
        for text in ["/-", "/01", "/+1", "/-1", "/1.0", "/ 0", "/٠", "/"]:
            error = self.assert_protocol(signatures.pointer, [0], text, code="SHAPE")
            self.assertEqual(error.field, "pointer" + text)
        self.assert_protocol(signatures.pointer, None, "/child", code="SHAPE")
        error = self.assert_protocol(signatures.pointer, {"a/b": []}, "/a~1b/01", code="SHAPE")
        self.assertEqual(error.field, "pointer/a~1b/01")

    def test_primitives_exact_numbers_booleans_and_no_resolver_side_effect(self):
        def forbidden(_):
            self.fail("primitive JSON data must not trigger a type/attachment read")
        cases = [(None, "null"), (False, "boolean"), (True, "boolean"),
                 (0, "integer"), (-7, "integer"), (Decimal("2.000"), "integer"),
                 (Decimal("0.123456789012345678901234567890123456789"), "number"),
                 ("", "string"), ({"authorized": True}, "json"), ([], "json")]
        for value, kind in cases:
            with self.subTest(value=value, kind=kind):
                self.assertIsNone(signatures.validate_value(value, primitive(kind), forbidden))
        for value, kind in [(False, "integer"), (True, "number"), (0, "boolean"),
                            (None, "integer"), ("0", "integer"), (Decimal("1.01"), "integer"),
                            ([], "string"), ({}, "null")]:
            self.assert_protocol(signatures.validate_value, value, primitive(kind), forbidden, code="JOIN")

    def test_json_data_boundary_rejects_duplicate_nonfinite_and_wrong_native_types(self):
        for data in [b'{"x":0,"x":null}', b'NaN', b'Infinity', b'{"n":-Infinity}', b'x: true']:
            self.assert_protocol(parse_json, data)
        for value in [Decimal("NaN"), Decimal("Infinity"), float("nan"), {1: "bad-key"}, {"x": object()}]:
            self.assert_protocol(signatures.validate_value, value, primitive("json"), None)
        self.assertEqual(parse_json((FIXTURES / "exact-data.json").read_bytes())["precise"],
                         Decimal("0.123456789012345678901234567890123456789"))

    def test_external_definition_selection_recursive_shapes_and_no_semantics(self):
        reads = []
        def resolve(ref):
            reads.append(ref)
            return (FIXTURES / "types.json").read_bytes()
        declaration = self.external()
        for value in [{"count": 0}, {"count": -1, "rows": ["", "false"]}]:
            self.assertIsNone(signatures.validate_value(value, declaration, resolve))
        self.assertEqual(reads, [declaration["ref"], declaration["ref"]])
        for value in [{}, {"count": None}, {"count": False}, {"count": 1},
                      {"count": 0, "extra": True}, {"count": 0, "rows": [False]}]:
            self.assert_protocol(signatures.validate_value, value, declaration, resolve, code="JOIN")
        declaration["definition"] = "absent"
        error = self.assert_protocol(signatures.validate_value, {}, declaration, resolve, code="JOIN")
        self.assertEqual(error.field, "type.definition")

    def test_enum_equality_is_structural_exact_and_boolean_distinct(self):
        declaration = self.external()
        cases = [(schema("number", enum=[Decimal("0.10000000000000000000000000001")]),
                  Decimal("0.10000000000000000000000000001"), Decimal("0.10000000000000000000000000002")),
                 (schema("integer", enum=[0]), Decimal("0.000"), False),
                 (schema("object", enum=[{"a": 0, "b": False}], additionalProperties=True),
                  {"b": False, "a": Decimal("0.0")}, {"a": False, "b": 0})]
        for shape, good, bad in cases:
            encoded = dump_json(types_document(shape))
            resolve = lambda ref: encoded
            self.assertIsNone(signatures.validate_value(good, declaration, resolve))
            self.assert_protocol(signatures.validate_value, bad, declaration, resolve, code="JOIN")
        encoded = dump_json(types_document(schema("object", properties=[
            {"name": "a/b~c", "schema": schema("integer")}], required=["a/b~c"])))
        error = self.assert_protocol(signatures.validate_value, {"a/b~c": False}, declaration,
                                     lambda ref: encoded, code="JOIN")
        self.assertEqual(error.field, "value/a~1b~0c")

    def test_enum_numeric_identity_is_not_encoding_spelling(self):
        declaration = self.external()
        cases = [(schema("number", enum=[10**21]), Decimal("1e21"), 10**21 + 1),
                 (schema("number", enum=[Decimal("1e21")]), 10**21, 10**21 - 1),
                 (schema("integer", enum=[-10**30]), Decimal("-1e30"), -10**30 + 1),
                 (schema("number", enum=[10**100]), Decimal("1e100"), 10**100 - 1),
                 (schema("array", items=schema("number"), enum=[[10**21]]),
                  [Decimal("1e21")], [10**21 + 1]),
                 (schema("object", additionalProperties=True, enum=[{"x": [10**21, False]}]),
                  {"x": [Decimal("1e21"), False]}, {"x": [Decimal("1e21"), 0]})]
        with localcontext() as context:
            context.prec = 1
            for shape, good, bad in cases:
                with self.subTest(shape=shape):
                    encoded = dump_json(types_document(shape))
                    resolve = lambda ref: encoded
                    self.assertIsNone(signatures.validate_value(good, declaration, resolve))
                    self.assert_protocol(signatures.validate_value, bad, declaration, resolve, code="JOIN")

    def test_file_ref_is_validated_but_never_read(self):
        declaration = {"kind": "file-ref", "primitive": None, "ref": None, "definition": None}
        self.assertIsNone(signatures.validate_value(self.signature()["core"], declaration, None))
        self.assert_protocol(signatures.validate_value, None, declaration, None)
        wrong_role = dict(self.signature()["core"], receivingrole="state.call")
        self.assert_protocol(signatures.validate_value, wrong_role, declaration, None)


class StructuralTypesTests(KernelTests):
    def test_open_definition_names_but_fixed_catalog_kind_and_property_strings(self):
        for field, bad in [("catalog", "loop-state/unified-draft-1"), ("kind", "signature")]:
            value = types_document(schema("null"))
            value[field] = bad
            self.assert_protocol(signatures.parse_types, dump_json(value))
        for bad in [None, 0, False, "has space", "é", "_prefix", ""]:
            value = types_document(schema("null"))
            value["definitions"][0]["name"] = bad
            self.assert_protocol(signatures.parse_types, dump_json(value))
        # Schema property names are strings, not public Name identifiers.
        value = types_document(schema("object", properties=[
            {"name": "", "schema": schema("null")},
            {"name": "arbitrary /~é", "schema": schema("boolean")}], required=[""]))
        signatures.parse_types(dump_json(value))

    def test_explicit_json_grammar_and_valid_recursive_schema(self):
        value = signatures.parse_types((FIXTURES / "types.json").read_bytes())
        self.assertEqual(value["definitions"][0]["name"], "Payload")
        for data in [b'catalog: loop-state/unified-draft-2', b'null', b'{"catalog":0,"catalog":1}',
                     (FIXTURES / "standalone.yaml").read_bytes()]:
            self.assert_protocol(signatures.parse_types, data)

    def test_full_fixed_schema_keys_no_semantic_extensions(self):
        base = types_document(schema("string"))
        for path in [(), ("definitions", 0), ("definitions", 0, "schema")]:
            target = base
            for part in path:
                target = target[part]
            for field in [None, *target]:
                changed = copy.deepcopy(base)
                item = changed
                for part in path:
                    item = item[part]
                if field is None:
                    item["policy_refs"] = []
                else:
                    del item[field]
                self.assert_protocol(signatures.parse_types, dump_json(changed))
        value = types_document(schema("object", properties=[{"name": "x", "schema": schema("null"), "extra": 1}]))
        self.assert_protocol(signatures.parse_types, dump_json(value))

    def test_all_schema_type_slot_and_membership_constraints(self):
        invalid = [schema("json"), schema("integer", properties=[{"name": "x", "schema": schema("null")}]),
                   schema("string", required=["x"]), schema("null", additionalProperties=True),
                   schema("array"), schema("object", items=schema("null")),
                   schema("object", required=["missing"]), schema("object", additionalProperties=0),
                   schema("object", properties=[{"name": "x", "schema": schema("null")}] * 2),
                   schema("object", properties=[{"name": "x", "schema": schema("null")}], required=["x", "x"])]
        for declaration in invalid:
            with self.subTest(declaration=declaration):
                self.assert_protocol(signatures.parse_types, dump_json(types_document(declaration)))
        value = types_document(schema("null"))
        value["definitions"].append(copy.deepcopy(value["definitions"][0]))
        self.assert_protocol(signatures.parse_types, dump_json(value))

    def test_enum_parse_syntax_nonempty_unique_and_top_level_type(self):
        invalid = [schema("string", enum=[]), schema("string", enum=["x", "x"]),
                   schema("integer", enum=[1, Decimal("1.0")]),
                   schema("integer", enum=[False]), schema("boolean", enum=[0]),
                   schema("null", enum=[0]), schema("number", enum=["0"]),
                   schema("object", additionalProperties=True,
                          enum=[{"a": 1, "b": 0}, {"b": Decimal("0.0"), "a": Decimal("1.0")}])]
        for declaration in invalid:
            with self.subTest(declaration=declaration):
                self.assert_protocol(signatures.parse_types, dump_json(types_document(declaration)))
        for kind, value in [("null", None), ("boolean", False), ("integer", -1),
                            ("number", Decimal("0.01")), ("string", "")]:
            signatures.parse_types(dump_json(types_document(schema(kind, enum=[value]))))

    def test_enum_schema_parsing_and_conjunctive_value_consumption(self):
        # Appendix847 requires enum members to have the declared top-level
        # type. It does not require a satisfiable Schema at parse time. These
        # are the exact four original inputs, not reduced or replaced cases.
        cases = [(schema("array", items=schema("integer"), enum=[[False]]), [0], "value/0"),
                 (schema("object", properties=[{"name": "x", "schema": schema("integer")}],
                         required=["x"], enum=[{}]), {"x": 0}, "value"),
                 (schema("object", properties=[{"name": "x", "schema": schema("integer", enum=[0])}],
                         enum=[{"x": 1}]), {"x": 0}, "value/x"),
                 (schema("object", enum=[{"undeclared": True}]), {}, "value")]
        external = self.external()
        for declaration, good, field in cases:
            with self.subTest(declaration=declaration):
                encoded = dump_json(types_document(declaration))
                parsed = signatures.parse_types(encoded)
                self.assertEqual(dump_json(parsed), encoded)
                # Consume the very same enum member from the actual decoded
                # shared bytes, not a substitute value or replacement grammar.
                bad = parsed["definitions"][0]["schema"]["enum"][0]
                reads = []
                def resolve(ref):
                    reads.append(ref)
                    return encoded
                error = self.assert_protocol(signatures.validate_value, bad, external, resolve, code="JOIN")
                self.assertEqual(error.field, field)
                self.assertEqual(reads, [external["ref"]])

                # Only the outer enum changes: every items/property/required/
                # closed-object constraint remains identical. The original
                # four enums have no satisfying member; do not pretend that a
                # positive value exists for those unchanged impossible enums.
                positive = copy.deepcopy(declaration)
                positive["enum"] = [good]
                encoded = dump_json(types_document(positive))
                parsed = signatures.parse_types(encoded)
                self.assertEqual(dump_json(parsed), encoded)
                good = parsed["definitions"][0]["schema"]["enum"][0]
                reads.clear()
                self.assertIsNone(signatures.validate_value(good, external, resolve))
                self.assertEqual(reads, [external["ref"]])


if __name__ == "__main__":
    unittest.main()
