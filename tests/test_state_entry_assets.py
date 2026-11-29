"""Owned asset regressions, not a second signature/protocol parser.

safe_load below inspects this package's declarations against its preserved public
inventory. Only loopstate.signatures provides selected-catalog validation. Its
absence, or undelivered Q files, is an explicit skipped integration obligation.
No lexical assertion here proves semantic truth, actual reading or eligibility.
"""

import argparse
import importlib
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'skills/composable-loops'
OPERATORS = PACKAGE / 'operators'
NAMES = ('delivery', 'do-sth', 'implementation-review', 'integration-review',
         'investigation', 'loop-skill-creator', 'orchestration', 'spec-review')
CATALOG = 'loop-state/unified-draft-2'
FILE_TYPE = dict(kind='file-ref', primitive=None, ref=None, definition=None)
JSON_TYPE = dict(kind='primitive', primitive='json', ref=None, definition=None)
QUALITY = {'references/quality-guidance.md', 'assets/plan-spec-template.md',
           'assets/orchestration-result-template.md'}
QUALITY_PATHS = {PACKAGE / member for member in QUALITY}

# Required args, original optional args (then the explicit optional context),
# variants, and (export name, variants, pointer, carrier) are the public baseline.
INVENTORY = {
    ('delivery', 'reviewed-plan'): (
        'goal baseline', 'accepted_plan source_evidence context', 'ReviewedPlan',
        [('plan_file', 'ReviewedPlan', '/value/plan_manifest', 'file'),
         ('value', 'ReviewedPlan', '/value', 'value')]),
    ('delivery', 'reviewed-change'): (
        'goal baseline', 'accepted_plan source_evidence context', 'ReviewedChange ReviewedPlan',
        [('plan_file', 'ReviewedPlan', '/value/plan_manifest', 'file'),
         ('candidate_file', 'ReviewedChange', '/value/candidate_manifest', 'file'),
         ('value', 'ReviewedChange ReviewedPlan', '/value', 'value')]),
    ('do-sth', 'perform'): (
        'task inputs procedure grant acceptance', '', 'BoundedResult',
        [('value', 'BoundedResult', '/value', 'value')]),
    ('implementation-review', 'change'): (
        'goal baseline contract candidate evidence', 'context', 'Decision',
        [('verdict', 'Decision', '/value/verdict', 'value')]),
    ('implementation-review', 'finding'): (
        'question baseline conclusion evidence', '', 'Decision',
        [('verdict', 'Decision', '/value/verdict', 'value')]),
    ('integration-review', 'combination'): (
        'task base target candidates combination evidence', '', 'Decision',
        [('verdict', 'Decision', '/value/verdict', 'value')]),
    ('investigation', 'finding'): (
        'question baseline criterion', 'context', 'Finding',
        [('value', 'Finding', '/value', 'value')]),
    ('loop-skill-creator', 'provide'): (
        'decision evidence scope', 'destination context', 'BoundCall Composition Method Operator',
        [('value', 'BoundCall Composition Method Operator', '/value', 'value')]),
    ('orchestration', 'outcome'): (
        'goal baseline acceptance', 'resume context', 'Outcome',
        [('value', 'Outcome', '/value', 'value')]),
    ('spec-review', 'plan'): (
        'goal baseline proposal evidence', 'context', 'Decision',
        [('verdict', 'Decision', '/value/verdict', 'value')]),
}

