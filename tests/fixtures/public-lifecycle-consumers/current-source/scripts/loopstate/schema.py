"""Closed decoded catalog, selected by explicit role, never by content/extension.

Appendix847 sections 1–7 are the source. Lexical/shape checks here do not read
files, normalize LocalRefs, resolve joins, interpret prose or authenticate facts.
Request and Result have dedicated validators; they are not receivingroles.
Signature YAML syntax belongs to signatures.py; its decoded shape is here.
"""

import re
from decimal import Decimal

from .codec import dump_json
from .errors import CODES, ProtocolError

CATALOG = "loop-state/unified-draft-2"
ROLES = frozenset(("state.index", "state.call", "state.return", "state.operation",
                   "state.input", "state.binding", "state.materialization",
                   "signature", "type.schema", "data.json", "attachment"))
COMMANDS = frozenset(("publish", "read", "check", "workspace.create", "workspace.init",
                      "workspace.inspect", "ref.read-exact", "git.diff"))
ATTACHMENT_ROLES = frozenset(("source", "assignment", "plan", "procedure", "report",
                             "evidence", "handoff"))
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z", re.ASCII)
_COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z", re.ASCII)
_SHA256 = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)


def _bad(field, code="SHAPE"):
    raise ProtocolError(code, field=field)


def _object(value, keys, field):
    if type(value) is not dict or set(value) != set(keys.split()):
        _bad(field)
    return value


def _string(value, field):
    if type(value) is not str or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        _bad(field)
    return value


def _enum(value, choices, field, code="SHAPE"):
    _string(value, field)
    if value not in choices:
        _bad(field, code)


def _id(value, field):
    if type(value) is not str or not _ID.fullmatch(value):
        _bad(field)


def _nat(value, field, minimum=0):
    if type(value) is not int or value < minimum:
        _bad(field)


def _boolean(value, field):
    if type(value) is not bool:
        _bad(field)


def _null(value, field):
    if value is not None:
        _bad(field)


def _nullable(value, checker, field):
    if value is not None:
        checker(value, field)


def _array(value, checker, field, unique=None, nonempty=False):
    if type(value) is not list or (nonempty and not value):
        _bad(field)
    seen = set()
    for n, item in enumerate(value):
        checker(item, f"{field}[{n}]")
        if unique is not None:
            key = unique(item)
            if key in seen:
                _bad(f"{field}[{n}]")
            seen.add(key)


def _workspace(value, field):
    _string(value, field)
    if (not value.startswith("/") or value == "/" or "\\" in value or "\0" in value
            or any(p in ("", ".", "..") for p in value[1:].split("/"))):
        _bad(field, "PATH_BOUNDARY")


def _member(value, field):
    _string(value, field)
    if (not value or value.startswith("/") or any(c in value for c in ("\\", ":", "\0"))
            or any(p in ("", ".", "..", ".git") for p in value.split("/"))):
        _bad(field, "MEMBER_INVALID")


def validate_workspace(value):
    _workspace(value, "workspace")
    return value


def validate_member(value):
    _member(value, "member")
    return value


def _commit(value, field):
    if type(value) is not str or not _COMMIT.fullmatch(value):
        _bad(field)


def _sha(value, field):
    if type(value) is not str or not _SHA256.fullmatch(value):
        _bad(field)


def _branch(value, field):
    _string(value, field)
    if (not value.startswith("refs/heads/") or not value[11:] or ".." in value or "@{" in value
            or value.endswith(("/", ".")) or "//" in value
            or any(ord(c) <= 32 or ord(c) == 127 or c in "~^:?*[\\" for c in value)
            or any(p.startswith(".") or p.endswith(".lock") for p in value.split("/"))):
        _bad(field)


def _ref(value, field, role=None, pinned=False):
    _object(value, "workspace fullcommit member receivingrole", field)
    _enum(value["receivingrole"], ROLES, field + ".receivingrole", "ROLE")
    if role is not None:
        roles = (role,) if type(role) is str else role
        if value["receivingrole"] not in roles:
            _bad(field + ".receivingrole", "ROLE")
    _member(value["member"], field + ".member")
    local = value["workspace"] is None and value["fullcommit"] is None
    if local:
        if pinned:
            _bad(field)
    else:
        _workspace(value["workspace"], field + ".workspace")
        _commit(value["fullcommit"], field + ".fullcommit")
    return value


