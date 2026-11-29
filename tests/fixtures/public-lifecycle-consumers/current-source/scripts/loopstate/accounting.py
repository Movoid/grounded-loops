"""Issue-ordered accounting derived only from the shared Operation history.

Evidence attachments remain opaque. An explicit owner action records judgment;
neither record bytes, Return.status nor this ledger certifies that judgment.
Canonical publication/Index provenance is checked by the enclosing engine.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .codec import parse_json
from .errors import ProtocolError
from .schema import validate_record, validate_ref

if TYPE_CHECKING:
    from .refs import Context


def _refkey(ref):
    return tuple(ref[k] for k in ("workspace", "fullcommit", "member", "receivingrole"))


def _require(condition, code, field_name=None):
    if not condition:
        raise ProtocolError(code, field=field_name)


def _fold_bounds(settlements):
    """Fold validated ephemeral settlements in immutable issue order."""
    lo = hi = 0
    for settlement in settlements:
        if settlement == "reset":
            lo = hi = 0
        elif settlement == "add":
            lo += 1
            hi += 1
        elif settlement is None:
            lo = 0
            hi += 1
        # Explicit omit is the identity transition.
    return lo, hi


def _unique_order(identities, edges):
    """Return the unique factual order, not a sorted guess at ambiguity."""
    remaining = set(identities)
    order = []
    unique = True
    while remaining:
        roots = [n for n in remaining
                 if not any(a in remaining and b == n for a, b in edges)]
        _require(bool(roots), "JOIN", "record")
        unique = unique and len(roots) == 1
        # Sorting only makes cycle detection deterministic.
        node = sorted(roots)[0]
        remaining.remove(node)
        order.append(node)
    return tuple(order) if unique else None


@dataclass
class _Record:
    ref: dict
    value: dict
    context: Context

    @property
    def identity(self):
        return (self.context.workspace, self.value["invocation"])


@dataclass
class _Position:
    call: _Record
    settlement: str | None = None


@dataclass
class _Service:
    call: _Record
    calls: dict = field(default_factory=dict)
    series: str | None = None
    receipts: dict = field(default_factory=dict)
    qualified: dict | None = None
    prefix: tuple | None = None
    frontier: dict | None = None


class Ledger:
    """Ephemeral mechanical projection; it is not another persistent record."""

    def __init__(self, resolver):
        self.resolver = resolver
        self.host = None
        self.positions = {}
        self.covered = {}
        self.services = {}
        self.aliases = {}
        self.gaps = set()
        self.dismissed = set()
        self.edges = set()
        self.closed = False
        self._occurrences = set()
        self._records = {}
        self._lineages = {}
        self._successors = {}
        self._final = None

    def _read(self, ref, role, context=None):
        validate_ref(ref, role)
        normalized = self.resolver.normalize(ref, context)
        key = _refkey(normalized)
        if key not in self._records:
            resolved = self.resolver.read(normalized)
            value = validate_record(parse_json(resolved.data), role)
            self._records[key] = _Record(normalized, value, resolved.context)
        return self._records[key]

    def _index(self, record):
        return self._read(dict(workspace=record.context.workspace,
                               fullcommit=record.context.commit,
                               member="state/index.json", receivingrole="state.index"),
                          "state.index")

    def _member(self, ref, role, context=None):
        record = self._read(ref, role, context)
        index = self._index(record)
        bucket = "calls" if role == "state.call" else "returns"
        _require(index.identity == record.identity, "JOIN", "invocation")
        _require(any(self.resolver.normalize(r, index.context) == record.ref
                     for r in index.value[bucket]), "JOIN", bucket)
        return record

    def _parent(self, call):
        if call.value["parent"] is None:
            return None
        parent = self._read(call.value["parent"], "state.index", call.context)
        # The parent must already be committed, not an unanchored same-bundle ref.
        _require(call.value["parent"]["workspace"] is not None, "JOIN", "parent")
        return parent.identity

    def _lineage(self, call, visiting=None):
        key = _refkey(call.ref)
        if key in self._lineages:
            return self._lineages[key]
        visiting = set() if visiting is None else visiting
        _require(key not in visiting, "JOIN", "continuation")
        visiting = visiting | {key}
        continuation = call.value["continuation"]
        chain = (call,)
        if continuation is not None:
            previous = self._member(continuation["call"], "state.call", call.context)
            if continuation["relation"] == "resume":
                _require(previous.identity == call.identity, "JOIN", "continuation")
                _require(previous.value["dispatch"] != call.value["dispatch"],
                         "JOIN", "dispatch")
                _require(self._parent(previous) == self._parent(call), "JOIN", "parent")
                index = self._index(call)
                _require(any(self.resolver.normalize(r, index.context) == previous.ref
                             for r in index.value["calls"]), "JOIN", "continuation")
                prior_returns = [self._member(r, "state.return", index.context)
                                 for r in index.value["returns"]]
                prior_returns = [r for r in prior_returns
                                 if r.identity == previous.identity and
                                 r.value["dispatch"] == previous.value["dispatch"]]
                _require(len(prior_returns) == 1 and
                         prior_returns[0].value["status"] == "checkpoint",
                         "JOIN", "continuation")
                predecessor = _refkey(previous.ref)
                _require(predecessor not in self._successors or
                         self._successors[predecessor] == key, "JOIN", "continuation")
                chain = self._lineage(previous, visiting) + (call,)
                self._successors[predecessor] = key
            else:
                # Retry is a fresh logical invocation, never a receipt alias.
                _require(previous.identity != call.identity and
                         previous.value["invocation"] != call.value["invocation"] and
                         previous.context.workspace != call.context.workspace,
                         "JOIN", "continuation")
        self._lineages[key] = chain
        return chain

    def _call(self, ref, context):
        call = self._member(ref, "state.call", context)
        self._lineage(call)
        return call

    def _direct_call(self, ref, context):
        call = self._call(ref, context)
        _require(self._parent(call) == self.host, "JOIN", "parent")
        _require(call.context.workspace != self.host[0], "JOIN", "parent")
        return call

    def _returned_call(self, returned):
        index = self._index(returned)
        matches = [self._member(r, "state.call", index.context)
                   for r in index.value["calls"]]
        matches = [c for c in matches if c.identity == returned.identity and
                   c.value["dispatch"] == returned.value["dispatch"]]
        _require(len(matches) == 1, "JOIN", "dispatch")
        returns = [self._read(r, "state.return", index.context)
                   for r in index.value["returns"]]
        _require(sum(r.identity == returned.identity and
                     r.value["dispatch"] == returned.value["dispatch"]
                     for r in returns) == 1, "JOIN", "dispatch")
        self._lineage(matches[0])
        return matches[0]

    def _return_for(self, ref, call, context):
        returned = self._member(ref, "state.return", context)
        _require(returned.identity == call.identity, "JOIN", "invocation")
        result_call = self._returned_call(returned)
        _require(any(c.ref == call.ref for c in self._lineage(result_call)),
                 "JOIN", "dispatch")
        return returned

    def _evidence(self, item, roles=("evidence",)):
        # Presence and role only. Never read or classify an attachment body.
        _require(any(a["role"] in roles for a in item["attachments"]),
                 "JOIN", "attachments")

    def _bounds(self, series, after=None):
        positions = self.positions.get(series, {})
        start = self.covered.get(series, 0) if after is None else after
        return _fold_bounds(p.settlement for p in list(positions.values())[start:])

    def counts(self):
        return [dict(series=s, issued=len(self.positions[s]),
                     covered=self.covered.get(s, 0),
                     lo=self._bounds(s)[0], hi=self._bounds(s)[1])
                for s in sorted(self.positions)]

    def _order(self, edges=None, identities=None):
        edges = self.edges if edges is None else edges
        return _unique_order(self.services if identities is None else identities, edges)

    def _history_ready(self):
        _require(not self.gaps, "PENDING", "key")
        _require(len(self.services) <= 3, "LIMIT", "key")
        order = self._order()
        _require(order is not None, "PENDING", "record")
        # A later predecessor cannot move an already qualified service's
        # historical ordinal or turn it retroactively into the third service.
        for identity, service in self.services.items():
            if service.qualified is not None:
                prior = service.prefix.index(identity)
                current = order.index(identity)
                _require(order[:current + 1] == service.prefix[:prior + 1],
                         "PENDING", "record")
        return order

    def _frontier(self):
        if self._final is None or self.gaps or len(self.services) != 3:
            return None
        identity, prefix, event, frontier = self._final
        return frontier if self._order() == prefix and prefix[-1] == identity else None

    def direct(self):
        order = None if self.gaps else self._order()
        third = self.services[order[-1]].call.ref if order is not None and len(order) == 3 else None
        return dict(known=len(self.services), occupied=min(3, len(self.services)),
                    excess=max(0, len(self.services) - 3), unresolved=len(self.gaps),
                    order="known" if order is not None else "unknown", third=third,
                    final=self._final[2] if self._frontier() is not None else None)

    def termination_required(self):
        frontier = self._frontier()
        return frontier is not None and any(self._bounds(s, frontier.get(s, 0))[0] >= 3
                                            for s in self.positions)

    @staticmethod
    def _complete(service):
        return service.qualified is not None or any(
            r.value["status"] == "failed" for r in service.receipts.values())

    def check_close(self, status):
        _require(status in ("result", "failed"), "TERMINAL", "status")
        _require(not self.closed, "TERMINAL")
        if status == "failed":
            return
        _require(not self.termination_required(), "TERMINATION_REQUIRED")
        self._history_ready()
        _require(all(self._complete(s) for s in self.services.values()), "PENDING", "subject")
        frontier = self._frontier()
        _require(len(self.services) < 3 or frontier is not None, "PENDING", "key")
        # A later earlier service may cover current heads, not move the final
        # boundary or erase possible-threshold uncertainty strictly after it.
        _require(frontier is None or all(
            self._bounds(s, frontier.get(s, 0))[1] < 3 for s in self.positions),
            "PENDING", "series")
        _require(all(self._bounds(s)[1] < 3 for s in self.positions), "PENDING", "series")

    def _service(self, key):
        _require(key in self.aliases, "JOIN", "key")
        return self.services[self.aliases[key]]

    def _registered_call(self, ref, context):
        call = self._direct_call(ref, context)
        _require(call.identity in self.services, "JOIN", "record")
        _require(self._lineage(call)[0].ref == self.services[call.identity].call.ref,
                 "JOIN", "continuation")
        return call

    def _record_service(self, item, context, commissioned=False):
        key = item["key"]
        _require(key not in self.dismissed, "REPLAY", "key")
        if item["subject"] is None:
            _require(key not in self.aliases and item["record"] is None, "REPLAY", "key")
            self.gaps.add(key)
            return
        call = self._direct_call(item["subject"], context)
        identity = call.identity
        _require(key not in self.aliases or self.aliases[key] == identity, "REPLAY", "key")
        if commissioned:
            _require(key not in self.aliases and key not in self.gaps and
                     identity not in self.services, "REPLAY", "key")
        if identity in self.services:
            existing = self.services[identity]
            _require(self._lineage(existing.call)[0].ref == self._lineage(call)[0].ref,
                     "JOIN", "continuation")
        earlier = None
        if item["record"] is not None:
            earlier = self._registered_call(item["record"], context).identity
            _require(earlier in self.services and earlier != identity, "JOIN", "record")
        edges = self.edges | ({(earlier, identity)} if earlier is not None else set())
        self._order(edges, set(self.services) | {identity})
        if identity not in self.services:
            root = self._lineage(call)[0]
            self.services[identity] = _Service(root, series=item["series"] if commissioned else None)
        self.services[identity].calls[_refkey(call.ref)] = call
        self.aliases[key] = identity
        self.gaps.discard(key)
        self.edges = edges

    def _event(self, item, operation, context):
        return dict(operation=self.resolver.normalize(
            dict(workspace=None, fullcommit=None,
                 member=f"state/operations/{operation['seq']}.json", receivingrole="state.operation"),
            context), item=item["id"])

    def _close(self, item, operation, context):
        returned = self._member(item["subject"], "state.return", context)
        _require(returned.identity == self.host, "JOIN", "subject")
        _require(returned.context == context, "JOIN", "subject")
        call = self._returned_call(returned)
        _require(any(i["action"] == "return.put" and
                     self.resolver.normalize(i["record"], context) == returned.ref and
                     self.resolver.normalize(i["subject"], context) == call.ref
                     for i in operation["items"]), "JOIN", "subject")
        self.check_close(returned.value["status"])
        if returned.value["status"] == "failed":
            self._evidence(item)
        self.closed = True

    def apply_item(self, item, operation, context):
        """Apply one validated shared Item; enclosing publication stays atomic."""
        try:
            validate_record(operation, "state.operation")
            _require(item in operation["items"], "JOIN", "items")
            host = (context.workspace, operation["invocation"])
            _require(self.host is None or self.host == host, "JOIN", "invocation")
            self.host = host
            _require(not self.closed, "TERMINAL")
            action, series, key = item["action"], item["series"], item["key"]
            if action == "occurrence.issue":
                call = self._call(item["subject"], context)
                positions = self.positions.setdefault(series, {})
                _require(key not in positions and call.identity not in self._occurrences,
                         "REPLAY", "key")
                positions[key] = _Position(call)
                self._occurrences.add(call.identity)
            elif action in ("occurrence.add", "occurrence.reset", "occurrence.omit"):
                _require(key in self.positions.get(series, {}), "JOIN", "key")
                position = self.positions[series][key]
                _require(position.settlement is None, "REPLAY", "key")
                self._evidence(item, ("report", "evidence"))
                self._return_for(item["subject"], position.call, context)
                position.settlement = action.split(".")[1]
            elif action == "service.record":
                self._evidence(item, ("source", "evidence"))
                self._record_service(item, context)
            elif action == "service.dismiss":
                self._evidence(item)
                _require(key in self.gaps and key not in self.aliases, "JOIN", "key")
                self.gaps.remove(key)
                self.dismissed.add(key)
            elif action == "service.order":
                self._evidence(item)
                service = self._service(key)
                later = self._registered_call(item["subject"], context)
                earlier = self._registered_call(item["record"], context)
                _require(later.identity == service.call.identity and
                         earlier.identity in self.services and earlier.identity != later.identity,
                         "JOIN", "record")
                edges = self.edges | {(earlier.identity, later.identity)}
                self._order(edges)
                self.edges = edges
            elif action == "service.issue":
                _require(self._bounds(series)[0] >= 3, "PENDING", "series")
                self._evidence(item)
                _require(len(self.services) < 3, "LIMIT", "key")
                order = self._history_ready()
                _require(all(self._complete(s) for s in self.services.values()), "PENDING", "subject")
                if order:
                    _require(item["record"] is not None, "JOIN", "record")
                    earlier = self._registered_call(item["record"], context)
                    _require(earlier.identity == order[-1], "JOIN", "record")
                else:
                    _require(item["record"] is None, "JOIN", "record")
                self._record_service(item, context, commissioned=True)
            elif action == "service.receipt":
                service = self._service(key)
                returned = self._return_for(item["subject"], service.call, context)
                service.receipts[_refkey(returned.ref)] = returned
            elif action == "service.qualify":
                order = self._history_ready()
                service = self._service(key)
                self._evidence(item)
                _require(service.qualified is None, "REPLAY", "key")
                normalized = self.resolver.normalize(item["subject"], context)
                _require(_refkey(normalized) in service.receipts, "JOIN", "subject")
                returned = service.receipts[_refkey(normalized)]
                _require(returned.value["status"] == "result", "PENDING", "subject")
                _require(service.series is None or service.series == series, "JOIN", "series")
                _require(service.series is not None or self._bounds(series)[0] >= 3,
                         "PENDING", "series")
                cuts = {c["series"]: c["upto"] for c in item["cuts"]}
                _require(series in cuts and all(
                    n == len(self.positions.get(s, {})) for s, n in cuts.items()), "JOIN", "cuts")
                event = self._event(item, operation, context)
                frontier = {s: len(p) for s, p in self.positions.items()}
                service.qualified = event
                service.prefix = order
                service.frontier = frontier
                self.covered.update(cuts)
                if len(order) == 3 and order[-1] == service.call.identity:
                    self._final = (service.call.identity, order, event, frontier)
            elif action == "host.close":
                self._close(item, operation, context)
            # Other catalog actions are owned by the engine/Input consumers.
        except ProtocolError as error:
            if error.item is None:
                error.item = item.get("id")
            raise


def replay(operations: list[tuple[dict, Context]], resolver) -> Ledger:
    """Replay selected canonical history; no scheduler or attachment decoder."""
    ledger = Ledger(resolver)
    for operation, context in operations:
        validate_record(operation, "state.operation")
        for item in operation["items"]:
            ledger.apply_item(item, operation, context)
    return ledger
