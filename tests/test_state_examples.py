"""Finite installed-consumer checks of the SAME shipped executable example.

Run normally after integration, or select an explicit assembled package:
python3 -I -B tests/test_state_examples.py --package-root /absolute/composable-loops
No cleanup is performed; every attempted installation and destination remains.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "skills/composable-loops"
EVIDENCE = ROOT / "openspec/changes/reorchestrate-state-only-loops/execution/executable-examples-0001/evidence/runs"


def inventory(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


class InstalledExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        cls.run_root = Path(tempfile.mkdtemp(prefix="installed-", dir=EVIDENCE))
        cls.package = cls.run_root / "installed/composable-loops"
        shutil.copytree(PACKAGE, cls.package)
        cls.before = inventory(cls.package)
        (cls.run_root / "package-before.json").write_text(json.dumps(cls.before, sort_keys=True, indent=2))
        cls.example = cls.package / "examples/complete.py"

    @classmethod
    def tearDownClass(cls):
        (cls.run_root / "package-after.json").write_text(json.dumps(inventory(cls.package), sort_keys=True, indent=2))
        print("retained installed example run:", cls.run_root, flush=True)

    def invoke(self, destination, label, *flags):
        argv = [sys.executable, "-I", "-B", str(self.example), "--destination", str(destination), *flags]
        result = subprocess.run(argv, capture_output=True, cwd=self.run_root,
                                env={"PATH": os.defpath, "LANG": "C.UTF-8"}, timeout=900)
        prefix = self.run_root / label
        prefix.with_suffix(".stdout.json").write_bytes(result.stdout)
        prefix.with_suffix(".stderr.txt").write_bytes(result.stderr)
        prefix.with_suffix(".invocation.json").write_text(json.dumps(dict(argv=argv, exit=result.returncode), indent=2))
        return result, json.loads(result.stdout)

    def test_complete_installed_public_workflow(self):
        destination = self.run_root / "consumer"
        result, summary = self.invoke(destination, "complete")
        self.assertEqual(result.returncode, 0, result.stdout.decode() + result.stderr.decode())
        self.assertEqual(summary["example_outcome"], "complete")
        self.assertEqual(summary["direct_count"], 0)
        self.assertEqual(summary["receiver_output"], {"seen": 0, "incremented": 1})
        receipts = destination / "receipts"
        environment = json.loads((receipts / "environment.json").read_bytes())
        for origin in environment["module_origins"].values():
            self.assertTrue(Path(origin).is_relative_to(self.package), origin)
        journal = json.loads((receipts / "journal.json").read_bytes())
        cli = {e["label"]: e for e in journal if e["kind"] == "cli"}
        missing_close = cli["direct-missing-close"]
        self.assertEqual(missing_close["exit"], 2)
        self.assertFalse(missing_close["response"]["changed"])
        self.assertIn("JOIN", [d["code"] for d in missing_close["response"]["diagnostics"]])
        self.assertEqual(cli["missing-exact-source"]["exit"], 3)
        self.assertFalse((destination / "direct/received/missing.md").exists())
        self.assertEqual(cli["reconcile-operation"]["response"]["data"]["refs"][0]["receivingrole"], "state.operation")
        operation = json.loads((destination / "direct/received/operation-2.json").read_bytes())
        self.assertEqual(operation["seq"], 2)
        replay = cli["same-operation-replay"]
        self.assertEqual(replay["exit"], 0)
        self.assertFalse(replay["response"]["changed"])
        self.assertTrue(all(i["status"] == "replayed" for i in replay["response"]["items"]))
        self.assertEqual(cli["receiver-unknown"]["exit"], 3)
        self.assertEqual(cli["receiver-inactive"]["exit"], 0)
        self.assertEqual(cli["required-unfulfilled"]["exit"], 3)
        self.assertEqual(cli["required-checkpoint"]["exit"], 0)
        self.assertEqual(summary["intentionally_pending_checkpoint"]["receivingrole"], "state.return")
        required = json.loads((receipts / "required-bind.bundle.json").read_bytes())
        self.assertEqual(required["records"]["state/binding.json"]["activations"][0]["observation"], "true")
        self.assertNotIn("host.close", [i["action"] for i in cli["required-checkpoint"]["request"]["arguments"]["items"]])
        blocked = next(e for e in journal if e.get("label") == "receiver-blocked-materialize")
        self.assertTrue(blocked["blocked"])
        self.assertEqual(blocked["diagnostic"]["code"], "PENDING")
        self.assertEqual(cli["missing-argument"]["exit"], 3)
        checkpoint_req = cli["missing-checkpoint"]["request"]
        self.assertNotIn("host.close", [i["action"] for i in checkpoint_req["arguments"]["items"]])
        # Inspect actual emitted catalog records, not reconstructed expected joins.
        missing = json.loads((receipts / "missing-bind.bundle.json").read_bytes())
        resume = json.loads((receipts / "resume-bind.bundle.json").read_bytes())
        call1 = missing["records"]["state/call.json"]
        call2 = resume["records"]["state/call-2.json"]
        self.assertEqual(call1["invocation"], call2["invocation"])
        self.assertNotEqual(call1["dispatch"], call2["dispatch"])
        self.assertEqual(call2["continuation"]["relation"], "resume")
        self.assertEqual(call2["continuation"]["call"]["member"], "state/call.json")
        received = json.loads((receipts / "receiver-bind.bundle.json").read_bytes())
        arg = received["records"]["state/binding.json"]["args"][0]
        self.assertEqual(arg["origin"], "export")
        self.assertEqual(arg["export"], "count")
        self.assertEqual(arg["source"]["receivingrole"], "state.materialization")
        reads = [e for e in journal if e["kind"] == "business-read"]
        self.assertEqual(len(reads), 2)
        self.assertTrue(all(e["value"] == 0 and e["sha256"] == hashlib.sha256(b"0").hexdigest() for e in reads))
        for name in ("direct", "producer", "receiver", "missing"):
            self.assertEqual(cli[name + "-final"]["exit"], 0)
        self.assertEqual(self.before, inventory(self.package))

    def test_explicit_package_root(self):
        destination = self.run_root / "explicit-consumer"
        result, summary = self.invoke(destination, "explicit-package", "--package-root", str(self.package))
        self.assertEqual(result.returncode, 0, result.stdout.decode() + result.stderr.decode())
        self.assertEqual(summary["example_outcome"], "complete")
        environment = json.loads((destination / "receipts/environment.json").read_bytes())
        self.assertEqual(Path(environment["package"]), self.package)
        self.assertTrue(all(Path(origin).is_relative_to(self.package) for origin in environment["module_origins"].values()))
        self.assertEqual(self.before, inventory(self.package))

    def test_refusal_does_not_overwrite_or_follow_destination_symlink(self):
        existing = self.run_root / "already-present"
        existing.mkdir()
        sentinel = existing / "caller-work.txt"
        sentinel.write_bytes(b"caller bytes\n")
        before = inventory(existing)
        result, response = self.invoke(existing, "existing-refusal")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(response["example_outcome"], "refused")
        self.assertEqual(before, inventory(existing))
        link = self.run_root / "linked"
        link.symlink_to(existing, target_is_directory=True)
        result, response = self.invoke(link, "direct-symlink-refusal")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(response["example_outcome"], "refused")
        result, response = self.invoke(link / "new-destination", "symlink-refusal")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(response["example_outcome"], "refused")
        self.assertFalse((existing / "new-destination").exists())
        result, response = self.invoke(Path("relative-destination"), "relative-refusal")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(response["example_outcome"], "refused")
        self.assertFalse((self.run_root / "relative-destination").exists())
        result, response = self.invoke(self.run_root / "missing-parent/new-destination", "missing-parent-refusal")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(response["example_outcome"], "refused")
        self.assertFalse((self.run_root / "missing-parent").exists())
        self.assertEqual(before, inventory(existing))
        self.assertEqual(self.before, inventory(self.package))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-root", type=Path, default=PACKAGE)
    parser.add_argument("--evidence-root", type=Path, default=EVIDENCE)
    args, remaining = parser.parse_known_args()
    PACKAGE, EVIDENCE = args.package_root.resolve(strict=True), args.evidence_root.resolve()
    unittest.main(argv=[sys.argv[0], *remaining], verbosity=2)
