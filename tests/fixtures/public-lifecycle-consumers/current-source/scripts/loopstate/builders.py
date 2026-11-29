"""Low-friction constructors for the SAME catalog, not a second record family.

Only structural repetition is derived. Callers still select exact sources,
actions, owner judgments, identity, base and capabilities explicitly.
"""
from hashlib import sha256
from pathlib import Path
from copy import deepcopy

from . import codec, schema
from .entry import _regular
from .errors import ProtocolError
from .publication import INDEX_MEMBER, Publications, anchor, snapshot
from .engine import Validator
from .bindings import BindingValidator
from .signatures import parse_signature, pointer, validate_value
from .accounting import replay


def ref(member, role, *, workspace=None, commit=None):
    return schema.validate_ref({"workspace": workspace, "fullcommit": commit,
                                "member": member, "receivingrole": role})


def attachment(role, source):
    schema.validate_ref(source, "attachment")
    if role not in schema.ATTACHMENT_ROLES:
        raise ProtocolError("SHAPE", field="attachment.role")
    return {"role": role, "ref": source}


def item(id, action, *, series=None, key=None, subject=None, record=None,
         cuts=(), attachments=()):
    return schema.validate_item({"id": id, "action": action, "series": series,
                                 "key": key, "subject": subject, "record": record,
                                 "cuts": list(cuts), "attachments": list(attachments)})


def call(invocation, dispatch, *, parent=None, continuation=None, binding=None, attachments=()):
    return schema.validate_record({"catalog": schema.CATALOG, "kind": "call",
        "invocation": invocation, "dispatch": dispatch, "parent": parent,
        "continuation": continuation, "binding": binding, "attachments": list(attachments)}, "state.call")


def returned(invocation, dispatch, status, *, input=None, binding=None, materialization=None, attachments=()):
    return schema.validate_record({"catalog": schema.CATALOG, "kind": "return",
        "invocation": invocation, "dispatch": dispatch, "status": status, "input": input,
        "binding": binding, "materialization": materialization,
        "attachments": list(attachments)}, "state.return")


def request(request_id, command, arguments):
    return schema.validate_request({"version": 1, "request_id": request_id,
                                    "command": command, "arguments": arguments})


def publish(request_id, workspace, branch, head, base, seq, actor, items, members, *, attachments=()):
    """Derive bytes/digests/modes only from explicitly selected member/role pairs.

    Does not stage, publish, add unrelated files or infer attachment meanings.
    The actual command rereads and rechecks these exact hashes before CAS.
    """
    workspace = str(Path(workspace).absolute())
    root = Path(workspace)
    if root != root.resolve() or not root.is_dir():
        raise ProtocolError("PATH_BOUNDARY", field="workspace")
    manifest = []
    for member, role in members:
        schema.validate_ref(ref(member, role))
        path = _regular(root, member)
        manifest.append({"member": member, "receivingrole": role,
                         "sha256": sha256(path.read_bytes()).hexdigest(),
                         "mode": "100755" if path.stat().st_mode & 0o111 else "100644"})
    return request(request_id, "publish", {"workspace": workspace, "branch": branch,
        "expected_head": head, "base": base, "seq": seq, "actor": actor,
        "items": list(items), "members": manifest, "attachments": list(attachments)})


class _Sources:
    """Admission adapter over the real Resolver, not a second validator.

    Every selected state read (including recursive Binding/ledger reads) uses
    Publications.state. The enclosing Validator still owns the state machine.
    In particular a later identical-tree nonpublication commit is not a source.
    No data/attachment bytes are searched for Ref-looking objects.
    """

    def __init__(self, resolver):
        self.resolver = resolver
        self.publications = Publications(resolver)
        self.resolved = {}

    def normalize(self, source, context=None):
        return self.resolver.normalize(source, context)

    def read(self, source, context=None):
        selected = self.normalize(source, context)
        if selected["receivingrole"].startswith("state."):
            self.publications.state(selected)
        key = tuple(sorted(selected.items()))
        if key not in self.resolved:
            self.resolved[key] = self.resolver.read(selected)
        return self.resolved[key]

    def state(self, source, role, context=None):
        schema.validate_ref(source, role)
        selected = self.normalize(source, context)
        record, actual, selected = self.publications.state(selected)
        Validator(self).index(snapshot(actual, INDEX_MEMBER, "state.index"))
        return record, actual, selected


def _signature(sources, source, mode, context=None):
    schema.validate_ref(source, "signature")
    resolved = sources.read(source, context)
    signature = parse_signature(resolved.data)
    selected = next((m for m in signature["modes"] if m["name"] == mode), None)
    if selected is None:
        raise ProtocolError("JOIN", field="binding.mode")
    return selected, resolved.context, resolved.ref


def _value(sources, value, declaration, context):
    # The existing type consumer resolves external Types in SIGNATURE context.
    def resolve_type(source):
        schema.validate_ref(source, "type.schema")
        return sources.read(source, context).data
    validate_value(value, declaration["type"], resolve_type)


