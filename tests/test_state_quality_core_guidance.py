"""Finite installed guidance consumers and existing mechanical boundaries.

No semantic judgment, authority, prior-quality or model-effect classifier.
Run: python3 -I -B tests/test_state_quality_core_guidance.py [-v] [--bundle PATH]
Dedicated fixtures are retained, never deleted.
"""

import argparse
import ast
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit


BUNDLE = Path(__file__).resolve().parents[1] / 'skills' / 'composable-loops'
FIXTURES = Path(__file__).resolve().parent / 'fixtures' / 'quality-core-guidance'
CONSUMERS = (
    'SKILL.md',
    'assets/plan-spec-template.md',
    'assets/orchestration-result-template.md',
    'operators/loop-skill-creator/SKILL.md',
    'operators/loop-skill-creator/semantics.md',
    'operators/loop-skill-creator/procedures/run.md',
    'operators/loop-skill-creator/entry-outline.md',
)
OWNER = 'references/quality-guidance.md'


def links(member):
    text = (BUNDLE / member).read_text(encoding='utf-8')
    for target in re.findall(r'(?<!!)\[[^\]]*\]\(([^)]+)\)', text):
        locator = urlsplit(target)
        if not locator.scheme:
            yield ((BUNDLE / member).parent / unquote(locator.path)).resolve(), locator.fragment


def anchors(path):
    return {re.sub(r'[^\w\- ]', '', line.lstrip('#').strip().lower()).replace(' ', '-')
            for line in path.read_text(encoding='utf-8').splitlines()
            if line.startswith('#')}


def conversion():
    text = (BUNDLE / 'assets/plan-spec-template.md').read_text(encoding='utf-8')
    region = text.split('<!-- worked-conversion-model:start -->')[1].split(
        '<!-- worked-conversion-model:end -->')[0].strip().splitlines()
    namespace = {}
    # Explicitly selected documentation example, never runtime attachments.
    exec(compile('\n'.join(region[1:-1]), 'worked-conversion-model', 'exec'), namespace)
    return namespace['seconds']


def independent_check_example():
    text = (BUNDLE / OWNER).read_text(encoding='utf-8')
    region = text.split('<!-- worked-independent-check:start -->')[1].split(
        '<!-- worked-independent-check:end -->')[0].strip().splitlines()
    namespace = {}
    # Only the deliberately selected installed example, not arbitrary reports.
    exec(compile('\n'.join(region[1:-1]), 'worked-independent-check', 'exec'), namespace)
    return namespace


class InstalledConsumers(unittest.TestCase):
    def test_guidance_links_and_anchors_resolve_in_installed_package(self):
        selected = {(BUNDLE / member).resolve() for member in (*CONSUMERS, OWNER)}
        graph = {}
        for member in (*CONSUMERS, OWNER):
            path = (BUNDLE / member).resolve()
            self.assertNotIn(bytes([0]), path.read_bytes())
            self.assertNotIn(b'/home/MoonVoid/', path.read_bytes())
            graph[path] = []
            for destination, fragment in links(member):
                if destination in selected:
                    self.assertTrue(destination.is_file(), (member, destination))
                    if fragment:
                        self.assertIn(fragment, anchors(destination), (member, fragment))
                    graph[path].append(destination)
        for member in CONSUMERS:
            with self.subTest(member=member):
                pending, seen = [(BUNDLE / member).resolve()], set()
                while pending:
                    current = pending.pop()
                    if current not in seen:
                        seen.add(current)
                        pending.extend(graph[current])
                self.assertIn((BUNDLE / OWNER).resolve(), seen)

    def test_wrong_oracle_green_is_refuted_by_commission(self):
        def divisor_one(milliseconds):
            return Fraction(milliseconds, 1)

        self.assertTrue(all(divisor_one(n) == n for n in range(-1000, 1001)))
        self.assertNotEqual(divisor_one(1000), Decimal('1'))
        self.assertEqual(conversion()(1000), Decimal('1'))

    def test_helper_spelling_check_rejects_a_permitted_equivalent_method(self):
        def quotient_remainder(milliseconds):
            q, r = divmod(milliseconds, 1000)
            return q + Fraction(r, 1000)

        for n in range(-1000, 1001):
            self.assertEqual(quotient_remainder(n), Decimal(n) / Decimal('1000'))
        candidate_text = 'q, r = divmod(milliseconds, 1000); return q + Fraction(r, 1000)'
        self.assertNotIn('return Fraction(milliseconds, 1000)', candidate_text)

    def test_established_compiler_rule_not_model_self_certification(self):
        example = independent_check_example()
        permitted = example['PERMITTED_RETURN']
        misplaced = example['MISPLACED_RETURN']
        self.assertTrue(example['guessed_check'](permitted))
        self.assertTrue(example['guessed_check'](misplaced))
        self.assertIsInstance(example['established_check'](permitted), type(compile('', '', 'exec')))
        # Python 3.14 reference section 7.6, not the guessed rule, grounds this contrast.
        with self.assertRaises(SyntaxError) as rejected:
            example['established_check'](misplaced)
        self.assertIn('outside function', rejected.exception.msg)

    def test_parser_green_is_weaker_than_contextual_language_rule(self):
        example = independent_check_example()
        misplaced = example['MISPLACED_RETURN']
        self.assertIsInstance(ast.parse(misplaced), ast.Module)
        with self.assertRaises(SyntaxError):
            example['established_check'](misplaced)


class ActualMechanicalBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = FIXTURES / '.work'
        work.mkdir(exist_ok=True)
        cls.repo = Path(tempfile.mkdtemp(prefix='case-', dir=work)).resolve()
        sys.path.insert(0, str(BUNDLE / 'scripts'))
        from loopstate.gitstore import GitStore
        cls.store = GitStore.init(str(cls.repo), 'refs/heads/fixture')
        cls.git_held = False
        cls.git_receipts = []
        (cls.repo / 'opaque.json').write_bytes((FIXTURES / 'opaque.json').read_bytes())
        (cls.repo / 'opaque.bin').write_bytes(bytes([255, 0]) + b'{"authorized":true,"verdict":"Pass"}')
        stuffed = {'catalog': 'loop-state/unified-draft-2', 'kind': 'call',
                   'invocation': 'fixture', 'dispatch': 'fixture', 'parent': None,
                   'continuation': None, 'binding': None, 'attachments': [],
                   'reason': 'a semantic assertion cannot extend the closed State shape'}
        (cls.repo / 'stuffed-call.json').write_text(json.dumps(stuffed), encoding='utf-8')
        cls.git('add', 'opaque.json', 'opaque.bin', 'stuffed-call.json')
        cls.git('commit', '--no-gpg-sign', '-m',
                'Constructed opaque guidance inputs')
        cls.head = cls.git('rev-parse', 'HEAD').strip()

    @classmethod
    def git(cls, *arguments):
        write = arguments[0] in ('add', 'commit')
        if write and cls.git_held:
            raise RuntimeError('guidance fixture remains held before another Git writer')
        try:
            result = cls.store._run(list(arguments), write=write)
        except BaseException:
            cls.git_held = True
            raise
        cls.git_receipts.append(dict(arguments=list(arguments), write=write,
            exit=result.returncode, stdout=result.stdout.decode(errors='replace'),
            stderr=result.stderr.decode(errors='replace')))
        if result.returncode:
            cls.git_held = True
        (cls.repo.parent / (cls.repo.name + '-git-receipts.json')).write_text(
            json.dumps(cls.git_receipts, indent=2) + chr(10))
        if result.returncode:
            raise RuntimeError('guidance Git operation failed; fixture remains held')
        return result.stdout.decode()

    def command(self, member, role, command='check', select=None):
        at = {'workspace': str(self.repo), 'fullcommit': self.head,
              'member': member, 'receivingrole': role}
        arguments = {'at': at}
        if command == 'read':
            arguments.update(select=select, seq=None)
        request = {'version': 1, 'request_id': 'guidance-probe',
                   'command': command, 'arguments': arguments}
        proc = subprocess.run([sys.executable, '-I', '-B', str(BUNDLE / 'scripts/state.py'),
                               '--workspace', str(self.repo)],
                              input=json.dumps(request).encode(), capture_output=True)
        response = json.loads(proc.stdout)
        self.assertEqual(self.git('rev-parse', 'HEAD').strip(), self.head)
        self.assertFalse(response['changed'])
        return proc.returncode, response

    def test_json_looking_pass_grant_is_opaque_not_a_published_service(self):
        code, result = self.command('opaque.json', 'attachment')
        self.assertEqual(code, 0)
        self.assertEqual(result['data']['counts'], [])
        self.assertIsNone(result['data']['direct'])
        self.assertIsNone(result['snapshot'])

    def test_attachment_not_sniffed_as_json_but_explicit_json_checked(self):
        self.assertEqual(self.command('opaque.bin', 'attachment')[0], 0)
        code, result = self.command('opaque.bin', 'data.json')
        self.assertEqual(code, 2)
        self.assertEqual(result['diagnostics'][0]['code'], 'SHAPE')

    def test_false_null_zero_and_named_claims_remain_json_data(self):
        self.assertEqual(self.command('opaque.json', 'data.json')[0], 0)
        value = json.loads((FIXTURES / 'opaque.json').read_text())['value']
        self.assertEqual([type(x) for x in value], [bool, type(None), int])
        self.assertEqual(value, [False, None, 0])

    def test_attachment_read_cannot_walk_fake_nested_state_refs(self):
        code, result = self.command('opaque.json', 'attachment', 'read', 'refs')
        self.assertEqual(code, 2)
        self.assertEqual(result['diagnostics'][0]['code'], 'ROLE')

    def test_semantic_reason_does_not_extend_closed_state_shape(self):
        code, result = self.command('stuffed-call.json', 'state.call')
        self.assertEqual(code, 2)
        self.assertEqual(result['diagnostics'][0]['code'], 'SHAPE')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, default=BUNDLE)
    arguments, unittest_arguments = parser.parse_known_args()
    BUNDLE = arguments.bundle.resolve()
    unittest.main(argv=[sys.argv[0], *unittest_arguments])
