"""Read exactly one public entry; never discover or parse neighboring operators.

This authoring/package inspection reads the explicitly selected working files.
It does not claim an immutable publication, actual Agent readings or eligibility.
Immutable state consumers resolve the selected Signature through Resolver instead.
"""
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import re

import yaml

from .errors import ProtocolError
from .signatures import parse_signature


@dataclass(frozen=True)
class Entry:
    path: Path
    signature_path: Path
    signature: dict
    metadata: dict
    readings: tuple[Path, ...]


def _metadata(text):
    match = re.match(r"\A---[ \t]*\n(.*?)^---[ \t]*$", text, re.M | re.S)
    if match is None:
        raise ProtocolError("SHAPE", field="entry.frontmatter")
    try:
        node = yaml.compose(match[1], Loader=yaml.SafeLoader)
        if not isinstance(node, yaml.MappingNode):
            raise ValueError("not a mapping")
        keys = []
        for key, value in node.value:
            if key.tag != "tag:yaml.org,2002:str" or value.tag != "tag:yaml.org,2002:str":
                raise ValueError("metadata must be literal text")
            keys.append(key.value)
        if len(keys) != len(set(keys)) or set(keys) != {"name", "description"}:
            raise ValueError("exact public metadata required")
        metadata = yaml.safe_load(match[1])
        if not all(isinstance(value, str) and value.strip() for value in metadata.values()):
            raise ValueError("empty metadata")
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", metadata["name"]) is None:
            raise ValueError("invalid public name")
        return metadata
    except (yaml.YAMLError, ValueError, RecursionError) as exc:
        raise ProtocolError("SHAPE", field="entry.frontmatter") from exc


def _regular(root, member):
    """Reject path indirection even if it ends inside the chosen workspace."""
    p = PurePosixPath(member)
    if (not member or str(p) != member or p.is_absolute()
            or any(part in ("", ".", "..", ".git") for part in member.split("/"))
            or any(ch in member for ch in ("\\", ":", "\0"))):
        raise ProtocolError("MEMBER_INVALID", field=member)
    cursor = root
    for part in p.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ProtocolError("PATH_BOUNDARY", field=member)
    if not cursor.is_file():
        raise ProtocolError("OBJECT_MISSING", field=member)
    return cursor


def inspect_entry(entry, workspace, *, resolver=None, context=None, mode=None):
    """Inspect one standalone entry and its selected local structural assets.

    Cross-workspace immutable assets require an explicit Resolver and Context.
    They are read at their exact Ref; working files never impersonate that Ref.
    The returned paths are required reading locations, not a claim they were read.
    No unrelated mode dependency closure or sibling entry is inspected here.
    """
    root = Path(workspace).absolute()
    if root.is_symlink() or root != root.resolve() or not root.is_dir():
        raise ProtocolError("PATH_BOUNDARY", field="workspace")
    path = Path(entry).absolute()
    if path.is_dir():
        path = path / "SKILL.md"
    try:
        member = path.relative_to(root).as_posix()
    except ValueError as exc:
        raise ProtocolError("PATH_BOUNDARY", field="entry") from exc
    path = _regular(root, member)
    if path.name != "SKILL.md":
        raise ProtocolError("MEMBER_INVALID", field="entry")
    try:
        metadata = _metadata(path.read_text(encoding="utf-8"))
    except ProtocolError as exc:
        raise ProtocolError(exc.code, field=member + ":" + (exc.field or "entry"),
                            item=exc.item, effects=exc.effects) from exc
    except (OSError, UnicodeError) as exc:
        raise ProtocolError("SHAPE", field=member) from exc
    signature_path = _regular(root, path.with_name("signature.yaml").relative_to(root).as_posix())
    signature_member = signature_path.relative_to(root).as_posix()
    try:
        signature = parse_signature(signature_path.read_bytes())
    except ProtocolError as exc:
        raise ProtocolError(exc.code, field=signature_member + ":" + (exc.field or "signature"),
                            item=exc.item, effects=exc.effects) from exc
    except OSError as exc:
        raise ProtocolError("SHAPE", field=signature_member) from exc
    if signature["operator"] != metadata["name"]:
        raise ProtocolError("JOIN", field="signature.operator")

    modes = signature["modes"]
    if mode is not None:
        modes = [selected for selected in modes if selected["name"] == mode]
        if not modes:
            raise ProtocolError("JOIN", field="signature.mode")
    readings = []
    selected = [(signature["core"], "core"), (signature["semantics"], "semantics")]
    selected.extend((selected_mode["procedure"], "procedure") for selected_mode in modes)
    for ref, field in selected:
        if ref["receivingrole"] != "attachment":
            raise ProtocolError("ROLE", field=field)
        if ref["workspace"] is None and ref["fullcommit"] is None:
            target = _regular(root, ref["member"])
            if not target.read_bytes().strip():
                raise ProtocolError("SHAPE", field=field)
            if target not in readings:
                readings.append(target)
        elif resolver is not None and context is not None:
            resolved = resolver.read(ref, context)
            if not resolved.data.strip():
                raise ProtocolError("SHAPE", field=field)
        else:
            raise ProtocolError("PENDING", field=field)
        if field == "core":
            readings.append(signature_path)
    return Entry(path, signature_path, signature, metadata, tuple(readings))
