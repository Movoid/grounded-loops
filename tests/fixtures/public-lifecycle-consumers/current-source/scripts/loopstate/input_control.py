"""Bounded Input transitions from unified-draft-2 §5.

No publication, private ledger, attachment decoder, grant or safe-point classifier.
The parent validates the complete graph and publishes all members atomically.
Context is the selected immutable containing cut (including an explicit pending
bundle context supplied by the parent), never the reader's checkout or HEAD.
"""

from copy import deepcopy

from .codec import parse_json
from .errors import ProtocolError
from .schema import validate_record, validate_ref


CATALOG = "loop-state/unified-draft-2"
_REF_KEYS = {"workspace", "fullcommit", "member", "receivingrole"}
_ACTIONS = {"input.init", "input.delegate", "input.focus", "input.request",
            "input.decide", "input.release"}


def _fail(code, field, item=None):
    raise ProtocolError(code, field=field, item=item)


def _normalize(value, context, resolver):
    """Only called on validated protocol structures, never on attachments."""
    if isinstance(value, dict):
        if set(value) == _REF_KEYS:
            return resolver.normalize(value, context=context)
        return {key: _normalize(part, context, resolver) for key, part in value.items()}
    if isinstance(value, list):
        return [_normalize(part, context, resolver) for part in value]
    return value


def _load(ref, role, context, resolver):
    validate_ref(ref, expected_role=role)
    resolved = resolver.read(ref, context=context)
    value = validate_record(parse_json(resolved.data), role)
    return value, resolved.context, resolved.ref


def _evidence(item, required=None):
    return any(attachment["role"] == "evidence"
               and (required is None or attachment["ref"] == required)
               for attachment in item["attachments"])


def _operation_ref(operation):
    return {"workspace": None, "fullcommit": None,
            "member": f"state/operations/{operation['seq']}.json",
            "receivingrole": "state.operation"}


def _event(operation, item):
    return {"operation": _operation_ref(operation), "item": item["id"]}


def _position(item, operation):
    matches = [i for i, entry in enumerate(operation["items"])
               if entry["id"] == item["id"]]
    if len(matches) != 1 or operation["items"][matches[0]] != item:
        _fail("JOIN", "items", item["id"])
    return matches[0]


def _selected(item, operation, context, resolver):
    """Separate ordered Input/current Call from final call registration joins."""
    position = _position(item, operation)
    current, calls = None, []
    if operation["base"] is not None:
        index, base_context, _ = _load(operation["base"], "state.index", context, resolver)
        if index["invocation"] != operation["invocation"]:
            _fail("JOIN", "base.invocation", item["id"])
        current = _normalize(index["input"], base_context, resolver)
        calls = _normalize(index["calls"], base_context, resolver)
        for ref in index["returns"]:
            returned, _, _ = _load(ref, "state.return", base_context, resolver)
            if returned["status"] in {"result", "failed"}:
                _fail("TERMINAL", "base.returns", item["id"])
    current_call = calls[-1] if calls else None
    for earlier in operation["items"][:position]:
        if earlier["action"] == "host.close":
            _fail("TERMINAL", "items", item["id"])
        if earlier["action"] in _ACTIONS:
            current = _normalize(earlier["record"], context, resolver)
        if earlier["action"] == "call.put":
            current_call = _normalize(earlier["record"], context, resolver)
    # Final graph joins permit a same-publication call.put forward reference.
    # Availability does not apply a later dispatch to this item's prestate (§4).
    calls += [_normalize(entry["record"], context, resolver)
              for entry in operation["items"] if entry["action"] == "call.put"]
    return current, calls, current_call


def _execution(execution, calls, invocation, context, resolver, item_id):
    """Check final registration membership, not ordered dispatch currentness."""
    if execution["state"] == "unknown":
        return
    call_ref = _normalize(execution["call"], context, resolver)
    if call_ref not in calls:
        _fail("JOIN", "execution.call", item_id)
    call, _, _ = _load(execution["call"], "state.call", context, resolver)
    if call["invocation"] != invocation:
        _fail("JOIN", "execution.call.invocation", item_id)


