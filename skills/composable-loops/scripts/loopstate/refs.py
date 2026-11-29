"""Exact local snapshot coordinates; role decoding belongs to explicit consumers."""

from dataclasses import dataclass

from .errors import ProtocolError
from .schema import validate_ref
from .gitstore import GitStore, canonical_workspace


@dataclass(frozen=True)
class Context:
    workspace: str
    commit: str


@dataclass(frozen=True)
class Resolved:
    ref: dict
    data: bytes
    context: Context


class Resolver:
    """Allowed roots are supplied authority bounds, never inferred from a Ref.

    read returns unchanged bytes. It does not sniff encodings, parse attachments,
    decode records, authenticate authority or recursively follow references.
    Consumers validate the expected receiving role with shared validate_ref and
    then explicitly select their decoder.
    """

    def __init__(self, allowed_roots):
        self.allowed_roots = tuple(canonical_workspace(root) for root in allowed_roots)

    def normalize(self, ref, context=None):
        validate_ref(ref)
        selected = dict(ref)
        if selected["workspace"] is None:
            if not isinstance(context, Context):
                raise ProtocolError("BASE", field="context")
            selected["workspace"] = context.workspace
            selected["fullcommit"] = context.commit
            validate_ref(selected)
        workspace = canonical_workspace(selected["workspace"])
        if not any(workspace == root or root in workspace.parents for root in self.allowed_roots):
            raise ProtocolError("PATH_BOUNDARY", field="workspace")
        return selected

    def read(self, ref, context=None):
        selected = self.normalize(ref, context)
        store = GitStore(selected["workspace"], "refs/heads/state")
        data = store.read_member(selected["fullcommit"], selected["member"])
        actual = Context(selected["workspace"], selected["fullcommit"])
        return Resolved(selected, data, actual)
