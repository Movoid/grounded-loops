"""Explicit signature YAML, StructuralTypes JSON and exact value consumers.

No attachment reader, semantic evaluator, activation or permission oracle lives
here. Ref/JSON/StructuralTypes grammar comes from the shared kernel.
"""

import re
from decimal import Decimal, InvalidOperation

import yaml
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

from .codec import dump_json, parse_json
from .errors import ProtocolError
from .schema import validate_record, validate_ref


CATALOG = "loop-state/unified-draft-2"
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z", re.ASCII)
_TAG = "tag:yaml.org,2002:"
_DATA_TAGS = {_TAG + name for name in ("map", "seq", "str", "bool", "int",
                                             "float", "null", "merge")}
_PRIMITIVES = {"null", "boolean", "integer", "number", "string", "json"}


def _fail(code, field):
    raise ProtocolError(code, field=field)


def _invalid(field):
    _fail("SHAPE", field)


def _inspect_yaml(node, active, done):
    """Check the original graph, not an already flattened/mutated mapping."""
    if node in active:
        _invalid("signature.yaml.cycle")
    if node in done:
        return
    if node.tag not in _DATA_TAGS:
        _invalid("signature.yaml.tag")
    active.add(node)
    if isinstance(node, MappingNode):
        seen = set()
        for key, value in node.value:
            if not isinstance(key, ScalarNode) or key.tag not in {_TAG + "str", _TAG + "merge"}:
                _invalid("signature.yaml.key")
            # Merge is distinct from the literal quoted key '<<'. Both still
            # have to satisfy the fixed decoded grammar after construction.
            identity = (key.tag, key.value)
            if identity in seen:
                _invalid("signature.yaml.duplicate")
            seen.add(identity)
            _inspect_yaml(key, active, done)
            _inspect_yaml(value, active, done)
    elif isinstance(node, SequenceNode):
        for child in node.value:
            _inspect_yaml(child, active, done)
    elif not isinstance(node, ScalarNode):
        _invalid("signature.yaml.node")
    active.remove(node)
    done.add(node)


def _decimal(loader, node):
    literal = loader.construct_scalar(node).replace("_", "")
    try:
        if ":" not in literal:
            value = Decimal(literal)
        else:
            # YAML's safe sexagesimal spelling, without context-rounded Decimal
            # arithmetic. Decimal(tuple) preserves all digits even at prec=1.
            negative = literal.startswith("-")
            parts = literal.lstrip("+-").split(":")
            whole = 0
            for part in parts[:-1]:
                whole = whole * 60 + int(part)
            tail = Decimal(parts[-1])
            if not tail.is_finite():
                _invalid("signature.yaml.number")
            _, digits, exponent = tail.as_tuple()
            scale = max(0, -exponent)
            coefficient = int("".join(map(str, digits)))
            coefficient = whole * 60 * 10 ** scale + coefficient * 10 ** max(exponent, 0)
            value = Decimal((int(negative), tuple(map(int, str(coefficient))), -scale))
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise ProtocolError("SHAPE", field="signature.yaml.number") from exc
    if not value.is_finite():
        _invalid("signature.yaml.number")
    return value


class _SignatureLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        inherited, explicit = {}, {}
        for key, value in node.value:
            if key.tag == _TAG + "merge":
                if isinstance(value, MappingNode):
                    sources = [value]
                elif isinstance(value, SequenceNode):
                    sources = value.value
                else:
                    _invalid("signature.yaml.merge")
                if any(not isinstance(source, MappingNode) for source in sources):
                    _invalid("signature.yaml.merge")
                for source in reversed(sources):
                    inherited.update(self.construct_object(source, deep=True))
            else:
                explicit[self.construct_object(key, deep=True)] = self.construct_object(value, deep=True)
        inherited.update(explicit)
        return inherited


# Construct directly rather than SafeConstructor.flatten_mapping(), which
# rewrites shared source nodes. Raw duplicate checks have already finished.
_SignatureLoader.add_constructor(_TAG + "map", lambda loader, node: loader.construct_mapping(node))
_SignatureLoader.add_constructor(_TAG + "float", _decimal)
_SignatureLoader.add_implicit_resolver(
    _TAG + "float",
    re.compile(r"^[-+]?(?:[0-9]+(?:[.][0-9]*)?|[.][0-9]+)[eE][-+]?[0-9]+$"),
    list("-+.0123456789"),
)


def _load_yaml(data):
    if not isinstance(data, bytes):
        _invalid("signature.bytes")
    loader = None
    try:
        loader = _SignatureLoader(data.decode("utf-8"))
        node = loader.get_single_node()
        if node is None:
            _invalid("signature")
        _inspect_yaml(node, set(), set())
        return loader.construct_document(node)
    except ProtocolError:
        raise
    except (UnicodeError, yaml.YAMLError, ValueError, TypeError, KeyError, RecursionError) as exc:
        raise ProtocolError("SHAPE", field="signature.yaml") from exc
    finally:
        if loader is not None:
            loader.dispose()