def _bundle(items, records, files=None):
    """Ephemeral Python result; files is member -> (receivingrole, bytes)."""
    files = dict(files or {})
    values = {}
    for member, (role, value) in records.items():
        schema.validate_member(member)
        schema.validate_record(value, role)
        if member in files:
            raise ProtocolError("EXISTS", field=member)
        values[member] = deepcopy(value)
        files[member] = (role, codec.dump_json(value))
    return {"items": items, "records": values, "files": files}


def selection(name, *, input=None, producer=None, export=None):
    """Select one exact input or one exact producer/named export, not a value."""
    if (input is None) == (producer is None) or (input is not None and export is not None):
        raise ProtocolError("SHAPE", field="selection.source")
    if producer is not None and export is None:
        raise ProtocolError("SHAPE", field="selection.export")
    return dict(name=name, input=input, producer=producer, export=export)


def _observations(observations, subject):
    rows = []
    for observation in observations:
        if type(observation) is not dict or set(observation) not in ({"condition", "value", "basis"},
                                    {"condition", "value", "basis", "subject"}):
            raise ProtocolError("SHAPE", field="observations")
        value = observation["value"]
        if value is True:
            value = "true"
        elif value is False:
            value = "false"
        elif value is None:
            value = "unknown"
        if value not in ("true", "false", "unknown"):
            raise ProtocolError("SHAPE", field="observation.value")
        rows.append(dict(condition=observation["condition"],
                         subject=observation.get("subject", subject),
                         observation=value, basis=observation["basis"]))
    return rows


def bind(resolver, call_record, signature, mode, selections=(), *,
         call_member="state/call.json", binding_member="state/binding.json",
         context=None, observations=(), providers=(), attachments=()):
    """Build a NEW typed Call + initial Binding and canonical received files.

    call_record is a caller-selected ordinary Call constructor result, never a
    retrofit of an immutable Call. Signature/input/producer refs must resolve
    at explicit immutable coordinates (or the supplied actual Context). A
    selection is selection(name, input=Ref) or
    selection(name, producer=MaterializationRef, export=Name). Missing arguments
    remain absent/PENDING; null, false and zero are actual material values.

    Returns {items, records, files}; no files or branches are written. Caller
    writes selected files and passes the items through normal publish preflight.
    Observations are explicit {condition,value,basis[,subject]} owner choices;
    providers are existing catalog Provider rows. No activation is inferred.
    """
    schema.validate_record(call_record, "state.call")
    sources = _Sources(resolver)
    selected_mode, sc, sigref = _signature(sources, signature, mode, context)
    cr, br = ref(call_member, "state.call"), ref(binding_member, "state.binding")
    if call_record["binding"] is not None and call_record["binding"] != br:
        raise ProtocolError("JOIN", field="call.binding")
    new_call = dict(deepcopy(call_record), binding=br)
    declarations = {a["name"]: a for a in selected_mode["args"]}
    args, files, seen = [], {}, set()
    for chosen in selections:
        if type(chosen) is not dict or set(chosen) != {"name", "input", "producer", "export"}:
            raise ProtocolError("SHAPE", field="selection")
        chosen = selection(**chosen)
        name = chosen["name"]
        if type(name) is not str or name not in declarations or name in seen:
            raise ProtocolError("SHAPE", field="binding.args")
        seen.add(name)
        declaration = declarations[name]
        role = "data.json" if declaration["carrier"] == "value" else "attachment"
        if chosen["input"] is not None:
            schema.validate_ref(chosen["input"], role)
            resolved = sources.read(chosen["input"], context)
            materialized = source = resolved.ref
            if role == "data.json":
                _value(sources, codec.parse_json(resolved.data), declaration, sc)
            origin = "input"
        else:
            materialization, mc, source = sources.state(
                chosen["producer"], "state.materialization", context)
            BindingValidator(sources).validate_materialization(source)
            binding, bc, _ = sources.publications.state(materialization["binding"], mc)
            pm, psc, _ = _signature(sources, binding["signature"], binding["mode"], bc)
            exported = next((e for e in pm["exports"] if e["name"] == chosen["export"]), None)
            if exported is None or materialization["variant"] not in exported["variants"]:
                raise ProtocolError("JOIN", field="binding.args." + name + ".export")
            if exported["carrier"] != declaration["carrier"]:
                raise ProtocolError("JOIN", field="binding.args." + name + ".carrier")
            data = sources.read(materialization["data"], mc)
            extracted = pointer(codec.parse_json(data.data), exported["pointer"])
            if role == "attachment":
                schema.validate_ref(extracted, "attachment")
                materialized = sources.read(extracted, data.context).ref
            else:
                _value(sources, extracted, exported, psc)
                _value(sources, extracted, declaration, sc)
                member = binding_member + ".args/" + name + ".json"
                materialized = ref(member, "data.json")
                files[member] = ("data.json", codec.dump_json(extracted))
            origin = "export"
        args.append(dict(name=name, origin=origin, source=source,
                         export=chosen["export"], materialized=materialized))
    binding = dict(catalog=schema.CATALOG, kind="binding", invocation=new_call["invocation"],
                   previous=None, call=cr, signature=sigref, mode=mode, args=args,
                   activations=_observations(observations, br),
                   providers=deepcopy(list(providers)), attachments=list(attachments))
    if call_member == binding_member:
        raise ProtocolError("EXISTS", field=call_member)
    return _bundle([item("call", "call.put", record=cr),
                    item("bind", "binding.put", subject=cr, record=br)],
                   {call_member: ("state.call", new_call),
                    binding_member: ("state.binding", binding)}, files)