def validate_transition(previous, new, item, operation, context, resolver):
    """Check one selected Input successor; do not publish or infer authority.

    ``previous`` and ``new`` are decoded Input dicts (previous may be None).
    The resolver must also expose same-bundle members in ``context``. Parent
    owns complete Index/Operation provenance, ordered full-graph joins and CAS.
    A replay is inspected at its old Ref, not published as a successor version.
    """
    if context is None:
        _fail("BASE", "context", item.get("id"))
    validate_record(operation, "state.operation")
    validate_record(new, "state.input")
    action, item_id = item["action"], item["id"]
    if action not in _ACTIONS:
        _fail("UNSUPPORTED", "action", item_id)
    if item["series"] is not None or item["cuts"] != []:
        _fail("SHAPE", "series/cuts", item_id)
    if action in {"input.init", "input.delegate", "input.focus"} and item["key"] is not None:
        _fail("SHAPE", "key", item_id)
    if action in {"input.request", "input.decide", "input.release"} and item["key"] is None:
        _fail("SHAPE", "key", item_id)
    validate_ref(item["record"], expected_role="state.input")
    record_ref = _normalize(item["record"], context, resolver)
    if (record_ref["workspace"], record_ref["fullcommit"]) != (context.workspace, context.commit):
        _fail("JOIN", "record", item_id)
    recorded, recorded_context, _ = _load(item["record"], "state.input", context, resolver)
    actual = _normalize(new, context, resolver)
    if actual != _normalize(recorded, recorded_context, resolver):
        _fail("JOIN", "record", item_id)
    normalized_item = _normalize(item, context, resolver)
    current, calls, current_call = _selected(item, operation, context, resolver)
    if new["invocation"] != operation["invocation"]:
        _fail("JOIN", "invocation", item_id)

    if action == "input.init":
        if previous is not None or current is not None:
            _fail("BASE", "previous", item_id)
        if item["subject"] is not None:
            _fail("SHAPE", "subject", item_id)
        if (new["version"] != 1 or new["previous"] is not None
                or new["requests"] != [] or new["barriers"] != []
                or new["binding"]["state"] not in {"never", "unknown"}):
            _fail("BASE", "input.init", item_id)
        if new["registrant"]["actor"] != operation["actor"]:
            _fail("JOIN", "registrant.actor", item_id)
        if not _evidence(normalized_item):
            _fail("JOIN", "attachments.evidence", item_id)
        _execution(actual["execution"], calls, new["invocation"], context, resolver, item_id)
        return

    if previous is None or current is None or actual["previous"] != current:
        _fail("BASE", "previous", item_id)
    validate_record(previous, "state.input")
    old_record, old_context, _ = _load(new["previous"], "state.input", context, resolver)
    old = _normalize(previous, old_context, resolver)
    if old != _normalize(old_record, old_context, resolver):
        _fail("BASE", "previous", item_id)
    if old["invocation"] != new["invocation"] or new["version"] != old["version"] + 1:
        _fail("BASE", "version/invocation", item_id)
    if operation["actor"] != old["registrant"]["actor"]:
        _fail("JOIN", "actor", item_id)
    if action != "input.release" and normalized_item["subject"] != current:
        _fail("BASE", "subject", item_id)
    expected = deepcopy(old)
    expected.update(version=new["version"], previous=current, attachments=actual["attachments"])

    if action == "input.delegate":
        expected["registrant"] = actual["registrant"]
    elif action == "input.focus":
        _execution(actual["execution"], calls, new["invocation"], context, resolver, item_id)
        expected["execution"] = actual["execution"]
    elif action == "input.request":
        matches = [request for request in old["requests"] if request["id"] == item["key"]]
        if matches:
            _fail("REPLAY", "requests", item_id)
        if len(actual["requests"]) != len(old["requests"]) + 1:
            _fail("JOIN", "requests", item_id)
        request = actual["requests"][-1]
        if (request["id"] != item["key"] or request["disposition"] != "pending"
                or request["decision"] is not None or request["ack"] is not None):
            _fail("JOIN", "requests", item_id)
        base, _, base_ref = _load(request["base"], "state.input", context, resolver)
        if base["invocation"] != new["invocation"] or base_ref["workspace"] != context.workspace:
            _fail("JOIN", "requests.base.invocation", item_id)
        expected["requests"].append(request)
    elif action == "input.decide":
        matches = [i for i, request in enumerate(old["requests"]) if request["id"] == item["key"]]
        if len(matches) != 1 or len(actual["requests"]) != len(old["requests"]):
            _fail("JOIN", "requests", item_id)
        index = matches[0]
        request, changed = old["requests"][index], actual["requests"][index]
        if request["disposition"] in {"accepted", "rejected"}:
            _fail("REPLAY", "requests.disposition", item_id)
        disposition = changed["disposition"]
        if disposition not in {"deferred", "rejected", "accepted"}:
            _fail("JOIN", "requests.disposition", item_id)
        if changed["decision"] is None or not _evidence(normalized_item, changed["decision"]):
            _fail("JOIN", "requests.decision", item_id)
        event = _normalize(_event(operation, item), context, resolver)
        expected["requests"][index].update(disposition=disposition, decision=changed["decision"],
                                            ack=None if disposition == "deferred" else event)
        if disposition == "accepted":
            if old["binding"]["state"] == "unknown":
                _fail("PENDING", "binding", item_id)
            base, base_context, base_ref = _load(request["base"], "state.input", context, resolver)
            if (base["invocation"] != new["invocation"]
                    or base_ref["workspace"] != context.workspace
                    or _normalize(base["binding"], base_context, resolver) != old["binding"]):
                _fail("BASE", "requests.base.binding", item_id)
            execution = old["execution"]
            if execution["state"] != "boundary" or execution["frame"] != old["owner_frame"]:
                _fail("PENDING", "execution", item_id)
            _execution(execution, calls, new["invocation"], context, resolver, item_id)
            if execution["call"] != current_call:
                _fail("JOIN", "execution.call", item_id)
            revision = 1 if old["binding"]["state"] == "never" else old["binding"]["revision"] + 1
            expected["binding"] = {"state": "accepted", "revision": revision,
                                   "material": request["candidate"]}
            expected["barriers"].append(event)
    elif action == "input.release":
        event = {"operation": normalized_item["subject"], "item": item["key"]}
        if event not in old["barriers"]:
            _fail("BASE", "barriers", item_id)
        if not _evidence(normalized_item):
            _fail("JOIN", "attachments.evidence", item_id)
        expected["barriers"].remove(event)
    if actual != expected:
        field = next(key for key in expected if actual[key] != expected[key])
        _fail("JOIN", field, item_id)