# The destination is either a repo-root file, a namespace/name#mode or a slot.
DEPENDENCIES = {
    ('delivery', 'reviewed-plan'): [
        ('file-references-spec-workflow.md', 'required', None, 'file', 'references/spec-workflow.md'),
        ('file-references-review-coordination.md', 'required', None, 'file', 'references/review-coordination.md'),
        ('loop-spec-review-plan', 'required', 'loop-spec-review-plan', 'loop', 'spec-review#plan'),
        ('skill-stage', 'required', 'skill-stage', 'skill', '$stage'),
        ('loop-investigation-finding', 'required', 'loop-investigation-finding', 'loop', 'investigation#finding')],
    ('implementation-review', 'change'): [
        ('skill-openspec-verify-change', 'optional', 'skill-openspec-verify-change', 'skill', '$openspec-verify-change')],
    ('investigation', 'finding'): [
        ('loop-implementation-review-finding', 'required', 'loop-implementation-review-finding', 'loop', 'implementation-review#finding'),
        ('file-references-extended-investigation-md', 'required', 'file-references-extended-investigation-md', 'file', 'references/extended-investigation.md'),
        ('file-method', 'required', 'file-method', 'file', '$method'),
        ('file-reading', 'required', 'file-reading', 'file', '$reading'),
        ('transfer', 'required', 'transfer', 'file', '/skills/composable-loops/references/call-contract.md')],
    ('loop-skill-creator', 'provide'): [
        ('file-entry-outline-md', 'required', 'file-entry-outline-md', 'file', 'entry-outline.md'),
        ('file-references-reusable-guidance-md', 'required', 'file-references-reusable-guidance-md', 'file', 'references/reusable-guidance.md'),
        ('loop-component', 'required', 'loop-component', 'loop', '$component')],
    ('orchestration', 'outcome'): [
        ('file-references-route-records-md', 'required', 'file-references-route-records-md', 'file', 'references/route-records.md'),
        ('file-references-review-gates-md', 'required', 'file-references-review-gates-md', 'file', 'references/review-gates.md'),
        ('file-references-recovery-md', 'required', 'file-references-recovery-md', 'file', 'references/recovery.md'),
        ('file-references-checkpoint-md', 'required', 'file-references-checkpoint-md', 'file', 'references/checkpoint.md'),
        ('loop-child', 'required', 'loop-child', 'loop', '$child'),
        ('loop-integration-review-combination', 'required', 'loop-integration-review-combination', 'loop', 'integration-review#combination'),
        ('owns-change-assurance', 'required', 'owns-change-assurance', 'file', 'references/combined-assurance.md'),
        ('freezes-plan', 'required', 'freezes-plan', 'file', 'references/combined-assurance.md'),
        ('needs-plan-review', 'required', 'needs-plan-review', 'loop', '$plan-review'),
        ('needs-change-review', 'required', 'needs-change-review', 'loop', '$change-review'),
        ('needs-finding-review', 'required', 'needs-finding-review', 'loop', '$finding-review')],
    ('spec-review', 'plan'): [
        ('skill-openspec-explore', 'optional', 'skill-openspec-explore', 'skill', '$openspec-explore')],
}
DEPENDENCIES[('delivery', 'reviewed-change')] = DEPENDENCIES[('delivery', 'reviewed-plan')] + [
    ('file-references-check-the-change-md', 'required', 'file-references-check-the-change-md', 'file', 'references/check-the-change.md'),
    ('file-references-iterative-delivery-md', 'required', 'file-references-iterative-delivery-md', 'file', 'references/iterative-delivery.md'),
    ('loop-implementation-review-change', 'required', 'loop-implementation-review-change', 'loop', 'implementation-review#change')]


def attachment(member):
    return dict(workspace=None, fullcommit=None, member=member, receivingrole='attachment')


def declaration(name):
    return yaml.safe_load((OPERATORS / name / 'signature.yaml').read_bytes())


def documents():
    for name in NAMES:
        yield from sorted((OPERATORS / name).rglob('*.md'))