def validate_ref(ref, expected_role=None) -> dict:
    return _ref(ref, "$", expected_role)


def _r(role=None, pinned=False):
    return lambda v, f: _ref(v, f, role, pinned)


def _attachment(value, field):
    _object(value, "role ref", field)
    _enum(value["role"], ATTACHMENT_ROLES, field + ".role")
    _ref(value["ref"], field + ".ref", "attachment")


def _attachments(value, field):
    _array(value, _attachment, field)


def _event(value, field, pinned=False):
    _object(value, "operation item", field)
    _ref(value["operation"], field + ".operation", "state.operation", pinned)
    _id(value["item"], field + ".item")


def _cut(value, field):
    _object(value, "series upto", field)
    _id(value["series"], field + ".series")
    _nat(value["upto"], field + ".upto")


def _continuation(value, field):
    _object(value, "relation call", field)
    _enum(value["relation"], ("resume", "retry"), field + ".relation")
    _ref(value["call"], field + ".call", "state.call", True)


def _call(v, f):
    _object(v, "catalog kind invocation dispatch parent continuation binding attachments", f)
    _id(v["dispatch"], f + ".dispatch")
    _nullable(v["parent"], _r("state.index", True), f + ".parent")
    _nullable(v["continuation"], _continuation, f + ".continuation")
    _nullable(v["binding"], _r("state.binding"), f + ".binding")


def _return(v, f):
    _object(v, "catalog kind invocation dispatch status input binding materialization attachments", f)
    _id(v["dispatch"], f + ".dispatch")
    _enum(v["status"], ("result", "checkpoint", "failed"), f + ".status")
    for key, role in (("input", "state.input"), ("binding", "state.binding"),
                      ("materialization", "state.materialization")):
        _nullable(v[key], _r(role), f + "." + key)
    if v["status"] != "result":
        _null(v["materialization"], f + ".materialization")
    elif (v["binding"] is None) != (v["materialization"] is None):
        _bad(f + ".materialization")


def _index(v, f):
    _object(v, "catalog kind invocation revision previous calls returns bindings materializations operations input children attachments", f)
    _nat(v["revision"], f + ".revision", 1)
    _nullable(v["previous"], _r("state.index", True), f + ".previous")
    for key, role in (("calls", "state.call"), ("returns", "state.return"),
                      ("bindings", "state.binding"), ("materializations", "state.materialization"),
                      ("operations", "state.operation"), ("children", "state.index")):
        _array(v[key], _r(role, key == "children"), f + "." + key)
    _nullable(v["input"], _r("state.input"), f + ".input")


def _execution(v, f):
    _object(v, "actor call frame state", f)
    _enum(v["state"], ("running", "boundary", "unknown"), f + ".state")
    for key, check in (("actor", _id), ("call", _r("state.call")), ("frame", _id)):
        (_null if v["state"] == "unknown" else check)(v[key], f + "." + key)


def _accepted(v, f):
    _object(v, "state revision material", f)
    _enum(v["state"], ("never", "accepted", "unknown"), f + ".state")
    if v["state"] == "accepted":
        _nat(v["revision"], f + ".revision", 1)
        _ref(v["material"], f + ".material", "attachment")
    else:
        _null(v["revision"], f + ".revision")
        _null(v["material"], f + ".material")


def _registrant(v, f):
    _object(v, "actor delegation", f)
    _id(v["actor"], f + ".actor")
    _ref(v["delegation"], f + ".delegation", "attachment")


def _input_request(v, f):
    _object(v, "id base source candidate disposition decision ack", f)
    _id(v["id"], f + ".id")
    _ref(v["base"], f + ".base", "state.input")
    for key in ("source", "candidate"):
        _ref(v[key], f + "." + key, "attachment")
    _enum(v["disposition"], ("pending", "deferred", "accepted", "rejected"), f + ".disposition")
    (_null if v["disposition"] == "pending" else _r("attachment"))(v["decision"], f + ".decision")
    (_event if v["disposition"] in ("accepted", "rejected") else _null)(v["ack"], f + ".ack")


