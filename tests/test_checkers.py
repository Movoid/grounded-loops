"""Run offline regressions through the public Loop checker commands."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
MODE = 'in: {}, out: decision, needs: {}, effects: inspect, then: return'


class CheckerCommands(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        for name in ('README.md', 'SOURCES.md'):
            shutil.copyfile(REPO / name, self.repo / name)
        for name in ('scripts', 'skills'):
            shutil.copytree(REPO / name, self.repo / name, ignore=shutil.ignore_patterns('__pycache__'))
        self.bundle = self.repo / 'skills/composable-loops'
        self.operator = self.bundle / 'operators/sample'
        self.operator.mkdir()
        self.entry = self.bundle / 'scripts/check_entry.py'
        self.package = self.repo / 'scripts/check-package.py'

    def write_modes(self, modes):
        fence = chr(96) * 3
        (self.operator / 'SKILL.md').write_text(
            f'---\nname: sample\ndescription: Read a decision.\n---\n## Call signature\n'
            f'{fence}yaml\n{modes}\n{fence}\n\n[External reading](https://example.org/).\n',
            encoding='utf-8')

    def check(self, cmd, expected, diagnostic=''):
        result = subprocess.run([sys.executable, *cmd], cwd=self.repo, text=True, capture_output=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, output)
        self.assertIn(diagnostic, output)

    def test_yaml_declarations(self):
        base = 'one: &one {' + MODE + '}'
        for modes, status, diagnostic in [
            (base + '\ntwo: *one', 0, ''),
            ('one: {<<: {' + MODE.replace('out: decision', 'out: false') + '}, out: decision}', 0, ''),
            (base + '\ntwo: &two {<<: *one, out: nested}\nthree: {<<: *two}', 0, ''),
            (base + '\ntwo: {<<: *one, out: first, out: second}', 1, 'duplicate YAML key'),
            ('one: {<<: {' + MODE + ', out: repeated}}', 1, 'duplicate YAML key'),
        ]:
            with self.subTest(modes=modes):
                self.write_modes(modes)
                self.check([self.entry, self.operator], status, diagnostic)
                self.check([self.package], status, diagnostic)

    def test_file_declarations(self):
        (self.operator / 'read me.md').write_text('# Notes\n', encoding='utf-8')
        (self.operator / 'part#one.md').write_text('# Notes\n', encoding='utf-8')
        for path, entry_status, package_status in [
            ('read%20me.md#notes', 0, 0), ('../sample/read%20me.md', 0, 0), ('$reading', 0, 0),
            ('part%23one.md#notes', 0, 0), ('notes%3Av2.md', 0, 1),
            ('missing.md', 0, 1), ('/notes.md', 1, 1), ('%2Fnotes.md', 1, 1),
            ('https://example.org/notes', 1, 1), ('//host/notes', 1, 1),
            (r'C:\notes.md', 1, 1), (r'\notes.md', 1, 1),
        ]:
            with self.subTest(path=path):
                required = "needs: {required: ['file:" + path + "']}"
                self.write_modes('one: {' + MODE.replace('needs: {}', required) + '}')
                self.check([self.entry, self.operator], entry_status, 'needs.required' if entry_status else '')
                self.check([self.package], package_status, 'sample' if package_status else '')

    def test_full_check_preserves_distribution(self):
        self.write_modes('one: {' + MODE + '}')
        def inventory():
            return {p.relative_to(self.bundle) for p in self.bundle.rglob('*') if p.is_file()}
        before = inventory()
        self.check([self.package], 0)
        self.assertEqual(inventory(), before)


if __name__ == '__main__':
    unittest.main()
