#!/usr/bin/env python3
"""Check the composable-loops package offline (Python, PyYAML and markdown-it-py)."""

import argparse
import os
import re
import subprocess
import sys
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


REPO = Path(__file__).resolve().parents[1]
BUNDLE = REPO / "skills/composable-loops"
# Import the grammar shipped with this checkout, including for --package copies.
sys.dont_write_bytecode = True
sys.path.insert(0, str(BUNDLE / "scripts"))
from check_entry import ID, Invalid, checked_modes, document, file_reference, label, public_entry


INVESTIGATION = Path("operators/investigation/SKILL.md")


@cache
def read(path):
    return path.read_text(encoding="utf-8")


class ExplicitAnchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.update(v for k, v in attrs if v and (k == "id" or (tag == "a" and k == "name")))


@cache
def markdown(path):
    anchors, links = set(), []
    explicit = ExplicitAnchors()
    tokens = document(read(path))
    for i, block in enumerate(tokens):
        if block.type == "heading_open":
            title = label(tokens[i + 1].children)
            slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            anchor, count = slug, 0
            while anchor in anchors:
                count += 1
                anchor = f"{slug}-{count}"
            anchors.add(anchor)
        elif block.type == "html_block":
            explicit.feed(block.content)
        elif block.type == "inline":
            for token in block.children:
                if token.type in ("link_open", "image"):
                    dest = token.attrGet("href" if token.type == "link_open" else "src")
                    links.append((block.map[0] + 1, dest))
                elif token.type == "html_inline":
                    explicit.feed(token.content)
    explicit.close()
    return anchors | explicit.ids, links


def local_file(base, rel, present="installed"):
    path = base / rel
    if not path.resolve().is_relative_to(base) or not path.is_file():
        return "broken", None
    return present, path


def prose_paragraphs(source):
    tokens = document(source)
    for i, token in enumerate(tokens):
        if token.type == "paragraph_open" and token.level == 0:
            yield " ".join(tokens[i + 1].content.split()), token.map[0] + 1


def target(source, dest, locate):
    url = urlsplit(dest)
    if url.netloc or url.scheme or url.path.startswith("/"):
        return "external"
    return local_target(source, unquote(url.path), unquote(url.fragment), locate)


def local_target(source, path, fragment, locate):
    rel = Path(os.path.normpath(source.parent / path)) if path else source
    if rel.parts[:1] == ("..",) or rel.is_absolute():
        return "broken (relative path leaves checked tree)"
    state, actual = locate(rel)
    if actual and fragment and actual.suffix == ".md" and fragment not in markdown(actual)[0]:
        return "broken fragment"
    return state