def _input(v, f):
    _object(v, "catalog kind invocation version previous owner_frame registrant execution binding requests barriers attachments", f)
    _nat(v["version"], f + ".version", 1)
    _nullable(v["previous"], _r("state.input"), f + ".previous")
    _id(v["owner_frame"], f + ".owner_frame")
    _registrant(v["registrant"], f + ".registrant")
    _execution(v["execution"], f + ".execution")
    _accepted(v["binding"], f + ".binding")
    _array(v["requests"], _input_request, f + ".requests", lambda x: x["id"])
    _array(v["barriers"], _event, f + ".barriers")


def _arg(v, f):
    _object(v, "name origin source export materialized", f)
    _id(v["name"], f + ".name")
    _enum(v["origin"], ("input", "export"), f + ".origin")
    _ref(v["materialized"], f + ".materialized", ("data.json", "attachment"))
    if v["origin"] == "input":
        _ref(v["source"], f + ".source", v["materialized"]["receivingrole"])
        _null(v["export"], f + ".export")
    else:
        _ref(v["source"], f + ".source", "state.materialization")
        _id(v["export"], f + ".export")


def _activation(v, f):
    _object(v, "condition subject observation basis", f)
    _id(v["condition"], f + ".condition")
    _ref(v["subject"], f + ".subject", "state.binding")
    _enum(v["observation"], ("true", "false", "unknown"), f + ".observation")
    _ref(v["basis"], f + ".basis", "attachment")


def _provider(v, f):
    _object(v, "dependency selection entry mode binding", f)
    _id(v["dependency"], f + ".dependency")
    _enum(v["selection"], ("use", "omit", "unknown"), f + ".selection")
    if v["selection"] != "use":
        for key in ("entry", "mode", "binding"):
            _null(v[key], f + "." + key)
    else:
        _ref(v["entry"], f + ".entry", ("signature", "attachment"))
        if v["entry"]["receivingrole"] == "signature":
            _id(v["mode"], f + ".mode")
            _nullable(v["binding"], _r("state.binding"), f + ".binding")
        else:
            _null(v["mode"], f + ".mode")
            _null(v["binding"], f + ".binding")


def _binding(v, f):
    _object(v, "catalog kind invocation previous call signature mode args activations providers attachments", f)
    _nullable(v["previous"], _r("state.binding"), f + ".previous")
    _ref(v["call"], f + ".call", "state.call")
    _ref(v["signature"], f + ".signature", "signature")
    _id(v["mode"], f + ".mode")
    _array(v["args"], _arg, f + ".args", lambda x: x["name"])
    _array(v["activations"], _activation, f + ".activations")
    _array(v["providers"], _provider, f + ".providers", lambda x: x["dependency"])


def _materialization(v, f):
    _object(v, "catalog kind invocation binding returned variant data attachments", f)
    for key, role in (("binding", "state.binding"), ("returned", "state.return"), ("data", "data.json")):
        _ref(v[key], f + "." + key, role)
    _id(v["variant"], f + ".variant")


# Each action specifies only its admitted non-null slots. Ref slots can be
# optional; all other unlisted slots MUST retain the fixed null/[] shape.
_ACTION_SLOTS = {
    "index.init": {},
    "call.put": {"record": "state.call"},
    "return.put": {"subject": "state.call", "record": "state.return"},
    "child.link": {"subject": "?state.index", "record": "state.index"},
    "binding.put": {"subject": "state.call", "record": "state.binding"},
    "materialization.put": {"subject": "state.return", "record": "state.materialization"},
    "occurrence.issue": {"series": "id", "key": "id", "subject": "state.call"},
    "occurrence.add": {"series": "id", "key": "id", "subject": "state.return"},
    "occurrence.reset": {"series": "id", "key": "id", "subject": "state.return"},
    "occurrence.omit": {"series": "id", "key": "id", "subject": "state.return"},
    "service.record": {"key": "id", "subject": "?state.call", "record": "?state.call"},
    "service.order": {"key": "id", "subject": "state.call", "record": "state.call"},
    "service.dismiss": {"key": "id"},
    "service.issue": {"series": "id", "key": "id", "subject": "state.call", "record": "?state.call"},
    "service.receipt": {"key": "id", "subject": "state.return"},
    "service.qualify": {"series": "id", "key": "id", "subject": "state.return"},
    "host.close": {"subject": "state.return"},
    "input.init": {"record": "state.input"},
    "input.delegate": {"subject": "state.input", "record": "state.input"},
    "input.focus": {"subject": "state.input", "record": "state.input"},
    "input.request": {"key": "id", "subject": "state.input", "record": "state.input"},
    "input.decide": {"key": "id", "subject": "state.input", "record": "state.input"},
    "input.release": {"key": "id", "subject": "state.operation", "record": "state.input"},
}
ACTIONS = frozenset(_ACTION_SLOTS)


