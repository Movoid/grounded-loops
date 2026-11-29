"""Validate canonical publication identity, manifests and derived Index structure.

No business authority, reviewer qualification or attachment contents are inferred.
Candidate commits are checked before the owning writer publishes its branch CAS.
"""
from contextlib import contextmanager
from hashlib import sha256

from . import codec, schema
from .errors import ProtocolError
from .gitstore import GitStore
from .refs import Context

INDEX_MEMBER = "state/index.json"
_REF_KEYS = {"workspace", "fullcommit", "member", "receivingrole"}
_ARRAY_ACTIONS = {
    "call.put": "calls", "return.put": "returns", "binding.put": "bindings",
    "materialization.put": "materializations",
}


@contextmanager
def _item_context(identity):
    """Retain a known consuming item without replacing a more precise cause."""
    try:
        yield
    except ProtocolError as error:
        if error.item is None:
            error.item = identity
        raise


def _record_owners(operation, context):
    """Explicit local record owners only; never traverse subjects or contents.

    Manifest bytes/mode belong to a physical member, so different receiving
    roles do not make two owners of that same member uniquely attributable.
    """
    owners = {}
    for item in operation["items"]:
        if item["record"] is not None:
            target = coordinate(item["record"], context)
            if target["workspace"] == context.workspace and target["fullcommit"] == context.commit:
                owners.setdefault(target["member"], set()).add(item["id"])
    return owners


def _unique_owner(owners, members):
    groups = [owners.get(member, set()) for member in members]
    if not groups or any(len(group) != 1 for group in groups):
        return None
    identities = set().union(*groups)
    return next(iter(identities)) if len(identities) == 1 else None


def snapshot(context, member, role):
    return {"workspace": context.workspace, "fullcommit": context.commit,
            "member": member, "receivingrole": role}


def coordinate(ref, context=None):
    """Pin a validated locator without opening or admitting its target root.

    Entitlement and physical availability belong to Resolver.read/normalize at
    the actual read boundary. Carrying a child locator is not such a read.
    """
    schema.validate_ref(ref)
    result = dict(ref)
    if result["workspace"] is None:
        if not isinstance(context, Context):
            raise ProtocolError("BASE", field="context")
        result.update(workspace=context.workspace, fullcommit=context.commit)
        schema.validate_ref(result)
    return result


def anchor(value, context, resolver):
    """Only use on a validated State tree, never on arbitrary business data."""
    if isinstance(value, dict):
        if set(value) == _REF_KEYS:
            return coordinate(value, context)
        return {key: anchor(item, context, resolver) for key, item in value.items()}
    if isinstance(value, list):
        return [anchor(item, context, resolver) for item in value]
    return value


class CanonicalResolver:
    """Resolver API with publication membership at actual State consumption.

    Normalization still only pins/checks coordinates. Reads of explicitly State
    roles use the existing local Publications checker before returning unchanged
    bytes; other roles stay opaque to this adapter. No child/provider locator is
    followed just because it occurs in a record. Pass this adapter to selected
    Binding, Input and accounting consumers instead of a raw byte resolver.
    Wrapping an adapter shares its immutable-publication cache.
    """

    def __init__(self, resolver):
        if isinstance(resolver, CanonicalResolver):
            self.raw_resolver = resolver.raw_resolver
            self.publications = resolver.publications
        else:
            self.raw_resolver = resolver
            self.publications = Publications(resolver)

    def normalize(self, ref, context=None):
        return self.raw_resolver.normalize(ref, context)

    def read(self, ref, context=None):
        selected = self.normalize(ref, context)
        if selected["receivingrole"].startswith("state."):
            self.publications.state(selected)
        return self.raw_resolver.read(selected)