class Check:
    def __init__(self, root, subset, external_loops):
        self.root, self.subset = root, subset
        self.external_loops = external_loops
        self.errors = []
        self.notes = set()
        self.modes = {}
        self.expected = {p.relative_to(BUNDLE) for p in BUNDLE.rglob("*.md")}
        self.files = {p.relative_to(root) for p in root.rglob("*.md")}
        if (REPO / ".git").exists():
            # A tracked entry lost from the checkout is not an unknown external
            # Loop. The index supplies names only, never substitute file contents.
            lost = subprocess.check_output(["git", "ls-files", "--deleted", "-z", "--", "*.md"], cwd=BUNDLE)
            self.expected.update(Path(os.fsdecode(p)) for p in lost.split(b"\0") if p)

    def selected(self, rel):
        return not self.subset or rel.parts[:1] != ("operators",) or rel.parts[:2] == INVESTIGATION.parts[:2]

    def locate(self, rel):
        """Use the checkout as evidence of an omission, never as an installed binding."""
        installed = self.selected(rel)
        base = self.root if installed else BUNDLE
        return local_file(base, rel, "installed" if installed else "omitted")

    def binding(self, source, use):
        kind, value = use.split(":", 1)
        if value.startswith("$"):
            return "dynamic"
        if kind == "skill":
            return "external"
        if kind == "file":
            path, fragment = file_reference(value)
            return local_target(source, path, fragment, self.locate)
        name, mode = value.split("#")
        entry = Path("operators", name, "SKILL.md")
        if entry not in self.expected | self.files:
            # Absence alone cannot distinguish an external mode from a lost
            # bundled entry in a detached copy. Ask for the maintainer's intent.
            if any((base / entry.parent).is_dir() for base in (self.root, BUNDLE)):
                return "broken (not a callable entry)"
            if value in self.external_loops:
                return "external (unverified)"
            return "broken (missing entry; if intentionally external, declare --external-loop ID#MODE)"
        state, actual = self.locate(entry)
        if actual:
            modes = self.modes.get(entry, {}) if state == "installed" else public_entry(read(actual), name)
            if mode not in modes:
                return "broken mode"
        return state

    def report(self, where, target, state):
        if state.startswith("broken"):
            self.errors.append(f"{where}: {state}: {target}")
        elif state != "installed":
            self.notes.add(f"{state}: {where} -> {target}")

    def examples(self, required):
        """Explicit bindings for examples; no interpretation of when text."""
        method = "file:../performance-optimization/references/performance-mechanisms.md"
        reviewer = "loop:implementation-review#finding"
        # Express both file bindings relative to the Investigation entry. The
        # experiment guide itself refers to the same coordination file via ../../.
        experiment = "file:references/experiments.md"
        coordination = "file:../delivery/references/review-coordination.md"
        if Path("SKILL.md") not in self.modes or "finding" not in self.modes.get(INVESTIGATION, set()):
            self.errors.append("subset examples require valid core and investigation#finding entries")
            return
        for step, selected, expected in [
            ("simple observation", {}, set()),
            ("performance method", {"file:$method": method}, {method}),
            ("reviewed assurance", {reviewer: reviewer}, {reviewer}),
            ("complex experiment", {"file:$method": experiment, "file:$reading": coordination,
                                    reviewer: reviewer}, {coordination, reviewer}),
        ]:
            active = {selected.get(use, use) for conditional, use in required if not conditional or use in selected}
            states = {use: self.binding(INVESTIGATION, use) for use in active}
            blocked = {use: state for use, state in states.items() if state != "installed"}
            where = f"investigation#finding / {step}"
            if blocked != dict.fromkeys(expected, "omitted"):
                self.errors.append(f"{where}: expected omitted {sorted(expected)}, got {blocked}")
            elif blocked:
                self.notes.add(f"blocked: {where} -> {', '.join(sorted(blocked))}; supply a matching binding")
            else:
                self.notes.add(f"available: {where} (structural prerequisites only)")

    def run(self):
        if self.root.name != BUNDLE.name:
            self.errors.append(f"package directory must be named {BUNDLE.name}")
        declarations = []
        paragraphs = {}
        documents = self.files | self.expected | {Path("SKILL.md")}
        for rel in sorted(filter(self.selected, documents)):
            state, path = self.locate(rel)
            if not path:
                self.report("package", rel, state)
                continue
            for line, dest in markdown(path)[1]:
                self.report(f"{rel}:{line}", dest, target(rel, dest, self.locate))
            if not self.subset:
                for text, line in prose_paragraphs(read(path)):
                    paragraphs.setdefault(text, []).append((rel, line))
            core = rel == Path("SKILL.md")
            if not core and not (len(rel.parts) == 3 and rel.match("operators/*/SKILL.md")):
                continue
            try:
                modes, errors = checked_modes(read(path), BUNDLE.name if core else rel.parent.name, core)
                self.errors.extend(f"{rel}{error}" for error in errors)
                self.modes[rel] = set(modes)
                for name, uses in modes.items():
                    declarations.extend((rel, name, *use) for use in uses)
            except Invalid as exc:
                self.errors.append(f"{rel}: {exc}")

        for locations in paragraphs.values():
            if len({rel for rel, _ in locations}) > 1:
                self.notes.add("advisory: duplicate paragraph: " + ", ".join(
                    f"{rel}:{line}" for rel, line in locations))

        for rel, mode, strength, _, use in declarations:
            self.report(f"{rel}#{mode} needs.{strength}", use, self.binding(rel, use))
        if self.subset:
            self.examples([(cond, use) for rel, mode, strength, cond, use in declarations
                           if (rel, mode, strength) == (INVESTIGATION, "finding", "required")])
        elif self.root == BUNDLE:
            for doc in (Path("README.md"), Path("SOURCES.md")):
                state, path = local_file(REPO, doc)
                if not path:
                    self.report("checkout", doc, state)
                    continue
                for line, dest in markdown(path)[1]:
                    state = target(doc, dest, lambda rel: local_file(REPO, rel))
                    if state.startswith("broken"):
                        self.report(f"{doc}:{line}", dest, state)


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=
        "Exit 1 for structural errors or a failed example; expected subset blockers are successful checks. "
        "Checks package Markdown and declared targets, plus README/SOURCES links for the full checkout. "
        "Git identifies unstaged tracked losses in a checkout. External availability, when conditions, "
        "evidence, permissions and verdicts are not evaluated.")
    parser.add_argument("--package", type=Path, default=BUNDLE, metavar="DIR",
                        help="check a package directory named composable-loops against the checkout (default: bundled package)")
    parser.add_argument("--subset", action="store_true", help="select only core + Investigation, even in a full "
                        "tree; exercise simple observation, omitted method, reviewer and experiment follow-on reading")
    parser.add_argument("--external-loop", action="append", default=[], metavar="ID#MODE",
                        help="identify an intentionally out-of-package concrete Loop mode (repeatable; does not verify it)")
    args = parser.parse_args()
    if any(not re.fullmatch(rf"{ID}#{ID}", value) for value in args.external_loop):
        parser.error("--external-loop expects a concrete ID#MODE")
    try:
        check = Check(args.package.resolve(), args.subset, set(args.external_loop))
        check.run()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for note in sorted(check.notes):
        print(note)
    for error in check.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    print(f"{'core + Investigation' if args.subset else 'full bundle'}: {len(check.errors)} error(s)")
    return bool(check.errors)


if __name__ == "__main__":
    sys.exit(main())
