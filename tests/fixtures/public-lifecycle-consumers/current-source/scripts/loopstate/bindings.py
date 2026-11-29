"""Read-only exact Binding/Materialization graph consumers (appendix847 §3).

No attachment is decoded and no structural result asserts semantic fulfillment,
authority, Input acceptance, or validity of a Git publication. The resolver owns
immutable snapshot access; the engine owns publication and Index membership.
"""

from dataclasses import dataclass

from .codec import parse_json
from .errors import ProtocolError
from .schema import validate_record, validate_ref
from .signatures import parse_signature, pointer, validate_value


class _Unavailable(Exception):
    """An unavailable graph fragment; other known fragments must still check."""


_MISSING = object()  # Never confuse unavailable facts with JSON null/0/false.


@dataclass(frozen=True)
class _Source:
    """Actual selected material; missing facts are not invented projections."""

    record: dict
    context: object
    ref: dict
    producer: object
    data: object


def _identity(ref):
    return tuple(ref[key] for key in ("workspace", "fullcommit", "member", "receivingrole"))


def _equal(left, right):
    """JSON structural equality, without Python bool == int coercion."""
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    if isinstance(left, (dict, list)) or isinstance(right, (dict, list)):
        return False
    return left == right


class BindingValidator:
    """Consume only the exact selected records, never a latest/global binding.

    `resolver` implements the shared Resolver API. Each public call gets a fresh
    traversal so neither failures nor results from a prior call become current.
    A validated dict is the actual decoded record, not an injected proof model.
    """

    def __init__(self, resolver):
        self.resolver = resolver
        self.pending = []

    def validate(self, binding_ref, *, require_ready=True):
        traversal = _Traversal(self.resolver)
        self.pending = traversal.pending
        try:
            result = traversal.binding(binding_ref, None, "binding")
        except _Unavailable:
            # An absent root has no actual Binding dict to return.
            raise ProtocolError("PENDING", field=self.pending[0]) from None
        if require_ready and self.pending:
            raise ProtocolError("PENDING", field=self.pending[0])
        return result

    def validate_materialization(self, ref):
        traversal = _Traversal(self.resolver)
        self.pending = traversal.pending
        try:
            result = traversal.materialization(ref, None, "materialization").record
        except _Unavailable:
            raise ProtocolError("PENDING", field=self.pending[0]) from None
        if self.pending:
            raise ProtocolError("PENDING", field=self.pending[0])
        return result


