"""Observe, then stop OWN CLI before native CAS; never replace a method."""
from hashlib import sha256
from pathlib import Path
import json
import os
import runpy
import signal
import sys

entry, workspace, trace_path, read_root = sys.argv[1:]
entry = Path(entry).resolve()
source = entry.parent / "loopstate/commands.py"
data = source.read_bytes()
lines = data.decode().splitlines()
line_number, = [i for i, line in enumerate(lines, 1)
                if line.strip() == "store.commit_prepared(head, candidate)"]


def observe(frame, event, arg):
    if event == "line" and frame.f_code.co_filename == str(source) and frame.f_lineno == line_number:
        trace = dict(pid=os.getpid(), parent_pid=os.getppid(), source=str(source),
                     sha256=sha256(data).hexdigest(), line=line_number,
                     text=lines[line_number - 1], methods_replaced=False,
                     candidate=frame.f_locals["candidate"], head=frame.f_locals["head"])
        with Path(trace_path).open("x") as stream:
            json.dump(trace, stream, indent=2, sort_keys=True)
        sys.settrace(None)
        os.kill(os.getpid(), signal.SIGSTOP)
    return observe


sys.argv = [str(entry), "--workspace", workspace, "--read-root", read_root]
sys.path.insert(0, str(entry.parent))
sys.settrace(observe)
runpy.run_path(str(entry), run_name="__main__")
