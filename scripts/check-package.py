#!/usr/bin/env python3
"""Audit the physical package and optional repository README, without fallback."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
REPO = Path(__file__).absolute().parents[1]
sys.path.insert(0, str(REPO / "skills/composable-loops/scripts"))
from loopstate import codec, schema
from loopstate.entry import inspect_entry, _metadata, _regular
from loopstate.errors import ProtocolError
from loopstate.maintenance import PackageAudit

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=REPO / "skills/composable-loops")
    parser.add_argument("--workspace", type=Path, help="containing snapshot layout root; defaults to package's skills parent")
    parser.add_argument("--subset", action="store_true", help="audit only core and installed Investigation; never substitutes checkout bytes")
    args = parser.parse_args(argv)
    package = args.package.absolute()
    workspace = args.workspace.absolute() if args.workspace else package.parents[1]
    output = {"version":1,"request_id":None,"command":"check","status":"ok",
              "changed":False,"snapshot":None,"items":[],"data":None,"diagnostics":[]}
    failures = []
    def error(exc):
        failures.append(exc)
        output["diagnostics"].append({"item":None,"code":exc.code,"phase":"preflight", "field":exc.field,"effects":"none"})
    def notice(field, code):
        output["diagnostics"].append({"item":None,"code":code,"phase":"verify", "field":field,"effects":"none"})
    try:
        if workspace != workspace.resolve() or package != package.resolve() or not package.is_dir():
            raise ProtocolError("PATH_BOUNDARY", field="package")
        core = _regular(workspace, (package / "SKILL.md").relative_to(workspace).as_posix())
        if _metadata(core.read_text(encoding="utf-8"))["name"] != "composable-loops":
            raise ProtocolError("JOIN", field="core.name")
        # Common always-selected links, not every optional operator's assets.
        for member in ("references/call-contract.md", "references/file-interface.md", "references/quality-guidance.md",
                       "assets/plan-spec-template.md", "assets/orchestration-result-template.md", "scripts/state.py"):
            _regular(workspace, (package / member).relative_to(workspace).as_posix())
        operators = package / "operators"
        if operators.is_symlink() or not operators.is_dir():
            raise ProtocolError("PATH_BOUNDARY", field="operators")
        audit = PackageAudit(package, workspace, subset=args.subset, error=error, notice=notice,
                             repository=package == workspace / "skills/composable-loops")
        for directory in sorted(operators.iterdir()):
            if args.subset and directory.name != "investigation":
                continue
            if directory.is_symlink():
                error(ProtocolError("PATH_BOUNDARY", field=directory.name))
            elif directory.is_dir() and (directory / "SKILL.md").exists():
                try:
                    audit.dependencies(inspect_entry(directory, workspace))
                except ProtocolError as exc:
                    error(exc)
        audit.markdown()
    except ProtocolError as exc:
        error(exc)
    except (OSError, ValueError, RecursionError):
        error(ProtocolError("SHAPE", field="package"))
    if failures:
        output["status"] = "invalid"
    schema.validate_result(output)
    sys.stdout.buffer.write(codec.dump_json(output)+bytes([10]))
    return 2 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
