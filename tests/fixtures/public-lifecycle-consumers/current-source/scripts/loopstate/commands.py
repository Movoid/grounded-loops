"""One structured command surface; all mutations use the same preflight/publication."""
from hashlib import sha256
from pathlib import Path
import sys

from . import codec, schema
from .engine import Validator
from .errors import ProtocolError
from .gitstore import GitStore
from .refs import Context, Resolver
from .publication import INDEX_MEMBER, CanonicalResolver, _item_context, _unique_owner, snapshot
from .signatures import parse_signature, parse_types
from .accounting import replay


def empty_data():
    return {"workspace": None, "repository": None, "gitdir": None, "common_dir": None,
            "object_dir": None, "object_format": None, "head_ref": None, "head": None,
            "local_metadata": None, "dirty_members": [], "refs": [], "counts": [],
            "direct": None, "artifact": None, "artifact_sha256": None}


def result(request=None):
    return {"version": 1, "request_id": request["request_id"] if request else None,
            "command": request["command"] if request else None, "status": "ok",
            "changed": False, "snapshot": None, "items": [], "data": None, "diagnostics": []}


def _uploaded_record_owners(args):
    """Exact explicit new physical member owners, before a candidate exists.

    A SnapshotRef is not this upload, even at the same workspace/member. Roles
    do not separate owners of the same bytes; subjects/attachments never own.
    Request grammar has already validated these locators and stable IDs.
    """
    uploaded = {member["member"] for member in args["members"]}
    owners = {}
    for item in args["items"]:
        ref = item["record"]
        if (ref is not None and ref["workspace"] is None and ref["fullcommit"] is None
                and ref["member"] in uploaded):
            owners.setdefault(ref["member"], set()).add(item["id"])
    return owners


