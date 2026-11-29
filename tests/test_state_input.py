"""§5 contrasts over real local Git snapshots and the delivered shared K APIs.

No stub/fallback: absent shared modules skip the suite with an explicit blocker;
broken delivered modules fail import. Fixture commits are not CAS publications.
"""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/composable-loops/scripts"
FIXTURES = ROOT / "tests/fixtures/input-control"
SHAPE_REQUIRED = ("__init__.py", "codec.py", "schema.py", "errors.py")
SHAPE_MISSING = [name for name in SHAPE_REQUIRED if not (SCRIPTS / "loopstate" / name).is_file()]
STORAGE_MISSING = [name for name in ("refs.py",) if not (SCRIPTS / "loopstate" / name).is_file()]
MISSING = SHAPE_MISSING + STORAGE_MISSING
if not SHAPE_MISSING:
    sys.path.insert(0, str(SCRIPTS))
    from loopstate import input_control as control
    from loopstate.errors import ProtocolError
if not MISSING:
    from loopstate.codec import dump_json
    from loopstate.refs import Context, Resolver
    from loopstate.gitstore import GitStore

CATALOG = "loop-state/unified-draft-2"


def local(member, role="attachment"):
    return dict(workspace=None, fullcommit=None, member=member, receivingrole=role)


def pin(value, context):
    """Fixture preparation only: explicit source-context pinning, no resolver mock."""
    if isinstance(value, dict):
        if set(value) == {"workspace", "fullcommit", "member", "receivingrole"}:
            return dict(value, workspace=context.workspace, fullcommit=context.commit) if value["workspace"] is None else deepcopy(value)
        return {key: pin(part, context) for key, part in value.items()}
    if isinstance(value, list):
        return [pin(part, context) for part in value]
    return value


def bundle_item(identity, action, record=None, subject=None, key=None, evidence=None):
    return dict(id=identity, action=action, series=None, key=key, subject=subject,
                record=record, cuts=[], attachments=[] if evidence is None else
                [dict(role="evidence", ref=deepcopy(evidence))])


