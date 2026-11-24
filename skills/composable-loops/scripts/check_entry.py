#!/usr/bin/env python3
"""Check the public format of one Loop operator (Python, PyYAML and markdown-it-py)."""

import argparse
import re
import sys
from collections.abc import Hashable
from functools import cache
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt


ID = r"[\w-]+"
SLOT = rf"\${ID}"
MERGE_KEY = object()


class Invalid(ValueError):
    pass


class Loader(yaml.SafeLoader):
    """PyYAML otherwise silently accepts the last of two public declarations."""

    def __init__(self, stream):
        super().__init__(stream)
        self.checked_mappings = set()

    def flatten_mapping(self, node):
        # PyYAML revisits aliased mappings after merging inherited key/value pairs.
        if node not in self.checked_mappings:
            self.checked_mappings.add(node)
            seen = set()
            for key, _ in node.value:
                if key.tag == "tag:yaml.org,2002:merge":
                    value = MERGE_KEY  # distinct from the literal string '<<'
                elif key.tag == "tag:yaml.org,2002:value":
                    value = key.value
                else:
                    value = self.construct_object(key)
                if isinstance(value, Hashable):
                    if value in seen:
                        raise Invalid(f"duplicate YAML key at block line {key.start_mark.line + 1}")
                    seen.add(value)
        super().flatten_mapping(node)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def mapping(value, label):
    if not isinstance(value, dict) or not all(text(key) for key in value):
        raise Invalid(f"{label} must be a mapping with nonempty string keys")
    return value


def yaml_mapping(source, label):
    try:
        return mapping(yaml.load(source, Loader=Loader), label)
    except yaml.YAMLError as exc:
        raise Invalid(f"{label}: {exc}") from exc


def public_entry(source, expected, core=False):
    match = FRONT_MATTER.match(source)
    if not match:
        raise Invalid("missing YAML front matter")
    meta = yaml_mapping(match[1], "front matter")
    if meta.get("name") != expected or not text(meta.get("description")):
        raise Invalid(f"expected name: {expected} and a nonempty description")
    if core:
        return {}
    modes = yaml_mapping(signature(source), "call signature")
    if not modes:
        raise Invalid("empty call signature")
    return modes


@cache
def file_reference(value):
    """Return the local path and fragment used for a concrete reading."""
    try:
        ref = urlsplit(value)
        path = unquote(ref.path, errors="strict")
        fragment = unquote(ref.fragment, errors="strict")
    except ValueError as exc:
        raise Invalid(f"invalid file reference {value!r}") from exc
    if (any(ch in value for ch in "\x00\t\r\n") or "\x00" in path or not (path or fragment)
            or ref.scheme or ref.netloc or value.startswith("/") or path.startswith(("/", "\\"))
            or PureWindowsPath(path).drive):
        raise Invalid(f"expected a relative file path or fragment, got {value!r}")
    return path, fragment


def dependencies(mode):
    """Validate one public mode; yield (strength, conditional, use)."""
    mapping(mode, "mode")
    fields = {"in", "out", "needs", "effects", "then"}
    if fields - mode.keys() or mode.keys() - (fields | {"optional"}):
        raise Invalid(f"expected in, out, needs, effects, then and optionally optional; got {list(mode)}")
    for key in ("out", "effects", "then"):
        if not text(mode[key]):
            raise Invalid(f"{key} must be nonempty text")
    for key in ("in", "optional"):
        if not all(text(v) for v in mapping(mode.get(key, {}), key).values()):
            raise Invalid(f"{key}: expected argument names mapped to nonempty meanings")
    if mode["in"].keys() & mode.get("optional", {}).keys():
        raise Invalid("same argument in both in and optional")
    for strength, group in mapping(mode["needs"], "needs").items():
        if strength not in ("required", "optional") or not isinstance(group, list) or not group:
            raise Invalid(f"needs.{strength}: expected a nonempty required or optional list")
        for item in group:
            conditional = isinstance(item, dict)
            if conditional:
                if item.keys() != {"when", "use"} or not text(item["when"]):
                    raise Invalid(f"needs.{strength}: expected {{when: condition, use: dependency}}")
                item = item["use"]
            if not text(item) or not re.fullmatch(
                rf"loop:(?:{SLOT}|{ID}#{ID})|skill:(?:{SLOT}|{ID})|file:(?:{SLOT}|[^$\s][^\n]*)", item
            ):
                raise Invalid(f"needs.{strength}: invalid dependency {item!r}")
            if item.startswith("file:") and not item.startswith("file:$"):
                try:
                    file_reference(item.removeprefix("file:"))
                except Invalid as exc:
                    raise Invalid(f"needs.{strength}: {exc}") from exc
            yield strength, conditional, item


FRONT_MATTER = re.compile(r"\A---[ \t]*\n(.*?)^---[ \t]*$", re.M | re.S)
PARSER = MarkdownIt("commonmark")


@cache
def document(source):
    # Front matter is metadata, not a heading. Keep Markdown source line numbers.
    meta = FRONT_MATTER.match(source)
    if meta:
        source = "\n" * source.count("\n", 0, meta.end()) + source[meta.end():]
    return PARSER.parse(source)


def label(children):
    return "".join(t.content for t in children if t.type in ("text", "code_inline"))


def signature(source):
    tokens = document(source)
    active = False
    seen = False
    body = None
    for i, token in enumerate(tokens):
        if token.level != 0:
            continue
        if token.type == "heading_open" and token.tag in ("h1", "h2"):
            active = token.tag == "h2" and label(tokens[i + 1].children) == "Call signature"
            if active and seen:
                raise Invalid("duplicate ## Call signature section")
            seen |= active
        elif active and body is None and token.type == "fence" and token.info.strip() in ("yaml", "yml"):
            body = token.content
    if body is None:
        raise Invalid("missing fenced YAML under ## Call signature")
    return body


def checked_modes(source, expected, core=False):
    """Return valid modes with their declarations and any format diagnostics."""
    valid, errors = {}, []
    for name, mode in public_entry(source, expected, core).items():
        try:
            if not re.fullmatch(ID, name):
                raise Invalid(f"invalid mode name {name!r}")
            valid[name] = list(dependencies(mode))
        except Invalid as exc:
            errors.append(f"#{name}: {exc}")
    return valid, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry", type=Path, help="operator directory or its SKILL.md")
    args = parser.parse_args()
    path = args.entry.absolute()
    if path.is_dir():
        path = path / "SKILL.md"
    try:
        if path.name != "SKILL.md":
            raise Invalid("expected an operator directory or SKILL.md")
        _, errors = checked_modes(path.read_text(encoding="utf-8"), path.parent.name)
    except (OSError, ValueError) as exc:
        errors = [f": {exc}"]
    for error in errors:
        print(f"ERROR: {path}{error}", file=sys.stderr)
    if not errors:
        print(f"{path}: operator entry format OK")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