class _Traversal:
    def __init__(self, resolver):
        self.resolver = resolver
        self.active = set()
        self.complete = {}
        self.current = {}
        self.pending = []

    def gap(self, field):
        if field not in self.pending:
            self.pending.append(field)

    @staticmethod
    def available(check, *args, **kwargs):
        """Suspend this check only; established invalidity is never caught.

        Acquisitions record precise gaps where absence is established. Callers
        gate each comparison on its own facts, not whole-graph readiness.
        """
        try:
            return check(*args, **kwargs)
        except _Unavailable:
            return _MISSING

    @staticmethod
    def fail(code, field):
        raise ProtocolError(code, field=field)

    @staticmethod
    def scoped(error, field):
        path = field + ("." + str(error.field) if error.field else "")
        return ProtocolError(error.code, field=path, item=error.item, effects=error.effects)

    def norm(self, ref, context, role, field):
        try:
            validate_ref(ref, expected_role=role)
            return self.resolver.normalize(ref, context)
        except ProtocolError as error:
            raise self.scoped(error, field) from error

    def read(self, ref, context, role, field):
        normalized = self.norm(ref, context, role, field)
        try:
            resolved = self.resolver.read(normalized)
        except ProtocolError as error:
            # Absent bytes or unavailable read capability can be reconciled.
            # Established unsafe members/boundaries/roles cannot be repaired
            # by waiting for a different participant and must stay invalid.
            if error.code not in ("OBJECT_MISSING", "IO_UNAVAILABLE", "UNSUPPORTED"):
                raise self.scoped(error, field) from error
            self.gap(field)
            raise _Unavailable from error
        return resolved, normalized

    def record(self, ref, context, role, field):
        resolved, normalized = self.read(ref, context, role, field)
        try:
            record = validate_record(parse_json(resolved.data), role)
        except ProtocolError as error:
            raise self.scoped(error, field) from error
        return record, resolved.context, normalized

    def refs(self, value, context, field):
        """Normalize declared record refs only; never inspect attachment content."""
        if isinstance(value, dict):
            if set(value) == {"workspace", "fullcommit", "member", "receivingrole"}:
                self.norm(value, context, value["receivingrole"], field)
            else:
                for name, child in value.items():
                    self.refs(child, context, field + "." + name)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                self.refs(child, context, field + "[" + str(index) + "]")

    def same(self, left, lc, right, rc, role, field):
        if self.norm(left, lc, role, field) != self.norm(right, rc, role, field):
            self.fail("JOIN", field)

    def signature(self, ref, context, mode, field):
        resolved, normalized = self.read(ref, context, "signature", field + ".signature")
        try:
            signature = parse_signature(resolved.data)
        except ProtocolError as error:
            raise self.scoped(error, field) from error
        selected = next((m for m in signature["modes"] if m["name"] == mode), None)
        if selected is None:
            self.fail("JOIN", field + ".mode." + mode)
        return signature, selected, resolved.context, normalized

    def arguments(self, binding, context, mode, field, subject=False):
        declared = {arg["name"]: arg for arg in mode["args"]}
        actual = {}
        for arg in binding["args"]:
            name = arg["name"]
            path = field + ".args." + name
            if name not in declared or name in actual:
                self.fail("SHAPE", path)
            declaration = declared[name]
            role = "data.json" if declaration["carrier"] == "value" else "attachment"
            materialized = self.norm(arg["materialized"], context, role, path + ".materialized")
            if arg["origin"] == "input":
                if arg["export"] is not None:
                    self.fail("SHAPE", path + ".export")
                source = self.norm(arg["source"], context, role, path + ".source")
                if source != materialized:
                    self.fail("JOIN", path + ".source")
            else:
                if arg["export"] is None:
                    self.fail("SHAPE", path + ".export")
                source = self.norm(arg["source"], context, "state.materialization", path + ".source")
            actual[name] = dict(arg, source=source, materialized=materialized)
        for name, declaration in declared.items():
            if not subject and declaration["required"] and name not in actual:
                self.gap(field + ".args." + name)
        return actual

    def available_arguments(self, binding, context, field):
        """Check stated Arg joins even when the selected signature is absent."""
        names = set()
        for arg in binding["args"]:
            path = field + ".args." + arg["name"]
            if arg["name"] in names:
                self.fail("SHAPE", path)
            names.add(arg["name"])
            if arg["origin"] == "input":
                if arg["export"] is not None:
                    self.fail("SHAPE", path + ".export")
                source = self.norm(arg["source"], context, None, path + ".source")
                materialized = self.norm(arg["materialized"], context, None, path + ".materialized")
                if source != materialized:
                    self.fail("JOIN", path + ".source")
            elif arg["export"] is None:
                self.fail("SHAPE", path + ".export")

    def project(self, ref, context, field, subject=False):
        """Read a subject tuple only; never follow subject activations/providers."""
        binding, bc, normalized = self.record(ref, context, "state.binding", field)
        if not subject:
            self.refs(binding, bc, field)
        try:
            call, _, callref = self.record(binding["call"], bc, "state.call", field + ".call")
        except _Unavailable:
            call = None
            callref = self.norm(binding["call"], bc, "state.call", field + ".call")
        if call is not None and call["invocation"] != binding["invocation"]:
            self.fail("JOIN", field + ".invocation")
        signature, mode, sc, sigref = self.signature(binding["signature"], bc, binding["mode"], field)
        args = self.arguments(binding, bc, mode, field, subject=subject)
        return binding, bc, normalized, call, callref, signature, mode, sc, sigref, args

    def activation(self, projection, condition, field):
        binding, bc, _, _, callref, _, mode, _, sigref, args = projection
        declaration = next(c for c in mode["conditions"] if c["name"] == condition)

        def subject_tuple(call, signature, selected_mode, arguments, materials):
            return (call, signature, selected_mode, condition,
                    [(name, arguments[name]["materialized"] if name in arguments else None)
                     for name in materials])

        expected = subject_tuple(callref, sigref, binding["mode"], args, declaration["materials"])
        observations = set()
        for index, observation in enumerate(binding["activations"]):
            if observation["condition"] != condition:
                continue
            path = field + ".activations." + condition + "[" + str(index) + "]"
            try:
                subject = self.project(observation["subject"], bc, path + ".subject", subject=True)
            except _Unavailable:
                continue
            sb, _, _, _, scr, _, sm, _, ssr, sa = subject
            sc = next((c for c in sm["conditions"] if c["name"] == condition), None)
            if sc is None:
                continue
            actual = subject_tuple(scr, ssr, sb["mode"], sa, sc["materials"])
            if actual == expected:
                observations.add(observation["observation"])
        if "true" in observations and "false" in observations:
            self.gap(field + ".activations." + condition + ".conflict")
            return "unknown"
        if "true" in observations:
            return "true"
        if "false" in observations:
            return "false"
        return "unknown"

    def normalized_observations(self, binding, context, field):
        return [dict(a, subject=self.norm(a["subject"], context, "state.binding", field + ".subject"),
                     basis=self.norm(a["basis"], context, "attachment", field + ".basis"))
                for a in binding["activations"]]

    def provider_rows(self, binding, context, mode, field):
        declared = None if mode is None else {d["id"]: d for d in mode["dependencies"]}
        providers = {}
        for p in binding["providers"]:
            name = p["dependency"]
            path = field + ".providers." + name
            if (declared is not None and name not in declared) or name in providers:
                self.fail("SHAPE", path)
            p = dict(p)
            if p["selection"] != "use":
                if any(p[k] is not None for k in ("entry", "mode", "binding")):
                    self.fail("SHAPE", path)
            else:
                loop = (p["entry"]["receivingrole"] == "signature" if declared is None
                        else declared[name]["use"]["kind"] == "loop")
                if p["entry"] is None or (loop and p["mode"] is None):
                    self.fail("SHAPE", path)
                if not loop and (p["mode"] is not None or p["binding"] is not None):
                    self.fail("SHAPE", path)
                p["entry"] = self.norm(p["entry"], context, "signature" if loop else "attachment", path + ".entry")
                if p["binding"] is not None:
                    p["binding"] = self.norm(p["binding"], context, "state.binding", path + ".binding")
            providers[name] = p
        return providers

    def provider_evolution(self, old_providers, new_providers, field):
        for name, old_provider in old_providers.items():
            path = field + ".previous.providers." + name
            new_provider = new_providers.get(name)
            if new_provider is None:
                self.fail("JOIN", path)
            if new_provider == old_provider or old_provider["selection"] == "unknown":
                continue
            if (old_provider["selection"] == new_provider["selection"] == "use"
                    and old_provider["binding"] is None and new_provider["binding"] is not None
                    and old_provider["entry"] == new_provider["entry"]
                    and old_provider["mode"] == new_provider["mode"]):
                continue
            self.fail("JOIN", path)

    def available_lineage(self, binding, context, ref, field):
        """Check declaration-independent joins even with a missing signature."""
        def coordinates(b, bc):
            args = {a["name"]: dict(a,
                    source=self.norm(a["source"], bc, None, field + ".args." + a["name"]),
                    materialized=self.norm(a["materialized"], bc, None, field + ".args." + a["name"]))
                    for a in b["args"]}
            return (self.norm(b["call"], bc, "state.call", field + ".call"),
                    self.norm(b["signature"], bc, "signature", field + ".signature"),
                    b["mode"], b["invocation"], args)

        seen = set()
        while True:
            if _identity(ref) in seen:
                self.gap(field + ".previous.cycle")
                return
            seen.add(_identity(ref))
            self.available_arguments(binding, context, field)
            call = None
            try:
                call, cc, _ = self.record(binding["call"], context, "state.call", field + ".call")
            except _Unavailable:
                pass
            if call is not None and call["invocation"] != binding["invocation"]:
                self.fail("JOIN", field + ".invocation")
            if binding["previous"] is None:
                if call is not None:
                    if call["binding"] is None:
                        self.fail("JOIN", field + ".call.binding")
                    self.same(call["binding"], cc, ref, None, "state.binding", field + ".call.binding")
                return
            previous, pc, pr = self.record(binding["previous"], context, "state.binding", field + ".previous")
            if coordinates(binding, context) != coordinates(previous, pc):
                self.fail("JOIN", field + ".previous.args")
            old = self.normalized_observations(previous, pc, field + ".previous.activations")
            new = self.normalized_observations(binding, context, field + ".activations")
            if new[:len(old)] != old:
                self.fail("JOIN", field + ".previous.activations")
            self.provider_evolution(self.provider_rows(previous, pc, None, field + ".previous"),
                                    self.provider_rows(binding, context, None, field), field)
            binding, context, ref = previous, pc, pr

    def lineage(self, projection, field):
        current = projection
        seen = set()
        while True:
            b, bc, br, call, _, _, mode, _, _, args = current
            identity = _identity(br)
            if identity in seen:
                self.gap(field + ".previous.cycle")
                return
            seen.add(identity)
            conditions = {c["name"] for c in mode["conditions"]}
            for a in b["activations"]:
                if a["condition"] not in conditions:
                    self.fail("SHAPE", field + ".activations." + a["condition"])
            new_providers = self.provider_rows(b, bc, mode, field)
            if b["previous"] is None:
                if call is None:
                    return
                if call["binding"] is None:
                    self.fail("JOIN", field + ".call.binding")
                self.same(call["binding"], self._call_context(current, field), br, None,
                          "state.binding", field + ".call.binding")
                return
            previous = self.project(b["previous"], bc, field + ".previous")
            pb, pc, _, _, pcall, _, pmode, _, psig, pargs = previous
            if (current[4] != pcall or current[8] != psig or b["mode"] != pb["mode"]
                    or b["invocation"] != pb["invocation"] or args != pargs):
                self.fail("JOIN", field + ".previous.args")
            old = self.normalized_observations(pb, pc, field + ".previous.activations")
            new = self.normalized_observations(b, bc, field + ".activations")
            if new[:len(old)] != old:
                self.fail("JOIN", field + ".previous.activations")
            old_providers = self.provider_rows(pb, pc, pmode, field + ".previous")
            self.provider_evolution(old_providers, new_providers, field)
            current = previous

    def _call_context(self, projection, field):
        # A Call may live in another immutable commit than the selected Binding.
        resolved, _ = self.read(projection[0]["call"], projection[1], "state.call", field + ".call")
        return resolved.context

    def type_value(self, value, declaration, signature_context, field):
        def resolve_type(ref):
            resolved, _ = self.read(ref, signature_context, "type.schema", field + ".type.ref")
            return resolved.data
        try:
            validate_value(value, declaration["type"], resolve_type)
        except ProtocolError as error:
            raise self.scoped(error, field) from error

    def json_value(self, ref, context, field):
        resolved, _ = self.read(ref, context, "data.json", field)
        try:
            return parse_json(resolved.data), resolved.context
        except ProtocolError as error:
            raise self.scoped(error, field) from error

    def argument_values(self, projection, field):
        for name in projection[9]:
            try:
                self.argument_value(projection, name, field)
            except _Unavailable:
                continue

    def argument_value(self, projection, name, field):
        _, _, _, _, _, _, mode, sc, _, args = projection
        declared = {a["name"]: a for a in mode["args"]}
        arg = args[name]
        declaration = declared[name]
        path = field + ".args." + name
        self.consume_argument(arg, declaration, sc, path)

    def consume_argument(self, arg, declaration, sc, path):
        # Without a receiver signature, explicit roles/provenance still have
        # real consumers; only the unavailable receiver Type check is deferred.
        carrier = (declaration["carrier"] if declaration is not None else
                   "value" if arg["materialized"]["receivingrole"] == "data.json" else "file")
        # Receiver bytes need neither a producer nor its declaration/schema.
        if carrier == "value":
            received = self.available(self.json_value, arg["materialized"], None, path + ".materialized")
        else:
            received = self.available(self.read, arg["materialized"], None, "attachment", path + ".materialized")
        if arg["origin"] == "export":
            source = self.available(self.materialization, arg["source"], None, path + ".source")
            if source is not _MISSING and source.producer is not _MISSING:
                producer = source.producer
                export = next((e for e in producer[6]["exports"] if e["name"] == arg["export"]), None)
                if export is None or source.record["variant"] not in export["variants"]:
                    self.fail("JOIN", path + ".export." + arg["export"])
                if export["carrier"] != carrier:
                    self.fail("JOIN", path + ".carrier")
                if source.data is not _MISSING:
                    data, dc = source.data
                    extracted = self.available(self.exported_value, data, export, path, arg["export"])
                    if extracted is not _MISSING:
                        if carrier == "file":
                            origin = self.norm(extracted, dc, "attachment", path + ".export." + arg["export"])
                            if origin != arg["materialized"]:
                                self.fail("JOIN", path + ".materialized")
                        else:
                            # Equality requires two real selected values, but
                            # not either external schema or the producer Return.
                            if received is not _MISSING and not _equal(extracted, received[0]):
                                self.fail("JOIN", path + ".materialized")
                            self.available(self.type_value, extracted, export, producer[7],
                                           path + ".export." + arg["export"])
        # Receiver Type needs only the receiver and its own declaration/schema.
        # A missing source/value/pointer/exporter schema suspends no part of it.
        if carrier == "value" and received is not _MISSING and declaration is not None:
            self.available(self.type_value, received[0], declaration, sc, path)

    def exported_value(self, data, export, path, name):
        try:
            return pointer(data, export["pointer"])
        except ProtocolError as error:
            if error.code != "PENDING":
                raise self.scoped(error, path + ".export." + name) from error
            self.gap(path + ".export." + name + ".pointer")
            raise _Unavailable from error

    def closure(self, projection, field):
        needed = {d["activation"] for d in projection[6]["dependencies"]
                  if d["activation"] is not None}
        statuses = {name: self.activation(projection, name, field) for name in sorted(needed)}
        for dependency in projection[6]["dependencies"]:
            try:
                self.dependency(projection, dependency, statuses, field)
            except _Unavailable:
                continue

    def dependency(self, projection, dependency, statuses, field):
        binding, bc, _, _, _, _, mode, sc, _, _ = projection
        providers = self.provider_rows(binding, bc, mode, field)
        name = dependency["id"]
        path = field + ".providers." + name
        condition = dependency["activation"]
        active = "true" if condition is None else statuses[condition]
        p = providers.get(name)
        if active == "false":
            # Inactive is not a provider fulfillment fact. No closure read.
            return
        if active == "unknown":
            if dependency["strength"] == "required" or p is None or p["selection"] != "omit":
                self.gap(path + ".activation." + condition)
        if p is None or p["selection"] == "unknown":
            if active == "true":
                self.gap(path)
            return
        if p["selection"] == "omit":
            if dependency["strength"] == "required":
                self.gap(path)
            return
        use = dependency["use"]
        if use["kind"] != "loop":
            if use["slot"] is None:
                self.same(p["entry"], None, use["ref"], sc, "attachment", path + ".entry")
            self.read(p["entry"], None, "attachment", path + ".entry")
            return
        # Explicit selection/actual coordinates do not require provider YAML.
        if use["slot"] is None and p["mode"] != use["mode"]:
            self.fail("JOIN", path + ".entry")
        if p["binding"] is None:
            self.gap(path + ".binding")
        else:
            actual = self.available(self.record, p["binding"], None, "state.binding", path + ".binding")
            if actual is not _MISSING:
                record, ac, _ = actual
                self.same(record["signature"], ac, p["entry"], None, "signature", path + ".binding.signature")
                if record["mode"] != p["mode"]:
                    self.fail("JOIN", path + ".binding.mode")
        selected = self.available(self.signature, p["entry"], None, p["mode"], path)
        if selected is not _MISSING and use["slot"] is None and selected[0]["operator"] != use["name"]:
            self.fail("JOIN", path + ".entry")
        if active == "true" and p["binding"] is not None:
            self.binding(p["binding"], None, path + ".binding")

    def binding(self, ref, context, field):
        normalized = self.norm(ref, context, "state.binding", field)
        key = _identity(normalized)
        if key in self.active:
            self.gap(field + ".cycle")
            return self.current[key]
        if key in self.complete:
            return self.complete[key]
        self.active.add(key)
        try:
            actual, context, _ = self.record(normalized, None, "state.binding", field)
            self.refs(actual, context, field)
            self.available_arguments(actual, context, field)
            self.current[key] = actual
            try:
                projection = self.project(normalized, None, field)
            except _Unavailable:
                # Missing selected signature/Call never erases a decoded record.
                # Checks requiring that declaration remain explicit pending.
                try:
                    self.available_lineage(actual, context, normalized, field)
                except _Unavailable:
                    pass
                for arg in actual["args"]:
                    path = field + ".args." + arg["name"]
                    normalized_arg = dict(arg,
                        source=self.norm(arg["source"], context, None, path + ".source"),
                        materialized=self.norm(arg["materialized"], context, None, path + ".materialized"))
                    try:
                        self.consume_argument(normalized_arg, None, None, path)
                    except _Unavailable:
                        pass
                return actual
            self.current[key] = projection[0]
            try:
                self.lineage(projection, field)
            except _Unavailable:
                # A present current declaration says nothing about missing
                # predecessor bytes. Its explicit immutable coordinates and
                # evolution still have the same declaration-free consumer.
                try:
                    self.available_lineage(actual, context, normalized, field)
                except _Unavailable:
                    pass
            self.argument_values(projection, field)
            self.closure(projection, field)
            self.complete[key] = projection[0]
            return projection[0]
        finally:
            self.active.remove(key)

    def materialization(self, ref, context, field):
        # Acquire independently available participants. Each join below names
        # only its actual prerequisites; no whole-projection readiness barrier.
        materialization, mc, mr = self.record(ref, context, "state.materialization", field)
        self.refs(materialization, mc, field)
        br = self.norm(materialization["binding"], mc, "state.binding", field + ".binding")
        selected_binding = self.available(self.record, br, None, "state.binding", field + ".binding")
        call = _MISSING
        if selected_binding is not _MISSING:
            binding, bc, _ = selected_binding
            if materialization["invocation"] != binding["invocation"]:
                self.fail("JOIN", field + ".invocation")
            call = self.available(self.record, binding["call"], bc, "state.call", field + ".binding.call")
            if call is not _MISSING and call[0]["invocation"] != binding["invocation"]:
                self.fail("JOIN", field + ".binding.invocation")
        selected_return = self.available(self.record, materialization["returned"], mc, "state.return", field + ".returned")
        if selected_return is not _MISSING:
            returned, rc, _ = selected_return
            if materialization["invocation"] != returned["invocation"]:
                self.fail("JOIN", field + ".invocation")
            if call is not _MISSING and returned["dispatch"] != call[0]["dispatch"]:
                self.fail("JOIN", field + ".returned.dispatch")
            if returned["status"] != "result":
                self.gap(field + ".returned.status")
            if returned["binding"] is None and returned["status"] == "result":
                self.fail("JOIN", field + ".returned")
            if returned["binding"] is not None:
                self.same(returned["binding"], rc, br, None, "state.binding", field + ".returned.binding")
            if returned["materialization"] is not None:
                self.same(returned["materialization"], rc, mr, None, "state.materialization", field + ".returned.materialization")
            elif returned["status"] == "result":
                self.fail("JOIN", field + ".returned.materialization")
        self.available(self.binding, br, None, field + ".binding")
        producer = (self.available(self.project, br, None, field + ".binding")
                    if selected_binding is not _MISSING else _MISSING)
        if producer is not _MISSING and materialization["variant"] not in producer[6]["variants"]:
            self.fail("JOIN", field + ".variant")
        data = self.available(self.json_value, materialization["data"], mc, field + ".data")
        # Producer declaration and data remain separate facts. The data tuple
        # carries its OWN immutable context for LocalRef file-pointer decoding.
        return _Source(materialization, mc, mr, producer, data)