class GitFixture:
    def __init__(self, testcase):
        self.root = Path(tempfile.mkdtemp(prefix="run-", dir=FIXTURES))
        testcase.addCleanup(self.cleanup)
        self.git("init", "--template=", "--initial-branch=input-test")
        self.seq, self.context, self.index_ref, self.current_ref, self.current = 0, None, None, None, None
        self.calls, self.returns, self.operations = [], [], []
        self.resolver = Resolver(allowed_roots=[str(self.root)])

    def cleanup(self):
        subprocess.run(["trash-put", str(self.root)], check=True, capture_output=True)

    def git(self, *args):
        # Git has no flags selecting a global/system configuration file; clear
        # inherited Git configuration/environment and use only this new fixture.
        environment = {"PATH": "/usr/bin:/bin", "HOME": str(self.root), "LC_ALL": "C",
                       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                       "GIT_TERMINAL_PROMPT": "0"}
        return subprocess.run(["git", "-c", "core.hooksPath=/dev/null",
                               "-c", "user.name=InputFixture",
                               "-c", "user.email=input-fixture@invalid", *args],
                              cwd=self.root, env=environment, capture_output=True, text=True, check=True).stdout.strip()

    def commit(self, files):
        for member, value in files.items():
            path = self.root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else json.dumps(value, separators=(",", ":")).encode())
        self.git("add", "--", *files)
        self.git("commit", "--no-gpg-sign", "-m", "constructed input fixture")
        return Context(workspace=str(self.root), commit=self.git("rev-parse", "HEAD"))

    def initial(self, state="never", execution="boundary"):
        value = json.loads((FIXTURES / "initial.json").read_text())
        value["binding"]["state"] = state
        if execution != "unknown":
            value["execution"] = dict(actor="executor", call=local("state/calls/c1.json", "state.call"),
                                      frame="owner", state=execution)
        return value

    def call(self, dispatch="d1", invocation="host"):
        return dict(catalog=CATALOG, kind="call", invocation=invocation, dispatch=dispatch, parent=None,
                    continuation=None, binding=None, attachments=[])

    def start(self, state="never", execution="boundary", modify=None):
        value = self.initial(state, execution)
        if modify:
            modify(value)
        result = self.step(value, "input.init", extra={"state/calls/c1.json": self.call(),
                           "evidence.md": b"Opaque untrusted evidence: no actual authority or safe point is proved.",
                           "candidate.md": b"same candidate bytes", "other.md": b"same candidate bytes"},
                           call_put=local("state/calls/c1.json", "state.call"))
        return result

    def successor(self):
        value = pin(self.current, self.context)
        value.update(version=value["version"] + 1, previous=deepcopy(self.current_ref))
        return value

    def step(self, value, action, key=None, subject=None, evidence=True, actor="reporter",
             extra=None, call_put=None, before=None, after=None, select_previous=None, prepared=False):
        previous, old_context = self.current, self.context
        self.seq += 1
        member = f"state/inputs/{self.seq}.json"
        ref = local(member, "state.input")
        if subject is None and action not in {"input.init", "input.release"}:
            subject = deepcopy(self.current_ref)
        item = dict(id=f"i{self.seq}", action=action, series=None, key=key, subject=subject, record=ref, cuts=[],
                    attachments=[dict(role="evidence", ref=local("evidence.md"))] if evidence else [])
        if value.get("requests") and action == "input.decide" and evidence:
            selected = next((request for request in value["requests"] if request["id"] == key), None)
            if selected is not None:
                item["attachments"][0]["ref"] = deepcopy(selected["decision"])
        items = list(before or []) + [item] + list(after or [])
        if call_put is not None:
            # Deliberate forward reference, admitted by the selected catalog.
            items.append(dict(id=f"c{self.seq}", action="call.put", series=None, key=None, subject=None,
                              record=call_put, cuts=[], attachments=[]))
        operation = dict(catalog=CATALOG, kind="operation", invocation="host", seq=self.seq, actor=actor,
                         base=deepcopy(self.index_ref), previous_head=old_context.commit if old_context else None,
                         branch="refs/heads/input-test", request_hash=hashlib.sha256(str(self.seq).encode()).hexdigest(),
                         items=items, members=[], attachments=[])
        op_ref = local(f"state/operations/{self.seq}.json", "state.operation")
        calls = self.calls + [entry["record"] for entry in items if entry["action"] == "call.put"]
        index = dict(catalog=CATALOG, kind="index", invocation="host", revision=self.seq,
                     previous=deepcopy(self.index_ref), calls=calls, returns=self.returns, bindings=[],
                     materializations=[], operations=self.operations + [op_ref],
                     input=ref if select_previous is None else select_previous, children=[], attachments=[])
        files = {member: value, op_ref["member"]: operation, "state/index.json": index}
        files.update(extra or {})
        if prepared:
            # Actual K object preparation, still NOT a canonical graph/publication.
            self.prepared_store = GitStore(str(self.root), "refs/heads/input-test")
            encoded = {path: data if isinstance(data, bytes) else json.dumps(data, separators=(",", ":")).encode()
                       for path, data in files.items()}
            candidate = self.prepared_store.prepare(old_context.commit, encoded, "host", self.seq,
                                                    operation["request_hash"])
            context = Context(str(self.root), candidate)
        else:
            context = self.commit(files)
        self.context, self.current = context, value
        self.current_ref = pin(ref, context)
        self.index_ref = pin(local("state/index.json", "state.index"), context)
        self.calls, self.operations = pin(calls, context), pin(index["operations"], context)
        return previous, value, item, operation, context, self.resolver

    def request(self, request_id="r1", base=None, candidate=None):
        value = self.successor()
        value["requests"].append(dict(id=request_id, base=base or deepcopy(self.current_ref),
                                      source=pin(local("evidence.md"), self.context),
                                      candidate=candidate or pin(local("candidate.md"), self.context),
                                      disposition="pending", decision=None, ack=None))
        args = self.step(value, "input.request", key=request_id)
        control.validate_transition(*args)
        return args

    def decision(self, disposition="accepted", request_id="r1"):
        value = self.successor()
        request = next(request for request in value["requests"] if request["id"] == request_id)
        event = dict(operation=local(f"state/operations/{self.seq + 1}.json", "state.operation"), item=f"i{self.seq + 1}")
        request.update(disposition=disposition, decision=pin(local("evidence.md"), self.context),
                       ack=None if disposition == "deferred" else event)
        if disposition == "accepted":
            old = value["binding"]
            revision = 1 if old["state"] == "never" else old["revision"] + 1
            value["binding"] = dict(state="accepted", revision=revision, material=deepcopy(request["candidate"]))
            value["barriers"].append(event)
        return value

    def checkpoint_request(self):
        """A pending request and actual c1 checkpoint before c2 resume tests."""
        value = self.successor()
        value["requests"].append(dict(id="r1", base=deepcopy(self.current_ref),
                                      source=pin(local("evidence.md"), self.context),
                                      candidate=pin(local("candidate.md"), self.context),
                                      disposition="pending", decision=None, ack=None))
        checkpoint_ref = local("state/returns/checkpoint.json", "state.return")
        checkpoint = self.returned("checkpoint", local(f"state/inputs/{self.seq + 1}.json", "state.input"))
        self.returns = [checkpoint_ref]
        returned_item = bundle_item("checkpoint", "return.put", checkpoint_ref, self.calls[-1])
        args = self.step(value, "input.request", key="r1",
                         extra={checkpoint_ref["member"]: checkpoint}, after=[returned_item])
        control.validate_transition(*args)
        self.returns = pin(self.returns, self.context)

    def resumed_call(self):
        value = self.call(dispatch="d2")
        value["continuation"] = dict(relation="resume", call=deepcopy(self.calls[-1]))
        return value

    def prepare_bundle(self, items, records, selected_input):
        """Real unpublished K candidate; no parent graph checks or CAS."""
        seq = self.seq + 1
        operation_ref = local(f"state/operations/{seq}.json", "state.operation")
        files = {ref["member"]: dump_json(value) for ref, value in records}
        members = [dict(member=ref["member"], receivingrole=ref["receivingrole"],
                        mode="100644", sha256=hashlib.sha256(files[ref["member"]]).hexdigest())
                   for ref, _ in records]
        arguments = dict(workspace=str(self.root), branch="refs/heads/input-test",
                         expected_head=self.context.commit, base=deepcopy(self.index_ref),
                         seq=seq, actor="reporter", items=items, members=members, attachments=[])
        request_hash = hashlib.sha256(dump_json(dict(command="publish", arguments=arguments))).hexdigest()
        operation = dict(catalog=CATALOG, kind="operation", invocation="host", seq=seq,
                         actor="reporter", base=deepcopy(self.index_ref),
                         previous_head=self.context.commit, branch="refs/heads/input-test",
                         request_hash=request_hash, items=items, members=members, attachments=[])
        calls = self.calls + [entry["record"] for entry in items if entry["action"] == "call.put"]
        index = dict(catalog=CATALOG, kind="index", invocation="host", revision=seq,
                     previous=deepcopy(self.index_ref), calls=calls, returns=deepcopy(self.returns),
                     bindings=[], materializations=[], operations=self.operations + [operation_ref],
                     input=selected_input, children=[], attachments=[])
        files[operation_ref["member"]] = dump_json(operation)
        files["state/index.json"] = dump_json(index)
        store = GitStore(str(self.root), "refs/heads/input-test")
        candidate = store.prepare(self.context.commit, files, "host", seq, request_hash)
        # Keep the store alive for this prepared object's local ownership; no commit.
        self.prepared_store = store
        return operation, Context(str(self.root), candidate)

    def returned(self, status="result", input_ref="selected"):
        return dict(catalog=CATALOG, kind="return", invocation="host", dispatch="d1", status=status,
                    input=deepcopy(self.current_ref) if input_ref == "selected" else input_ref,
                    binding=None, materialization=None, attachments=[])


