"""Offline lexical maintenance of the selected physical package.

This is not active dependency resolution or interpretation of Markdown meaning.
The entry reader owns signature grammar; this module only checks local assets
and reports repeated ordinary paragraphs in the selected installation scope.
"""
import html
import os
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit

from .entry import _regular
from .errors import ProtocolError


def _lines(text):
    """Keep source line numbers while excluding frontmatter and code examples."""
    lines = text.splitlines()
    result = []
    frontmatter = bool(lines and lines[0] == "---" and any(
        line in {"---", "..."} for line in lines[1:]))
    fence = None
    for index, line in enumerate(lines):
        if frontmatter:
            result.append("")
            if index and line in {"---", "..."}:
                frontmatter = False
            continue
        content = re.sub(r"^ {0,3}(?:> ?)+", "", line)
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", content)
        if fence is not None:
            result.append("")
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            result.append("")
        elif line.startswith(("    ", "\t")):
            result.append("")
        else:
            result.append(line)
    return result


def _without_code(line):
    # Matching delimiter runs, including code containing a shorter backtick run.
    return re.sub(r"(`+)(?!`)(.*?)\1(?!`)", "", line)


def _heading_text(text):
    """Visible labels for the bundle's ordinary Markdown heading forms.

    Destinations, titles, reference identifiers and HTML attributes are not
    heading text. Code-span contents are visible (unlike prose link auditing).
    This is a lexical locator helper, not a Markdown renderer or policy reader.
    """
    code = []
    def literal(match):
        code.append(match[2])
        return f"\0{len(code) - 1}\0"
    text = re.sub(r"(`+)(?!`)(.*?)\1(?!`)", literal, text)
    text = re.sub(r"<((?:https?://|mailto:)[^>]+)>", lambda m: m[1], text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(
        r"(?<!\\)!?\[([^]\n]*)\]\(\s*(?:<[^>\n]*>|(?:\\.|[^\s()\\]|\([^()]*\))*)"
        r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?\s*\)",
        lambda m: m[1], text)
    text = re.sub(r"(?<!\\)!?\[([^]\n]*)\](?:\[[^]\n]*\])?", lambda m: m[1], text)
    text = re.sub(r"(?<!\w)_{1,2}(.+?)_{1,2}(?!\w)", lambda m: m[1], text)
    text = re.sub(r"\\([\\`*{}\[\]()#+.!_<>-])", r"\1", text)
    text = html.unescape(text)
    text = re.sub(r"\0([0-9]+)\0", lambda m: code[int(m[1])], text)
    return text.lower()


def _headings(lines):
    slugs, counts = set(), {}
    for index, line in enumerate(lines):
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        text = heading[1] if heading else None
        paragraph = line.strip() and not re.match(r"^ {0,3}(?:>|[-+*]\s|[0-9]+[.)]\s|<|\[[^]]+\]:)", line)
        if text is None and paragraph and index + 1 < len(lines) and re.fullmatch(r" {0,3}(?:=+|-+)\s*", lines[index + 1]):
            text = line.strip()
        if text is None:
            continue
        text = _heading_text(text)
        slug = "".join(c for c in text if c in "-_ " or not unicodedata.category(c).startswith(("P", "S")))
        slug = slug.replace(" ", "-")
        number = counts.get(slug, 0)
        while (slug if number == 0 else f"{slug}-{number}") in slugs:
            number += 1
        counts[slug] = number + 1
        slugs.add(slug if number == 0 else f"{slug}-{number}")
    return slugs


def _links(lines):
    definitions = {}
    for number, line in enumerate(lines, 1):
        line = _without_code(line)
        match = re.match(r"^ {0,3}\[([^]\n]+)\]:\s*(?:<([^>]+)>|(\S+))", line)
        if match:
            target = match[2] or match[3]
            definitions[" ".join(match[1].lower().split())] = target
            yield number, target
    for number, raw in enumerate(lines, 1):
        line = _without_code(raw)
        if re.match(r"^ {0,3}\[[^]]+\]:", line):
            continue
        # Balanced parentheses in a destination are permitted; titles are not
        # part of the path. Escaped Markdown punctuation is unescaped below.
        for match in re.finditer(r"(?<!\\)\[[^]\n]*\]\(\s*(?:<([^>\n]+)>|((?:\\.|[^\s()\\]|\([^()]*\))*))", line):
            yield number, match[1] if match[1] is not None else match[2]
        for match in re.finditer(r"(?<!\\)\[([^]\n]+)\](?:\[([^]\n]*)\])?(?!\()", line):
            label = match[2] or match[1]
            target = definitions.get(" ".join(label.lower().split()))
            if target is not None:
                yield number, target


def _paragraphs(lines):
    paragraph, start = [], None
    nested = False
    table = False
    def ordinary(line):
        return bool(line.strip()) and not re.match(
            r"^\s*(?:#|>|[-+*]\s|[0-9]+[.)]\s|\||<|\[[^]]+\]:|[-=]{3,}\s*$)", line)
    for number, line in enumerate([*lines, ""], 1):
        header = number < len(lines) and re.fullmatch(
            r" {0,3}\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*", lines[number])
        table = bool(header or (table and "|" in line))
        if not line.strip():
            nested = False
        elif re.match(r"^ {0,3}(?:>|[-+*]\s|[0-9]+[.)]\s)", line):
            nested = True
        setext = number < len(lines) and re.fullmatch(r" {0,3}(?:=+|-+)\s*", lines[number])
        if ordinary(line) and not setext and not nested and not table and _without_code(line).strip():
            if start is None:
                start = number
            paragraph.append(line.strip())
        elif paragraph:
            yield start, " ".join(" ".join(paragraph).split())
            paragraph, start = [], None