def validate_return(current_ref, returned, context, resolver):
    """Check selected Return.input and success-only mechanical Input holds.

    Does not establish complete business arguments, semantic currentness, actual
    acknowledgements delivered, authority or absence of unregistered changes.
    Parent separately checks dispatch/binding/materialization/host.close joins.
    """
    if context is None:
        _fail("BASE", "context")
    validate_record(returned, "state.return")
    if _normalize(returned["input"], context, resolver) != _normalize(current_ref, context, resolver):
        _fail("JOIN", "input")
    if current_ref is None:
        return
    current, _, _ = _load(current_ref, "state.input", context, resolver)
    if current["invocation"] != returned["invocation"]:
        _fail("JOIN", "input.invocation")
    if returned["status"] == "result":
        validate_result_control(current)


def validate_result_control(current):
    """Check only the decoded §5 result holds, without resolving any identity.

    None makes no never/accepted/unknown claim. The receiving parent must still
    select/resolve the current Input and Return and check complete actual inputs.
    This pure projection is not an alternate transition or publication entry.
    """
    if current is None:
        return
    validate_record(current, "state.input")
    if current["binding"]["state"] == "unknown":
        _fail("PENDING", "input.binding")
    if any(request["disposition"] in {"pending", "deferred"} for request in current["requests"]):
        _fail("PENDING", "input.requests")
    if current["barriers"]:
        _fail("PENDING", "input.barriers")


def read_ack(event, context, resolver):
    """Read the exact historical final decision; never modify current Input."""
    operation, operation_context, _ = _load(event["operation"], "state.operation", context, resolver)
    matches = [item for item in operation["items"] if item["id"] == event["item"]]
    if len(matches) != 1 or matches[0]["action"] != "input.decide":
        _fail("JOIN", "ack.item")
    item = matches[0]
    record, record_context, _ = _load(item["record"], "state.input", operation_context, resolver)
    matches = [request for request in record["requests"] if request["id"] == item["key"]]
    if (len(matches) != 1 or matches[0]["disposition"] not in {"accepted", "rejected"}
            or _normalize(matches[0]["ack"], record_context, resolver) != _normalize(event, context, resolver)):
        _fail("JOIN", "ack")
    return _normalize(record, record_context, resolver)