@unittest.skipIf(bool(SHAPE_MISSING), "shared K-shape dependencies not delivered: " + ", ".join(SHAPE_MISSING))
class InputShapeBoundaries(unittest.TestCase):
    """Pure U builder/result projection, not snapshot or transition joins."""

    def setUp(self):
        self.initial = json.loads((FIXTURES / "initial.json").read_text())

    def build(self, state="never"):
        value = self.initial
        return control.input_init(value["invocation"], value["owner_frame"], value["registrant"],
                                  value["execution"], state, local("evidence.md"))

    def invalid_result(self, value, code, field=None):
        with self.assertRaises(ProtocolError) as caught:
            control.validate_result_control(value)
        self.assertEqual(caught.exception.code, code)
        if field is not None:
            self.assertEqual(caught.exception.field, field)
        self.assertEqual(caught.exception.effects, "none")

    def request(self, disposition):
        return dict(id="r1", base=local("state/inputs/1.json", "state.input"),
                    source=local("evidence.md"), candidate=local("candidate.md"),
                    disposition=disposition, decision=None if disposition == "pending" else local("evidence.md"),
                    ack=dict(operation=local("state/operations/3.json", "state.operation"), item="i3")
                    if disposition in {"accepted", "rejected"} else None)

    def test_init_never_has_no_accepted_revision_or_material(self):
        value = self.build()
        self.assertEqual(value, self.initial)
        self.assertEqual(value["binding"], dict(state="never", revision=None, material=None))
        self.assertEqual(value["version"], 1)
        self.assertIsNone(value["previous"])
        self.assertEqual(value["requests"], [])
        self.assertEqual(value["barriers"], [])

    def test_init_unknown_is_explicit_and_not_defaulted_never(self):
        value = self.build("unknown")
        self.assertEqual(value["binding"], dict(state="unknown", revision=None, material=None))
        self.invalid_result(value, "PENDING", "input.binding")

    def test_init_does_not_accept_or_infer_a_state(self):
        for state in ("accepted", None, "", "NEVER"):
            with self.subTest(state=state), self.assertRaises(ProtocolError) as caught:
                self.build(state)
            self.assertEqual(caught.exception.code, "BASE")

    def test_init_copies_mutable_arguments(self):
        before = deepcopy(self.initial)
        value = self.build()
        value["registrant"]["actor"] = "changed"
        value["execution"]["state"] = "changed"
        value["attachments"][0]["ref"]["member"] = "changed"
        self.assertEqual(self.initial, before)

    def test_init_requires_structural_delegation_and_evidence(self):
        for field in ("delegation", "evidence"):
            with self.subTest(field=field):
                value = deepcopy(self.initial)
                evidence = local("evidence.md")
                if field == "delegation":
                    value["registrant"]["delegation"] = None
                else:
                    evidence["receivingrole"] = "data.json"
                with self.assertRaises(ProtocolError):
                    control.input_init("host", "owner", value["registrant"], value["execution"], "never", evidence)

    def test_unknown_execution_does_not_manufacture_actor_or_call(self):
        value = self.build()
        self.assertEqual(value["execution"], dict(actor=None, call=None, frame=None, state="unknown"))
        self.initial["execution"]["actor"] = "executor"
        with self.assertRaises(ProtocolError):
            self.build()

    def test_null_control_result_makes_no_state_claim(self):
        self.assertIsNone(control.validate_result_control(None))

    def test_known_never_result_does_not_demand_initial_acceptance(self):
        value = self.build()
        control.validate_result_control(value)
        self.assertEqual(value["binding"]["state"], "never")

    def test_pending_or_deferred_result_remains_held(self):
        for disposition in ("pending", "deferred"):
            with self.subTest(disposition=disposition):
                value = self.build()
                value["requests"] = [self.request(disposition)]
                self.invalid_result(value, "PENDING", "input.requests")

    def test_rejected_updates_permit_known_never_result_projection(self):
        value = self.build()
        value["requests"] = [self.request("rejected")]
        control.validate_result_control(value)
        self.assertEqual(value["binding"], dict(state="never", revision=None, material=None))

    def test_accepted_binding_permits_result_projection_only_without_barrier(self):
        value = self.build()
        value["binding"] = dict(state="accepted", revision=1, material=local("candidate.md"))
        value["requests"] = [self.request("accepted")]
        control.validate_result_control(value)
        value["barriers"] = [deepcopy(value["requests"][0]["ack"])]
        self.invalid_result(value, "PENDING", "input.barriers")

    def test_never_does_not_bypass_an_unreleased_barrier(self):
        value = self.build()
        value["barriers"] = [dict(operation=local("state/operations/3.json", "state.operation"), item="i3")]
        self.invalid_result(value, "PENDING", "input.barriers")

    def test_pure_result_check_is_read_only(self):
        value = self.build()
        before = deepcopy(value)
        control.validate_result_control(value)
        self.assertEqual(value, before)
        value["requests"] = [self.request("pending")]
        before = deepcopy(value)
        self.invalid_result(value, "PENDING")
        self.assertEqual(value, before)

    def test_malformed_or_proof_fields_cannot_enter_result_projection(self):
        for change in (lambda value: value.update(grant=True),
                       lambda value: value["binding"].update(revision=0),
                       lambda value: value.update(version=True)):
            value = self.build()
            change(value)
            self.invalid_result(value, "SHAPE")