class PackageAudit:
    """One offline audit; notices never change the caller structural verdict."""
    def __init__(self, package, workspace, *, subset, error, notice, repository=False):
        self.package = package
        self.workspace = workspace
        self.subset = subset
        self.error = error
        self.notice = notice
        self.readme = workspace / "README.md" if repository and not subset else None
        self.documents = {}
        self.required_resources = set()
        self.scoped_resources = {}

    def member(self, path):
        return path.relative_to(self.workspace).as_posix()

    def selected(self, path):
        relative = path.relative_to(self.package)
        return not (self.subset and relative.parts[:1] == ("operators",)
                    and len(relative.parts) >= 2 and relative.parts[1] != "investigation")

    def omitted(self, path):
        relative = path.relative_to(self.package)
        if relative.parts[:1] == ("operators",) and len(relative.parts) >= 2:
            directory = self.package / "operators" / relative.parts[1]
            return not directory.exists() and not directory.is_symlink()
        return False

    def resource(self, path, field, *, repository=False):
        if not path.is_relative_to(self.workspace):
            raise ProtocolError("PATH_BOUNDARY", field=field)
        bundled = path.is_relative_to(self.package)
        if not bundled and not repository:
            raise ProtocolError("PATH_BOUNDARY", field=field)
        if bundled and (not self.selected(path) or self.omitted(path)):
            self.notice("scope:omitted:" + field, "PENDING")
            return None
        try:
            return _regular(self.workspace, self.member(path))
        except ProtocolError as exc:
            if exc.code == "OBJECT_MISSING" and path in self.scoped_resources and path not in self.required_resources:
                self.notice("scope:" + self.scoped_resources[path] + ":" + field, "PENDING")
                return None
            raise ProtocolError(exc.code, field=field) from exc

    def document(self, path):
        if path not in self.documents:
            try:
                self.documents[path] = _lines(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError):
                raise ProtocolError("SHAPE", field=self.member(path))
        return self.documents[path]

    def dependencies(self, entry):
        """Only concrete unconditional required local file/skill declarations.

        Slots, external refs and conditions require an actual call/owner and
        are not recursively activated by an offline package inventory.
        """
        for mode in entry.signature["modes"]:
            for dependency in mode["dependencies"]:
                use = dependency["use"]
                prefix = f"{self.member(entry.signature_path)}:{mode['name']}:{dependency['id']}"
                if use["kind"] == "loop" or use["slot"] is not None:
                    self.notice("scope:late-bound:" + prefix, "PENDING")
                    continue
                ref = use["ref"]
                if ref["workspace"] is not None or ref["fullcommit"] is not None:
                    self.notice("scope:external:" + prefix, "PENDING")
                    continue
                path = self.workspace / ref["member"]
                if dependency["strength"] != "required" or dependency["activation"] is not None:
                    reason = "conditional" if dependency["activation"] is not None else "optional"
                    self.scoped_resources[path] = reason
                    self.notice("scope:" + reason + ":" + prefix, "PENDING")
                    continue
                self.required_resources.add(path)
                field = f"{self.member(entry.signature_path)}:{mode['name']}:{dependency['id']}:{ref['member']}"
                try:
                    self.resource(path, field)
                except ProtocolError as exc:
                    self.error(exc)

    def markdown(self):
        def walk(directory):
            for path in sorted(directory.iterdir()):
                if not self.selected(path):
                    continue
                if path.is_symlink():
                    self.error(ProtocolError("PATH_BOUNDARY", field=self.member(path)))
                elif path.is_dir():
                    yield from walk(path)
                elif path.suffix.lower() == ".md":
                    yield path
        sources = list(walk(self.package))
        # Only the optional, explicitly selected repository entry is added.
        # Its targets are checked, not recursively enrolled as new sources.
        if self.readme is not None and (self.readme.exists() or self.readme.is_symlink()):
            try:
                sources.append(_regular(self.workspace, self.member(self.readme)))
            except ProtocolError as exc:
                self.error(exc)
        paragraphs = {}
        for path in sources:
            try:
                lines = self.document(path)
                for number, target in _links(lines):
                    try:
                        self.link(path, number, target)
                    except ProtocolError as exc:
                        self.error(exc)
                for number, text in _paragraphs(lines):
                    paragraphs.setdefault(text, []).append((path, number))
            except ProtocolError as exc:
                self.error(exc)
        for occurrences in paragraphs.values():
            if len({path for path, _ in occurrences}) > 1:
                locations = ";".join(f"{self.member(path)}:{number}" for path, number in occurrences)
                self.notice("advisory:duplicate-prose:" + locations, "CONTENT_CONFLICT")

    def link(self, source, number, target):
        target = html.unescape(re.sub(r"\\([\\`*{}\[\]()#+.!_<>-])", r"\1", target))
        if not target or any(marker in target for marker in ("${", "{{", "<", ">")):
            return
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("//"):
            return
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            return
        field = f"{self.member(source)}:{number}:{target}"
        path = Path(os.path.abspath(source.parent / unquote(parsed.path))) if parsed.path else source
        regular = self.resource(path, field, repository=source == self.readme)
        if regular is not None and parsed.fragment:
            if regular.suffix.lower() != ".md" or unquote(parsed.fragment) not in _headings(self.document(regular)):
                raise ProtocolError("MEMBER_INVALID", field=field)
