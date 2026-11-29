"""JSON-only shell adapter. Diagnostics never turn a supported Revise into failure."""
import argparse
import sys
from pathlib import Path

from . import codec, schema
from .commands import Commands, result
from .errors import ProtocolError

_CONFLICT = {"PENDING", "BASE", "REPLAY", "LIMIT", "TERMINAL", "TERMINATION_REQUIRED",
             "EXISTS", "NOT_EMPTY", "REPO_BOUNDARY", "OBJECT_MISSING", "CONTENT_CONFLICT",
             "HEAD_CHANGED", "INDEX_CONFLICT", "IO_UNAVAILABLE", "UNSUPPORTED"}


def run(data, *, workspace, allowed_roots=None):
    request = None
    try:
        request = codec.parse_json(data)
        schema.validate_request(request)
    except ProtocolError as exc:
        response = result()
        response["status"] = "invalid"
        response["diagnostics"] = [{"item": exc.item, "code": exc.code, "phase": "decode",
                                    "field": exc.field, "effects": "none"}]
        return response, 2
    try:
        response = Commands(workspace, allowed_roots).execute(request)
        return response, {"ok": 0, "invalid": 2, "conflict": 3, "unknown": 4}[response["status"]]
    except ProtocolError as exc:
        response = result(request)
        if exc.effects in ("partial", "unknown"):
            response["status"], response["changed"], status = "unknown", None, 4
        else:
            response["status"] = "conflict" if exc.code in _CONFLICT else "invalid"
            status = 3 if response["status"] == "conflict" else 2
        response["diagnostics"] = [{"item": exc.item, "code": exc.code, "phase": "preflight",
                                    "field": exc.field, "effects": exc.effects}]
        if request["command"] == "publish":
            response["items"] = [{"id": item["id"], "status": "unknown" if status == 4 else "not-published",
                                  "refs": []} for item in request["arguments"]["items"]]
        schema.validate_result(response)
        return response, status
    except (OSError, ValueError, KeyError, RuntimeError, RecursionError):
        # An unexpected exception cannot establish that a mutation never happened.
        # Do not emit exception text (potentially containing input bytes/secrets).
        response = result(request)
        mutation = request["command"] in {"publish", "workspace.create", "workspace.init", "git.diff", "ref.read-exact"}
        response["status"] = "unknown" if mutation else "conflict"
        response["changed"] = None if mutation else False
        response["diagnostics"] = [{"item": None, "code": "RECEIPT_UNKNOWN" if mutation else "IO_UNAVAILABLE",
                                    "phase": "reply", "field": None, "effects": "unknown" if mutation else "none"}]
        if request["command"] == "publish":
            response["items"] = [{"id": item["id"], "status": "unknown", "refs": []}
                                 for item in request["arguments"]["items"]]
        schema.validate_result(response)
        return response, 4 if mutation else 3


def main(argv=None):
    parser = argparse.ArgumentParser(description="One catalog JSON request on stdin; one JSON result on stdout.")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help="own caller workspace, not a read fallback")
    parser.add_argument("--read-root", type=Path, action="append", default=[], help="explicit immutable source root; repeatable")
    args = parser.parse_args(argv)
    workspace = str(args.workspace.absolute())
    roots = [workspace] + [str(p.absolute()) for p in args.read_root]
    response, exit_code = run(sys.stdin.buffer.read(), workspace=workspace, allowed_roots=roots)
    sys.stdout.buffer.write(codec.dump_json(response) + b"\n")
    return exit_code