class EntryAssets(unittest.TestCase):
    def test_eight_thin_discoverable_entries(self):
        for name in NAMES:
            with self.subTest(operator=name):
                text = (OPERATORS / name / 'SKILL.md').read_text()
                front = yaml.safe_load(text.split('---', 2)[1])
                self.assertEqual(set(front), {'name', 'description'})
                self.assertEqual(front['name'], name)
                self.assertTrue(front['description'])
                for link in ('[Public signature](signature.yaml)',
                             '[Semantic contract](semantics.md)',
                             '[Procedure](procedures/run.md)'):
                    self.assertIn(link, text)
                self.assertNotIn('```yaml', text)
                self.assertNotIn('loop_profile', text)

    def test_preserved_modes_args_variants_and_exports(self):
        seen = set()
        for name in NAMES:
            signature = declaration(name)
            self.assertEqual(signature['operator'], name)
            self.assertEqual(signature['catalog'], CATALOG)
            self.assertEqual(signature['kind'], 'signature')
            for mode in signature['modes']:
                key = name, mode['name']
                with self.subTest(operator=name, mode=mode['name']):
                    required, optional, variants, exports = INVENTORY[key]
                    expected = [dict(name=arg, required=needed, carrier='file', type=FILE_TYPE)
                                for needed, args in ((True, required), (False, optional))
                                for arg in args.split()]
                    self.assertEqual(mode['args'], expected)
                    self.assertEqual(mode['variants'], variants.split())
                    self.assertEqual(mode['exports'], [
                        dict(name=export, variants=admitted.split(), pointer=pointer,
                             carrier=carrier, type=FILE_TYPE if carrier == 'file' else JSON_TYPE)
                        for export, admitted, pointer, carrier in exports])
                seen.add(key)
        self.assertEqual(seen, set(INVENTORY))

    def test_preserved_dependencies_and_declared_condition_materials(self):
        for name in NAMES:
            for mode in declaration(name)['modes']:
                with self.subTest(operator=name, mode=mode['name']):
                    expected = []
                    rows = DEPENDENCIES.get((name, mode['name']), [])
                    for ident, strength, activation, kind, target in rows:
                        use = dict(kind=kind, name=None, mode=None, slot=None, ref=None)
                        if target.startswith('$'):
                            use['slot'] = target[1:]
                        elif kind == 'loop':
                            use['name'], use['mode'] = target.split('#')
                        else:
                            member = target[1:] if target.startswith('/') else (
                                'skills/composable-loops/operators/' + name + '/' + target)
                            use['ref'] = attachment(member)
                        expected.append(dict(id=ident, strength=strength, use=use, activation=activation))
                    self.assertEqual(mode['dependencies'], expected)
                    materials = [arg['name'] for arg in mode['args'] if arg['required']] + ['context']
                    self.assertEqual(mode['conditions'], [
                        dict(name=activation, materials=materials,
                             semantics=attachment(f'skills/composable-loops/operators/{name}/semantics.md'))
                        for _, _, activation, _, _ in rows if activation is not None])

    def test_whole_owned_resources_and_direct_provider_sources_exist(self):
        for name in NAMES:
            signature = declaration(name)
            member = f'skills/composable-loops/operators/{name}/'
            self.assertEqual(signature['core'], attachment('skills/composable-loops/SKILL.md'))
            self.assertEqual(signature['semantics'], attachment(member + 'semantics.md'))
            for mode in signature['modes']:
                self.assertEqual(mode['procedure'], attachment(member + 'procedures/run.md'))
                for ref in [signature['core'], signature['semantics'], mode['procedure']] + [
                        d['use']['ref'] for d in mode['dependencies'] if d['use']['ref'] is not None]:
                    path = ROOT / ref['member']
                    self.assertEqual(path.relative_to(ROOT).as_posix(), ref['member'])
                    self.assertNotIn('..', path.relative_to(ROOT).parts)
                    self.assertNotIn('#', ref['member'])
                    self.assertTrue(path.is_file(), str(path))
                    self.assertFalse(path.is_symlink(), str(path))
                for dep in mode['dependencies']:
                    use = dep['use']
                    if use['kind'] == 'loop' and use['slot'] is None:
                        self.assertIn((use['name'], use['mode']), INVENTORY)

    def test_authored_markdown_links_except_explicit_quality_join(self):
        for path in documents():
            # Ignore illustrative code, including the not-installed compare sample.
            text = re.sub(r'(?ms)^(```|~~~)[^\n]*\n.*?^\1[ \t]*$', '', path.read_text())
            for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
                parsed = urlsplit(link)
                if parsed.scheme or not parsed.path:
                    continue
                target = (path.parent / unquote(parsed.path)).resolve()
                with self.subTest(source=str(path.relative_to(ROOT)), link=link):
                    self.assertTrue(target.is_relative_to(ROOT))
                    if target not in QUALITY_PATHS:
                        self.assertTrue(target.is_file(), str(target))

    def test_quality_links_are_owned_role_aids(self):
        for name in set(NAMES) - {'do-sth'}:
            self.assertIn('../../references/quality-guidance.md',
                          (OPERATORS / name / 'semantics.md').read_text())
        for name in ('delivery', 'loop-skill-creator'):
            self.assertIn('../../assets/plan-spec-template.md',
                          (OPERATORS / name / 'semantics.md').read_text())
        self.assertIn('../../assets/orchestration-result-template.md',
                      (OPERATORS / 'orchestration/semantics.md').read_text())

    def test_quality_asset_join_closure(self):
        missing = sorted(str(path.relative_to(ROOT)) for path in QUALITY_PATHS if not path.is_file())
        if missing:
            self.skipTest('Q join pending: ' + ', '.join(missing))

    def test_no_old_inline_policy_grammar_in_current_owned_assets(self):
        for path in documents():
            text = path.read_text()
            for retired in ('loop_profile:', 'profile-2', 'policy_refs:',
                            'different_executor:', 'fresh_context:', 'one_independent_combination'):
                self.assertNotIn(retired, text, str(path))

    def test_creator_teaches_current_separate_file_sample(self):
        text = (OPERATORS / 'loop-skill-creator/entry-outline.md').read_text()
        sample = yaml.safe_load(re.search(r'```yaml\n(.*?)\n```', text, re.S).group(1))
        self.assertEqual(sample['operator'], 'compare')
        self.assertEqual(sample['catalog'], CATALOG)
        self.assertEqual(sample['modes'][0]['variants'], ['Within', 'Exceeded'])
        self.assertEqual(sample['modes'][0]['dependencies'], [])
        self.assertEqual(sample['modes'][0]['procedure'],
                         attachment('skills/compare/procedures/compare.md'))
        self.assertEqual([(arg['name'], arg['required']) for arg in sample['modes'][0]['args']],
                         [('observed', True), ('limit', True), ('label', False)])

    def test_review_continuity_text_does_not_reintroduce_replacement_rule(self):
        # This is a wording regression, not a proof that an actual reviewer qualifies.
        for name in ('spec-review', 'implementation-review', 'integration-review'):
            text = re.sub(r'\s+', ' ', (OPERATORS / name / 'semantics.md').read_text())
            self.assertIn('Initial review starts in a fresh independent context', text)
            self.assertIn('complete changed subject to the same reviewer', text)
            self.assertIn('separately issued review call/occurrence with this retained reviewer', text)
            self.assertIn('every actual producer', text)
            self.assertIn('findings and checkpoint the affected gate', text)
            for old in ('seek a fresh review', 'give a fresh context the whole new revision',
                        'A new reviewer who has not seen the earlier rounds'):
                self.assertNotIn(old, text)

    def test_shared_selected_signature_parser_accepts_entries_and_creator_sample(self):
        shared = PACKAGE / 'scripts/loopstate/signatures.py'
        if not shared.is_file():
            self.skipTest('I-signature join pending: ' + str(shared.relative_to(ROOT)) +
                          ' parse_signature(data:bytes)->dict')
        sys.path.insert(0, str(PACKAGE / 'scripts'))
        try:
            parse_signature = importlib.import_module('loopstate.signatures').parse_signature
            for name in NAMES:
                with self.subTest(operator=name):
                    parsed = parse_signature((OPERATORS / name / 'signature.yaml').read_bytes())
                    self.assertEqual(parsed['operator'], name)
            outline = (OPERATORS / 'loop-skill-creator/entry-outline.md').read_text()
            sample = re.search(r'```yaml\n(.*?)\n```', outline, re.S).group(1).encode()
            self.assertEqual(parse_signature(sample)['operator'], 'compare')
        finally:
            sys.path.pop(0)

    def test_active_reference_branches_use_no_retired_wire_examples(self):
        for name in NAMES:
            self.assertEqual(sorted(path.relative_to(OPERATORS / name).as_posix()
                                    for path in (OPERATORS / name).rglob('*.yaml')),
                             ['signature.yaml'])
        for path in documents():
            text = path.read_text()
            for retired in ('profile: 2', 'yaml loop-records', 'retry_series:',
                            'one_independent_combination', 'independent: true | false | null',
                            'seek a fresh review', 'each in a fresh context',
                            'fresh reviewer assess the complete change',
                            'Do not continue this call under amended terms'):
                self.assertNotIn(retired, text, str(path.relative_to(ROOT)))
        route = OPERATORS / 'orchestration/references/route-packet/route.md'
        self.assertIn('not a machine State', route.read_text())
        self.assertIn('not observed agent executions',
                      (OPERATORS / 'spec-review/references/cold-call.md').read_text())

    def test_nonterminal_input_revision_and_direction_history_boundaries(self):
        for name in NAMES:
            text = re.sub(r'\s+', ' ', (OPERATORS / name / 'semantics.md').read_text())
            for phrase in ('caller proposes input changes', 'owning callee accepts or rejects',
                           'safe point', 'same nonterminal invocation',
                           'lifetime budgets', 'Acceptance cannot revive a terminal invocation',
                           'one local publication', 'exactly seven JSON State kinds',
                           'local Git metadata'):
                self.assertIn(phrase, text, name)
        for member in ('delivery/references/review-coordination.md',
                       'orchestration/references/recovery.md'):
            text = (OPERATORS / member).read_text()
            for phrase in ('entitled recursive host prefix', 'actual workspace',
                           'actual qualified service', 'DIRECT',
                           'three further qualifying failures'):
                self.assertIn(phrase, text.lower() if phrase.islower() else text, member)

    def test_direction_threshold_examples_distinguish_early_action_from_service(self):
        # Source-grounded stipulated cases from O38 and the approved feedback
        # early-service scenario. This checks the published examples, not a
        # second ledger, prose classifier or runtime accounting implementation.
        text = re.sub(r'\s+', ' ',
                      (OPERATORS / 'orchestration/references/recovery.md').read_text())
        cases = (
            ('Two established failures and a common cause', 'Three established failures', (
                '(lo, hi) = (2, 2)', 'Reconsider and inspect the verified cause',
                'correct or revise the route within authority',
                'No mandatory service is due and service.issue is not permitted',
                'does not prohibit early evidence-driven action')),
            ('Three established failures', 'Two plus an unknown', (
                '(lo, hi) = (3, 3)', 'Hold the next affected retry/correction',
                'obtain mandatory independent cumulative direction service',
                'A receipt alone does not release it')),
            ('Two plus an unknown', 'An early issue already happened', (
                '(lo, hi) = (0, 3)', 'Hold and reconcile',
                'do not count the unknown as failure or commission service',
                'later add establishes (3, 3)', 'later applicable reset establishes (0, 0)')),
        )
        for start, end, phrases in cases:
            with self.subTest(case=start):
                self.assertTrue('**' + start + ':**' in text, 'Missing published case: ' + start)
                case = text.split('**' + start + ':**', 1)[1].split('**' + end + ':**', 1)[0]
                for phrase in phrases:
                    self.assertTrue(phrase in case, start + ': ' + phrase)
        self.assertTrue('same retained reviewer' in text)

    def test_actual_early_direction_history_is_not_erased_or_authorized(self):
        text = re.sub(r'\s+', ' ',
                      (OPERATORS / 'orchestration/references/recovery.md').read_text())
        self.assertTrue('**An early issue already happened:**' in text, 'Missing actual early-issue case')
        case = text.split('**An early issue already happened:**', 1)[1].split(
            '## Actual cumulative direction service', 1)[0]
        for phrase in ('two established failures', 'actual distinct DIRECT issue E',
                       'Record E, retain its policy violation',
                       'consume one of the three lifetime positions with no refund',
                       'Registration leaves (lo, hi) = (2, 2), adds no failure',
                       'neither retroactive commission permission nor qualified service',
                       'alias of E consumes no second position',
                       'mere self-reconsideration consumes none',
                       "not automatic reuse of E's old report"):
            self.assertTrue(phrase in case, 'Actual early-issue case: ' + phrase)
        for phrase in ('at the then-issued prefix rather than the issue or receipt cut',
                       'identified as third in known actual order when qualified',
                       'Three occupied positions alone', 'do not create that boundary',
                       'same host call one parent edge'):
            self.assertTrue(phrase in text, 'Actual qualified boundary: ' + phrase)

    def test_direction_callers_do_not_turn_common_cause_into_early_service(self):
        # These are actual selected caller/procedure paths, not only the two
        # initial finding lines. Semantic suitability still needs human review.
        for member in ('delivery/semantics.md', 'orchestration/semantics.md',
                       'delivery/references/review-coordination.md',
                       'orchestration/references/combined-assurance.md',
                       'orchestration/references/recovery.md',
                       'delivery/procedures/run.md', 'orchestration/procedures/run.md'):
            text = re.sub(r'\s+', ' ', (OPERATORS / member).read_text())
            with self.subTest(member=member):
                for phrase in ('three established', 'Before that threshold',
                               'not an early independent direction commission',
                               'early/off-policy', 'capacity'):
                    observed = text.lower() if phrase == 'three established' else text
                    self.assertTrue(phrase in observed, member + ': ' + phrase)
        creator = re.sub(r'\s+', ' ',
                         (OPERATORS / 'loop-skill-creator/entry-outline.md').read_text())
        self.assertTrue('Do not invent a mandatory service at two failures' in creator)
        self.assertTrue('or forbid supported early action' in creator)
        for path in documents():
            text = re.sub(r'\s+', ' ', path.read_text())
            for retired in ('At three, or earlier on a verified common cause',
                            'or an earlier verified common cause, require cumulative independent',
                            'or earlier if a common cause is verified',
                            'or an earlier common cause',
                            'resolve E or obtain the required direction judgment',
                            'resolve it or hold/review before issuing'):
                self.assertFalse(retired in text, str(path.relative_to(ROOT)) + ': ' + retired)

    def test_shared_schema_accepts_ordinary_cold_call_return_samples(self):
        if not (PACKAGE / 'scripts/loopstate/schema.py').is_file():
            self.skipTest('I-shape join pending: loopstate/schema.py and codec.py')
        sys.path.insert(0, str(PACKAGE / 'scripts'))
        try:
            codec = importlib.import_module('loopstate.codec')
            schema = importlib.import_module('loopstate.schema')
            packet = OPERATORS / 'spec-review/references/cold-packet'
            for name, status in (('a', 'result'), ('b', 'checkpoint'), ('c', 'failed')):
                call = codec.parse_json((packet / (name + '-call.json')).read_bytes())
                returned = codec.parse_json((packet / (name + '-return.json')).read_bytes())
                schema.validate_record(call, 'state.call')
                schema.validate_record(returned, 'state.return')
                self.assertEqual((call['invocation'], call['dispatch']),
                                 (returned['invocation'], returned['dispatch']))
                self.assertEqual(returned['status'], status)
                self.assertIsNone(call['binding'])
                self.assertIsNone(returned['materialization'])
                for attachment in call['attachments'] + returned['attachments']:
                    ref = attachment['ref']
                    schema.validate_ref(ref, 'attachment')
                    self.assertIsNone(ref['workspace'])
                    self.assertIsNone(ref['fullcommit'])
                    self.assertNotIn('#', ref['member'])
                    self.assertTrue((ROOT / ref['member']).is_file(), ref['member'])
            # JSON spelling does not change an opaque attachment into a State.
            data = (packet / 'decision.json').read_bytes()
            self.assertIs(schema.validate_record(data, 'attachment'), data)
        finally:
            sys.path.pop(0)

    def test_shared_entry_reader_inspects_each_actual_mode(self):
        if not (PACKAGE / 'scripts/loopstate/entry.py').is_file():
            self.skipTest('Parent join pending: loopstate/entry.py with real signature/shape dependencies')
        sys.path.insert(0, str(PACKAGE / 'scripts'))
        try:
            inspect_entry = importlib.import_module('loopstate.entry').inspect_entry
            for name, mode in INVENTORY:
                with self.subTest(operator=name, mode=mode):
                    entry = inspect_entry(OPERATORS / name, ROOT, mode=mode)
                    self.assertEqual(entry.metadata['name'], name)
                    self.assertEqual(entry.signature['operator'], name)
                    self.assertEqual(set(entry.readings), {
                        PACKAGE / 'SKILL.md', OPERATORS / name / 'signature.yaml',
                        OPERATORS / name / 'semantics.md',
                        OPERATORS / name / 'procedures/run.md'})
        finally:
            sys.path.pop(0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--workspace', type=Path)
    args, remaining = parser.parse_known_args()
    if args.workspace is not None:
        ROOT = args.workspace.resolve(strict=True)
        PACKAGE = ROOT / 'skills/composable-loops'
        OPERATORS = PACKAGE / 'operators'
        QUALITY_PATHS = {PACKAGE / member for member in QUALITY}
    unittest.main(argv=[sys.argv[0], *remaining])
