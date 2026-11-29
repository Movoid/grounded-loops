"""Physical-copy installation regressions, not semantic/gate execution evidence.

Only child interpreters import loopstate, from the actual newly copied scripts.
No source-checkout fallback, pending-change fixtures or alternate YAML grammar.
Mutable copies and their command logs are retained under the ignored runs/.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_MEMBER = Path("skills/composable-loops")
PACKAGE = ROOT / PACKAGE_MEMBER
FIXTURES = ROOT / "tests/fixtures/state-installation"

# This probe is needed because the public check CLI intentionally returns no
# reading list/module origins. It only observes actual installed implementation.
PROBE = textwrap.dedent(r'''
    import json
    import os
    from pathlib import Path
    import runpy
    import sys
    root = Path(sys.argv[2]).resolve()
    scripts = root / "skills/composable-loops/scripts"
    action = sys.argv[1]
    if action == "script":
        script, arguments = sys.argv[3], sys.argv[4:]
        sys.argv = [script] + arguments
        try:
            runpy.run_path(script, run_name="__main__")
        except SystemExit as error:
            exit_code = error.code
        else:
            exit_code = 0
    else:
        sys.path.insert(0, str(scripts))
        from loopstate import signatures
        from loopstate.entry import inspect_entry
        if action == "entry":
            reads = []
            def opened(event, args):
                if event == "open" and isinstance(args[0], (str, bytes)):
                    path = Path(os.fsdecode(args[0])).absolute()
                    if path.is_relative_to(root):
                        reads.append(path.relative_to(root).as_posix())
            sys.addaudithook(opened)
            selected = sys.argv[4] if len(sys.argv) > 4 else None
            entry = inspect_entry(root / sys.argv[3], root, mode=selected)
            result = {"entry": entry.path.relative_to(root).as_posix(),
                      "operator": entry.signature["operator"],
                      "modes": [mode["name"] for mode in entry.signature["modes"]],
                      "readings": [p.relative_to(root).as_posix() for p in entry.readings],
                      "opened": sorted(set(reads))}
        elif action == "signature":
            value = signatures.parse_signature((root / sys.argv[3]).read_bytes())
            result = {"operator": value["operator"], "core": value["core"],
                      "semantics": value["semantics"],
                      "modes": [mode["name"] for mode in value["modes"]]}
        elif action == "decimal":
            from decimal import Decimal, localcontext
            # Exact numeric YAML profile observation through the installed
            # shared loader; the signature grammar has no arbitrary number slot.
            with localcontext() as context:
                context.prec = 1
                value = signatures._load_yaml((root / sys.argv[3]).read_bytes())
            result = {"numbers": [str(n) for n in value["numbers"]],
                      "all_decimal": all(type(n) is Decimal for n in value["numbers"])}
        else:
            raise AssertionError("unknown observation")
        print(json.dumps(result, sort_keys=True))
        exit_code = 0
    origins = {name: str(Path(module.__file__).resolve())
               for name, module in sys.modules.items()
               if (name == "loopstate" or name.startswith("loopstate."))
               and getattr(module, "__file__", None)}
    print("INSTALLED_ORIGINS=" + json.dumps(origins, sort_keys=True), file=sys.stderr)
    raise SystemExit(exit_code)

''')


def inventory(root):
    """Include directories, symlinks and file content: bytecode writes count."""
    result = {}
    for path in sorted(root.rglob("*")):
        member = path.relative_to(root).as_posix()
        if path.is_symlink():
            result[member] = ("link", os.readlink(path))
        elif path.is_dir():
            result[member] = ("directory",)
        else:
            result[member] = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
    return result


class InstalledTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (FIXTURES / "runs").mkdir(exist_ok=True)
        cls.run_root = Path(tempfile.mkdtemp(prefix="actual-", dir=FIXTURES / "runs"))
        cls.source_inventory = inventory(PACKAGE)
        print("Physical installation evidence: " + str(cls.run_root), flush=True)

    @classmethod
    def tearDownClass(cls):
        if inventory(PACKAGE) != cls.source_inventory:
            raise AssertionError("source package changed during physical-installation tests")

    def setUp(self):
        self.case = self.run_root / self._testMethodName
        self.case.mkdir()
        self.command_number = 0

    def install(self, name, *, keep=None, omit=()):
        """Copy delivered bytes, selecting immediate operators only at copy time."""
        layout = self.case / name / "layout"
        layout.mkdir(parents=True)
        source_operators = PACKAGE / "operators"

        def excluded(directory, names):
            ignored = {n for n in names if n == "__pycache__" or n.endswith(".pyc")}
            if Path(directory) == source_operators:
                ignored.update(n for n in names if n in omit or (keep is not None and n not in keep))
            return ignored

        shutil.copytree(PACKAGE, layout / PACKAGE_MEMBER, ignore=excluded, symlinks=True)
        (layout / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts/check-package.py", layout / "scripts/check-package.py", follow_symlinks=False)
        self.assertFalse(any(path.is_symlink() for path in layout.rglob("*")))
        return layout

    def command(self, layout, arguments, *, stdin=""):
        self.command_number += 1
        prefix = layout.parent / ("command-%03d" % self.command_number)
        command = [sys.executable, "-I", "-B", *map(str, arguments)]
        before = inventory(layout)
        # No PYTHONPATH, user-site, author dependency overlay or secret-bearing
        # environment is consulted by the harness. -I also isolates Python.
        completed = subprocess.run(command, cwd=layout, input=stdin, text=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   env={"PATH": os.defpath, "LANG": "C.UTF-8"}, timeout=30)
        prefix.with_suffix(".json").write_text(json.dumps({
            "argv": command, "cwd": str(layout), "stdin": stdin,
            "returncode": completed.returncode}, indent=2) + "\n")
        prefix.with_suffix(".stdout").write_text(completed.stdout)
        prefix.with_suffix(".stderr").write_text(completed.stderr)
        self.assertEqual(inventory(layout), before, "inspection wrote to installed distribution: " + str(prefix))
        self.assertNotIn("Traceback", completed.stderr, str(prefix) + "\n" + completed.stderr)
        return completed

    def assert_result(self, completed, *, code=0, status="ok", diagnostic=None, package_notices=False):
        self.assertEqual(completed.returncode, code, completed.stdout + completed.stderr)
        result = json.loads(completed.stdout)
        self.assertEqual(result["status"], status, result)
        self.assertIs(result["changed"], False, result)
        if diagnostic is None:
            if package_notices:
                for notice in result["diagnostics"]:
                    self.assertIsNone(notice["item"], notice)
                    self.assertEqual((notice["phase"], notice["effects"]), ("verify", "none"), notice)
                    self.assertTrue((notice["code"] == "CONTENT_CONFLICT" and (notice["field"] or "").startswith("advisory:duplicate-prose:")) or
                                    (notice["code"] == "PENDING" and (notice["field"] or "").startswith("scope:")), notice)
            else:
                self.assertEqual(result["diagnostics"], [], result)
        else:
            diagnostic_code, field = diagnostic
            # A format cause can acquire its entry/asset scope at the CLI
            # boundary. Do not insist on the current unlocated parser field.
            self.assertTrue(any(d["code"] == diagnostic_code and (
                d["field"] == field or (field.startswith("signature") and
                                        field in (d["field"] or "")))
                for d in result["diagnostics"]), result)
            self.assertTrue(all(d["effects"] == "none" for d in result["diagnostics"]))
        return result

    def entry(self, layout, name, *flags):
        return self.command(layout, [layout / PACKAGE_MEMBER / "scripts/check_entry.py",
                                    layout / PACKAGE_MEMBER / "operators" / name, *flags])

    def audit(self, layout, *flags):
        return self.command(layout, [layout / "scripts/check-package.py", *flags])

    def probe(self, layout, action, *arguments, stdin=""):
        completed = self.command(layout, ["-c", PROBE, action, layout, *arguments], stdin=stdin)
        lines = [line for line in completed.stderr.splitlines() if line.startswith("INSTALLED_ORIGINS=")]
        self.assertEqual(len(lines), 1, completed.stderr)
        origins = json.loads(lines[0].split("=", 1)[1])
        self.assertIn("loopstate.signatures", origins)
        installed_scripts = layout / PACKAGE_MEMBER / "scripts"
        for name, origin in origins.items():
            path = Path(origin)
            self.assertTrue(path.is_relative_to(installed_scripts), (name, origin))
            self.assertTrue(path.is_file(), (name, origin))
            self.assertFalse(path.is_relative_to(PACKAGE), (name, origin))
        return completed

    def assert_read_set(self, layout, name, mode, procedures=("run.md",)):
        member = (PACKAGE_MEMBER / "operators" / name).as_posix()
        completed = self.probe(layout, "entry", member, mode)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        result = json.loads(completed.stdout)
        expected = [(PACKAGE_MEMBER / "SKILL.md").as_posix(), member + "/signature.yaml",
                    member + "/semantics.md", *[member + "/procedures/" + p for p in procedures]]
        self.assertEqual(result["entry"], member + "/SKILL.md")
        self.assertEqual(result["readings"], expected)
        self.assertEqual(result["opened"], sorted([member + "/SKILL.md", *expected]))
        return result

    def creator_leaf(self, layout, name="unfamiliar-duration.v73"):
        """Materialize actual separate-file Creator sample, without another parser."""
        outline = (layout / PACKAGE_MEMBER / "operators/loop-skill-creator/entry-outline.md").read_text()
        skill = re.search(r"### SKILL.md\n\n```markdown\n(.*?)\n```", outline, re.S).group(1)
        signature = re.search(r"```yaml\n(.*?)\n```", outline, re.S).group(1)
        semantics = outline.split("### semantics.md\n\n", 1)[1].split("\n### procedures/compare.md", 1)[0]
        procedure = outline.split("### procedures/compare.md\n\n", 1)[1].split("\n## Guidance", 1)[0]
        directory = layout / PACKAGE_MEMBER / "operators" / name
        (directory / "procedures").mkdir(parents=True)
        signature = signature.replace("skills/compare/", directory.relative_to(layout).as_posix() + "/")
        signature = signature.replace("operator: compare\n", "operator: " + name + "\n")
        skill = skill.replace("name: compare\n", "name: " + name + "\n")
        for member, content in (("SKILL.md", skill), ("signature.yaml", signature),
                                ("semantics.md", semantics), ("procedures/compare.md", procedure)):
            (directory / member).write_text(content + "\n")
        return directory

    def test_full_and_trimmed_delivered_layouts(self):
        scenarios = (("full", None, ()), ("no-delivery", None, ("delivery",)),
                     ("minimal", {"orchestration", "do-sth"}, ()),
                     ("investigation-only", {"investigation"}, ()),
                     ("ordinary-only", {"do-sth"}, ()))
        for label, keep, omit in scenarios:
            with self.subTest(layout=label):
                layout = self.install(label, keep=keep, omit=omit)
                installed = {p.name for p in (layout / PACKAGE_MEMBER / "operators").iterdir() if p.is_dir()}
                if keep is not None:
                    self.assertEqual(installed, keep)
                if label != "full":
                    self.assertNotIn("delivery", installed)
                self.assert_result(self.audit(layout), package_notices=True)
                for name, mode in (("orchestration", "outcome"), ("do-sth", "perform"),
                                   ("investigation", "finding")):
                    if name in installed:
                        self.assert_result(self.entry(layout, name, "--mode", mode))
                        self.assert_read_set(layout, name, mode)
                if label == "investigation-only":
                    self.assert_result(self.audit(layout, "--subset"), package_notices=True)
                # Actual installed CLI startup, no unavailable trace stub.
                state = layout / PACKAGE_MEMBER / "scripts/state.py"
                result = self.command(layout, [state, "--workspace", layout], stdin="{}")
                self.assert_result(result, code=2, status="invalid", diagnostic=("SHAPE", "$"))

    def test_public_script_module_origins_are_installed(self):
        layout = self.install("scripts", keep={"do-sth"})
        entry = layout / PACKAGE_MEMBER / "operators/do-sth/SKILL.md"
        commands = ((layout / "scripts/check-package.py", [], ""),
                    (layout / PACKAGE_MEMBER / "scripts/check_entry.py", [entry, "--mode", "perform"], ""),
                    (layout / PACKAGE_MEMBER / "scripts/state.py", ["--workspace", layout], "{}"))
        for script, flags, stdin in commands:
            with self.subTest(script=script.name):
                completed = self.probe(layout, "script", script, *flags, stdin=stdin)
                self.assert_result(completed, code=2 if script.name == "state.py" else 0,
                                   status="invalid" if script.name == "state.py" else "ok",
                                   diagnostic=("SHAPE", "$") if script.name == "state.py" else None)

    def test_creator_leaf_added_then_removed_without_peer_edits(self):
        layout = self.install("creator", omit=("delivery",))
        peers = inventory(layout)
        self.assert_result(self.audit(layout), package_notices=True)
        leaf = self.creator_leaf(layout)
        self.assert_result(self.entry(layout, leaf.name, "--mode", "compare"))
        self.assert_read_set(layout, leaf.name, "compare", ("compare.md",))
        self.assert_result(self.audit(layout), package_notices=True)
        self.assertEqual({k: v for k, v in inventory(layout).items() if k in peers}, peers)
        # Retain removed bytes outside this installation; never delete a fixture.
        (layout.parent / "removed").mkdir()
        leaf.rename(layout.parent / "removed" / leaf.name)
        self.assertEqual(inventory(layout), peers)
        self.assert_result(self.audit(layout), package_notices=True)
        member = (PACKAGE_MEMBER / "operators" / leaf.name).as_posix()
        self.assert_result(self.entry(layout, leaf.name), code=3, status="conflict",
                           diagnostic=("OBJECT_MISSING", member))

    def test_separate_signature_required_even_with_valid_inline_copy(self):
        layout = self.install("inline", keep={"do-sth"})
        directory = layout / PACKAGE_MEMBER / "operators/do-sth"
        signature = directory / "signature.yaml"
        inline = "\n## Call signature\n```yaml\n" + signature.read_text() + "```\n"
        with (directory / "SKILL.md").open("a") as stream:
            stream.write(inline)
        signature.rename(directory / "signature.retained")
        member = (PACKAGE_MEMBER / "operators/do-sth/signature.yaml").as_posix()
        self.assert_result(self.entry(layout, "do-sth"), code=3, status="conflict",
                           diagnostic=("OBJECT_MISSING", member))
        self.assert_result(self.audit(layout), code=2, status="invalid",
                           diagnostic=("OBJECT_MISSING", member))

    def test_missing_selected_semantic_and_procedure_report_exact_member(self):
        for asset in ("semantics.md", "procedures/run.md"):
            with self.subTest(asset=asset):
                layout = self.install(asset.replace("/", "-"), keep={"do-sth"})
                target = layout / PACKAGE_MEMBER / "operators/do-sth" / asset
                target.rename(target.with_suffix(".retained"))
                member = target.relative_to(layout).as_posix()
                self.assert_result(self.entry(layout, "do-sth", "--mode", "perform"),
                                   code=3, status="conflict", diagnostic=("OBJECT_MISSING", member))
                self.assert_result(self.audit(layout), code=2, status="invalid",
                                   diagnostic=("OBJECT_MISSING", member))

    def test_explicit_mode_ignores_unselected_body_and_malformed_sibling(self):
        layout = self.install("mode", keep={"implementation-review", "do-sth"})
        directory = layout / PACKAGE_MEMBER / "operators/implementation-review"
        # Both real shipped modes share one procedure; point only finding at a
        # missing physical file to make the scope distinction observable.
        signature = directory / "signature.yaml"
        original = signature.read_text()
        member = (PACKAGE_MEMBER / "operators/implementation-review/procedures/run.md").as_posix()
        self.assertEqual(original.count("member: " + member), 2)
        head, tail = original.rsplit("member: " + member, 1)
        missing = member.replace("run.md", "unselected-finding.md")
        signature.write_text(head + "member: " + missing + tail)
        (layout / PACKAGE_MEMBER / "operators/do-sth/signature.yaml").write_text("malformed: [\n")
        self.assert_result(self.entry(layout, "implementation-review", "--mode", "change"))
        self.assert_read_set(layout, "implementation-review", "change")
        self.assert_result(self.entry(layout, "implementation-review", "--mode", "finding"),
                           code=3, status="conflict", diagnostic=("OBJECT_MISSING", missing))
        self.assert_result(self.entry(layout, "implementation-review"), code=3, status="conflict",
                           diagnostic=("OBJECT_MISSING", missing))
        result = self.assert_result(self.audit(layout), code=2, status="invalid",
                                    diagnostic=("OBJECT_MISSING", missing))
        self.assertTrue(any(d["code"] == "SHAPE" and "signature.yaml" in (d["field"] or "")
                            for d in result["diagnostics"]), result)

    def test_standalone_and_subset_isolate_malformed_sibling(self):
        layout = self.install("sibling", keep={"investigation", "do-sth"})
        (layout / PACKAGE_MEMBER / "operators/do-sth/signature.yaml").write_text("bad: [\n")
        self.assert_result(self.entry(layout, "investigation", "--mode", "finding"))
        self.assert_read_set(layout, "investigation", "finding")
        self.assert_result(self.audit(layout, "--subset"), package_notices=True)
        self.assert_result(self.audit(layout), code=2, status="invalid",
                           diagnostic=("SHAPE", "signature.yaml"))

    def test_full_inventory_malformed_diagnostic_locates_selected_asset(self):
        layout = self.install("diagnostic-scope", keep={"investigation", "do-sth"})
        member = (PACKAGE_MEMBER / "operators/do-sth/signature.yaml").as_posix()
        (layout / member).write_text("bad: [\n")
        self.assert_result(self.entry(layout, "investigation", "--mode", "finding"))
        result = self.assert_result(self.audit(layout), code=2, status="invalid",
                                    diagnostic=("SHAPE", "signature.yaml"))
        # Approved loop-authoring/spec.md: malformed declarations must locate
        # entry/asset/mode and cause. Field accepts text; no new wire is needed.
        self.assertTrue(any(d["code"] == "SHAPE" and member in (d["field"] or "")
                            for d in result["diagnostics"]),
                        "full inventory lost malformed signature asset: " + json.dumps(result))

    def test_shared_parser_merge_precedence_override_and_duplicate_rejection(self):
        layout = self.install("profile")
        leaf = self.creator_leaf(layout)
        signature = leaf / "signature.yaml"
        text = signature.read_text()
        core_line = next(line for line in text.splitlines() if line.startswith("core: "))
        semantics_line = next(line for line in text.splitlines() if line.startswith("semantics: "))
        core = core_line.split(": ", 1)[1]
        # Existing fields hold anchors: no extra registry/profile keys. Earlier
        # mapping must win; explicit member override must beat both inherited.
        merged = text.replace(core_line, "core: &core " + core).replace(
            semantics_line, "semantics: {<<: [{<<: *core, member: " +
            leaf.relative_to(layout).as_posix() + "/semantics.md}, *core]}")
        signature.write_text(merged)
        parsed = self.probe(layout, "signature", signature.relative_to(layout))
        self.assertEqual(json.loads(parsed.stdout)["semantics"]["member"],
                         (leaf / "semantics.md").relative_to(layout).as_posix())
        self.assert_result(self.entry(layout, leaf.name, "--mode", "compare"))
        self.assert_result(self.audit(layout), package_notices=True)
        explicit = merged.replace("semantics: {<<: [{<<: *core, member: " +
                                  leaf.relative_to(layout).as_posix() + "/semantics.md}, *core]}",
                                  "semantics: {<<: *core, member: " +
                                  leaf.relative_to(layout).as_posix() + "/semantics.md}")
        signature.write_text(explicit)
        self.assert_result(self.entry(layout, leaf.name))
        self.assert_result(self.audit(layout), package_notices=True)
        duplicates = (text + "operator: duplicate-explicit\n",
                      text.replace(core_line, "core: {<<: " + core[:-1] +
                                   ", member: duplicate-member}, member: skills/composable-loops/SKILL.md}"))
        for value in duplicates:
            with self.subTest(duplicate=value):
                signature.write_text(value)
                self.assert_result(self.entry(layout, leaf.name), code=2, status="invalid",
                                   diagnostic=("SHAPE", "signature.yaml.duplicate"))
                self.assert_result(self.audit(layout), code=2, status="invalid",
                                   diagnostic=("SHAPE", "signature.yaml.duplicate"))

    def test_installed_exact_decimal_loader_and_rejected_profiles(self):
        layout = self.install("numbers", keep={"do-sth"})
        source = layout / "exact-numbers.yaml"
        source.write_text("numbers: [0.123456789012345678901234567890123456789, 1e-40, -12:34:56.12345678901234567890123456789]\n")
        observed = self.probe(layout, "decimal", source.relative_to(layout))
        value = json.loads(observed.stdout)
        self.assertTrue(value["all_decimal"])
        self.assertEqual(value["numbers"], ["0.123456789012345678901234567890123456789",
                                            "1E-40", "-45296.12345678901234567890123456789"])
        signature = layout / PACKAGE_MEMBER / "operators/do-sth/signature.yaml"
        original = signature.read_text()
        bad_profiles = (("nonfinite", original + "number: .inf\n", "signature.yaml.number"),
                        ("numeric-extension", original + "number: 0.12345678901234567890123456789\n", "signature"),
                        ("cycle", original + "extra: &cycle [*cycle]\n", "signature.yaml.cycle"),
                        ("unsafe-tag", original + "extra: !custom value\n", "signature.yaml.tag"),
                        ("inline-only", "## Call signature\n```yaml\n" + original + "```\n", "signature.yaml"))
        for label, value, field in bad_profiles:
            with self.subTest(profile=label):
                signature.write_text(value)
                self.assert_result(self.entry(layout, "do-sth"), code=2, status="invalid", diagnostic=("SHAPE", field))
                self.assert_result(self.audit(layout), code=2, status="invalid", diagnostic=("SHAPE", field))

    def test_cli_missing_arguments_and_unknown_mode_have_bounded_diagnostics(self):
        layout = self.install("arguments", keep={"do-sth"})
        entry_script = layout / PACKAGE_MEMBER / "scripts/check_entry.py"
        entry = layout / PACKAGE_MEMBER / "operators/do-sth"
        commands = ([layout / "scripts/check-package.py", "--package"],
                    [layout / "scripts/check-package.py", "--workspace"],
                    [entry_script], [entry_script, entry, "--mode"],
                    [entry_script, entry, "--workspace"],
                    [layout / PACKAGE_MEMBER / "scripts/state.py", "--workspace"],
                    [layout / PACKAGE_MEMBER / "scripts/state.py", "--read-root"])
        for arguments in commands:
            with self.subTest(arguments=arguments):
                completed = self.command(layout, arguments)
                self.assertEqual(completed.returncode, 2, completed.stderr)
                self.assertIn("usage:", completed.stderr)
                self.assertIn("error:", completed.stderr)
                self.assertEqual(completed.stdout, "")
        self.assert_result(self.entry(layout, "do-sth", "--mode", "unfamiliar-absent-mode"),
                           code=2, status="invalid", diagnostic=("JOIN", "signature.mode"))


if __name__ == "__main__":
    unittest.main()
