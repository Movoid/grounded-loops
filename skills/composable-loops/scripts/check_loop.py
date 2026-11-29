#!/usr/bin/env python3
"""Current shared catalog CLI (compatibility filename, no legacy protocol).

Read one catalog Request from stdin. Use --workspace and repeatable --read-root.
The retired profile-2 route/effect/gate proof formats are not accepted here.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from loopstate.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