def observe(resolver, binding, observations=(), *, member="state/binding-next.json",
            providers=None, context=None):
    """Append explicit observations; preserve all anchored source identities.

    providers=None preserves rows; otherwise caller supplies the complete chosen
    catalog rows. Evolution/readiness is checked by ordinary publish preflight.
    Unknown/conflicting observations are not interpreted or erased.
    """
    sources = _Sources(resolver)
    old, bc, previous = sources.state(binding, "state.binding", context)
    BindingValidator(sources).validate(previous, require_ready=False)
    new = anchor(old, bc, resolver)
    new["previous"] = previous
    new["activations"] += _observations(observations, previous)
    if providers is not None:
        new["providers"] = deepcopy(list(providers))
    target = ref(member, "state.binding")
    return _bundle([item("observe", "binding.put", subject=new["call"], record=target)],
                   {member: ("state.binding", new)})


def materialize(resolver, binding, variant, data, *, return_member="state/return.json",
                member="state/materialization.json", input=None, context=None, attachments=()):
    """Build a NEW result Return and its reverse-joined Materialization.

    Binding must be an actual ready published source. data may be an immutable
    Ref, checked now, or a LocalRef to caller-prepared same-bundle business data,
    checked by final publish preflight. This helper does not create business data
    or host.close, infer a variant, or retrofit an already committed Return.
    """
    sources = _Sources(resolver)
    selected, bc, binding = sources.state(binding, "state.binding", context)
    BindingValidator(sources).validate(binding)
    cr, _, call_ref = sources.publications.state(selected["call"], bc)
    mode, _, _ = _signature(sources, selected["signature"], selected["mode"], bc)
    if variant not in mode["variants"]:
        raise ProtocolError("JOIN", field="materialization.variant")
    schema.validate_ref(data, "data.json")
    if data["workspace"] is not None or context is not None:
        resolved = sources.read(data, context)
        codec.parse_json(resolved.data)
        data = resolved.ref
    rr, mr = ref(return_member, "state.return"), ref(member, "state.materialization")
    result = returned(selected["invocation"], cr["dispatch"], "result", input=input,
                      binding=binding, materialization=mr, attachments=attachments)
    record = dict(catalog=schema.CATALOG, kind="materialization",
                  invocation=selected["invocation"], binding=binding, returned=rr,
                  variant=variant, data=data, attachments=list(attachments))
    if return_member == member:
        raise ProtocolError("EXISTS", field=member)
    return _bundle([item("return", "return.put", subject=call_ref, record=rr),
                    item("materialize", "materialization.put", subject=rr, record=mr)],
                   {return_member: ("state.return", result), member: ("state.materialization", record)})


def settle(resolver, series, occurrence, action, returned, *, id="settle",
           context=None, attachments=()):
    """Select an add/reset/omit judgment against one exact canonical Return.

    The caller still owns the judgment and evidence. The actual occurrence/
    dispatch/series join and resulting bounds belong to final ledger preflight.
    """
    if action not in ("add", "reset", "omit"):
        raise ProtocolError("SHAPE", field="settle.action")
    _, _, returned = _Sources(resolver).state(returned, "state.return", context)
    return _bundle([item(id, "occurrence." + action, series=series, key=occurrence,
                         subject=returned, attachments=attachments)], {})


def service(resolver, at, action, id, *, key, series=None, subject=None, earlier=None,
            affected_series=(), attachments=()):
    """Construct one existing service Item at an explicit canonical ledger cut.

    Caller chooses action, semantic qualification and affected series. Only
    qualify derives cuts: sorted unique selected series -> actual issued counts
    from this SAME replayed Index. Publish alone applies the action. A changed
    base or a preceding same-bundle issue requires rebuilding at its real cut;
    stale cuts are rejected by normal preflight, never silently refreshed.
    """
    if action not in ("record", "order", "dismiss", "issue", "receipt", "qualify"):
        raise ProtocolError("SHAPE", field="service.action")
    sources = _Sources(resolver)
    index, ic, at = sources.state(at, "state.index")
    operations = []
    for source in index["operations"]:
        op, oc, _ = sources.publications.state(source, ic)
        operations.append((op, oc))
    ledger = replay(operations, sources)
    cuts = []
    selected = list(affected_series)
    if selected and action != "qualify":
        raise ProtocolError("SHAPE", field="service.affected_series")
    if action == "qualify":
        if any(type(s) is not str for s in selected):
            raise ProtocolError("SHAPE", field="service.affected_series")
        issued = {row["series"]: row["issued"] for row in ledger.counts()}
        cuts = [dict(series=s, upto=issued.get(s, 0)) for s in sorted(set(selected))]
    built = item(id, "service." + action, series=series, key=key, subject=subject,
                 record=earlier, cuts=cuts, attachments=attachments)
    return _bundle([built], {})
