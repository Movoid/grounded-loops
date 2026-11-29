"""Retained offline-maintenance contracts on physical delivered installations."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MEMBER = Path("skills/composable-loops")
FIXTURES = ROOT / "tests/fixtures/package-maintenance"
SENTINEL = "Migration review sentinel: preserve exact source custody before every consequential handoff."
PROBE = r'''
import json, os, runpy, sys
from pathlib import Path
root = Path(sys.argv[1]).absolute()
source = Path(sys.argv[2]).absolute()
reads, installed_reads, fixture_reads = [], [], []
def opened(event, args):
    if event == "open" and isinstance(args[0], (str, bytes)):
        path = Path(os.fsdecode(args[0])).absolute()
        if path.is_relative_to(source) and not path.is_relative_to(root):
            reads.append(str(path))
        if path.is_relative_to(root):
            installed_reads.append(path.relative_to(root).as_posix())
        if path.is_relative_to(root.parent):
            fixture_reads.append(str(path))
sys.addaudithook(opened)
script = root / "scripts/check-package.py"
sys.argv = [str(script), *sys.argv[3:]]
try:
    runpy.run_path(str(script), run_name="__main__")
except SystemExit as exc:
    code = exc.code
else:
    code = 0
origins = {name: str(Path(module.__file__).absolute())
           for name, module in sys.modules.items()
           if (name == "loopstate" or name.startswith("loopstate."))
           and getattr(module, "__file__", None)}
print("OBSERVATION=" + json.dumps({"origins": origins, "foreign_reads": reads, "installed_reads": sorted(set(installed_reads)), "fixture_reads": sorted(set(fixture_reads))}, sort_keys=True), file=sys.stderr)
raise SystemExit(code)
'''


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        member = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[member] = ["link", os.readlink(path)]
        elif path.is_dir():
            result[member] = ["directory"]
        else:
            result[member] = ["file", hashlib.sha256(path.read_bytes()).hexdigest()]
    return result


class PackageMaintenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (FIXTURES / "runs").mkdir(exist_ok=True)
        cls.run_root = Path(tempfile.mkdtemp(prefix="actual-", dir=FIXTURES / "runs"))
        cls.source_before = inventory(ROOT / MEMBER)
        print("Physical maintenance evidence: " + str(cls.run_root), flush=True)

    @classmethod
    def tearDownClass(cls):
        if inventory(ROOT / MEMBER) != cls.source_before:
            raise AssertionError("source distribution changed")

    def setUp(self):
        self.case = self.run_root / self._testMethodName
        self.case.mkdir()
        self.counter = 0

    def install(self, name="full", keep=None, repository=False):
        root = self.case / name / "layout"
        root.mkdir(parents=True)
        def excluded(directory, names):
            ignored = {n for n in names if n == "__pycache__" or n.endswith(".pyc")}
            if Path(directory) == ROOT / MEMBER / "operators" and keep is not None:
                ignored.update(n for n in names if n not in keep)
            return ignored
        shutil.copytree(ROOT / MEMBER, root / MEMBER, ignore=excluded, symlinks=True)
        (root / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts/check-package.py", root / "scripts/check-package.py", follow_symlinks=False)
        if repository:
            for member in ("README.md", "SOURCES.md", "docs/INTENT.md"):
                path = root / member
                path.parent.mkdir(exist_ok=True)
                shutil.copy2(ROOT / member, path, follow_symlinks=False)
        self.assertFalse(any(p.is_symlink() for p in root.rglob("*")))
        return root

    def append(self, root, member, text):
        path = root / MEMBER / member
        path.write_text(path.read_text() + "\n" + text + "\n")
        return path

    def audit(self, root, *flags):
        self.counter += 1
        prefix = root.parent / ("audit-%03d" % self.counter)
        before = inventory(root)
        argv = [sys.executable, "-I", "-B", "-c", PROBE, str(root), str(ROOT), *flags]
        completed = subprocess.run(argv, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   env={"PATH": os.defpath, "LANG": "C.UTF-8"}, timeout=30)
        after = inventory(root)
        observation = [line for line in completed.stderr.splitlines() if line.startswith("OBSERVATION=")]
        metadata = json.loads(observation[0].split("=", 1)[1]) if len(observation) == 1 else None
        record = {"argv": argv, "cwd": str(root), "returncode": completed.returncode,
                  "stdout": completed.stdout, "stderr": completed.stderr, "observation": metadata,
                  "before": before, "after": after, "changed": before != after}
        prefix.with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n")
        self.assertEqual(before, after, str(prefix))
        self.assertNotIn("Traceback", completed.stderr, completed.stderr)
        self.assertIsNotNone(metadata, completed.stderr)
        self.assertEqual(metadata["foreign_reads"], [], metadata)
        self.assertIn("loopstate.signatures", metadata["origins"])
        for name, origin in metadata["origins"].items():
            self.assertTrue(Path(origin).is_relative_to(root / MEMBER / "scripts"), (name, origin))
        return completed, json.loads(completed.stdout)

    def assert_ok(self, run):
        completed, result = run
        self.assertEqual(completed.returncode, 0, result)
        self.assertEqual(result["status"], "ok", result)
        self.assertIs(result["changed"], False)
        self.assertIsNone(result["snapshot"])
        self.assertEqual(set(result), {"version", "request_id", "command", "status", "changed",
                                       "snapshot", "items", "data", "diagnostics"})
        self.assertTrue(all(d["item"] is None and d["phase"] == "verify" and d["effects"] == "none"
                            and ((d["code"] == "CONTENT_CONFLICT" and (d["field"] or "").startswith("advisory:duplicate-prose:"))
                                 or (d["code"] == "PENDING" and (d["field"] or "").startswith("scope:")))
                            for d in result["diagnostics"]), result)
        return result

    def assert_damage(self, run, code, *locations):
        completed, result = run
        self.assertEqual(completed.returncode, 2, result)
        self.assertEqual(result["status"], "invalid", result)
        self.assertTrue(any(d["code"] == code and all(location in (d["field"] or "") for location in locations)
                            for d in result["diagnostics"]), result)
        return result

    def test_actual_full_and_trimmed_installations(self):
        entries = {p.name for p in (ROOT / MEMBER / "operators").iterdir() if p.is_dir()}
        for name, keep in (("full", None), ("no-delivery", entries - {"delivery"}),
                           ("minimal", {"orchestration", "do-sth"}), ("investigation", {"investigation"})):
            with self.subTest(name=name):
                self.assert_ok(self.audit(self.install(name, keep)))

    def test_broken_local_path_and_intact_control(self):
        root = self.install()
        self.assert_ok(self.audit(root))
        path = self.append(root, "SKILL.md", "[required](references/migration-required-missing.md)")
        line = len(path.read_text().splitlines())
        self.assert_damage(self.audit(root), "OBJECT_MISSING", "SKILL.md:" + str(line), "migration-required-missing.md")

    def test_fragment_and_reference_link_forms(self):
        root = self.install()
        self.append(root, "references/quality-guidance.md", "# Maintenance target\n\nSetext target\n-------------\n")
        self.append(root, "SKILL.md", "[good](references/quality-guidance.md#maintenance-target)\n[setext][valid-target]\n\n[valid-target]: references/quality-guidance.md#setext-target")
        self.assert_ok(self.audit(root))
        self.append(root, "SKILL.md", "[bad](references/quality-guidance.md#migration-missing-fragment)")
        self.assert_damage(self.audit(root), "MEMBER_INVALID", "SKILL.md:", "migration-missing-fragment")

    def test_concrete_required_resource_and_optional_conditional_external_contrasts(self):
        for label in ("required", "optional", "conditional", "external"):
            with self.subTest(declaration=label):
                root = self.install(label)
                path = root / MEMBER / "operators/delivery/signature.yaml"
                text = path.read_text().replace("member: skills/composable-loops/operators/delivery/references/spec-workflow.md",
                                                "member: skills/composable-loops/operators/delivery/references/migration-missing.md")
                if label == "optional":
                    text = text.replace("- id: file-references-spec-workflow.md\n    strength: required", "- id: file-references-spec-workflow.md\n    strength: optional")
                elif label == "conditional":
                    text = text.replace("member: skills/composable-loops/operators/delivery/references/migration-missing.md\n        receivingrole: attachment\n    activation: null",
                                        "member: skills/composable-loops/operators/delivery/references/migration-missing.md\n        receivingrole: attachment\n    activation: skill-stage")
                elif label == "external":
                    text = text.replace("workspace: null\n        fullcommit: null\n        member: skills/composable-loops/operators/delivery/references/migration-missing.md",
                                        "workspace: /unavailable-external-package\n        fullcommit: " + "a" * 40 + "\n        member: skills/composable-loops/operators/delivery/references/migration-missing.md")
                path.write_text(text)
                if label in {"optional", "conditional"}:
                    self.append(root, "operators/delivery/SKILL.md", "[scoped aid](references/migration-missing.md)")
                run = self.audit(root)
                if label == "required":
                    self.assert_damage(run, "OBJECT_MISSING", "delivery/signature.yaml", "reviewed-plan", "migration-missing.md")
                else:
                    self.assert_ok(run)

    def test_duplicate_prose_is_located_nonfailing_and_excludes_examples(self):
        root = self.install()
        first = self.append(root, "references/call-contract.md", SENTINEL)
        first_line = len(first.read_text().splitlines())
        second = self.append(root, "references/file-interface.md", SENTINEL)
        second_line = len(second.read_text().splitlines())
        self.append(root, "references/quality-guidance.md", "```text\n" + SENTINEL + "\n```\n\n> " + SENTINEL + "\n\n`" + SENTINEL + "`")
        for member in ("references/call-contract.md", "references/quality-guidance.md"):
            self.append(root, member, "Maintenance table | value\n--- | ---\nCopied cell | copied cell")
        result = self.assert_ok(self.audit(root))
        fields = [d["field"] for d in result["diagnostics"] if (d["field"] or "").startswith("advisory:duplicate-prose:")
                  and "call-contract.md:" + str(first_line) in d["field"]]
        self.assertEqual(len(fields), 1, result)
        self.assertIn("file-interface.md:" + str(second_line), fields[0])
        self.assertNotIn("quality-guidance.md", fields[0])
        table_line = next(i for i, line in enumerate(first.read_text().splitlines(), 1) if line.startswith("Maintenance table |"))
        self.assertFalse(any("call-contract.md:" + str(table_line) in (d["field"] or "") for d in result["diagnostics"]), result)

    def test_fenced_inline_and_external_links_are_not_missing_assets(self):
        root = self.install()
        self.append(root, "SKILL.md", "```markdown\n[fiction](not-installed.md#missing)\n```\n\n> ```markdown\n> [quoted fiction](not-installed-either.md)\n> ```\n\n`[literal](also-not-installed.md)`\n\n[external](https://example.invalid/absent#missing)\n\n[dynamic](${provider}/reading.md)")
        self.assert_ok(self.audit(root))

    def test_subset_isolates_damaged_unselected_sibling(self):
        root = self.install()
        (root / MEMBER / "operators/delivery/signature.yaml").write_text("bad: [\n")
        self.append(root, "operators/delivery/SKILL.md", "[bad](missing-in-delivery.md)")
        self.assert_ok(self.audit(root, "--subset"))
        self.assert_damage(self.audit(root), "SHAPE", "delivery/signature.yaml")

    def test_images_are_local_assets_but_escaped_markup_is_not_a_link(self):
        root = self.install()
        self.append(root, "SKILL.md", r"\[literal](not-installed.md)")
        self.assert_ok(self.audit(root))
        self.append(root, "SKILL.md", "![required image](references/missing-image.png)")
        self.assert_damage(self.audit(root), "OBJECT_MISSING", "SKILL.md:", "missing-image.png")

    def test_subset_checks_selected_markdown_without_reading_other_siblings(self):
        root = self.install()
        self.append(root, "operators/investigation/SKILL.md", "[selected](selected-missing.md)")
        self.assert_damage(self.audit(root, "--subset"), "OBJECT_MISSING", "investigation/SKILL.md:", "selected-missing.md")
        record = json.loads((root.parent / "audit-001.json").read_text())
        reads = record["observation"]["installed_reads"]
        self.assertTrue(any("operators/investigation/" in p for p in reads), reads)
        self.assertFalse(any("operators/delivery/" in p for p in reads), reads)

    def test_symlink_target_is_diagnosed_without_reading_it(self):
        root = self.install()
        outside = root.parent / "outside.md"
        outside.write_text("# Must not be read\n")
        (root / MEMBER / "references/linked.md").symlink_to(outside)
        self.append(root, "SKILL.md", "[escape](references/linked.md)")
        self.assert_damage(self.audit(root), "PATH_BOUNDARY", "linked.md")
        record = json.loads((root.parent / "audit-001.json").read_text())
        self.assertNotIn(str(outside), record["observation"]["fixture_reads"])

    def test_real_heading_labels_and_nonheading_locators(self):
        # O4 derives these labels from visible text, not the tested slugger.
        cases = (
            ("linked", "## Read the [call contract](call-contract.md)\n", "read-the-call-contract", True),
            ("destination-not-label", "## Read the [call contract](call-contract.md)\n", "read-the-call-contractcall-contractmd", False),
            ("reference", "## Read [the contract][contract]\n\n[contract]: call-contract.md\n", "read-the-contract", True),
            ("formatted", "## Read **the** `call` _contract_\n", "read-the-call-contract", True),
            ("code-is-literal", "## Read `[call](contract.md)`\n", "read-callcontractmd", True),
            ("code-emphasis-literal", "## Use `_raw_`\n", "use-_raw_", True),
            ("visible-autolink", "## <https://example.invalid/guide>\n", "httpsexampleinvalidguide", True),
            ("title-not-label", '## [Read **call**](call-contract.md "not visible")\n', "read-call", True),
            ("angle-destination", "## [Read](<call-contract.md>)\n", "read", True),
            ("escaped-link-literal", r"## Read \[call](contract.md)" + "\n", "read-callcontractmd", True),
            ("html-in-heading", '## Read <span id="hidden">the contract</span>\n', "read-the-contract", True),
            ("html-id", '## Topic\n\n<a id="hidden"></a>\n', "hidden", False),
            ("html-name", '<a name="hidden"></a>\n', "hidden", False),
            ("attribute-in-code", 'Text `id="hidden"`\n', "hidden", False),
            ("setext-linked", "Read the [call contract](call-contract.md)\n-----------------------------------------\n", "read-the-call-contract", True),
            ("duplicates", "## Topic\n\n## Topic\n", "topic-1", True),
            ("slug-collision", "## Topic\n\n## Topic\n\n## Topic-1\n", "topic-1-1", True),
            ("fenced", "```markdown\n## Hidden\n```\n", "hidden", False),
            ("indented", "    ## Hidden\n", "hidden", False),
            ("list-is-not-setext", "- Hidden\n--------\n", "--hidden", False),
            ("line-citation", "## Topic\n", "L1", False),
            ("wrong-fragment", "## Topic\n", "absent", False),
            ("whole-file", "Ordinary whole-file reading.\n", "", True),
        )
        for label, body, fragment, valid in cases:
            with self.subTest(label=label):
                root = self.install(label)
                (root / MEMBER / "references/maintenance-heading.md").write_text(body)
                target = "references/maintenance-heading.md" + ("#" + fragment if fragment else "")
                source = self.append(root, "SKILL.md", "[selected reading](" + target + ")")
                line = len(source.read_text().splitlines())
                run = self.audit(root)
                if valid:
                    self.assert_ok(run)
                else:
                    self.assert_damage(run, "MEMBER_INVALID", "SKILL.md:" + str(line), target)

    def test_repository_readme_and_same_missing_target_from_common(self):
        for label in ("intact", "readme", "common", "repository-target"):
            with self.subTest(source=label):
                root = self.install(label, repository=True)
                if label == "readme":
                    source = root / "README.md"
                    target = "skills/composable-loops/references/maintenance-missing.md"
                elif label == "common":
                    source = root / MEMBER / "SKILL.md"
                    target = "references/maintenance-missing.md"
                elif label == "repository-target":
                    source = root / "README.md"
                    target = "docs/maintenance-missing.md"
                else:
                    source = target = None
                if source is not None:
                    source.write_text(source.read_text() + "\n[required reading](" + target + ")\n")
                    line = len(source.read_text().splitlines())
                    self.assert_damage(self.audit(root), "OBJECT_MISSING", source.relative_to(root).as_posix() + ":" + str(line), target)
                else:
                    self.assert_ok(self.audit(root))
                record = json.loads((root.parent / ("audit-%03d.json" % self.counter)).read_text())
                self.assertIn("README.md", record["observation"]["installed_reads"])

    def test_repository_targets_are_bounded_not_recursive_inventory(self):
        root = self.install(repository=True)
        target = root / "docs/maintenance-target.md"
        target.write_text("# Repository target\n\n[not a selected source](deep-missing.md)\n")
        unrelated = root / "docs/unrelated.md"
        unrelated.write_text("[unrelated](missing.md)\n")
        readme = root / "README.md"
        readme.write_text(readme.read_text() + "\n[whole](docs/maintenance-target.md)\n[section](docs/maintenance-target.md#repository-target)\n")
        self.assert_ok(self.audit(root))
        record = json.loads((root.parent / "audit-001.json").read_text())
        self.assertIn("docs/maintenance-target.md", record["observation"]["installed_reads"])
        self.assertNotIn("docs/unrelated.md", record["observation"]["installed_reads"])
        readme.write_text(readme.read_text() + "\n[wrong section](docs/maintenance-target.md#absent)\n")
        self.assert_damage(self.audit(root), "MEMBER_INVALID", "README.md:", "maintenance-target.md#absent")

    def test_repository_scope_does_not_leak_to_subset_or_standalone(self):
        root = self.install("subset", repository=True)
        readme = root / "README.md"
        readme.write_text(readme.read_text() + "\n[not selected](docs/missing.md)\n")
        self.assert_ok(self.audit(root, "--subset"))
        record = json.loads((root.parent / "audit-001.json").read_text())
        self.assertNotIn("README.md", record["observation"]["installed_reads"])
        self.assertFalse(any("operators/delivery/" in p for p in record["observation"]["installed_reads"]))
        root = self.install("standalone", keep={"orchestration", "do-sth"})
        outside = root.parent / "README.md"
        outside.write_text("[not selected](missing.md)\n")
        self.assert_ok(self.audit(root))
        record = json.loads((root.parent / "audit-002.json").read_text())
        self.assertNotIn(str(outside), record["observation"]["fixture_reads"])
        root = self.install("trimmed-with-readme", keep={"orchestration", "do-sth"}, repository=True)
        readme = root / "README.md"
        readme.write_text(readme.read_text() + "\n[omitted sibling](skills/composable-loops/operators/delivery/SKILL.md)\n")
        self.assert_ok(self.audit(root))

    def test_repository_readme_and_targets_do_not_follow_symlinks(self):
        for label in ("readme", "target", "escape"):
            with self.subTest(boundary=label):
                root = self.install(label)
                outside = root.parent / "outside.md"
                outside.write_text("# Outside must not be read\n")
                readme = root / "README.md"
                if label == "readme":
                    readme.symlink_to(outside)
                    target = "README.md"
                elif label == "target":
                    (root / "linked.md").symlink_to(outside)
                    readme.write_text("[unsafe](linked.md#outside-must-not-be-read)\n")
                    target = "linked.md"
                else:
                    readme.write_text("[escape](../outside.md#outside-must-not-be-read)\n")
                    target = "../outside.md"
                self.assert_damage(self.audit(root), "PATH_BOUNDARY", target)
                record = json.loads((root.parent / ("audit-%03d.json" % self.counter)).read_text())
                self.assertNotIn(str(outside), record["observation"]["fixture_reads"])


if __name__ == "__main__":
    unittest.main()