def _item(v, f):
    _object(v, "id action series key subject record cuts attachments", f)
    _id(v["id"], f + ".id")
    _enum(v["action"], ACTIONS, f + ".action")
    action = v["action"]
    for key in ("series", "key", "subject", "record"):
        slot = _ACTION_SLOTS[action].get(key)
        if slot is None:
            _null(v[key], f + "." + key)
        elif slot == "id":
            _id(v[key], f + "." + key)
        elif not (slot.startswith("?") and v[key] is None):
            _ref(v[key], f + "." + key, slot.lstrip("?"), action == "child.link")
    _array(v["cuts"], _cut, f + ".cuts", lambda x: x["series"])
    if action == "service.qualify":
        series = [c["series"] for c in v["cuts"]]
        if not series or series != sorted(series) or v["series"] not in series:
            _bad(f + ".cuts")
    elif v["cuts"] != []:
        _bad(f + ".cuts")
    if action == "service.record" and v["subject"] is None:
        _null(v["record"], f + ".record")
    _attachments(v["attachments"], f + ".attachments")
    needed = ()
    if action in ("occurrence.add", "occurrence.reset", "occurrence.omit"):
        needed = ("report", "evidence")
    elif action == "service.record":
        needed = ("source", "evidence")
    elif action in ("service.order", "service.dismiss", "service.issue", "service.qualify",
                    "input.init", "input.decide", "input.release"):
        needed = ("evidence",)
    if needed and not any(a["role"] in needed for a in v["attachments"]):
        _bad(f + ".attachments")


def validate_item(value):
    try:
        _item(value, "$")
    except ProtocolError as error:
        if type(value) is dict and type(value.get("id")) is str and _ID.fullmatch(value["id"]):
            error.item = value["id"]
        raise
    return value


def _items(value, field):
    def check(v, f):
        try:
            _item(v, f)
        except ProtocolError as error:
            if type(v) is dict and type(v.get("id")) is str and _ID.fullmatch(v["id"]):
                error.item = v["id"]
            raise
    _array(value, check, field, lambda x: x["id"], nonempty=True)


def _member_write(v, f):
    _object(v, "member receivingrole sha256 mode", f)
    _member(v["member"], f + ".member")
    _enum(v["receivingrole"], ROLES, f + ".receivingrole", "ROLE")
    if v["receivingrole"] in ("state.index", "state.operation"):
        _bad(f + ".receivingrole", "ROLE")
    if v["member"] == "state/index.json" or v["member"].startswith("state/operations/"):
        _bad(f + ".member")
    _sha(v["sha256"], f + ".sha256")
    _enum(v["mode"], ("100644", "100755"), f + ".mode")


def _publication(v, f):
    _branch(v["branch"], f + ".branch")
    _nullable(v["base"], _r("state.index", True), f + ".base")
    _nat(v["seq"], f + ".seq", 1)
    _id(v["actor"], f + ".actor")
    _items(v["items"], f + ".items")
    _array(v["members"], _member_write, f + ".members", lambda x: x["member"])
    _attachments(v["attachments"], f + ".attachments")


def _operation(v, f):
    _object(v, "catalog kind invocation seq actor base previous_head branch request_hash items members attachments", f)
    _publication(v, f)
    _nullable(v["previous_head"], _commit, f + ".previous_head")
    _sha(v["request_hash"], f + ".request_hash")


def _type(v, f, carrier):
    _object(v, "kind primitive ref definition", f)
    _enum(v["kind"], ("primitive", "external", "file-ref"), f + ".kind")
    if v["kind"] == "primitive":
        _enum(v["primitive"], ("null", "boolean", "integer", "number", "string", "json"), f + ".primitive")
        _null(v["ref"], f + ".ref")
        _null(v["definition"], f + ".definition")
    elif v["kind"] == "external":
        _null(v["primitive"], f + ".primitive")
        _ref(v["ref"], f + ".ref", "type.schema")
        _id(v["definition"], f + ".definition")
    else:
        for key in ("primitive", "ref", "definition"):
            _null(v[key], f + "." + key)
        if carrier != "file":
            _bad(f)


