"""Read-only, progressive navigation of an explicitly selected Index prefix.

The public entry requires the actual shared codec/schema/Resolver and the
parent engine publication validator. No shape-only fallback is provided.
TraceStep is ephemeral Python data for the parent fixed-Result adapter, not
another record family. A walk establishes neither semantic coverage nor the
currentness/completeness of any linked child. Attachments stay opaque.
"""
from dataclasses import dataclass
from typing import Callable, Iterator


DEFAULT_MAX_INDEXES = 4096


@dataclass(frozen=True)
class TraceStep:
    """One exact edge/visit; ``source`` is its containing Index, not custody.

    kind: index, reference, revisit, or gap. ``code`` is set only on a gap.
    Only local Index metadata and normalized locators are exposed, never a
    nested record with raw LocalRefs or a copied/flattened child forest.
    Missing/stale/currentness observations have no automatic semantic weight.
    """

    kind: str
    ref: dict
    source: dict | None
    relation: str
    invocation: str | None = None
    revision: int | None = None
    code: str | None = None
    # Only direct Index source attachments, not interpreted authority.
    source_refs: tuple[dict, ...] = ()


@dataclass(frozen=True)
class _Loaded:
    ref: dict
    record: dict
    links: tuple[tuple[str, dict], ...]


@dataclass(frozen=True)
class _Problem:
    ref: dict
    code: str


def _identity(ref: dict) -> tuple:
    # All inputs here are already normalized by the selected loader. Role is
    # part of identity; byte equality is not a substitute.
    return tuple(ref[key] for key in
                 ("workspace", "fullcommit", "member", "receivingrole"))


def _walk(index_ref: dict, load: Callable, *,
          max_indexes: int = DEFAULT_MAX_INDEXES) -> Iterator[TraceStep]:
    """Private algorithm seam: load supplies validated, normalized Index cuts.

    Isolated tests can exercise graph order against real Git blobs without
    pretending their reader is the missing shared publication validator.
    """
    if type(max_indexes) is not int or max_indexes < 1:
        raise ValueError("max_indexes must be a positive integer")
    # Iterative DFS avoids Python recursion limits. Exit markers distinguish
    # actual cycles from shared/repeated exact cuts. Only followed Index edges
    # enter this stack; direct record/attachment refs are emitted, not read.
    stack = [("enter", index_ref, None, "root")]
    active, seen, failures = set(), set(), {}
    attempted = 0
    while stack:
        action, ref, source, relation = stack.pop()
        key = _identity(ref)
        if action == "exit":
            active.remove(key)
            continue
        if key in active:
            yield TraceStep("gap", ref, source, relation, code="index-cycle")
            continue
        if key in seen:
            if key in failures:
                yield TraceStep("gap", ref, source, relation, code=failures[key])
            else:
                yield TraceStep("revisit", ref, source, relation)
            continue
        if attempted == max_indexes:
            # Deliberately stop: omitted frontier is not a coverage assertion.
            yield TraceStep("gap", ref, source, relation, code="index-limit")
            return
        attempted += 1
        seen.add(key)
        loaded = load(ref)
        if isinstance(loaded, _Problem):
            failures[key] = loaded.code
            yield TraceStep("gap", loaded.ref, source, relation, code=loaded.code)
            continue
        ref = loaded.ref
        yield TraceStep("index", ref, source, relation,
                        invocation=loaded.record["invocation"],
                        revision=loaded.record["revision"],
                        source_refs=tuple(target for slot, target in loaded.links
                                          if slot == "attachments.source"))
        children, previous = [], []
        for slot, target in loaded.links:
            yield TraceStep("reference", target, ref, slot)
            if slot == "children":
                # No HEAD polling or assumption that a pinned empty children
                # list describes the child now. Preserve this explicit limit.
                yield TraceStep("gap", target, ref, slot,
                                code="child-currentness-unestablished")
                children.append(("enter", target, ref, slot))
            elif slot == "previous":
                previous.append(("enter", target, ref, slot))
        active.add(key)
        stack.append(("exit", ref, source, relation))
        # Child/grandchild cuts are progressive; old local snapshots still
        # follow, so replacing a parent child link never erases its history.
        stack.extend(reversed(children + previous))


def walk(index_ref: dict, resolver, *,
         max_indexes: int = DEFAULT_MAX_INDEXES) -> Iterator[TraceStep]:
    """Yield bounded exact Index navigation/gaps without any writes or stdout.

    ``index_ref`` must be an explicit SnapshotRef with state.index role. Every
    LocalRef below it inherits Resolved.context, never cwd/live HEAD. Index read and
    publication failures preserve the precise shared ProtocolError.code as a
    gap. Malformed refs/records and programming errors are not hidden.

    The shared engine.validate_index_publication(index, resolved, resolver)
    checks actual canonical local publication lineage, not business authority
    or full semantic joins. A later commit containing copied Index bytes is
    not a publication. Import failure is intentionally not turned into success.
    """
    from .codec import parse_json
    from .errors import ProtocolError
    from .schema import validate_record, validate_ref

    validate_ref(index_ref, "state.index")
    if index_ref["workspace"] is None:
        raise ProtocolError("SHAPE", field="index_ref")

    # Exact root shape can be checked with actual K-shape alone. Successful
    # traversal still requires the real parent publication API, never a stub.
    from .engine import validate_index_publication

    roles = {"previous": "state.index", "children": "state.index",
             "calls": "state.call", "returns": "state.return",
             "bindings": "state.binding", "materializations": "state.materialization",
             "operations": "state.operation", "input": "state.input"}

    def load(ref):
        validate_ref(ref, "state.index")
        try:
            normalized = resolver.normalize(ref)
            resolved = resolver.read(normalized)
        except ProtocolError as error:
            return _Problem(ref, error.code)
        record = validate_record(parse_json(resolved.data), "state.index")
        try:
            validate_index_publication(record, resolved, resolver)
        except ProtocolError as error:
            return _Problem(normalized, error.code)
        links = []

        def anchor(value, role):
            validate_ref(value, role)
            # Already pinned locators need no new containing context. Defer
            # their root/object availability checks to an actual selected read,
            # so an unavailable child does not prevent a readable parent visit.
            if value["workspace"] is not None:
                return value
            return resolver.normalize(value, resolved.context)

        for slot, role in roles.items():
            values = record[slot]
            if slot in ("previous", "input"):
                values = [] if values is None else [values]
            for value in values:
                links.append((slot, anchor(value, role)))
        for attachment in record["attachments"]:
            value = attachment["ref"]
            links.append(("attachments." + attachment["role"],
                          anchor(value, "attachment")))
        return _Loaded(normalized, record, tuple(links))

    yield from _walk(index_ref, load, max_indexes=max_indexes)
