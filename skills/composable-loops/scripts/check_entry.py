#!/usr/bin/env python3
"""Check one selected current entry, without an inline or legacy parser."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from loopstate import codec, schema
from loopstate.entry import inspect_entry
from loopstate.errors import ProtocolError

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entry", type=Path)
    parser.add_argument("--workspace", type=Path, default=Path(__file__).absolute().parents[3])
    parser.add_argument("--mode", help="inspect only this selected procedure; absent audits all declared procedure assets")
    args = parser.parse_args(argv)
    response = {"version":1,"request_id":None,"command":"check","status":"ok",
                "changed":False,"snapshot":None,"items":[],"data":None,"diagnostics":[]}
    try:
        inspect_entry(args.entry, args.workspace, mode=args.mode)
        code = 0
    except ProtocolError as error:
        response["status"] = "conflict" if error.code in {"PENDING","OBJECT_MISSING"} else "invalid"
        response["diagnostics"] = [{"item":error.item,"code":error.code,"phase":"preflight",
                                     "field":error.field,"effects":"none"}]
        code = 3 if response["status"] == "conflict" else 2
    except (OSError, ValueError, RecursionError):
        response["status"] = "invalid"
        response["diagnostics"] = [{"item":None,"code":"SHAPE","phase":"decode",
                                     "field":"entry","effects":"none"}]
        code = 2
    schema.validate_result(response)
    sys.stdout.buffer.write(codec.dump_json(response)+bytes([10]))
    return code

if __name__ == "__main__":
    raise SystemExit(main())