def _pointer(value, field):
    _string(value, field)
    if (value and not value.startswith("/")) or re.search(r"~(?:[^01]|$)", value):
        _bad(field)


def _arg_decl(v, f):
    _object(v, "name required carrier type", f)
    _id(v["name"], f + ".name")
    _boolean(v["required"], f + ".required")
    _enum(v["carrier"], ("value", "file"), f + ".carrier")
    _type(v["type"], f + ".type", v["carrier"])


def _export(v, f):
    _object(v, "name variants pointer carrier type", f)
    _id(v["name"], f + ".name")
    _array(v["variants"], _id, f + ".variants", lambda x: x)
    _pointer(v["pointer"], f + ".pointer")
    _enum(v["carrier"], ("value", "file"), f + ".carrier")
    _type(v["type"], f + ".type", v["carrier"])


def _condition(v, f):
    _object(v, "name materials semantics", f)
    _id(v["name"], f + ".name")
    _array(v["materials"], _id, f + ".materials", lambda x: x)
    _ref(v["semantics"], f + ".semantics", "attachment")


def _use(v, f):
    _object(v, "kind name mode slot ref", f)
    _enum(v["kind"], ("loop", "skill", "file"), f + ".kind")
    if v["slot"] is not None:
        _id(v["slot"], f + ".slot")
        for key in ("name", "mode", "ref"):
            _null(v[key], f + "." + key)
    elif v["kind"] == "loop":
        _id(v["name"], f + ".name")
        _id(v["mode"], f + ".mode")
        _null(v["ref"], f + ".ref")
    else:
        _null(v["name"], f + ".name")
        _null(v["mode"], f + ".mode")
        _ref(v["ref"], f + ".ref", "attachment")


def _dependency(v, f):
    _object(v, "id strength use activation", f)
    _id(v["id"], f + ".id")
    _enum(v["strength"], ("required", "optional"), f + ".strength")
    _use(v["use"], f + ".use")
    _nullable(v["activation"], _id, f + ".activation")


def _mode(v, f):
    _object(v, "name args variants exports conditions dependencies procedure", f)
    _id(v["name"], f + ".name")
    for key, check, name in (("args", _arg_decl, "name"), ("exports", _export, "name"),
                             ("conditions", _condition, "name"), ("dependencies", _dependency, "id")):
        _array(v[key], check, f + "." + key, lambda x, n=name: x[n])
    _array(v["variants"], _id, f + ".variants", lambda x: x)
    _ref(v["procedure"], f + ".procedure", "attachment")
    args = {a["name"] for a in v["args"]}
    conditions = {c["name"] for c in v["conditions"]}
    for e in v["exports"]:
        if not set(e["variants"]) <= set(v["variants"]):
            _bad(f + ".exports")
    for c in v["conditions"]:
        if not set(c["materials"]) <= args:
            _bad(f + ".conditions")
    for d in v["dependencies"]:
        if d["activation"] is not None and d["activation"] not in conditions:
            _bad(f + ".dependencies")


def _signature(v, f):
    _object(v, "catalog kind operator core semantics modes", f)
    _id(v["operator"], f + ".operator")
    _ref(v["core"], f + ".core", "attachment")
    _ref(v["semantics"], f + ".semantics", "attachment")
    _array(v["modes"], _mode, f + ".modes", lambda x: x["name"])


def _json_type(value, expected):
    if expected == "null":
        return value is None
    if expected == "boolean":
        return type(value) is bool
    if expected == "integer":
        return type(value) is int or (type(value) is Decimal and value.is_finite() and value == value.to_integral_value())
    if expected == "number":
        return type(value) in (int, Decimal)
    return type(value) is {"string": str, "object": dict, "array": list}[expected]


def _property(v, f):
    _object(v, "name schema", f)
    _string(v["name"], f + ".name")
    _schema(v["schema"], f + ".schema")