def _successor(previous, previous_ref, context, resolver, attachments):
    validate_record(previous, "state.input")
    recorded, old_context, ref = _load(previous_ref, "state.input", context, resolver)
    old = _normalize(previous, old_context, resolver)
    if old != _normalize(recorded, old_context, resolver):
        _fail("BASE", "previous")
    result = deepcopy(old)
    result.update(version=old["version"] + 1, previous=ref)
    if attachments is not None:
        result["attachments"] = deepcopy(attachments)
    return old, result


def input_init(invocation, owner_frame, registrant, execution, state, evidence):
    """Build lazy control. Never infer nonacceptance from a missing record."""
    if state not in {"never", "unknown"}:
        _fail("BASE", "binding.state")
    value = {"catalog": CATALOG, "kind": "input", "invocation": invocation, "version": 1,
             "previous": None, "owner_frame": owner_frame, "registrant": deepcopy(registrant),
             "execution": deepcopy(execution),
             "binding": {"state": state, "revision": None, "material": None},
             "requests": [], "barriers": [],
             "attachments": [{"role": "evidence", "ref": deepcopy(evidence)}]}
    return validate_record(value, "state.input")


def input_delegate(previous, previous_ref, registrant, context, resolver, *, attachments=None):
    _, value = _successor(previous, previous_ref, context, resolver, attachments)
    value["registrant"] = deepcopy(registrant)
    return validate_record(value, "state.input")


def input_focus(previous, previous_ref, execution, context, resolver, *, attachments=None):
    _, value = _successor(previous, previous_ref, context, resolver, attachments)
    value["execution"] = deepcopy(execution)
    return validate_record(value, "state.input")


def input_request(previous, previous_ref, request_id, base, source, candidate, context, resolver, *, attachments=None):
    old, value = _successor(previous, previous_ref, context, resolver, attachments)
    identity = _normalize({"base": base, "source": source, "candidate": candidate}, context, resolver)
    matches = [request for request in old["requests"] if request["id"] == request_id]
    if matches:
        if any(matches[0][key] != identity[key] for key in identity):
            _fail("REPLAY", "requests")
        return old  # Inspect/reply at previous_ref; do not publish this as new.
    value["requests"].append({"id": request_id, "base": deepcopy(base), "source": deepcopy(source),
                              "candidate": deepcopy(candidate), "disposition": "pending",
                              "decision": None, "ack": None})
    return validate_record(value, "state.input")


def input_decide(previous, previous_ref, request_id, disposition, decision, operation_ref, item_id,
                 context, resolver, *, attachments=None):
    old, value = _successor(previous, previous_ref, context, resolver, attachments)
    if disposition not in {"deferred", "rejected", "accepted"}:
        _fail("SHAPE", "requests.disposition")
    matches = [request for request in value["requests"] if request["id"] == request_id]
    if len(matches) != 1:
        _fail("JOIN", "requests")
    request = matches[0]
    if request["disposition"] in {"accepted", "rejected"}:
        if (request["disposition"] != disposition
                or request["decision"] != _normalize(decision, context, resolver)):
            _fail("REPLAY", "requests.disposition")
        return old  # Historical final replay, never a new acceptance/revision.
    validate_ref(operation_ref, expected_role="state.operation")
    event = {"operation": deepcopy(operation_ref), "item": item_id}
    request.update(disposition=disposition, decision=deepcopy(decision),
                   ack=None if disposition == "deferred" else event)
    if disposition == "accepted":
        if old["binding"]["state"] == "unknown":
            _fail("PENDING", "binding")
        base, base_context, base_ref = _load(request["base"], "state.input", context, resolver)
        if (base["invocation"] != old["invocation"]
                or base_ref["workspace"] != context.workspace
                or _normalize(base["binding"], base_context, resolver) != old["binding"]):
            _fail("BASE", "requests.base.binding")
        revision = 1 if old["binding"]["state"] == "never" else old["binding"]["revision"] + 1
        value["binding"] = {"state": "accepted", "revision": revision, "material": request["candidate"]}
        value["barriers"].append(event)
    return validate_record(value, "state.input")


def input_release(previous, previous_ref, event, evidence, context, resolver, *, attachments=None):
    _, value = _successor(previous, previous_ref, context, resolver, attachments)
    selected = _normalize(event, context, resolver)
    if selected not in value["barriers"]:
        _fail("BASE", "barriers")
    value["barriers"].remove(selected)
    value["attachments"].append({"role": "evidence", "ref": deepcopy(evidence)})
    return validate_record(value, "state.input")
