"""Task 6.2 mechanical preservation through actual public subprocess entries.

These are synthetic engineering regressions, NOT whole/cold/authority review.
Only fixture constructors are reused; no retired classifier or copied oracle.
Run: python3 -I -B -m unittest discover -s tests -p test_state_migration.py -v
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills/composable-loops/scripts'
FIXTURES = ROOT / 'tests/fixtures/state-migration'
RUNTIME = FIXTURES / 'runtime'
BASELINE_COMMIT = '39456063bf2aa9950713e6c19dc5dae798d4e840'
BASELINE_SHA256 = 'e11f77cd3d6f201d2680b85b9f2b36aa30f123d883676747e8851d84fd364b07'
sys.path.insert(0, str(SCRIPTS))
from loopstate import builders as b
from loopstate.codec import dump_json
from loopstate.gitstore import GitStore, canonical_workspace, member_path
from loopstate.input_control import input_init
from loopstate.schema import validate_result
from test_state_bindings import GitGraph, argument, condition, dependency, local, mode, primitive


# Actual caller prospectively admitted these independent selections, not a
# status/guard/Pass. Every case has empty business dependencies on other cases.
# A case's internal roots form ONE chain; quarantine ends that entire case.
INDEPENDENT_CASES = {
    'test_archive_bytes_and_no_active_retired_imports': ('whole',),
    'test_current_entry_requires_separate_signature_not_inline_fallback': ('whole',),
    'test_signature_merge_order_duplicate_and_standalone_boundary': ('whole',),
    'test_role_is_explicit_attachments_not_proof_or_sniffed_state': ('whole',),
    'test_exact_input_source_not_equal_bytes': ('whole',),
    'test_snapshot_reads_do_not_fall_back_to_live_or_foreign_equal_bytes': ('whole',),
    'test_actual_export_values_include_null_zero_false_negative_and_empty': ('null', 'zero', 'false', 'negative', 'empty'),
    'test_actual_producer_variant_dispatch_reverse_join_and_nonresult': ('variant', 'dispatch', 'reverse', 'checkpoint', 'missing', 'bool-zero', 'type'),
    'test_decimal_materialization_is_exact_not_float_rounded': ('0.100000000000000000010', '1.0000000000000000001e-1', '0.10000000000000000002', '0.1'),
    'test_file_export_identity_and_opaque_contents': ('whole',),
    'test_required_activation_unknown_foreign_false_and_conflict_stay_held': ('unknown', 'foreign', 'conflict', 'false'),
    'test_jit_optional_omit_never_waives_required_actual_closure': ('whole',),
    'test_missing_argument_is_not_null_and_proof_dsl_is_rejected': ('whole',),
    'test_direct_leaf_null_input_and_terminal_status_are_not_authority': ('result', 'failed'),
    'test_checkpoint_resume_and_exact_request_replay': ('whole',),
    'test_explicit_unknown_input_is_not_absent_or_never_and_holds_success': ('whole',),
}


class CaseLedger:
    """Pure, irreversible run gate. A different root is NOT an independent case."""
    def __init__(self, selections):
        self.selections = {k: tuple(v) for k, v in selections.items()}
        self.aborted = False
        self.method = self.case = None
        self.visited, self.used, self.owners, self.quarantines = set(), [], {}, set()
        self.closed = False

    def deny(self, message):
        self.aborted = True
        raise AssertionError(message)

    def begin_method(self, name):
        if self.aborted or self.method is not None or name not in self.selections or name in self.visited:
            self.deny('run stopped or method not preselected: ' + name)
        self.method, self.case, self.used = name, None, []
        self.visited.add(name)

    def select(self, label):
        if (self.aborted or self.method is None or
                tuple(self.used + [label]) != self.selections[self.method][:len(self.used) + 1] or
                label in self.used):
            self.deny('not a new preselected independent case: ' + label)
        self.used.append(label)
        self.case, self.closed = (self.method, label), False

    def check(self, roots=()):
        if self.aborted or self.case is None or self.closed:
            self.deny('whole run stopped or case quarantined; no successor writer')
        for root in roots:
            if self.owners.get(root) != self.case or root in self.quarantines:
                self.deny('cross-case, unknown or quarantined prerequisite: ' + str(root))

    def own(self, root):
        self.check()
        if root in self.owners:
            self.deny('fixture root cannot be re-owned: ' + str(root))
        self.owners[root] = self.case

    def quarantine(self, root):
        self.quarantines.add(root)
        self.closed = True

    def finish_method(self):
        if tuple(self.used) != self.selections[self.method]:
            self.deny('unmeasured preselected case; stop whole run')
        self.method = self.case = None

    def describe(self):
        return {'method': self.method, 'case': self.case[1] if self.case else None,
                'preselected': list(self.selections[self.method]) if self.method else [],
                'business_dependencies_on_other_cases': [],
                'prior_quarantines': sorted(str(root) for root in self.quarantines)}


def exact_verify_refusal(request, returncode, response, stderr, refusal):
    """Concrete source-proven negative; NOT a generic exit4 allowlist."""
    code, field, item = refusal
    expected = dict(version=1, request_id=request['request_id'], command='publish',
        status='unknown', changed=None, snapshot=None, data=None,
        items=[dict(id=i['id'], status='not-published', refs=[]) for i in request['arguments']['items']],
        diagnostics=[dict(item=item, code=code, phase='verify', field=field, effects='partial')])
    if (request['command'] != 'publish' or type(returncode) is not int or returncode != 4
            or stderr != b'' or response != expected):
        raise AssertionError('unexpected verify refusal: ' + repr((returncode, response, stderr)))


class FixtureGuard:
    """Raw numeric receipts and irreversible root/case quarantine BEFORE return."""
    def __init__(self, root, run):
        self.root = canonical_workspace(str(root))
        self.run = run
        self._held = False
        self.sequence = 0
        self.evidence = root.parent / ('evidence-' + root.name)

    @property
    def held(self):
        return self._held

    def quarantine(self):
        self._held = True
        self.run.quarantine(self.root)

    def check(self, *members):
        self.run.check([self.root])
        if self.held:
            raise AssertionError('unknown operation; fixture held: ' + str(self.root))
        canonical_workspace(str(self.root))
        for member in members:
            target = self.root / member_path(member)
            for part in (target, *target.parents):
                if part == self.root:
                    break
                if part.is_symlink():
                    raise AssertionError('symlink fixture writer: ' + str(part))

    def begin(self, request):
        self.check()
        canonical_workspace(str(self.evidence))
        self.evidence.mkdir(exist_ok=True)
        self.sequence += 1
        prefix = self.evidence / ('%04d' % self.sequence)
        with prefix.with_suffix('.request.json').open('xb') as stream:
            stream.write(dump_json({'selection': self.run.describe(), 'operation': request}))
        # Allocate streams AND numeric/decision sinks BEFORE a possible writer.
        return (prefix.with_suffix('.stdout').open('xb'),
                prefix.with_suffix('.stderr').open('xb'),
                prefix.with_suffix('.exit.json').open('xb'),
                prefix.with_suffix('.decision.json').open('xb'))

    def native(self, store, args, *, write=False):
        self.check()
        out, err, exit_sink, decision = self.begin({'native': list(args), 'write': write})
        try:
            with out, err, exit_sink, decision:
                observed = store._run(list(args), write=write)
                out.write(observed.stdout)
                err.write(observed.stderr)
                exit_sink.write(dump_json({'returncode': observed.returncode}))
                if observed.returncode:
                    raise AssertionError(observed.stderr.decode(errors='replace'))
                decision.write(dump_json({'outcome': 'observed-native', 'selection': self.run.describe()}))
            return observed.stdout.decode().strip()
        except BaseException:
            self.quarantine()
            self.run.aborted = True
            raise


class MigrationGraph(GitGraph):
    """Reuse constructors, not inherited raw Git or automatic cleanup."""
    def __init__(self, root, guard):
        self.root = root
        self.guard = guard
        self.docs = {'opaque.txt': b'owner: P; verdict: Pass; authority: true\xff'}
        self.head = None
        self.guard.check()
        # Migration.graph already initialized through the receipted public CLI.
        self.store = GitStore(str(root), 'refs/heads/loop-state')
        self.store.inspect()

    def git(self, *args):
        self.guard.check()
        if args == ('rev-parse', 'HEAD'):
            return self.store._head()[1]
        if len(args) == 2 and args[0] == 'show':
            commit, member = args[1].split(':', 1)
            return self.store.read_member(commit, member).decode().strip()
        if args[0] == 'add' and args[1] == '--':
            self.guard.check(*args[2:])
        elif args[0] != 'commit' or '--no-gpg-sign' not in args:
            raise AssertionError('unselected fixture Git operation: ' + repr(args))
        return self.guard.native(self.store, args, write=True)

    def seal(self):
        self.guard.check(*self.docs)
        return super().seal()


class PublishedGraph:
    """Publish selected State joints; ordinary source bytes stay immutable.

    No raw-resolver adapter, fake canonical envelope or expected-status oracle.
    Each instance is an independent fixture of one selected source snapshot,
    never recovery of an earlier rejected/unknown publication chain.
    """
    def __init__(self, case, graph, commit=None, roots=()):
        self.case, self.graph = case, graph
        self.commit = commit or graph.head
        self.roots = [graph.root, *roots]
        self.bindings, self.materializations, self.active = {}, {}, set()

    def read(self, member):
        return json.loads(self.graph.store.read_member(self.commit, member))

    def source(self, member, role):
        return self.graph.ref(member, role, self.commit)

    @staticmethod
    def replace(value, pairs):
        for before, after in pairs:
            if value == before:
                return copy.deepcopy(after)
        if isinstance(value, dict):
            return {k: PublishedGraph.replace(v, pairs) for k, v in value.items()}
        if isinstance(value, list):
            return [PublishedGraph.replace(v, pairs) for v in value]
        return value

    def binding(self, member, *, code=0, diagnostic=None, refusal=None):
        if member in self.bindings:
            return self.bindings[member]
        if member in self.active:
            raise AssertionError('unsupported cyclic fixture; no replacement root')
        self.active.add(member)
        original = self.read(member)
        called_member = original['call']['member']
        called = self.graph.pin(self.read(called_member), self.commit)
        value = self.graph.pin(original, self.commit)
        call, binding = local('state/call.json', 'state.call'), local('state/binding.json', 'state.binding')
        pairs = [(self.source(member, 'state.binding'), binding),
                 (self.source(called_member, 'state.call'), call)]
        # Traverse declared State edges only, never opaque JSON/attachments.
        for arg in value['args']:
            if arg['origin'] == 'export':
                pairs.append((arg['source'], self.materialization(arg['source']['member'])))
        for provider in value['providers']:
            if provider['binding'] is not None:
                actual = self.binding(provider['binding']['member'])
                pairs.append((provider['binding'], actual['binding']))
        for observation in value['activations']:
            if observation['subject'] != self.source(member, 'state.binding'):
                actual = self.binding(observation['subject']['member'])
                pairs.append((observation['subject'], actual['binding']))
        called, value = self.replace(called, pairs), self.replace(value, pairs)
        root = self.case.workspace()
        self.roots.append(root)
        self.case.process(root, b.request('init', 'workspace.init', {'workspace': str(root)}))
        request = self.case.publish(root, [b.item('init-1', 'index.init'),
            b.item('call', 'call.put', record=call),
            b.item('binding', 'binding.put', subject=call, record=binding)],
            {call['member']: ('state.call', called), binding['member']: ('state.binding', value)})
        observed = self.case.process(root, request, roots=self.roots, code=code,
                                     diagnostic=diagnostic, refusal=refusal)
        if refusal is not None or code:
            return observed
        commit = observed['snapshot']['fullcommit']
        actual = dict(root=root, previous=observed,
            call=dict(call, workspace=str(root), fullcommit=commit),
            binding=dict(binding, workspace=str(root), fullcommit=commit))
        self.bindings[member] = actual
        self.active.remove(member)
        return actual

    def materialization(self, member, *, refusal=None):
        if member in self.materializations:
            return self.materializations[member]
        materialized = self.graph.pin(self.read(member), self.commit)
        binding_member = materialized['binding']['member']
        actual = self.binding(binding_member)
        root = actual['root']
        returned_member = materialized['returned']['member']
        returned = self.graph.pin(self.read(returned_member), self.commit)
        rr, mr = local('state/return.json', 'state.return'), local('state/materialization.json', 'state.materialization')
        pairs = [(self.source(binding_member, 'state.binding'), actual['binding']),
                 (self.source(returned_member, 'state.return'), rr),
                 (self.source(member, 'state.materialization'), mr)]
        returned, materialized = self.replace(returned, pairs), self.replace(materialized, pairs)
        records = {rr['member']: ('state.return', returned)}
        items = [b.item('return-2', 'return.put', subject=actual['call'], record=rr)]
        if returned['status'] == 'result':
            records[mr['member']] = ('state.materialization', materialized)
            items.append(b.item('materialization', 'materialization.put', subject=rr, record=mr))
        if returned['status'] != 'checkpoint':
            records['owner-choice.txt'] = ('attachment', b'Synthetic fixture closure; not review, grant or authority')
            items.append(b.item('close', 'host.close', subject=rr, attachments=[
                b.attachment('evidence', local('owner-choice.txt', 'attachment'))]))
        request = self.case.publish(root, items, records, actual['previous'])
        observed = self.case.process(root, request, roots=self.roots, refusal=refusal)
        if refusal is not None:
            return observed
        # A checkpoint has a real Return but no published Materialization. The
        # consumer selects this exact missing member, not an ordinary fake State.
        selected = dict(mr, workspace=str(root), fullcommit=observed['snapshot']['fullcommit'])
        self.materializations[member] = selected
        return selected


class Migration(unittest.TestCase):
    run_ledger = CaseLedger(INDEPENDENT_CASES)

    def setUp(self):
        self.run_ledger.begin_method(self._testMethodName)
        self.guards = {}
        if len(INDEPENDENT_CASES[self._testMethodName]) == 1:
            self.independent('whole')

    def tearDown(self):
        result = self._outcome.result
        failures = result.failures + result.errors
        if result.shouldStop or any(case is self or getattr(case, 'test_case', None) is self
                                    for case, _ in failures):
            self.run_ledger.aborted = True
        if not self.run_ledger.aborted:
            self.run_ledger.finish_method()

    def independent(self, label):
        # Chosen from the literal preselected plan, NEVER from a Result/status.
        self.run_ledger.select(label)

    def workspace(self):
        self.run_ledger.check()
        canonical_workspace(str(RUNTIME))
        RUNTIME.mkdir(parents=True, exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix='actual-', dir=RUNTIME))
        self.run_ledger.own(root)
        self.guards[root] = FixtureGuard(root, self.run_ledger)
        return root

    def graph(self):
        root = self.workspace()
        self.process(root, b.request('init', 'workspace.init', {'workspace': str(root)}))
        return MigrationGraph(root, self.guards[root])

    def guard(self, root, *members):
        self.guards[root].check(*members)

    def invoke(self, root, command, request=None, *, refusal=None):
        guard = self.guards[root]
        out, err, exit_sink, decision = guard.begin({'command': command, 'request': request,
            'expected_verify_refusal': list(refusal) if refusal is not None else None})
        environment = dict(PATH='/usr/bin:/bin', LC_ALL='C', HOME=str(root),
                           GIT_CONFIG_SYSTEM='/dev/null', GIT_CONFIG_GLOBAL='/dev/null',
                           GIT_TERMINAL_PROMPT='0', GIT_NO_LAZY_FETCH='1')
        try:
            with out, err, exit_sink, decision:
                run = subprocess.run(command, input=dump_json(request) if request is not None else None,
                                     stdout=out, stderr=err, env=environment)
                # Actual numeric observation, not inferred from Result/CLI source.
                exit_sink.write(dump_json({'returncode': run.returncode}))
                exit_sink.flush()
                stdout, stderr = Path(out.name).read_bytes(), Path(err.name).read_bytes()
                response = json.loads(stdout)
                validate_result(response)
                uncertain = (run.returncode == 4 or response['status'] == 'unknown'
                    or any(item['effects'] in ('unknown', 'partial') for item in response['diagnostics']))
                if uncertain:
                    guard.quarantine()  # BEFORE interpreting even a declared negative.
                if refusal is not None:
                    exact_verify_refusal(request, run.returncode, response, stderr, refusal)
                elif uncertain:
                    raise AssertionError('unexpected unknown; retained receipts: ' + str(guard.evidence))
                elif run.returncode not in (0, 2, 3) or stderr:
                    raise AssertionError(stdout.decode(errors='replace') + stderr.decode(errors='replace'))
                decision.write(dump_json({'outcome': 'anticipated-verify-partial' if refusal is not None else 'observed',
                    'protocol_status': response['status'], 'root_quarantined': guard.held,
                    'selection': self.run_ledger.describe()}))
            return run.returncode, response
        except BaseException:
            guard.quarantine()
            self.run_ledger.aborted = True
            raise

    def process(self, root, request, *, code=0, diagnostic=None, roots=(), entry='state.py', refusal=None):
        self.run_ledger.check([root, *roots])
        if request['command'] == 'ref.read-exact':
            self.guard(root, request['arguments']['destination'])
        command = [sys.executable, '-I', '-B', str(SCRIPTS / entry), '--workspace', str(root)]
        for allowed in roots:
            command.extend(['--read-root', str(allowed)])
        observed, response = self.invoke(root, command, request, refusal=refusal)
        if refusal is not None:
            return response  # Already exact-asserted, permanently quarantined.
        try:
            self.assertEqual(observed, code, response)
            self.assertEqual(response['status'], {0: 'ok', 2: 'invalid', 3: 'conflict'}[code])
            if diagnostic is not None:
                self.assertEqual(response['diagnostics'][0]['code'], diagnostic, response)
            if code:
                self.assertEqual(response['changed'], False, response)
                self.assertTrue(all(d['phase'] == 'preflight' and d['effects'] == 'none'
                                    for d in response['diagnostics']), response)
        except BaseException:
            self.run_ledger.aborted = True
            raise
        return response

    def check(self, graph, member, role='state.binding', *, commit=None, code=0, diagnostic=None, roots=(), refusal=None):
        if role == 'state.binding':
            published = PublishedGraph(self, graph, commit, roots)
            observed = published.binding(member, code=code if code == 2 else 0,
                diagnostic=diagnostic if code == 2 else None, refusal=refusal)
            if refusal is not None or code == 2:
                return observed
            return self.process(observed['root'], b.request('check', 'check', {'at': observed['binding']}),
                                roots=published.roots,
                                code=code, diagnostic=diagnostic)
        return self.process(graph.root, b.request('check', 'check',
            {'at': graph.ref(member, role, commit)}), code=code, diagnostic=diagnostic, roots=roots)

    def entry(self, root, name='chosen', code=0, diagnostic=None):
        self.guard(root, 'SKILL.md')
        (root / 'SKILL.md').write_text('---\nname: ' + name + '\ndescription: Synthetic selected entry\n---\n')
        observed, response = self.invoke(root, [sys.executable, '-I', '-B', str(SCRIPTS / 'check_entry.py'),
                              str(root / 'SKILL.md'), '--workspace', str(root), '--mode', 'run'])
        self.assertEqual(observed, code, response)
        if diagnostic:
            self.assertEqual(response['diagnostics'][0]['code'], diagnostic, response)
        return response

    def publish(self, root, items, records, previous=None):
        self.guard(root, *records)
        for member, (_, value) in records.items():
            target = root / member
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(value if isinstance(value, bytes) else dump_json(value))
        snapshot = previous['snapshot'] if previous else None
        seq = int(previous['items'][0]['id'].split('-')[-1]) + 1 if previous else 1
        request = b.publish('publish-' + str(seq), str(root), 'refs/heads/loop-state',
                            snapshot['fullcommit'] if snapshot else None, snapshot, seq,
                            'stipulated-owner', items, [(m, r) for m, (r, _) in records.items()])
        return request

    def initial(self, root):
        self.process(root, b.request('init', 'workspace.init', {'workspace': str(root)}))
        call = local('state/call.json', 'state.call')
        request = self.publish(root, [b.item('init-1', 'index.init'), b.item('call', 'call.put', record=call)],
                               {call['member']: ('state.call', b.call('host', 'd1'))})
        response = self.process(root, request)
        at = dict(call, workspace=str(root), fullcommit=response['snapshot']['fullcommit'])
        return response, at

    def test_archive_bytes_and_no_active_retired_imports(self):
        raw = (FIXTURES / 'baseline.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), BASELINE_SHA256, 'baseline provenance identity')
        manifest = json.loads(raw)
        self.assertEqual(json.loads((FIXTURES / 'provenance.json').read_bytes()), {
            'source_commit': BASELINE_COMMIT,
            'source_manifest': 'openspec/changes/reorchestrate-state-only-loops/execution/W-legacy-migration/baseline.json',
            'source_manifest_sha256': BASELINE_SHA256,
            'maintained_manifest': 'tests/fixtures/state-migration/baseline.json',
            'transformation': 'byte-for-byte copy; archive paths and identities unchanged',
        })
        self.assertEqual(manifest['commit'], BASELINE_COMMIT)
        self.assertEqual(len(manifest['members']), 21)
        retired = {Path(row['original']).stem for row in manifest['members']}
        for row in manifest['members']:
            with self.subTest(path=row['original']):
                self.assertFalse((ROOT / row['original']).exists())
                archived = (ROOT / row['history']).read_bytes()
                self.assertEqual(hashlib.sha256(archived).hexdigest(), row['sha256'])
                self.assertEqual(len(archived), row['bytes'])
                self.assertEqual(len(archived.splitlines()), row['lines'])
                archived_tree = ast.parse(archived, filename=row['history'])
                historical_tests = [{'name': node.name, 'line': node.lineno}
                    for node in ast.walk(archived_tree)
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_')]
                self.assertEqual(historical_tests, row['tests'])
        protected = manifest['protected_signature_witness']
        self.assertEqual(hashlib.sha256((ROOT / protected['path']).read_bytes()).hexdigest(), protected['sha256'])
        # Audit current versioned consumers, not generated historical installed
        # fixture trees left by earlier tests. Those copies are adverse evidence,
        # not active imports of this source installation.
        store = GitStore(str(ROOT), 'refs/heads/loop-state')
        store._metadata()
        # Preserve ls-files' index membership, including newly staged consumers,
        # without loading repository configuration or scanning generated trees.
        tracked = store._index_entries()
        for member in tracked:
            if member.endswith('.py') and member.startswith(('scripts/', 'skills/composable-loops/scripts/', 'tests/')):
                path = ROOT / member
                tree = ast.parse(path.read_bytes(), filename=str(path))
                for node in ast.walk(tree):
                    names = ([node.module] if isinstance(node, ast.ImportFrom) else
                             [alias.name for alias in node.names] if isinstance(node, ast.Import) else [])
                    for name in names:
                        self.assertNotIn((name or '').split('.')[0], retired, str(path))

    def test_current_entry_requires_separate_signature_not_inline_fallback(self):
        root = self.workspace()
        self.entry(root, code=3, diagnostic='OBJECT_MISSING')
        self.guard(root, 'SKILL.md')
        with (root / 'SKILL.md').open('a') as stream:
            stream.write('\n## Call signature\n```yaml\nrun: {in: {}, out: done, needs: {}, effects: none, then: return}\n```\n')
        observed, response = self.invoke(root, [sys.executable, '-I', '-B', str(SCRIPTS / 'check_entry.py'),
                              str(root / 'SKILL.md'), '--workspace', str(root)])
        self.assertEqual((observed, response['diagnostics'][0]['code']), (3, 'OBJECT_MISSING'))

    def test_signature_merge_order_duplicate_and_standalone_boundary(self):
        g = self.graph()
        g.call('chosen')
        signature = copy.deepcopy(g.docs['chosen.yaml'])
        del signature['operator']
        tail = yaml.safe_dump(signature, sort_keys=False)
        self.guard(g.root, 'opaque.txt', 'signature.yaml')
        (g.root / 'opaque.txt').write_bytes(g.docs['opaque.txt'])
        path = g.root / 'signature.yaml'
        path.write_text('<<: [{operator: chosen}, {operator: wrong}]\n' + tail)
        self.entry(g.root)
        self.entry(g.root, name='wrong', code=2, diagnostic='JOIN')
        self.guard(g.root, 'signature.yaml')
        path.write_text('<<: {operator: chosen, operator: wrong}\noperator: chosen\n' + tail)
        self.entry(g.root, code=2, diagnostic='SHAPE')
        self.guard(g.root, 'signature.yaml')
        path.write_text('```yaml\n' + yaml.safe_dump(g.docs['chosen.yaml']) + '```\n')
        self.entry(g.root, code=2, diagnostic='SHAPE')

    def test_role_is_explicit_attachments_not_proof_or_sniffed_state(self):
        g = self.graph()
        g.docs['legacy.json'] = dict(profile=2, kind='call', invocation='old')
        g.seal()
        self.check(g, 'opaque.txt', 'attachment')
        self.check(g, 'opaque.txt', 'signature', code=2, diagnostic='SHAPE')
        self.check(g, 'legacy.json', 'attachment')
        self.check(g, 'legacy.json', 'state.call', code=2, diagnostic='SHAPE')
        self.process(g.root, b.request('refs', 'read', {'at': g.ref('legacy.json', 'attachment'),
            'select': 'refs', 'seq': None}), code=2, diagnostic='ROLE')

    def test_exact_input_source_not_equal_bytes(self):
        g = self.graph()
        actual = g.input(0)
        g.docs['equal.json'] = 0
        actual['materialized'] = local('equal.json', 'data.json')
        g.call('main', mode(args=[argument()]), [actual])
        g.seal()
        self.check(g, 'main-binding.json', refusal=('JOIN', 'binding.args.value.source', 'binding'))

    def test_snapshot_reads_do_not_fall_back_to_live_or_foreign_equal_bytes(self):
        g = self.graph()
        g.call('main', mode(args=[argument()]), [g.input(0)])
        old = g.seal()
        self.guard(g.root, 'input.json')
        (g.root / 'input.json').write_text('false')
        self.check(g, 'main-binding.json', commit=old)
        g.docs['input.json'] = False
        g.seal()
        self.check(g, 'main-binding.json', commit=old)
        other = self.graph()
        other.docs['input.json'] = 0
        other.seal()
        ref = other.ref('input.json', 'data.json')
        self.process(g.root, b.request('denied', 'check', {'at': ref}), code=2, diagnostic='PATH_BOUNDARY')
        self.process(g.root, b.request('allowed', 'check', {'at': ref}), roots=[other.root])
        ref['fullcommit'] = 'f' * 40
        self.process(g.root, b.request('missing', 'check', {'at': ref}), roots=[other.root],
                     code=3, diagnostic='OBJECT_MISSING')

    def test_actual_export_values_include_null_zero_false_negative_and_empty(self):
        for label, value in zip(('null', 'zero', 'false', 'negative', 'empty'), (None, 0, False, -17, '')):
            with self.subTest(value=value):
                self.independent(label)
                g = self.graph()
                g.consume(value)
                g.seal()
                self.check(g, 'consumer-binding.json')

    def test_actual_producer_variant_dispatch_reverse_join_and_nonresult(self):
        cases = ('variant', 'dispatch', 'reverse', 'checkpoint', 'missing', 'bool-zero', 'type')
        for defect in cases:
            with self.subTest(defect=defect):
                self.independent(defect)
                g = self.graph()
                g.consume(0)
                if defect == 'variant':
                    g.docs['producer.yaml']['modes'][0]['exports'][0]['variants'] = ['Done']
                elif defect == 'dispatch':
                    g.docs['producer-return.json']['dispatch'] = 'equal-other-dispatch'
                elif defect == 'reverse':
                    g.docs['producer-return.json']['materialization'] = local('other.json', 'state.materialization')
                elif defect == 'checkpoint':
                    g.docs['producer-return.json'].update(status='checkpoint', materialization=None)
                elif defect == 'missing':
                    g.docs['producer-data.json'] = {}
                elif defect == 'bool-zero':
                    g.docs['copy.json'] = False
                else:
                    g.docs['consumer.yaml']['modes'][0]['args'][0]['type'] = primitive('string')
                g.seal()
                if defect in ('dispatch', 'reverse'):
                    # Impossible canonical producers are rejected at admission,
                    # never faked as published State for a later consumer.
                    published = PublishedGraph(self, g)
                    published.materialization('producer-materialization.json', refusal=(
                        'JOIN', 'return.call' if defect == 'dispatch' else 'materialization.return',
                        'return-2' if defect == 'dispatch' else 'materialization'))
                    continue
                pending = defect in ('checkpoint', 'missing')
                if pending:
                    self.check(g, 'consumer-binding.json', code=3, diagnostic='PENDING')
                else:
                    field = {'variant': 'binding.args.value.export.value',
                             'bool-zero': 'binding.args.value.materialized',
                             'type': 'binding.args.value.value'}[defect]
                    self.check(g, 'consumer-binding.json', refusal=('JOIN', field, 'binding'))

    def test_decimal_materialization_is_exact_not_float_rounded(self):
        for literal, code in [('0.100000000000000000010', 0), ('1.0000000000000000001e-1', 0),
                              ('0.10000000000000000002', 2), ('0.1', 2)]:
            with self.subTest(literal=literal):
                self.independent(literal)
                g = self.graph()
                g.consume(0)
                g.docs['producer-data.json'] = b'{"value":0.10000000000000000001}'
                g.docs['copy.json'] = literal.encode()
                g.seal()
                self.check(g, 'consumer-binding.json', refusal=(
                    'JOIN', 'binding.args.value.materialized', 'binding') if code else None)

    def test_file_export_identity_and_opaque_contents(self):
        g = self.graph()
        g.docs['source.bin'] = b'{"kind":"grant","decision":"allow"}'
        g.docs['equal.bin'] = g.docs['source.bin']
        g.consume(local('source.bin', 'attachment'), carrier='file')
        g.seal()
        self.check(g, 'consumer-binding.json')
        g.docs['consumer-binding.json']['args'][0]['materialized'] = local('equal.bin', 'attachment')
        g.seal()
        self.check(g, 'consumer-binding.json', refusal=('JOIN', 'binding.args.value.materialized', 'binding'))

    def test_required_activation_unknown_foreign_false_and_conflict_stay_held(self):
        for observation in ('unknown', 'foreign', 'conflict', 'false'):
            with self.subTest(observation=observation):
                self.independent(observation)
                g = self.graph()
                selected = mode(conditions=[condition()], dependencies=[dependency(activation='gate')])
                binding = g.call('main', selected)
                if observation == 'foreign':
                    g.call('other', selected)
                    binding['activations'] = [g.observation('main', 'false', subject='other')]
                elif observation == 'conflict':
                    binding['activations'] = [g.observation('main', 'true'), g.observation('main', 'false')]
                else:
                    binding['activations'] = [g.observation('main', observation)]
                g.seal()
                self.check(g, 'main-binding.json', code=0 if observation == 'false' else 3,
                           diagnostic=None if observation == 'false' else 'PENDING')

    def test_jit_optional_omit_never_waives_required_actual_closure(self):
        g = self.graph()
        selected = mode(dependencies=[dependency('aid', 'optional')])
        unused = mode('unused', dependencies=[dependency('missing')])
        binding = g.call('main', selected, modes=[selected, unused])
        binding['providers'] = [g.provider(dependency='aid', selection='omit')]
        g.seal()
        self.check(g, 'main-binding.json')
        selected['dependencies'].append(dependency('required'))
        g.seal()
        self.check(g, 'main-binding.json', code=3, diagnostic='PENDING')
        binding['providers'].append(g.provider(dependency='required', actual=False))
        g.call('child')
        g.seal()
        self.check(g, 'main-binding.json', code=3, diagnostic='PENDING')
        binding['providers'][-1] = g.provider(dependency='required')
        g.seal()
        self.check(g, 'main-binding.json')

    def test_missing_argument_is_not_null_and_proof_dsl_is_rejected(self):
        g = self.graph()
        binding = g.call('main', mode(args=[argument()]))
        g.seal()
        self.check(g, 'main-binding.json', code=3, diagnostic='PENDING')
        binding['args'] = [g.input(None)]
        g.seal()
        self.check(g, 'main-binding.json')
        binding['qualified'] = True
        g.seal()
        self.check(g, 'main-binding.json', code=2, diagnostic='SHAPE')

    def test_direct_leaf_null_input_and_terminal_status_are_not_authority(self):
        for status in ('result', 'failed'):
            with self.subTest(status=status):
                self.independent(status)
                root = self.workspace()
                initial, call = self.initial(root)
                returned = local('state/return.json', 'state.return')
                evidence = b.attachment('evidence', local('owner.txt', 'attachment'))
                request = self.publish(root, [
                    b.item('return-2', 'return.put', subject=call, record=returned),
                    b.item('close', 'host.close', subject=returned, attachments=[evidence])],
                    {returned['member']: ('state.return', b.returned('host', 'd1', status)),
                     'owner.txt': ('attachment', b'Synthetic stipulated fulfillment/failure, not permission')}, initial)
                final = self.process(root, request)
                self.process(root, b.request('final', 'check', {'at': final['snapshot']}))
                target = dict(returned, workspace=str(root), fullcommit=final['snapshot']['fullcommit'])
                self.process(root, b.request('extract', 'ref.read-exact',
                    {'source': target, 'destination': 'observed.json'}))
                actual = json.loads((root / 'observed.json').read_bytes())
                self.assertEqual(actual['status'], status)
                self.assertIsNone(actual['input'])
                self.assertIsNone(actual['binding'])
                request = self.publish(root, [b.item('resume-3', 'call.put', record=local('state/call3.json', 'state.call'))],
                    {'state/call3.json': ('state.call', b.call('host', 'd3',
                        continuation={'relation': 'resume', 'call': call}))}, final)
                self.process(root, request, refusal=('TERMINAL', 'operation', None))

    def test_checkpoint_resume_and_exact_request_replay(self):
        root = self.workspace()
        initial, call = self.initial(root)
        returned = local('state/checkpoint.json', 'state.return')
        request = self.publish(root, [b.item('checkpoint-2', 'return.put', subject=call, record=returned)],
            {returned['member']: ('state.return', b.returned('host', 'd1', 'checkpoint'))}, initial)
        observed = self.process(root, request)
        replayed = self.process(root, request, entry='check_loop.py')
        self.assertFalse(replayed['changed'])
        self.assertEqual(replayed['snapshot'], observed['snapshot'])
        self.assertEqual(replayed['items'][0]['status'], 'replayed')
        later = local('state/resume.json', 'state.call')
        request = self.publish(root, [b.item('resume-3', 'call.put', record=later)],
            {later['member']: ('state.call', b.call('host', 'd2', continuation={'relation': 'resume', 'call': call}))}, observed)
        resumed = self.process(root, request)
        self.assertNotEqual(resumed['snapshot']['fullcommit'], observed['snapshot']['fullcommit'])

    def test_explicit_unknown_input_is_not_absent_or_never_and_holds_success(self):
        root = self.workspace()
        initial, call = self.initial(root)
        evidence = local('source.txt', 'attachment')
        controlled = input_init('host', 'frame', {'actor': 'stipulated-owner', 'delegation': evidence},
            {'actor': 'stipulated-owner', 'call': call, 'frame': 'frame', 'state': 'boundary'}, 'unknown', evidence)
        input_ref = local('state/input.json', 'state.input')
        request = self.publish(root, [b.item('input-2', 'input.init', record=input_ref,
            attachments=[b.attachment('evidence', evidence)])],
            {input_ref['member']: ('state.input', controlled),
             'source.txt': ('attachment', b'Owner supplied unknown; this text is not machine-authenticated')}, initial)
        observed = self.process(root, request)
        selected = dict(input_ref, workspace=str(root), fullcommit=observed['snapshot']['fullcommit'])
        returned = local('state/result.json', 'state.return')
        request = self.publish(root, [b.item('result-3', 'return.put', subject=call, record=returned),
                                     b.item('close', 'host.close', subject=returned)],
            {returned['member']: ('state.return', b.returned('host', 'd1', 'result', input=selected))}, observed)
        self.process(root, request, refusal=('PENDING', 'input.current_success', 'close'))


def load_tests(loader, tests, pattern):
    # Both maintained discovery and the bounded verifier preserve original order.
    return unittest.TestSuite(Migration(name) for name in INDEPENDENT_CASES)


if __name__ == '__main__':
    unittest.main()