def _object(value, keys, field):
    if not isinstance(value, dict) or set(value) != set(keys.split()):
        _invalid(field)
    return value


def _name(value, field):
    if not isinstance(value, str) or _NAME.fullmatch(value) is None:
        _invalid(field)
    return value


def _choice(value, choices, field):
    if not isinstance(value, str) or value not in choices:
        _invalid(field)


def _list(value, field):
    if not isinstance(value, list):
        _invalid(field)
    return value


def _names(value, field):
    values = _list(value, field)
    seen = set()
    for item in values:
        name = _name(item, field)
        if name in seen:
            _invalid(field)
        seen.add(name)
    return seen


def _declarations(value, key, field, check):
    seen = set()
    for index, item in enumerate(_list(value, field)):
        path = f"{field}[{index}]"
        check(item, path)
        name = _name(item[key], f"{path}.{key}")
        if name in seen:
            _invalid(f"{path}.{key}")
        seen.add(name)
    return seen


def _type(value, field):
    _object(value, "kind primitive ref definition", field)
    kind = value["kind"]
    _choice(kind, {"primitive", "external", "file-ref"}, field + ".kind")
    if kind == "primitive":
        _choice(value["primitive"], _PRIMITIVES, field + ".primitive")
        if value["ref"] is not None or value["definition"] is not None:
            _invalid(field)
    elif kind == "external":
        if value["primitive"] is not None:
            _invalid(field + ".primitive")
        validate_ref(value["ref"], expected_role="type.schema")
        _name(value["definition"], field + ".definition")
    elif any(value[key] is not None for key in ("primitive", "ref", "definition")):
        _invalid(field)


def _carrier(value, field):
    _choice(value["carrier"], {"value", "file"}, field + ".carrier")
    _type(value["type"], field + ".type")
    if value["carrier"] == "value" and value["type"]["kind"] == "file-ref":
        _invalid(field + ".type")


def _argument(value, field):
    _object(value, "name required carrier type", field)
    if type(value["required"]) is not bool:
        _invalid(field + ".required")
    _carrier(value, field)


def _export(value, field):
    _object(value, "name variants pointer carrier type", field)
    _names(value["variants"], field + ".variants")
    _tokens(value["pointer"], field + ".pointer")
    _carrier(value, field)


def _condition(value, field):
    _object(value, "name materials semantics", field)
    _names(value["materials"], field + ".materials")
    validate_ref(value["semantics"], expected_role="attachment")


def _use(value, field):
    _object(value, "kind name mode slot ref", field)
    _choice(value["kind"], {"loop", "skill", "file"}, field + ".kind")
    if value["slot"] is not None:
        _name(value["slot"], field + ".slot")
        if any(value[key] is not None for key in ("name", "mode", "ref")):
            _invalid(field)
    elif value["kind"] == "loop":
        _name(value["name"], field + ".name")
        _name(value["mode"], field + ".mode")
        if value["ref"] is not None:
            _invalid(field + ".ref")
    else:
        if value["name"] is not None or value["mode"] is not None:
            _invalid(field)
        validate_ref(value["ref"], expected_role="attachment")


def _dependency(value, field):
    _object(value, "id strength use activation", field)
    _choice(value["strength"], {"required", "optional"}, field + ".strength")
    _use(value["use"], field + ".use")
    if value["activation"] is not None:
        _name(value["activation"], field + ".activation")


def _mode(value, field):
    _object(value, "name args variants exports conditions dependencies procedure", field)
    args = _declarations(value["args"], "name", field + ".args", _argument)
    variants = _names(value["variants"], field + ".variants")
    _declarations(value["exports"], "name", field + ".exports", _export)
    conditions = _declarations(value["conditions"], "name", field + ".conditions", _condition)
    _declarations(value["dependencies"], "id", field + ".dependencies", _dependency)
    validate_ref(value["procedure"], expected_role="attachment")
    for export in value["exports"]:
        if not set(export["variants"]) <= variants:
            _invalid(field + ".exports.variants")
    for condition in value["conditions"]:
        if not set(condition["materials"]) <= args:
            _invalid(field + ".conditions.materials")
    for dependency in value["dependencies"]:
        if dependency["activation"] is not None and dependency["activation"] not in conditions:
            _invalid(field + ".dependencies.activation")