@unittest.skipIf(bool(MISSING), "shared K dependencies not delivered: " + ", ".join(MISSING))
class InputTransitions(unittest.TestCase):
    def setUp(self):
        self.fixture = GitFixture(self)

    def valid(self, args):
        control.validate_transition(*args)

    def invalid(self, args, code=None):
        with self.assertRaises(ProtocolError) as caught:
            control.validate_transition(*args)
        if code:
            self.assertEqual(caught.exception.code, code)
        self.assertEqual(caught.exception.effects, "none")

    def test_lazy_null_return_is_not_never_and_no_initial_acceptance(self):
        f = self.fixture
        self.valid(f.start())
        control.validate_return(None, f.returned(input_ref=None), f.context, f.resolver)
        control.validate_return(f.current_ref, f.returned(), f.context, f.resolver)
        with self.assertRaises(ProtocolError):
            control.validate_return(f.current_ref, f.returned(input_ref=None), f.context, f.resolver)
        self.assertEqual(f.current["binding"], dict(state="never", revision=None, material=None))
        with self.assertRaises(ProtocolError):
            control.input_init("host", "owner", f.current["registrant"], f.current["execution"],
                               "accepted", local("evidence.md"))

    def test_init_unknown_is_preserved_and_result_blocked(self):
        f = self.fixture
        self.valid(f.start(state="unknown"))
        for status in ("checkpoint", "failed"):
            control.validate_return(f.current_ref, f.returned(status), f.context, f.resolver)
        with self.assertRaises(ProtocolError) as caught:
            control.validate_return(f.current_ref, f.returned(), f.context, f.resolver)
        self.assertEqual(caught.exception.code, "PENDING")
        f.request()
        with self.assertRaises(ProtocolError) as caught:
            control.input_decide(f.current, f.current_ref, "r1", "accepted", local("evidence.md"),
                                 local("state/operations/3.json", "state.operation"), "i3", f.context, f.resolver)
        self.assertEqual(caught.exception.code, "PENDING")

    def test_init_requires_evidence_and_correct_registrant(self):
        f = self.fixture
        args = f.start()
        for change, code in ((lambda a: a[2].update(attachments=[]), "SHAPE"),
                             (lambda a: a[3].update(actor="executor"), "JOIN")):
            mutated = list(deepcopy(args[:4])) + list(args[4:])
            change(mutated)
            # Keep the operation's item the supplied item.
            mutated[3]["items"][0] = mutated[2]
            self.invalid(tuple(mutated), code)

    def test_init_cannot_start_accepted(self):
        f = self.fixture
        def change(value):
            value["binding"] = dict(state="accepted", revision=1, material=local("candidate.md"))
        self.invalid(f.start(modify=change), "BASE")

    def test_carried_refs_are_pinned_and_old_local_does_not_move(self):
        f = self.fixture
        self.valid(f.start())
        initial_context = f.context
        value = f.successor()
        value["execution"]["state"] = "running"
        args = f.step(value, "input.focus")
        self.valid(args)
        self.assertEqual(value["registrant"]["delegation"]["fullcommit"], initial_context.commit)
        bad = f.successor()
        bad["registrant"]["delegation"] = local("evidence.md")
        self.invalid(f.step(bad, "input.focus"), "JOIN")

    def test_exact_predecessor_version_and_owner_cannot_change(self):
        f = self.fixture
        self.valid(f.start())
        original = deepcopy(f.current_ref)
        f.request()
        value = f.successor()
        value["previous"] = original
        self.invalid(f.step(value, "input.focus"), "BASE")

    def test_registrant_delegation_is_old_reporter_not_executor(self):
        f = self.fixture
        self.valid(f.start(execution="running"))
        value = control.input_delegate(f.current, f.current_ref, dict(actor="new-reporter",
                                       delegation=pin(local("evidence.md"), f.context)), f.context, f.resolver)
        self.valid(f.step(value, "input.delegate"))
        value = f.successor()
        value["execution"]["state"] = "boundary"
        self.valid(f.step(value, "input.focus", actor="new-reporter"))
        value = f.successor()
        self.invalid(f.step(value, "input.focus", actor="executor"), "JOIN")

    def test_delegate_cannot_rebind_owner_or_binding(self):
        f = self.fixture
        self.valid(f.start())
        value = f.successor()
        value["owner_frame"] = "nested"
        self.invalid(f.step(value, "input.delegate"), "JOIN")

    def test_request_replay_and_conflict_do_not_add_versions(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        request = f.current["requests"][0]
        args = (f.current, f.current_ref, "r1", request["base"], request["source"], request["candidate"], f.context, f.resolver)
        before_head, original_ref = f.git("rev-parse", "HEAD"), deepcopy(f.current_ref)
        original_bytes = f.resolver.read(original_ref).data
        replay = control.input_request(*args)
        self.assertEqual(replay, pin(f.current, f.context))
        self.assertEqual(replay["version"], f.current["version"])
        with self.assertRaises(ProtocolError) as caught:
            control.input_request(*args[:5], pin(local("other.md"), f.context), *args[6:])
        self.assertEqual(caught.exception.code, "REPLAY")
        self.assertEqual(f.git("rev-parse", "HEAD"), before_head)
        self.assertEqual(f.current_ref, original_ref)
        self.assertEqual(f.resolver.read(original_ref).data, original_bytes)
        self.invalid(f.step(f.successor(), "input.request", key="r1"), "REPLAY")

    def test_same_base_survives_focus_and_defer_versions(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        base_ref = deepcopy(f.current["requests"][0]["base"])
        self.valid(f.step(f.decision("deferred"), "input.decide", key="r1"))
        self.valid(f.step(f.successor(), "input.focus"))
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        self.assertEqual(f.current["binding"]["revision"], 1)
        self.assertEqual(f.current["requests"][0]["base"], base_ref)

    def test_reject_defer_dont_require_execution_owner_actor_or_boundary(self):
        f = self.fixture
        self.valid(f.start(execution="unknown"))
        f.request()
        self.valid(f.step(f.decision("deferred"), "input.decide", key="r1"))
        self.assertIsNone(f.current["requests"][0]["ack"])
        self.valid(f.step(f.decision("rejected"), "input.decide", key="r1"))
        self.assertEqual(f.current["barriers"], [])
        self.assertEqual(f.current["binding"]["state"], "never")
        control.validate_return(f.current_ref, f.returned(), f.context, f.resolver)

    def test_pending_and_deferred_hold_result_not_failure_or_checkpoint(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        for deferred in (False, True):
            if deferred:
                self.valid(f.step(f.decision("deferred"), "input.decide", key="r1"))
            for status in ("checkpoint", "failed"):
                control.validate_return(f.current_ref, f.returned(status), f.context, f.resolver)
            with self.assertRaises(ProtocolError):
                control.validate_return(f.current_ref, f.returned(), f.context, f.resolver)

    def test_accepting_same_candidate_in_new_request_advances_and_keeps_barriers(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        first_material = deepcopy(f.current["binding"]["material"])
        first_event = pin(f.current["barriers"][0], f.context)
        f.request("r2", candidate=first_material)
        self.valid(f.step(f.decision(request_id="r2"), "input.decide", key="r2"))
        self.assertEqual(f.current["binding"]["revision"], 2)
        self.assertEqual(f.current["binding"]["material"], first_material)
        self.assertEqual(f.current["barriers"][0], first_event)
        self.assertEqual(len(f.current["barriers"]), 2)

    def test_two_requests_same_base_cannot_both_accept(self):
        f = self.fixture
        self.valid(f.start())
        old_base = deepcopy(f.current_ref)
        f.request()
        f.request("r2", base=old_base)
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        self.invalid(f.step(f.decision(request_id="r2"), "input.decide", key="r2"), "BASE")

    def test_accept_requires_owner_frame_and_boundary(self):
        f = self.fixture
        self.valid(f.start(execution="running"))
        f.request()
        self.invalid(f.step(f.decision(), "input.decide", key="r1"), "PENDING")

    def test_focus_foreign_or_unregistered_call_is_not_owner(self):
        f = self.fixture
        self.valid(f.start())
        value = f.successor()
        value["execution"]["call"] = local("state/calls/foreign.json", "state.call")
        self.invalid(f.step(value, "input.focus", extra={"state/calls/foreign.json": f.call(invocation="other")}), "JOIN")

    def test_accept_local_publication_ack_barrier_and_material_are_exact(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        value = f.decision()
        value["requests"][0]["ack"]["item"] = "different"
        self.invalid(f.step(value, "input.decide", key="r1"), "JOIN")

    def test_final_replay_is_historical_and_rewrite_is_conflict(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision("rejected"), "input.decide", key="r1"))
        before_head, original_ref = f.git("rev-parse", "HEAD"), deepcopy(f.current_ref)
        original_bytes = f.resolver.read(original_ref).data
        replay = control.input_decide(f.current, f.current_ref, "r1", "rejected",
                                     f.current["requests"][0]["decision"], local("state/operations/4.json", "state.operation"),
                                     "i4", f.context, f.resolver)
        self.assertEqual(replay, pin(f.current, f.context))
        self.assertEqual(replay["version"], f.current["version"])
        self.assertEqual(replay["requests"][0]["ack"], pin(f.current["requests"][0]["ack"], f.context))
        with self.assertRaises(ProtocolError) as caught:
            control.input_decide(f.current, f.current_ref, "r1", "accepted", local("evidence.md"),
                                 local("state/operations/4.json", "state.operation"), "i4", f.context, f.resolver)
        self.assertEqual(caught.exception.code, "REPLAY")
        self.assertEqual(f.git("rev-parse", "HEAD"), before_head)
        self.assertEqual(f.current_ref, original_ref)
        self.assertEqual(f.resolver.read(original_ref).data, original_bytes)
        self.invalid(f.step(f.successor(), "input.decide", key="r1"), "REPLAY")

    def test_accepted_replay_keeps_revision_barrier_and_original_ack(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        before_head, original_ref = f.git("rev-parse", "HEAD"), deepcopy(f.current_ref)
        original_bytes = f.resolver.read(original_ref).data
        replay = control.input_decide(f.current, original_ref, "r1", "accepted",
                                     f.current["requests"][0]["decision"],
                                     local("state/operations/4.json", "state.operation"), "i4",
                                     f.context, f.resolver)
        self.assertEqual(replay, pin(f.current, f.context))
        self.assertEqual(replay["binding"]["revision"], 1)
        self.assertEqual(len(replay["barriers"]), 1)
        self.assertEqual(replay["requests"][0]["ack"]["item"], "i3")
        self.assertEqual(f.git("rev-parse", "HEAD"), before_head)
        self.assertEqual(f.resolver.read(original_ref).data, original_bytes)
        self.invalid(f.step(f.successor(), "input.decide", key="r1"), "REPLAY")

    def test_accept_and_ack_resolve_in_real_prepared_candidate_before_publication(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        before_head = f.git("rev-parse", "HEAD")
        args = f.step(f.decision(), "input.decide", key="r1", prepared=True)
        self.assertNotEqual(f.context.commit, before_head)
        self.assertEqual(f.git("rev-parse", "HEAD"), before_head)
        self.assertFalse((f.root / f.current_ref["member"]).exists())
        self.valid(args)
        event = pin(f.current["requests"][0]["ack"], f.context)
        self.assertEqual(event, pin(f.current["barriers"][0], f.context))
        historical = control.read_ack(event, f.context, f.resolver)
        self.assertEqual(historical, pin(f.current, f.context))
        self.assertEqual(historical["binding"]["material"], historical["requests"][0]["candidate"])
        self.assertEqual(f.git("rev-parse", "HEAD"), before_head)

    def test_release_is_one_specified_event_and_late_ack_stays_historical(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        first_event = pin(f.current["barriers"][0], f.context)
        historical = control.read_ack(first_event, f.context, f.resolver)
        self.assertEqual(historical["binding"]["revision"], 1)
        f.request("r2", candidate=deepcopy(f.current["binding"]["material"]))
        self.valid(f.step(f.decision(request_id="r2"), "input.decide", key="r2"))
        value = control.input_release(f.current, f.current_ref, first_event, pin(local("evidence.md"), f.context),
                                      f.context, f.resolver)
        self.valid(f.step(value, "input.release", subject=first_event["operation"], key=first_event["item"]))
        self.assertEqual(len(f.current["barriers"]), 1)
        self.assertEqual(control.read_ack(first_event, f.context, f.resolver)["binding"]["revision"], 1)
        self.assertEqual(f.current["binding"]["revision"], 2)
        with self.assertRaises(ProtocolError):
            control.validate_return(f.current_ref, f.returned(), f.context, f.resolver)

    def test_no_evidence_cannot_release_barrier(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        event = pin(f.current["barriers"][0], f.context)
        value = f.successor()
        value["barriers"] = []
        self.invalid(f.step(value, "input.release", subject=event["operation"], key=event["item"], evidence=False), "SHAPE")

    def test_same_bundle_close_order_blocks_input_after_close(self):
        f = self.fixture
        self.valid(f.start())
        close = dict(id="close", action="host.close", series=None, key=None,
                     subject=local("state/returns/final.json", "state.return"), record=None, cuts=[], attachments=[])
        self.invalid(f.step(f.successor(), "input.focus", before=[close],
                            extra={"state/returns/final.json": f.returned("failed")}), "TERMINAL")

    def test_previous_terminal_blocks_new_input(self):
        f = self.fixture
        self.valid(f.start())
        terminal = f.returned("failed")
        f.returns = [local("state/returns/final.json", "state.return")]
        self.valid(f.step(f.successor(), "input.focus", extra={"state/returns/final.json": terminal}))
        self.invalid(f.step(f.successor(), "input.focus"), "TERMINAL")

    def test_context_is_required_even_when_everything_else_matches(self):
        f = self.fixture
        args = f.start()
        self.invalid((*args[:4], None, args[5]), "BASE")

    def test_builders_preserve_input_and_derive_acceptance_without_publishing(self):
        f = self.fixture
        self.valid(f.start())
        old = deepcopy(f.current)
        value = control.input_request(f.current, f.current_ref, "r1", f.current_ref,
                                      pin(local("evidence.md"), f.context), pin(local("candidate.md"), f.context), f.context, f.resolver)
        self.assertEqual(f.current, old)
        self.valid(f.step(value, "input.request", key="r1"))
        value = control.input_decide(f.current, f.current_ref, "r1", "accepted", pin(local("evidence.md"), f.context),
                                     local("state/operations/3.json", "state.operation"), "i3", f.context, f.resolver)
        self.assertEqual(value["binding"]["revision"], 1)
        self.valid(f.step(value, "input.decide", key="r1"))

    def test_unlisted_fields_cannot_change_during_focus(self):
        changes = {
            "owner": lambda value: value.update(owner_frame="nested"),
            "version": lambda value: value.update(version=value["version"] + 1),
            "invocation": lambda value: value.update(invocation="other"),
            "registrant": lambda value: value["registrant"].update(actor="someone-else"),
            "binding": lambda value: value["binding"].update(state="unknown"),
        }
        for name, change in changes.items():
            with self.subTest(name=name):
                f = GitFixture(self)
                self.valid(f.start())
                value = f.successor()
                change(value)
                self.invalid(f.step(value, "input.focus"))

    def test_equal_bytes_other_input_ref_is_not_selected_predecessor(self):
        f = self.fixture
        self.valid(f.start())
        value = f.successor()
        value["previous"] = local("state/inputs/clone.json", "state.input")
        self.invalid(f.step(value, "input.focus", extra={"state/inputs/clone.json": deepcopy(f.current)}), "BASE")

    def test_request_identity_and_older_requests_are_immutable(self):
        for field in ("id", "base", "source", "candidate", "delete"):
            with self.subTest(field=field):
                f = GitFixture(self)
                self.valid(f.start())
                f.request()
                value = f.decision("rejected")
                request = value["requests"][0]
                if field == "id":
                    request[field] = "renamed"
                elif field == "base":
                    request[field] = deepcopy(f.current_ref)
                elif field in {"source", "candidate"}:
                    request[field] = pin(local("other.md"), f.context)
                else:
                    value["requests"] = []
                self.invalid(f.step(value, "input.decide", key="r1"), "JOIN")

    def test_accept_contrasts_revision_material_ack_and_barriers(self):
        changes = {
            "revision": lambda value: value["binding"].update(revision=2),
            "material": lambda value: value["binding"].update(material=local("other.md")),
            "ack-null": lambda value: value["requests"][0].update(ack=None),
            "ack-foreign": lambda value: value["requests"][0]["ack"].update(item="other"),
            "barrier-missing": lambda value: value.update(barriers=[]),
            "barrier-extra": lambda value: value["barriers"].append(dict(operation=local("state/operations/3.json", "state.operation"), item="other")),
        }
        for name, change in changes.items():
            with self.subTest(name=name):
                f = GitFixture(self)
                self.valid(f.start())
                f.request()
                value = f.decision()
                change(value)
                self.invalid(f.step(value, "input.decide", key="r1"))

    def test_nested_frame_cannot_accept_but_can_reject(self):
        f = self.fixture
        self.valid(f.start(modify=lambda value: value["execution"].update(frame="nested")))
        f.request()
        self.invalid(f.step(f.decision(), "input.decide", key="r1"), "PENDING")
        other = GitFixture(self)
        self.valid(other.start(execution="running", modify=lambda value: value["execution"].update(frame="nested")))
        other.request()
        self.valid(other.step(other.decision("rejected"), "input.decide", key="r1"))

    def test_focus_registered_foreign_invocation_is_rejected(self):
        f = self.fixture
        self.valid(f.start())
        value = f.successor()
        ref = local("state/calls/foreign.json", "state.call")
        value["execution"]["call"] = ref
        self.invalid(f.step(value, "input.focus", call_put=ref,
                            extra={ref["member"]: f.call(dispatch="d2", invocation="other")}), "JOIN")

    def test_accept_cannot_use_an_old_registered_dispatch(self):
        f = self.fixture
        self.valid(f.start())
        f.checkpoint_request()
        new_call = local("state/calls/c2.json", "state.call")
        # §4 makes c1 stale only AFTER the c2 put, not before a future put (F1).
        earlier = bundle_item("earlier-call", "call.put", new_call)
        self.invalid(f.step(f.decision(), "input.decide", key="r1", before=[earlier],
                            extra={new_call["member"]: f.resumed_call()}), "JOIN")

    def test_release_cannot_erase_two_barriers_at_once(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        f.request("r2", candidate=deepcopy(f.current["binding"]["material"]))
        self.valid(f.step(f.decision(request_id="r2"), "input.decide", key="r2"))
        event = pin(f.current["barriers"][0], f.context)
        value = f.successor()
        value["barriers"] = []
        self.invalid(f.step(value, "input.release", subject=event["operation"], key=event["item"]), "JOIN")

    def test_wrong_release_event_cannot_clear_the_matching_barrier(self):
        f = self.fixture
        self.valid(f.start())
        f.request()
        self.valid(f.step(f.decision(), "input.decide", key="r1"))
        event = pin(f.current["barriers"][0], f.context)
        value = f.successor()
        value["barriers"] = []
        self.invalid(f.step(value, "input.release", subject=event["operation"], key="other"), "BASE")

    def test_return_cannot_select_an_older_input_revision(self):
        f = self.fixture
        self.valid(f.start())
        old_ref = deepcopy(f.current_ref)
        self.valid(f.step(f.successor(), "input.focus"))
        with self.assertRaises(ProtocolError) as caught:
            control.validate_return(f.current_ref, f.returned(input_ref=old_ref), f.context, f.resolver)
        self.assertEqual(caught.exception.code, "JOIN")


@unittest.skipIf(bool(MISSING), "shared K dependencies not delivered: " + ", ".join(MISSING))
class InputOrderedBundles(unittest.TestCase):
    """§4 ordered prestates versus §5 current call; final Ref joins stay forward.

    Fixed source contrasts, not an oracle copied from _selected. K prepares real
    unpublished objects; full graph/semantic authority/CAS remain out of scope.
    """

    def setUp(self):
        self.f = GitFixture(self)
        initial = self.f.start()
        self.assertEqual([item["action"] for item in initial[3]["items"]],
                         ["input.init", "call.put"])
        control.validate_transition(*initial)  # Initial Call forward locator remains legal.
        self.f.checkpoint_request()
        self.evidence = pin(local("evidence.md"), self.f.context)

    def successor(self, previous, previous_ref):
        value = deepcopy(previous)
        value.update(version=previous["version"] + 1, previous=deepcopy(previous_ref))
        return value

    def accepted(self, previous, previous_ref, identity, request_id="r1"):
        value = self.successor(previous, previous_ref)
        request = next(request for request in value["requests"] if request["id"] == request_id)
        event = dict(operation=local(f"state/operations/{self.f.seq + 1}.json", "state.operation"),
                     item=identity)
        request.update(disposition="accepted", decision=deepcopy(self.evidence), ack=event)
        value["binding"] = dict(state="accepted", material=deepcopy(request["candidate"]),
                                revision=1 if previous["binding"]["state"] == "never"
                                else previous["binding"]["revision"] + 1)
        value["barriers"].append(deepcopy(event))
        return value

    def prepare(self, items, records, selected_input):
        f = self.f
        original = f.resolver.read(f.current_ref).data
        operation, context = f.prepare_bundle(items, records, selected_input)
        self.assertNotEqual(context.commit, f.context.commit)
        self.assertEqual(f.git("rev-parse", "HEAD"), f.context.commit)
        for ref, _ in records:
            self.assertFalse((f.root / ref["member"]).exists())
        self.assertEqual(f.resolver.read(f.current_ref).data, original)
        def unchanged_snapshot():
            self.assertEqual(f.git("rev-parse", "HEAD"), f.context.commit)
            self.assertEqual(f.resolver.read(f.current_ref).data, original)
        self.addCleanup(unchanged_snapshot)
        return operation, context

    def ordered(self, names):
        """Construct the named order; each test states its own source expectation."""
        f = self.f
        old, previous_ref = pin(f.current, f.context), deepcopy(f.current_ref)
        c2 = local("state/calls/c2.json", "state.call")
        items, records, transitions = [], [], []
        for name in names:
            if name == "put":
                items.append(bundle_item("put-c2", "call.put", c2))
                continue
            ref = local(f"state/inputs/ordered-{name}.json", "state.input")
            if name == "focus":
                new = self.successor(old, previous_ref)
                new["execution"]["call"] = deepcopy(c2)
                item = bundle_item("focus-c2", "input.focus", ref, previous_ref)
            else:
                self.assertEqual(name, "accept")
                new = self.accepted(old, previous_ref, "accept-one")
                item = bundle_item("accept-one", "input.decide", ref, previous_ref, "r1", self.evidence)
            items.append(item)
            records.append((ref, new))
            transitions.append((old, new, item))
            old, previous_ref = new, ref
        records.append((c2, f.resumed_call()))
        operation, context = self.prepare(items, records, previous_ref)
        return transitions, operation, context

    def assert_transition_error(self, transition, operation, context, field):
        with self.assertRaises(ProtocolError) as caught:
            control.validate_transition(*transition, operation, context, self.f.resolver)
        self.assertEqual((caught.exception.code, caught.exception.field, caught.exception.effects),
                         ("JOIN", field, "none"))

    def test_accept_c1_before_later_resumed_call_uses_c1_prestate(self):
        transitions, operation, context = self.ordered(["accept", "put"])
        control.validate_transition(*transitions[0], operation, context, self.f.resolver)

    def test_future_focus_resolves_but_does_not_make_c2_current_for_accept(self):
        transitions, operation, context = self.ordered(["focus", "accept", "put"])
        control.validate_transition(*transitions[0], operation, context, self.f.resolver)
        self.assert_transition_error(transitions[1], operation, context, "execution.call")

    def test_earlier_resumed_call_makes_unfocused_c1_stale(self):
        transitions, operation, context = self.ordered(["put", "accept"])
        self.assert_transition_error(transitions[0], operation, context, "execution.call")

    def test_earlier_resumed_call_then_focus_c2_permits_accept(self):
        transitions, operation, context = self.ordered(["put", "focus", "accept"])
        for transition in transitions:
            control.validate_transition(*transition, operation, context, self.f.resolver)

    def test_forward_focus_then_registration_before_accept_permits_accept(self):
        transitions, operation, context = self.ordered(["focus", "put", "accept"])
        for transition in transitions:
            control.validate_transition(*transition, operation, context, self.f.resolver)

    def test_initial_forward_call_only_becomes_current_after_its_put(self):
        for put_before_accept in (True, False):
            with self.subTest(put_before_accept=put_before_accept):
                f = GitFixture(self)
                self.f = f
                base_operation_ref = local("state/operations/1.json", "state.operation")
                base_operation = dict(catalog=CATALOG, kind="operation", invocation="host",
                                      seq=1, actor="reporter", base=None, previous_head=None,
                                      branch="refs/heads/input-test", request_hash="0" * 64,
                                      items=[bundle_item("init-index", "index.init")],
                                      members=[], attachments=[])
                base_index = dict(catalog=CATALOG, kind="index", invocation="host", revision=1,
                                  previous=None, calls=[], returns=[], bindings=[], materializations=[],
                                  operations=[base_operation_ref], input=None, children=[], attachments=[])
                f.context = f.commit({"state/index.json": base_index,
                                      base_operation_ref["member"]: base_operation,
                                      "evidence.md": b"Opaque decision evidence, not an actual grant.",
                                      "candidate.md": b"complete initial candidate is a semantic stipulation"})
                f.seq = 1
                f.index_ref = pin(local("state/index.json", "state.index"), f.context)
                f.operations = pin([base_operation_ref], f.context)
                self.evidence = pin(local("evidence.md"), f.context)
                refs = [local(f"state/inputs/initial-{number}.json", "state.input") for number in range(3)]
                a = f.initial()
                b = self.successor(a, refs[0])
                b["requests"].append(dict(id="r1", base=refs[0], source=self.evidence,
                                          candidate=pin(local("candidate.md"), f.context),
                                          disposition="pending", decision=None, ack=None))
                c = self.accepted(b, refs[1], "accept-first")
                c1 = local("state/calls/c1.json", "state.call")
                init = bundle_item("init-input", "input.init", refs[0], evidence=self.evidence)
                request = bundle_item("request-first", "input.request", refs[1], refs[0], "r1")
                accept = bundle_item("accept-first", "input.decide", refs[2], refs[1], "r1", self.evidence)
                put = bundle_item("put-first", "call.put", c1)
                items = [init, put, request, accept] if put_before_accept else [init, request, accept, put]
                operation, context = f.prepare_bundle(items, list(zip(refs, [a, b, c])) + [(c1, f.call())], refs[-1])
                control.validate_transition(None, a, init, operation, context, f.resolver)
                control.validate_transition(a, b, request, operation, context, f.resolver)
                if put_before_accept:
                    control.validate_transition(b, c, accept, operation, context, f.resolver)
                else:
                    self.assert_transition_error((b, c, accept), operation, context, "execution.call")
                self.assertEqual(f.git("rev-parse", "HEAD"), f.context.commit)
                self.assertNotEqual(context.commit, f.context.commit)
                self.assertFalse((f.root / refs[-1]["member"]).exists())

    def test_ordered_call_fix_does_not_allow_unlisted_owner_change(self):
        f = self.f
        ref = local("state/inputs/bad-owner.json", "state.input")
        new = self.accepted(pin(f.current, f.context), f.current_ref, "accept-one")
        new["owner_frame"] = "nested"
        selected = bundle_item("accept-one", "input.decide", ref, f.current_ref, "r1", self.evidence)
        operation, context = self.prepare([selected], [(ref, new)], ref)
        self.assert_transition_error((f.current, new, selected), operation, context, "owner_frame")

    def test_five_input_items_keep_exact_ack_history_and_replay_after_release(self):
        f = self.f
        refs = [local(f"state/inputs/history-{number}.json", "state.input") for number in range(5)]
        a = self.accepted(pin(f.current, f.context), f.current_ref, "accept-one")
        b = self.successor(a, refs[0])
        b["requests"].append(dict(id="r2", base=deepcopy(refs[0]), source=self.evidence,
                                  candidate=deepcopy(a["binding"]["material"]), disposition="pending",
                                  decision=None, ack=None))
        c = self.accepted(b, refs[1], "accept-two", "r2")
        first_event, second_event = deepcopy(c["barriers"])
        d = self.successor(c, refs[2])
        d["barriers"].remove(first_event)
        e = self.successor(d, refs[3])
        e["barriers"].remove(second_event)
        items = [bundle_item("accept-one", "input.decide", refs[0], f.current_ref, "r1", self.evidence),
                 bundle_item("request-two", "input.request", refs[1], refs[0], "r2"),
                 bundle_item("accept-two", "input.decide", refs[2], refs[1], "r2", self.evidence),
                 bundle_item("release-one", "input.release", refs[3], first_event["operation"],
                             first_event["item"], self.evidence),
                 bundle_item("release-two", "input.release", refs[4], second_event["operation"],
                             second_event["item"], self.evidence)]
        values = [a, b, c, d, e]
        operation, context = self.prepare(items, list(zip(refs, values)), refs[-1])
        old = f.current
        for new, selected in zip(values, items):
            control.validate_transition(old, new, selected, operation, context, f.resolver)
            old = new
        historical_bytes = f.resolver.read(refs[0], context).data
        first = control.read_ack(first_event, context, f.resolver)
        second = control.read_ack(second_event, context, f.resolver)
        self.assertEqual(first, pin(a, context))
        self.assertEqual(second, pin(c, context))
        self.assertEqual((first["binding"]["revision"], len(first["barriers"])), (1, 1))
        self.assertEqual((second["binding"]["revision"], len(second["barriers"])), (2, 2))
        self.assertEqual((e["binding"]["revision"], e["barriers"]), (2, []))
        control.validate_return(refs[-1], f.returned(input_ref=refs[-1]), context, f.resolver)
        with self.assertRaises(ProtocolError) as caught:
            control.validate_return(refs[-1], f.returned(input_ref=refs[0]), context, f.resolver)
        self.assertEqual((caught.exception.code, caught.exception.field), ("JOIN", "input"))
        replay = control.input_decide(e, refs[-1], "r1", "accepted", self.evidence,
                                     local("state/operations/4.json", "state.operation"), "later-ack",
                                     context, f.resolver)
        self.assertEqual(replay, pin(e, context))
        self.assertEqual(replay["requests"][0]["ack"], pin(first_event, context))
        self.assertEqual(f.resolver.read(refs[0], context).data, historical_bytes)
        self.assertEqual(f.git("rev-parse", "HEAD"), f.context.commit)


if __name__ == "__main__":
    unittest.main()
