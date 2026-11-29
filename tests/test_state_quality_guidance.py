"""Installed guidance distribution and its explicitly bounded worked model.

The commission in plan-spec-template.md fixes exact integer-ms scaling before
the candidate. These tests execute that shipped example, not a semantic grader
or a scheduler. Link/byte availability is tested separately from the model.
Neither establishes actual consumer decisions, authority or a cold trial.

Run: python3 -I -B tests/test_state_quality_guidance.py [-v] [--bundle PATH]
The optional root permits the same tests on a physically reduced local copy.
No fixture discovery in pending changes, network access or filesystem writes.
"""

import argparse
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import unquote, urlsplit


BUNDLE = Path(__file__).resolve().parents[1] / 'skills' / 'composable-loops'
ASSETS = (
    'references/quality-guidance.md',
    'assets/plan-spec-template.md',
    'assets/orchestration-result-template.md',
)
MODEL_START = '<!-- worked-conversion-model:start -->'
MODEL_END = '<!-- worked-conversion-model:end -->'
DOMAIN = range(-1000, 1001)


def worked_model_source():
    text = (BUNDLE / ASSETS[1]).read_text(encoding='utf-8')
    if text.count(MODEL_START) != 1 or text.count(MODEL_END) != 1:
        raise AssertionError('expected one explicitly marked worked model')
    region = text.split(MODEL_START, 1)[1].split(MODEL_END, 1)[0].strip()
    lines = region.splitlines()
    if len(lines) < 3 or lines[0] != '```python' or lines[-1] != '```':
        raise AssertionError('worked model must be one Python fence')
    return chr(10).join(lines[1:-1])


def load_worked_model(source):
    # The installed example is intentionally a Markdown snippet, not an
    # importable framework module. Execute only this explicitly selected local
    # test subject; production readers never execute arbitrary attachments.
    namespace = {}
    exec(compile(source, str(BUNDLE / ASSETS[1]), 'exec'), namespace)
    return namespace['seconds']


class GuidanceDistribution(unittest.TestCase):
    def test_owning_assets_are_standalone_utf8_markdown(self):
        # A distribution fact only: no local research checkout is needed.
        for member in ASSETS:
            with self.subTest(member=member):
                data = (BUNDLE / member).read_bytes()
                self.assertEqual(data.decode('utf-8').encode('utf-8'), data)
                self.assertNotIn(b'/home/MoonVoid/', data)

    def test_relative_resources_stay_inside_the_three_file_delivery(self):
        # Supplemental reachability check, not a claim that a reader understood
        # the resource or that parent entry/procedure links have been installed.
        delivered = {(BUNDLE / member).resolve() for member in ASSETS}
        for member in ASSETS:
            text = (BUNDLE / member).read_text(encoding='utf-8')
            for target in re.findall(r'(?<!!)\[[^\]]*\]\(([^)]+)\)', text):
                locator = urlsplit(target)
                if locator.scheme:
                    continue
                with self.subTest(member=member, target=target):
                    resource = (BUNDLE / member).parent / unquote(locator.path)
                    self.assertIn(resource.resolve(), delivered)
                    self.assertTrue(resource.is_file())


class ConstructedPromise(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = worked_model_source()
        cls.seconds = staticmethod(load_worked_model(cls.source))

    def compare_with_source(self, implementation):
        # Independent oracle from the constructed commission: exact decimal
        # scaling. It does not copy candidate Fraction construction. All inputs
        # in this declared finite domain are terminating decimals here.
        for milliseconds in DOMAIN:
            expected = Decimal(milliseconds) / Decimal('1000')
            self.assertEqual(implementation(milliseconds), expected,
                             f'commission counterexample: {milliseconds} ms')

    def test_installed_candidate_on_declared_finite_domain(self):
        self.compare_with_source(self.seconds)

    def test_zero_and_negative_are_data_not_missing(self):
        self.assertEqual(self.seconds(0), 0)
        self.assertEqual(self.seconds(-1), Fraction(-1, 1000))
        self.assertEqual(self.seconds(-1000), -1)

    def test_unknown_is_not_silently_converted_to_zero(self):
        # Models input only. The *agent's* blocked-unit decision/owner must be
        # checked against the worked handoff, not inferred from this exception.
        for value in (None, False, True, '1000', 1000.0):
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError,
                                            '^milliseconds must be an integer$'):
                    self.seconds(value)

    def test_equivalent_safe_algorithm_is_not_pinned_out(self):
        def quotient_and_remainder(milliseconds):
            quotient, remainder = divmod(milliseconds, 1000)
            return quotient + Fraction(remainder, 1000)

        self.compare_with_source(quotient_and_remainder)

    def test_valid_syntax_and_same_interface_can_still_break_the_promise(self):
        # Same actual shipped entry, with independently source-derived unit
        # and positive-only faults. Compilation succeeds; the oracle rejects.
        for replacement in (
                'Fraction(milliseconds, 1)',
                'Fraction(abs(milliseconds), 1000)'):
            with self.subTest(replacement=replacement):
                original = 'Fraction(milliseconds, 1000)'
                self.assertEqual(self.source.count(original), 1)
                mutant = load_worked_model(self.source.replace(original, replacement))
                with self.assertRaisesRegex(AssertionError,
                                            'commission counterexample: -1000 ms'):
                    self.compare_with_source(mutant)

    def test_model_green_does_not_check_the_consumer_join(self):
        # This local producer is correct; an incompatible consumer can still
        # make a composed result wrong. No framework Pass is computed here.
        produced_seconds = self.seconds(1000)
        wrong_round_trip_ms = produced_seconds  # consumer mistakes s for ms
        self.assertNotEqual(wrong_round_trip_ms, 1000)
        self.assertEqual(produced_seconds * 1000, 1000)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, default=BUNDLE)
    arguments, unittest_arguments = parser.parse_known_args()
    BUNDLE = arguments.bundle.resolve()
    unittest.main(argv=[sys.argv[0], *unittest_arguments])