class Commands:
    def __init__(self, workspace, allowed_roots=None):
        # Invocation through the installed tool is local to this chosen caller D.
        # Read roots are an explicit process capability, not inferred from Ref text.
        self.workspace = str(Path(workspace).absolute())
        self.resolver = CanonicalResolver(Resolver(allowed_roots or [self.workspace]))
        self.graph = self.resolver.publications

    def _own(self, workspace):
        if workspace != self.workspace:
            raise ProtocolError("PATH_BOUNDARY", field="workspace")

    def _inspect(self, workspace):
        self._own(workspace)
        return GitStore(workspace, "refs/heads/loop-state").inspect()

    def execute(self, request):
        schema.validate_request(request)
        command, args = request["command"], request["arguments"]
        response = result(request)
        if command == "publish":
            return self._publish(request)
        if command in ("workspace.create", "workspace.init", "workspace.inspect"):
            return self._workspace(request)
        if command == "read":
            at = self.resolver.normalize(args["at"])
            resolved = self.resolver.read(at)
            value, context = None, resolved.context
            if at["receivingrole"].startswith("state."):
                value, context, at = self.graph.state(at)
            data = empty_data()
            data["refs"] = [at]
            if at["receivingrole"] == "state.index":
                Validator(self.resolver).index(at)
                response["snapshot"] = at
            if args["select"] in ("counts", "operation"):
                if at["receivingrole"] != "state.index":
                    raise ProtocolError("ROLE", field="at")
                if args["select"] == "operation":
                    if args["seq"] > value["revision"]:
                        raise ProtocolError("OBJECT_MISSING", field="seq")
                    data["refs"] = [self.resolver.normalize(value["operations"][args["seq"]-1], context)]
                else:
                    operations = [(self.graph.state(ref, context)[0], self.graph.raw(ref, context)[1])
                                  for ref in value["operations"]]
                    ledger = replay(operations, self.resolver)
                    data["counts"] = ledger.counts()
                    data["direct"] = ledger.direct()
                    if data["direct"]["unresolved"] or data["direct"]["order"] == "unknown":
                        # Keep the actual known projection and SnapshotRef. An
                        # exception would replace this useful partial response.
                        response["status"] = "conflict"
                        response["diagnostics"] = [{"item": None, "code": "PENDING",
                            "phase": "verify", "effects": "none",
                            "field": "direct.unresolved" if data["direct"]["unresolved"] else "direct.order"}]
            elif args["select"] == "refs":
                # Only validated State refs are traversed; never arbitrary data
                # or attachment text resembling a locator.
                if not at["receivingrole"].startswith("state."):
                    raise ProtocolError("ROLE", field="at")
                from .publication import anchor
                normalized = anchor(value, context, self.resolver)
                refs = []
                def collect(item):
                    if isinstance(item, dict):
                        if set(item) == {"workspace", "fullcommit", "member", "receivingrole"}:
                            if item not in refs:
                                refs.append(item)
                        else:
                            for child in item.values():
                                collect(child)
                    elif isinstance(item, list):
                        for child in item:
                            collect(child)
                collect(normalized)
                data["refs"] = refs
            response["data"] = data
        elif command == "check":
            at = self.resolver.normalize(args["at"])
            resolved = self.resolver.read(at)
            role = at["receivingrole"]
            if role == "signature":
                parse_signature(resolved.data)
            elif role == "type.schema":
                parse_types(resolved.data)
            elif role == "data.json":
                codec.parse_json(resolved.data)
            elif role == "attachment":
                pass  # exact bytes/role only, no sniffing or semantic decoder
            elif role == "state.index":
                Validator(self.resolver).index(at)
                response["snapshot"] = at
            elif role == "state.binding":
                self.graph.state(at)
                from .bindings import BindingValidator
                BindingValidator(self.resolver).validate(at)
            elif role == "state.materialization":
                self.graph.state(at)
                from .bindings import BindingValidator
                BindingValidator(self.resolver).validate_materialization(at)
            else:
                _, context, _ = self.graph.state(at)
                Validator(self.resolver).index(snapshot(context, INDEX_MEMBER, "state.index"))
            data = empty_data()
            data["refs"] = [at]
            response["data"] = data
        elif command == "ref.read-exact":
            resolved = self.resolver.read(args["source"])
            changed = self._artifact(args["destination"], resolved.data)
            data = empty_data()
            data["refs"] = [resolved.ref]
            data["artifact"] = args["destination"]
            data["artifact_sha256"] = sha256(resolved.data).hexdigest()
            response["changed"], response["data"] = changed, data
        elif command == "git.diff":
            self._own(args["workspace"])
            # Backend returns literal binary-safe diff bytes, never textconv,
            # external drivers or an interpretation of those bytes.
            payload = GitStore(args["workspace"], "refs/heads/loop-state").diff(
                args["from"], args["to"], args["members"])
            response["changed"] = self._artifact(args["destination"], payload)
            data = empty_data()
            data["artifact"], data["artifact_sha256"] = args["destination"], sha256(payload).hexdigest()
            response["data"] = data
        else:
            raise ProtocolError("UNSUPPORTED", field="command")
        schema.validate_result(response)
        return response

    def _artifact(self, member, payload):
        # No overwrite, symlink traversal, implicit parent creation or reads of
        # neighboring files. Failed preparation is not a committed state update.
        from .entry import _regular
        schema.validate_ref({"workspace": None, "fullcommit": None,
                             "member": member, "receivingrole": "attachment"})
        root = Path(self.workspace)
        if root.is_symlink() or root != root.resolve() or not root.is_dir():
            raise ProtocolError("PATH_BOUNDARY", field="workspace")
        cursor = root
        parts = member.split("/")
        for part in parts[:-1]:
            cursor = cursor / part
            if cursor.is_symlink() or not cursor.is_dir():
                raise ProtocolError("PATH_BOUNDARY", field="destination")
        path = cursor / parts[-1]
        if path.is_symlink():
            raise ProtocolError("PATH_BOUNDARY", field="destination")
        if path.exists():
            _regular(root, member)
            if path.read_bytes() == payload:
                return False
            raise ProtocolError("CONTENT_CONFLICT", field="destination")
        try:
            with path.open("xb") as stream:
                stream.write(payload)
        except FileExistsError as exc:
            raise ProtocolError("CONTENT_CONFLICT", field="destination") from exc
        except OSError as exc:
            raise ProtocolError("PARTIAL_EFFECT", field="destination", effects="partial") from exc
        return True

    def _workspace(self, request):
        args, command = request["arguments"], request["command"]
        self._own(args["workspace"])
        store = GitStore(args["workspace"], "refs/heads/loop-state")
        response = result(request)
        if command == "workspace.create":
            store = GitStore.create(args["workspace"], store.branch)
            response["changed"] = True
        elif command == "workspace.init":
            before = store.inspect()
            store = GitStore.init(args["workspace"], store.branch)
            response["changed"] = before["repository"] == "absent"
        observed = store.inspect()
        data = empty_data()
        for key in data:
            if key in observed:
                data[key] = observed[key]
        response["data"] = data
        schema.validate_result(response)
        return response

    def _publish(self, request):
        args = request["arguments"]
        self._own(args["workspace"])
        store = GitStore(args["workspace"], args["branch"])
        inspected = store.inspect()
        head = inspected["head"]
        digest = sha256(codec.dump_json({"command": "publish", "arguments": args})).hexdigest()
        current = None
        current_context = None
        if head is not None:
            from .errors import ProtocolError as PE
            current_ref = {"workspace": self.workspace, "fullcommit": head,
                           "member": INDEX_MEMBER, "receivingrole": "state.index"}
            try:
                self.resolver.read(current_ref)
            except PE as exc:
                if exc.code != "OBJECT_MISSING":
                    raise
            else:
                current = self.graph.index(current_ref)
                current_context = self.graph.raw(current_ref)[1]
        # Lost-reply replay is checked before comparing today's base/head.
        if current is not None and args["seq"] <= current["revision"]:
            selected = current["operations"][args["seq"]-1]
            previous_operation, context, selected = self.graph.state(selected, current_context)
            if previous_operation["request_hash"] != digest:
                raise ProtocolError("REPLAY", field="seq")
            return self._published_result(request, context, previous_operation, True)
        if args["expected_head"] != head:
            raise ProtocolError("HEAD_CHANGED", field="expected_head")
        owners = _uploaded_record_owners(args)
        if current is None:
            if args["base"] is not None or args["seq"] != 1:
                raise ProtocolError("BASE", field="base")
            invocation = self._initial_invocation(args, owners)
        else:
            expected = snapshot(current_context, INDEX_MEMBER, "state.index")
            if (args["base"] != expected or args["seq"] != current["revision"] + 1):
                raise ProtocolError("BASE", field="base")
            invocation = current["invocation"]
        files = {}
        for member in args["members"]:
            with _item_context(_unique_owner(owners, [member["member"]])):
                from .entry import _regular
                path = _regular(Path(self.workspace), member["member"])
                payload = path.read_bytes()
                if sha256(payload).hexdigest() != member["sha256"]:
                    raise ProtocolError("CONTENT_CONFLICT", field=member["member"])
                executable = bool(path.stat().st_mode & 0o111)
                if executable != (member["mode"] == "100755"):
                    raise ProtocolError("CONTENT_CONFLICT", field=member["member"])
                if member["receivingrole"].startswith("state."):
                    schema.validate_record(codec.parse_json(payload), member["receivingrole"])
                files[member["member"]] = payload
        operation = {"catalog": "loop-state/unified-draft-2", "kind": "operation",
                     "invocation": invocation, "seq": args["seq"], "actor": args["actor"],
                     "base": args["base"], "previous_head": head, "branch": args["branch"],
                     "request_hash": digest, "items": args["items"], "members": args["members"],
                     "attachments": args["attachments"]}
        schema.validate_record(operation, "state.operation")
        # LocalRefs need no fabricated commit to derive arrays: child links use
        # exact existing snapshots; new refs remain local until candidate exists.
        index = self._derive_index(current, current_context, operation)
        files[INDEX_MEMBER] = codec.dump_json(index)
        files["state/operations/%s.json" % args["seq"]] = codec.dump_json(operation)
        try:
            candidate = store.prepare(head, files, invocation, args["seq"], digest,
                                      modes={m["member"]: m["mode"] for m in args["members"]})
        except ProtocolError as exc:
            if exc.effects == "none":
                raise
            # No CAS was called, but preparation itself reports residue.
            return self._publication_failure(request, exc, "apply", "not-published")
        try:
            candidate_context = Context(self.workspace, candidate)
            candidate_ref = snapshot(candidate_context, INDEX_MEMBER, "state.index")
            Validator(self.resolver).index(candidate_ref, admission=True)
        except ProtocolError as exc:
            # A known structural rejection is not a filesystem rollback: the
            # immutable candidate and private index have already been written.
            return self._publication_failure(request, exc, "verify", "not-published")
        try:
            store.commit_prepared(head, candidate)
        except ProtocolError as exc:
            return self._publication_failure(request, exc, "apply", "unknown")
        try:
            return self._published_result(request, candidate_context, operation, False)
        except ProtocolError as exc:
            # CAS returned; failure to construct a receipt cannot assert none.
            unknown = ProtocolError(exc.code, field=exc.field, item=exc.item, effects="unknown")
            return self._publication_failure(request, unknown, "reply", "unknown")

    def _publication_failure(self, request, error, phase, item_status):
        """Existing Result after preparation: preserve physical and formal facts.

        Before CAS, not-published items retain exact formal knowledge. At/after
        CAS, uncertain receipts keep unknown items. Neither stage can erase
        preparation residue or attribute the failure to preflight.
        """
        response = result(request)
        response["status"], response["changed"] = "unknown", None
        response["items"] = [{"id": item["id"], "status": item_status, "refs": []}
                             for item in request["arguments"]["items"]]
        response["diagnostics"] = [{"item": error.item, "code": error.code, "phase": phase,
            "field": error.field, "effects": "unknown" if error.effects == "unknown" else "partial"}]
        schema.validate_result(response)
        return response

    def _initial_invocation(self, args, owners):
        from .entry import _regular
        invocations = set()
        for member in args["members"]:
            if member["receivingrole"].startswith("state."):
                with _item_context(_unique_owner(owners, [member["member"]])):
                    value = codec.parse_json(_regular(Path(self.workspace), member["member"]).read_bytes())
                    schema.validate_record(value, member["receivingrole"])
                    invocations.add(value["invocation"])
        if len(invocations) != 1:
            raise ProtocolError("JOIN", field="invocation")
        return invocations.pop()

    def _derive_index(self, current, context, operation):
        from .publication import anchor
        if current is None:
            index = {"catalog": operation["catalog"], "kind": "index",
                     "invocation": operation["invocation"], "revision": 1, "previous": None,
                     "calls": [], "returns": [], "bindings": [], "materializations": [],
                     "operations": [], "input": None, "children": [], "attachments": []}
        else:
            index = anchor(current, context, self.resolver)
            index["revision"], index["previous"] = operation["seq"], operation["base"]
        actions = {"call.put": "calls", "return.put": "returns", "binding.put": "bindings",
                   "materialization.put": "materializations"}
        for item in operation["items"]:
            if item["action"] in actions:
                index[actions[item["action"]]].append(item["record"])
            elif item["action"].startswith("input."):
                index["input"] = item["record"]
            elif item["action"] == "child.link":
                if item["subject"] is None:
                    index["children"].append(item["record"])
                else:
                    try:
                        pos = index["children"].index(item["subject"])
                    except ValueError as exc:
                        raise ProtocolError("BASE", field="child.link.subject", item=item["id"]) from exc
                    index["children"][pos] = item["record"]
        index["operations"].append({"workspace": None, "fullcommit": None,
                                    "member": "state/operations/%s.json" % operation["seq"],
                                    "receivingrole": "state.operation"})
        # Prior attachments have already been anchored. Only equal literal new
        # LocalRefs coalesce here; full contextual de-duplication is verified on
        # the actual immutable candidate before CAS.
        for attachment in operation["attachments"]:
            if attachment not in index["attachments"]:
                index["attachments"].append(attachment)
        schema.validate_record(index, "state.index")
        return index

    def _published_result(self, request, context, operation, replayed):
        response = result(request)
        response["snapshot"] = snapshot(context, INDEX_MEMBER, "state.index")
        response["changed"] = not replayed
        response["items"] = [{"id": item["id"], "status": "replayed" if replayed else "published",
                              "refs": [self.resolver.normalize(ref, context)
                                       for ref in (item["record"], item["subject"]) if ref is not None]}
                             for item in operation["items"]]
        schema.validate_result(response)
        return response