def _json_key(value):
    # Numeric equality is exact across integer/decimal representations, even
    # inside objects/arrays; Python's True == 1 is NOT JSON type equality.
    if value is None:
        return ("null",)
    if type(value) is bool:
        return ("boolean", value)
    if type(value) in (int, Decimal):
        return ("number", value)
    if type(value) is str:
        return ("string", value)
    if type(value) is list:
        return ("array", tuple(_json_key(x) for x in value))
    return ("object", tuple((k, _json_key(value[k])) for k in sorted(value)))


def _schema(v, f):
    _object(v, "type enum properties required additionalProperties items", f)
    _enum(v["type"], ("null", "boolean", "integer", "number", "string", "object", "array"), f + ".type")
    _array(v["properties"], _property, f + ".properties", lambda x: x["name"])
    _array(v["required"], _string, f + ".required", lambda x: x)
    _boolean(v["additionalProperties"], f + ".additionalProperties")
    if v["type"] == "object":
        if not set(v["required"]) <= {p["name"] for p in v["properties"]}:
            _bad(f + ".required")
    elif v["properties"] or v["required"] or v["additionalProperties"]:
        _bad(f)
    if v["type"] == "array":
        _schema(v["items"], f + ".items")
    else:
        _null(v["items"], f + ".items")
    if v["enum"] is not None:
        def check(x, path):
            dump_json(x)
            if not _json_type(x, v["type"]):
                _bad(path)
        _array(v["enum"], check, f + ".enum", unique=_json_key, nonempty=True)


def _definition(v, f):
    _object(v, "name schema", f)
    _id(v["name"], f + ".name")
    _schema(v["schema"], f + ".schema")


def _types(v, f):
    _object(v, "catalog kind definitions", f)
    _array(v["definitions"], _definition, f + ".definitions", lambda x: x["name"])


_STATES = {"call": _call, "return": _return, "index": _index, "input": _input,
           "binding": _binding, "materialization": _materialization, "operation": _operation}


def validate_record(value, receivingrole) -> dict:
    """Validate the selected decoded grammar; return the SAME value, never normalize.

    attachment is opaque: no type/content inspection, even invalid UTF-8 bytes.
    data.json accepts any JSON value, not just objects (return annotation denotes
    the state API convention, not a coercion of these two role payloads).
    """
    _enum(receivingrole, ROLES, "receivingrole", "ROLE")
    if receivingrole == "attachment":
        return value
    if receivingrole == "data.json":
        dump_json(value)
        return value
    if type(value) is not dict:
        _bad("$")
    expected = receivingrole[6:] if receivingrole.startswith("state.") else (
        "structural-types" if receivingrole == "type.schema" else "signature")
    if "kind" in value:
        _enum(value["kind"], (expected,), "$.kind", "ROLE")
    try:
        checker = _STATES.get(expected, _types if expected == "structural-types" else _signature)
        checker(value, "$")
        if type(value["catalog"]) is not str or value["catalog"] != CATALOG:
            _bad("$.catalog")
        if expected in _STATES:
            _id(value["invocation"], "$.invocation")
            _attachments(value["attachments"], "$.attachments")
        return value
    except RecursionError:
        _bad("$")


def validate_types(value) -> dict:
    """Explicit StructuralTypes entry; exactly the role-selected shared grammar."""
    return validate_record(value, "type.schema")


def validate_request(value) -> dict:
    _object(value, "version request_id command arguments", "$")
    if type(value["version"]) is not int or value["version"] != 1:
        _bad("$.version")
    _id(value["request_id"], "$.request_id")
    _enum(value["command"], COMMANDS, "$.command")
    command, v, f = value["command"], value["arguments"], "$.arguments"
    if command == "publish":
        _object(v, "workspace branch expected_head base seq actor items members attachments", f)
        _workspace(v["workspace"], f + ".workspace")
        _nullable(v["expected_head"], _commit, f + ".expected_head")
        _publication(v, f)
    elif command == "read":
        _object(v, "at select seq", f)
        _ref(v["at"], f + ".at", pinned=True)
        _enum(v["select"], ("record", "refs", "counts", "operation"), f + ".select")
        if v["select"] == "operation":
            _ref(v["at"], f + ".at", "state.index", True)
            _nat(v["seq"], f + ".seq", 1)
        else:
            _null(v["seq"], f + ".seq")
    elif command == "check":
        _object(v, "at", f)
        _ref(v["at"], f + ".at", pinned=True)
    elif command.startswith("workspace."):
        _object(v, "workspace", f)
        _workspace(v["workspace"], f + ".workspace")
    elif command == "ref.read-exact":
        _object(v, "source destination", f)
        _ref(v["source"], f + ".source", pinned=True)
        _member(v["destination"], f + ".destination")
    else:
        _object(v, "workspace from to members destination", f)
        _workspace(v["workspace"], f + ".workspace")
        _commit(v["from"], f + ".from")
        _commit(v["to"], f + ".to")
        _array(v["members"], _member, f + ".members", lambda x: x)
        _member(v["destination"], f + ".destination")
    return value