class Publications:
    def __init__(self, resolver):
        self.resolver = resolver
        self._records = {}
        self._indexes = {}
        self._visiting = set()

    def raw(self, ref, context=None):
        normalized = self.resolver.normalize(ref, context)
        key = tuple(normalized[name] for name in sorted(_REF_KEYS))
        if key not in self._records:
            resolved = self.resolver.read(normalized)
            value = codec.parse_json(resolved.data)
            role = normalized["receivingrole"]
            if role.startswith("state."):
                schema.validate_record(value, role)
            self._records[key] = (value, resolved.context, normalized)
        return self._records[key]

    def same(self, left, right, left_context=None, right_context=None):
        if left is None or right is None:
            return left is right
        return coordinate(left, left_context) == coordinate(right, right_context)

    def state(self, ref, context=None):
        value, ctx, normalized = self.raw(ref, context)
        if not normalized["receivingrole"].startswith("state."):
            raise ProtocolError("ROLE", field="state")
        if normalized["receivingrole"] == "state.index":
            self.index(normalized)
        else:
            idx = self.index(snapshot(ctx, INDEX_MEMBER, "state.index"))
            op = self.raw(idx["operations"][-1], ctx)[0]
            if normalized["receivingrole"] == "state.operation":
                expected = snapshot(ctx, "state/operations/%s.json" % op["seq"], "state.operation")
                if normalized != expected:
                    raise ProtocolError("JOIN", field="operation.publication")
            else:
                matches = [m for m in op["members"]
                           if m["member"] == normalized["member"]
                           and m["receivingrole"] == normalized["receivingrole"]]
                if len(matches) != 1:
                    raise ProtocolError("JOIN", field="state.publication")
        return value, ctx, normalized

    def index(self, ref, context=None):
        value, ctx, normalized = self.raw(ref, context)
        if normalized["receivingrole"] != "state.index" or normalized["member"] != INDEX_MEMBER:
            raise ProtocolError("ROLE", field="index")
        key = (ctx.workspace, ctx.commit)
        if key in self._indexes:
            return self._indexes[key]
        if key in self._visiting:
            raise ProtocolError("JOIN", field="index.previous.cycle")
        self._visiting.add(key)
        try:
            seq = value["revision"]
            if seq < 1:
                raise ProtocolError("JOIN", field="index.revision")
            op_ref = snapshot(ctx, "state/operations/%s.json" % seq, "state.operation")
            op, op_context, _ = self.raw(op_ref)
            if op["seq"] != seq or op["invocation"] != value["invocation"]:
                raise ProtocolError("JOIN", field="operation.identity")
            description = GitStore(ctx.workspace, op["branch"]).describe_commit(ctx.commit)
            parents = description["parents"]
            if len(parents) > 1 or parents != ([] if op["previous_head"] is None else [op["previous_head"]]):
                raise ProtocolError("JOIN", field="operation.previous_head")
            if not self.same(op["base"], value["previous"], ctx, ctx):
                raise ProtocolError("JOIN", field="index.previous")
            previous = None
            previous_context = None
            if op["base"] is None:
                if seq != 1:
                    raise ProtocolError("BASE", field="operation.seq")
            else:
                base = self.resolver.normalize(op["base"], ctx)
                if (op["base"]["workspace"] is None or base["workspace"] != ctx.workspace
                        or base["fullcommit"] != op["previous_head"]):
                    raise ProtocolError("BASE", field="operation.base")
                previous = self.index(base)
                previous_context = self.raw(base)[1]
                if previous["revision"] + 1 != seq or previous["invocation"] != value["invocation"]:
                    raise ProtocolError("BASE", field="index.identity")
            self._request_identity(op, ctx)
            self._manifest(op, ctx, description)
            derived = self.derive(previous, previous_context, op, ctx, op_ref)
            if anchor(value, ctx, self.resolver) != anchor(derived, ctx, self.resolver):
                raise ProtocolError("JOIN", field="index.derivation")
            # Memoize only after every canonical-publication check succeeded.
            self._indexes[key] = value
            return value
        finally:
            self._visiting.remove(key)

    def _request_identity(self, operation, context):
        arguments = {
            "workspace": context.workspace, "branch": operation["branch"],
            "expected_head": operation["previous_head"], "base": operation["base"],
            "seq": operation["seq"], "actor": operation["actor"],
            "items": operation["items"], "members": operation["members"],
            "attachments": operation["attachments"],
        }
        digest = sha256(codec.dump_json({"command": "publish", "arguments": arguments})).hexdigest()
        if operation["request_hash"] != digest:
            raise ProtocolError("CONTENT_CONFLICT", field="operation.request_hash")

    def _manifest(self, operation, context, description):
        declared = {item["member"]: item for item in operation["members"]}
        if len(declared) != len(operation["members"]):
            raise ProtocolError("SHAPE", field="members")
        generated = {INDEX_MEMBER, "state/operations/%s.json" % operation["seq"]}
        if generated & declared.keys() or any(p.startswith("state/operations/") for p in declared):
            raise ProtocolError("MEMBER_INVALID", field="members.generated")
        owners = _record_owners(operation, context)
        changes = {row["member"]: row for row in description["changed"]}
        if set(changes) != set(declared) | generated:
            difference = set(changes) ^ (set(declared) | generated)
            identity = _unique_owner(owners, difference) if difference <= declared.keys() else None
            raise ProtocolError("JOIN", field="members.actual_diff", item=identity)
        if (operation["base"] is None) != (changes[INDEX_MEMBER]["old_oid"] is None):
            raise ProtocolError("BASE", field="index.bootstrap")
        for member, row in changes.items():
            identity = _unique_owner(owners, [member]) if member not in generated else None
            with _item_context(identity):
                if row["new_mode"] not in ("100644", "100755"):
                    raise ProtocolError("MEMBER_INVALID", field=member)
                if member != INDEX_MEMBER and row["old_oid"] is not None:
                    raise ProtocolError("EXISTS", field=member)
                if member in generated:
                    if row["new_mode"] != "100644":
                        raise ProtocolError("MEMBER_INVALID", field=member)
                    continue
                item = declared[member]
                if row["new_mode"] != item["mode"]:
                    raise ProtocolError("CONTENT_CONFLICT", field=member)
                resolved = self.resolver.read(snapshot(context, member, item["receivingrole"]))
                if sha256(resolved.data).hexdigest() != item["sha256"]:
                    raise ProtocolError("CONTENT_CONFLICT", field=member)
                if item["receivingrole"].startswith("state."):
                    record = codec.parse_json(resolved.data)
                    schema.validate_record(record, item["receivingrole"])
                    if record["invocation"] != operation["invocation"]:
                        raise ProtocolError("JOIN", field=member)
        # Every uploaded machine record has an explicit owning action, not merely
        # a blob in the tree. A record can be the target of several joined items.
        records = set()
        for item in operation["items"]:
            if item["record"] is not None and item["record"]["receivingrole"].startswith("state."):
                target = coordinate(item["record"], context)
                if target["workspace"] == context.workspace and target["fullcommit"] == context.commit:
                    records.add((target["member"], target["receivingrole"]))
        for item in operation["members"]:
            if item["receivingrole"].startswith("state.") and (item["member"], item["receivingrole"]) not in records:
                raise ProtocolError("JOIN", field="members.unowned_record",
                                    item=_unique_owner(owners, [item["member"]]))
        for item in operation["items"]:
            with _item_context(item["id"]):
                if item["record"] is None:
                    continue
                target = coordinate(item["record"], context)
                if target["workspace"] == context.workspace and target["fullcommit"] == context.commit:
                    if target["member"] not in declared:
                        raise ProtocolError("OBJECT_MISSING", field="items.record")
                    if declared[target["member"]]["receivingrole"] != target["receivingrole"]:
                        raise ProtocolError("ROLE", field="items.record")

    def derive(self, previous, previous_context, operation, context, operation_ref):
        if previous is None:
            index = {
                "catalog": operation["catalog"], "kind": "index", "invocation": operation["invocation"],
                "revision": 1, "previous": None, "calls": [], "returns": [],
                "bindings": [], "materializations": [], "operations": [], "input": None,
                "children": [], "attachments": [],
            }
        else:
            index = anchor(previous, previous_context, self.resolver)
            index["revision"] = operation["seq"]
            index["previous"] = operation["base"]
        inits = [item for item in operation["items"] if item["action"] == "index.init"]
        if len(inits) != (1 if previous is None else 0):
            identity = inits[0]["id"] if previous is not None and len(inits) == 1 else None
            raise ProtocolError("BASE", field="index.init", item=identity)
        if inits and operation["items"][0]["action"] != "index.init":
            raise ProtocolError("JOIN", field="index.init.order", item=inits[0]["id"])
        for item in operation["items"]:
            with _item_context(item["id"]):
                action = item["action"]
                if action in _ARRAY_ACTIONS:
                    key = _ARRAY_ACTIONS[action]
                    target = self.resolver.normalize(item["record"], context)
                    if target["workspace"] != context.workspace or target["fullcommit"] != context.commit:
                        raise ProtocolError("JOIN", field="items.local_new_record")
                    if any(self.same(old, target, context, context) for old in index[key]):
                        raise ProtocolError("JOIN", field="items.duplicate_put")
                    index[key].append(item["record"])
                elif action.startswith("input."):
                    index["input"] = item["record"]
                elif action == "child.link":
                    # Reconstruct this local projection from the exact recorded
                    # edge. Full child identity is checked by Validator on a new
                    # publication, not by reopening children to read an old parent.
                    child_ref = coordinate(item["record"], context)
                    if item["record"]["workspace"] is None:
                        raise ProtocolError("JOIN", field="children.snapshot")
                    if child_ref["workspace"] == context.workspace:
                        raise ProtocolError("JOIN", field="children.self")
                    same_workspace = [pos for pos, old in enumerate(index["children"])
                                      if coordinate(old, context)["workspace"] == child_ref["workspace"]]
                    if item["subject"] is None:
                        if same_workspace:
                            raise ProtocolError("JOIN", field="children.identity")
                        index["children"].append(child_ref)
                    else:
                        subject = coordinate(item["subject"], context)
                        found = [pos for pos, old in enumerate(index["children"])
                                 if self.same(subject, old, context, context)]
                        if (len(found) != 1 or len(same_workspace) != 1
                                or found != same_workspace):
                            raise ProtocolError("BASE", field="child.link.subject")
                        index["children"][found[0]] = child_ref
        index["operations"].append(operation_ref)
        seen = {(a["role"], tuple(sorted(coordinate(a["ref"], context).items())))
                for a in index["attachments"]}
        for item in operation["attachments"]:
            identity = (item["role"], tuple(sorted(coordinate(item["ref"], context).items())))
            if identity not in seen:
                seen.add(identity)
                index["attachments"].append(item)
        schema.validate_record(index, "state.index")
        return index
