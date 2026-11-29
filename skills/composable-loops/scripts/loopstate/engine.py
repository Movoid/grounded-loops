"""Cross-record invocation validation over the single canonical publication graph."""
from contextlib import contextmanager

from .errors import ProtocolError
from .publication import CanonicalResolver, Publications, anchor
from .input_control import validate_transition
from .bindings import BindingValidator
from .accounting import replay


@contextmanager
def _item_errors(item):
    """Retain an explicit deeper cause; otherwise attribute the consuming item."""
    try:
        yield
    except ProtocolError as error:
        if error.item is None:
            error.item = item
        raise


def validate_index_publication(index, resolved, resolver):
    """Canonical local lineage only; unavailable children remain navigation gaps."""
    ref = resolver.normalize(resolved.ref, resolved.context)
    checked = Publications(resolver).index(ref)
    if checked != index:
        raise ProtocolError("CONTENT_CONFLICT", field="index.bytes")


class Validator:
    def __init__(self, resolver):
        self.resolver = CanonicalResolver(resolver)
        self.publications = self.resolver.publications

    def index(self, ref, *, admission=False):
        """Check a local invocation; admission also opens its new child edges.

        Existing local read/check is not recursive trace coverage. Only a new
        prepared candidate needs affected child identities revalidated before
        CAS; historical child availability is not a local-read prerequisite.
        """
        graph = self.publications
        index = graph.index(ref)
        _, context, _ = graph.raw(ref)
        invocation = index["invocation"]
        calls, returns, bindings, materializations = {}, {}, {}, {}
        call_items, return_items = {}, {}
        binding_children = {}
        current_input = None
        current_input_ref = None
        closed = False
        operations = []
        binding_checker = BindingValidator(self.resolver)

        def identity(at, ctx):
            normalized = self.resolver.normalize(at, ctx)
            return tuple(sorted(normalized.items()))

        def record(at, role, ctx):
            value, resolved_context, normalized = graph.state(at, ctx)
            if normalized["receivingrole"] != role:
                raise ProtocolError("ROLE", field=role)
            if resolved_context.workspace != context.workspace or value["invocation"] != invocation:
                raise ProtocolError("JOIN", field="record.owner")
            return value, resolved_context, normalized

        for operation_ref in index["operations"]:
            operation, op_context, _ = graph.state(operation_ref, context)
            if closed:
                raise ProtocolError("TERMINAL", field="operation")
            operations.append((operation, op_context))
            final_returns = []
            close_return = None
            close_item = None
            for position, item in enumerate(operation["items"]):
                with _item_errors(item["id"]):
                    action = item["action"]
                    if closed:
                        raise ProtocolError("TERMINAL", item=item["id"], field="items")
                    if action == "call.put":
                        call, call_context, call_ref = record(item["record"], "state.call", op_context)
                        if call["dispatch"] in calls:
                            raise ProtocolError("JOIN", item=item["id"], field="call.dispatch")
                        continuation = call["continuation"]
                        if continuation is None:
                            if calls:
                                raise ProtocolError("JOIN", item=item["id"], field="call.continuation")
                        else:
                            old, old_context, old_ref = graph.state(continuation["call"], call_context)
                            if old_ref["receivingrole"] != "state.call" or continuation["call"]["workspace"] is None:
                                raise ProtocolError("JOIN", field="call.continuation.snapshot")
                            if continuation["relation"] == "resume":
                                previous = calls.get(old["dispatch"])
                                returned = returns.get(old["dispatch"])
                                if (old_context.workspace != context.workspace or old["invocation"] != invocation
                                        or previous is None or not graph.same(previous[2], old_ref)
                                        or returned is None or returned[0]["status"] != "checkpoint"):
                                    raise ProtocolError("JOIN", item=item["id"], field="call.resume")
                                if old["dispatch"] != next(reversed(calls)):
                                    raise ProtocolError("JOIN", field="call.resume.latest_dispatch")
                            elif old["invocation"] == invocation or old_context.workspace == context.workspace:
                                raise ProtocolError("JOIN", item=item["id"], field="call.retry")
                        if call["parent"] is not None:
                            _, parent_context, _ = graph.state(call["parent"], call_context)
                            if call["parent"]["workspace"] is None or parent_context.workspace == context.workspace:
                                raise ProtocolError("JOIN", field="call.parent")
                        calls[call["dispatch"]] = (call, call_context, call_ref)
                        call_items[call["dispatch"]] = item["id"]
                    elif action == "binding.put":
                        binding, bind_context, bind_ref = record(item["record"], "state.binding", op_context)
                        call, _, call_ref = graph.state(binding["call"], bind_context)
                        actual = calls.get(call["dispatch"])
                        if (actual is None or not graph.same(actual[2], call_ref)
                                or not graph.same(item["subject"], call_ref, op_context)
                                or call["binding"] is None):
                            raise ProtocolError("JOIN", item=item["id"], field="binding.call")
                        key = identity(bind_ref, bind_context)
                        if key in bindings:
                            raise ProtocolError("JOIN", field="binding.duplicate")
                        if binding["previous"] is None:
                            if not graph.same(call["binding"], bind_ref, actual[1]):
                                raise ProtocolError("JOIN", field="binding.initial")
                            if bind_context.commit != actual[1].commit:
                                raise ProtocolError("JOIN", field="binding.initial.publication")
                        else:
                            previous_key = identity(binding["previous"], bind_context)
                            if previous_key not in bindings or previous_key in binding_children:
                                raise ProtocolError("JOIN", field="binding.previous")
                            binding_children[previous_key] = key
                        binding_checker.validate(bind_ref, require_ready=False)
                        bindings[key] = (binding, bind_context, bind_ref)
                    elif action == "return.put":
                        returned, return_context, return_ref = record(item["record"], "state.return", op_context)
                        dispatch = returned["dispatch"]
                        actual = calls.get(dispatch)
                        if (actual is None or dispatch in returns
                                or not graph.same(item["subject"], actual[2], op_context)):
                            raise ProtocolError("JOIN", item=item["id"], field="return.call")
                        if dispatch != next(reversed(calls)):
                            raise ProtocolError("JOIN", field="return.current_dispatch")
                        if actual[0]["binding"] is None:
                            if returned["binding"] is not None or returned["materialization"] is not None:
                                raise ProtocolError("JOIN", field="return.untyped")
                        else:
                            if returned["binding"] is not None:
                                binding, binding_context, _ = graph.state(returned["binding"], return_context)
                                if not graph.same(binding["call"], actual[2], binding_context):
                                    raise ProtocolError("JOIN", field="return.binding")
                            if returned["status"] == "result":
                                if returned["binding"] is None or returned["materialization"] is None:
                                    raise ProtocolError("JOIN", field="return.materialization")
                            elif returned["materialization"] is not None:
                                raise ProtocolError("JOIN", field="return.nonresult_export")
                        returns[dispatch] = (returned, return_context, return_ref)
                        return_items[dispatch] = item["id"]
                        if returned["status"] in ("result", "failed"):
                            final_returns.append((returned, return_context, return_ref))
                    elif action == "materialization.put":
                        materialized, mat_context, mat_ref = record(item["record"], "state.materialization", op_context)
                        returned, returned_context, returned_ref = graph.state(materialized["returned"], mat_context)
                        actual = returns.get(returned["dispatch"])
                        if (actual is None or not graph.same(actual[2], returned_ref)
                                or not graph.same(item["subject"], returned_ref, op_context)
                                or not graph.same(returned["materialization"], mat_ref, returned_context)
                                or mat_context.commit != returned_context.commit):
                            raise ProtocolError("JOIN", field="materialization.return")
                        binding_checker.validate_materialization(mat_ref)
                        key = identity(mat_ref, mat_context)
                        if key in materializations:
                            raise ProtocolError("JOIN", field="materialization.duplicate")
                        materializations[key] = (materialized, mat_context, mat_ref)
                    elif action.startswith("input."):
                        new, new_context, new_ref = record(item["record"], "state.input", op_context)
                        previous = current_input
                        if previous is not None:
                            previous = anchor(previous[0], previous[1], self.resolver)
                        validate_transition(previous, new, item, operation, new_context, self.resolver)
                        if (new["previous"] is None) != (current_input_ref is None):
                            raise ProtocolError("JOIN", field="input.previous")
                        if current_input_ref is not None and not graph.same(new["previous"], current_input_ref, new_context):
                            raise ProtocolError("BASE", field="input.previous")
                        current_input = (new, new_context, new_ref)
                        current_input_ref = new_ref
                    elif action == "host.close":
                        if position != len(operation["items"]) - 1:
                            raise ProtocolError("TERMINAL", field="host.close.order")
                        matches = [r for r in final_returns if graph.same(item["subject"], r[2], op_context)]
                        if len(matches) != 1 or len(final_returns) != 1:
                            raise ProtocolError("JOIN", field="host.close.return")
                        close_return = matches[0]
                        close_item = item["id"]
                        returned, return_context, _ = close_return
                        if returned["status"] == "failed" and not item["attachments"]:
                            raise ProtocolError("PENDING", field="host.close.evidence")
                        closed = True
                    elif action == "child.link":
                        # New edges need actual canonical child identity. Historical
                        # edges were recorded at their own boundary; inspecting or
                        # extending an unrelated parent path must not reopen every
                        # child in its entire historical prefix. Local derivation
                        # still checks exact subject/replacement/owner coordinates.
                        if admission and op_context.commit == context.commit:
                            graph.index(item["record"], op_context)
                            child, child_context, _ = graph.raw(item["record"], op_context)
                            if item["subject"] is not None:
                                graph.index(item["subject"], op_context)
                                old, old_context, _ = graph.raw(item["subject"], op_context)
                                if ((child_context.workspace, child["invocation"])
                                        != (old_context.workspace, old["invocation"])):
                                    raise ProtocolError("JOIN", field="children.identity")
            if len(final_returns) != (1 if close_return is not None else 0):
                raise ProtocolError("JOIN", field="return.final_close",
                                    item=return_items[final_returns[0][0]["dispatch"]])
            # Forward references are allowed in one publication; assess them at
            # its combined boundary, not at whichever item happens to arrive first.
            for returned, return_context, _ in (r for r in returns.values() if r[1].commit == op_context.commit):
                with _item_errors(return_items[returned["dispatch"]]):
                    if not graph.same(returned["input"], current_input_ref, return_context):
                        raise ProtocolError("JOIN", field="return.input")
                    if returned["binding"] is not None and identity(returned["binding"], return_context) not in bindings:
                        raise ProtocolError("JOIN", field="return.registered_binding")
                    if returned["materialization"] is not None and identity(returned["materialization"], return_context) not in materializations:
                        raise ProtocolError("JOIN", field="return.registered_materialization")
            for call, call_context, _ in (c for c in calls.values() if c[1].commit == op_context.commit):
                with _item_errors(call_items[call["dispatch"]]):
                    if call["binding"] is not None and identity(call["binding"], call_context) not in bindings:
                        raise ProtocolError("JOIN", field="call.registered_binding")
            ledger = replay(operations, self.resolver)
            if close_return is not None:
                status = close_return[0]["status"]
                if current_input is not None and status == "result":
                    controlled = current_input[0]
                    if (controlled["binding"]["state"] == "unknown" or controlled["barriers"]
                            or any(r["disposition"] in ("pending", "deferred") for r in controlled["requests"])):
                        raise ProtocolError("PENDING", field="input.current_success", item=close_item)
                # replay already consumes host.close exactly once, including
                # its pre-close ledger guards. Checking again after it is
                # closed would reject every lawful terminal publication.
        return index