def parse_signature(data: bytes) -> dict:
    """Read only standalone YAML signature bytes; never Markdown fences."""
    value = _load_yaml(data)
    _object(value, "catalog kind operator core semantics modes", "signature")
    if value["catalog"] != CATALOG or value["kind"] != "signature":
        _invalid("signature.catalog/kind")
    _name(value["operator"], "signature.operator")
    validate_ref(value["core"], expected_role="attachment")
    validate_ref(value["semantics"], expected_role="attachment")
    _declarations(value["modes"], "name", "signature.modes", _mode)
    return value


def parse_types(data: bytes) -> dict:
    """Read explicit StructuralTypes JSON through the shared grammar owner."""
    return validate_record(parse_json(data), "type.schema")


def _tokens(text, field="pointer"):
    if not isinstance(text, str) or (text and not text.startswith("/")):
        _fail("SHAPE", field)
    if text == "":
        return []
    tokens = text[1:].split("/")
    if any(re.search(r"~(?:[^01]|$)", token) for token in tokens):
        _fail("SHAPE", field)
    return [token.replace("~1", "/").replace("~0", "~") for token in tokens]


def pointer(value, text):
    """RFC6901 source-export read: absent exports are PENDING, never null."""
    tokens = _tokens(text)
    field = "pointer"
    for token, raw in zip(tokens, text[1:].split("/")):
        field += "/" + raw
        if isinstance(value, dict):
            if token not in value:
                _fail("PENDING", field)
            value = value[token]
        elif isinstance(value, list):
            if re.fullmatch(r"0|[1-9][0-9]*", token, flags=re.ASCII) is None:
                _fail("SHAPE", field)
            # Compare before int(), avoiding Python's digit-limit ValueError for
            # a syntactically valid but obviously absent enormous array index.
            limit = str(len(value))
            if len(token) > len(limit) or (len(token) == len(limit) and token >= limit):
                _fail("PENDING", field)
            value = value[int(token)]
        else:
            _fail("SHAPE", field)
    return value


def _matches(value, kind):
    if kind == "json":
        return True  # The shared codec has already validated the JSON graph.
    if kind == "null":
        return value is None
    if kind == "boolean":
        return type(value) is bool
    if kind == "integer":
        return type(value) is int or (isinstance(value, Decimal) and value == value.to_integral_value())
    if kind == "number":
        return type(value) is int or isinstance(value, Decimal)
    if kind == "string":
        return isinstance(value, str)
    if kind == "object":
        return isinstance(value, dict)
    if kind == "array":
        return isinstance(value, list)
    return False


def _equal_value(left, right):
    """Exact equality of already validated JSON values, not encoding spelling.

    Integers and Decimals compare by exact numeric value; booleans are a
    distinct JSON type, including inside object/array enum members. The shared
    codec remains the sole JSON validity/serialization boundary.
    """
    if type(left) in (int, Decimal) and type(right) in (int, Decimal):
        return left == right
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(
            _equal_value(item, right[name]) for name, item in left.items())
    if type(left) is list:
        return len(left) == len(right) and all(
            _equal_value(a, b) for a, b in zip(left, right))
    return left == right


def _schema_value(value, schema, field):
    if not _matches(value, schema["type"]):
        _fail("JOIN", field)
    if schema["type"] == "object":
        properties = {prop["name"]: prop["schema"] for prop in schema["properties"]}
        if not set(schema["required"]) <= set(value):
            _fail("JOIN", field)
        if not schema["additionalProperties"] and not set(value) <= set(properties):
            _fail("JOIN", field)
        for name, item in value.items():
            if name in properties:
                token = name.replace("~", "~0").replace("/", "~1")
                _schema_value(item, properties[name], f"{field}/{token}")
    elif schema["type"] == "array":
        for index, item in enumerate(value):
            _schema_value(item, schema["items"], f"{field}/{index}")
    if schema["enum"] is not None:
        if not any(_equal_value(value, item) for item in schema["enum"]):
            _fail("JOIN", field)


def validate_value(value, type_decl, resolve_type):
    """Validate explicit JSON data, never its semantic fitness or authority.

    resolve_type(ref) -> bytes reads an immutable type.schema in caller-owned
    context. It is called only for an explicitly external Type. Success is None.
    file-ref validates the selected file reference; file-content reading belongs
    to the caller's explicit carrier consumer, not this function.
    """
    _type(type_decl, "type")
    dump_json(value)  # Reuse the exact JSON boundary; no second JSON validator.
    kind = type_decl["kind"]
    if kind == "file-ref":
        validate_ref(value, expected_role="attachment")
    elif kind == "primitive":
        if not _matches(value, type_decl["primitive"]):
            _fail("JOIN", "value")
    else:
        document = parse_types(resolve_type(type_decl["ref"]))
        definition = next((entry for entry in document["definitions"]
                           if entry["name"] == type_decl["definition"]), None)
        if definition is None:
            _fail("JOIN", "type.definition")
        _schema_value(value, definition["schema"], "value")