def _diagnostic(v, f):
    _object(v, "item code phase field effects", f)
    _nullable(v["item"], _id, f + ".item")
    _enum(v["code"], CODES, f + ".code")
    _enum(v["phase"], ("decode", "preflight", "apply", "verify", "reply"), f + ".phase")
    _nullable(v["field"], _string, f + ".field")
    _enum(v["effects"], ("none", "partial", "unknown"), f + ".effects")


def _count(v, f):
    _object(v, "series issued covered lo hi", f)
    _id(v["series"], f + ".series")
    for key in ("issued", "covered", "lo", "hi"):
        _nat(v[key], f + "." + key)


def _direct(v, f):
    _object(v, "known occupied excess unresolved order third final", f)
    for key in ("known", "occupied", "excess", "unresolved"):
        _nat(v[key], f + "." + key)
    _enum(v["order"], ("known", "unknown"), f + ".order")
    _nullable(v["third"], _r("state.call", True), f + ".third")
    if v["final"] is not None:
        _event(v["final"], f + ".final", True)


def _data(v, f):
    _object(v, "workspace repository gitdir common_dir object_dir object_format head_ref head local_metadata dirty_members refs counts direct artifact artifact_sha256", f)
    _nullable(v["workspace"], _workspace, f + ".workspace")
    _nullable(v["repository"], lambda x, p: _enum(x, ("absent", "unborn", "ready"), p), f + ".repository")
    for key in ("gitdir", "common_dir", "object_dir", "head_ref"):
        _nullable(v[key], _string, f + "." + key)
    _nullable(v["object_format"], lambda x, p: _enum(x, ("sha1", "sha256"), p), f + ".object_format")
    _nullable(v["head"], _commit, f + ".head")
    _nullable(v["local_metadata"], _boolean, f + ".local_metadata")
    _array(v["dirty_members"], _member, f + ".dirty_members")
    _array(v["refs"], _r(pinned=True), f + ".refs")
    _array(v["counts"], _count, f + ".counts", lambda x: x["series"])
    _nullable(v["direct"], _direct, f + ".direct")
    _nullable(v["artifact"], _member, f + ".artifact")
    _nullable(v["artifact_sha256"], _sha, f + ".artifact_sha256")


def _item_result(v, f):
    _object(v, "id status refs", f)
    _id(v["id"], f + ".id")
    _enum(v["status"], ("published", "replayed", "not-published", "unknown"), f + ".status")
    _array(v["refs"], _r(pinned=True), f + ".refs")


def validate_result(value) -> dict:
    _object(value, "version request_id command status changed snapshot items data diagnostics", "$")
    if type(value["version"]) is not int or value["version"] != 1:
        _bad("$.version")
    _nullable(value["request_id"], _id, "$.request_id")
    _nullable(value["command"], lambda x, p: _enum(x, COMMANDS, p), "$.command")
    _enum(value["status"], ("ok", "invalid", "conflict", "unknown"), "$.status")
    _nullable(value["changed"], _boolean, "$.changed")
    if value["status"] == "unknown":
        _null(value["changed"], "$.changed")
    _nullable(value["snapshot"], _r("state.index", True), "$.snapshot")
    _array(value["items"], _item_result, "$.items", lambda x: x["id"])
    if value["command"] != "publish" and value["items"]:
        _bad("$.items")
    _nullable(value["data"], _data, "$.data")
    if value["data"] is not None and value["data"]["direct"] is not None and value["command"] != "read":
        _bad("$.data.direct")
    _array(value["diagnostics"], _diagnostic, "$.diagnostics")
    return value
