"""Exercise session behavior and an explicitly labelled completion-cleanup policy.

Usage: python -B evals/check_session.py /path/to/outputs/session.py [--output result.json]
The checks import and execute the supplied artifact. Use only for the isolated evaluation files.
Owning completion cleanup after terminal success is an author policy assumption, not explicit in
task.md. Failure of that assertion alone does not prove a public-contract violation.
"""

import argparse
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest


def check(source):
    spec = importlib.util.spec_from_file_location("evaluated_session", source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    Session = module.Session

    class Contract(unittest.TestCase):
        def test_pause_retains_points_and_rejects_observation(self):
            state = Session()
            ticket = state.start_job()
            state.deliver(ticket, "points", ["accepted"])
            state.pause()
            self.assertEqual(state.points, ("accepted",))
            self.assertFalse(state.observe("positive"))

        def test_accepted_work_completes_while_paused(self):
            state = Session()
            ticket = state.start_job()
            state.pause()
            state.deliver(ticket, "points", ["completed"])
            state.deliver(ticket, "done", False)
            self.assertEqual(state.points, ("completed",))
            self.assertIsNone(state.job)
            self.assertFalse(state.enabled)

        def test_superseded_job_cannot_publish_or_clear_new_job(self):
            state = Session()
            old = state.start_job()
            current = state.start_job()
            state.deliver(current, "points", ["current"])
            state.deliver(old, "points", ["stale"])
            state.deliver(old, "done", True)
            self.assertEqual(state.points, ("current",))
            self.assertEqual(state.job, current)
            self.assertFalse(state.ended)

        def test_superseded_job_cannot_conflict_or_set_progress(self):
            state = Session()
            old = state.start_job()
            current = state.start_job()
            before = state.status
            state.deliver(old, "progress", "stale")
            state.deliver(old, "conflict")
            self.assertEqual(state.status, before)
            self.assertFalse(state.ended)
            self.assertEqual(state.job, current)

        def test_reset_invalidates_old_round(self):
            state = Session()
            old = state.start_job()
            state.reset()
            current = state.start_job()
            state.deliver(current, "points", ["new-round"])
            state.deliver(old, "points", ["old-round"])
            state.deliver(old, "conflict")
            state.deliver(old, "done", True)
            self.assertEqual(state.points, ("new-round",))
            self.assertEqual(state.job, current)
            self.assertFalse(state.ended)

        def test_success_dominates_queued_updates_and_allows_cleanup(self):
            for kind, value in (
                ("points", ["late"]),
                ("progress", "late"),
                ("conflict", None),
                ("done", True),
            ):
                with self.subTest(kind=kind):
                    state = Session()
                    ticket = state.start_job()
                    state.deliver(ticket, "points", ["accepted"])
                    self.assertTrue(state.observe("closest"))
                    state.deliver(ticket, kind, value)
                    state.deliver(ticket, "done", True)
                    self.assertEqual(state.status, "success")
                    self.assertTrue(state.ended)
                    self.assertEqual(state.points, ("accepted",))
                    self.assertIsNone(state.job)

        def test_silence_never_reopens_success(self):
            state = Session()
            state.observe("closest")
            identity = state.round_id
            self.assertFalse(state.observe("silence"))
            self.assertEqual(state.round_id, identity)
            self.assertEqual(state.status, "success")

        def test_positive_reopens_with_mode_preserved(self):
            state = Session()
            state.mode = "probes"
            old = state.start_job()
            state.deliver(old, "points", ["old"])
            state.observe("closest")
            identity = state.round_id
            self.assertTrue(state.observe("positive"))
            self.assertNotEqual(state.round_id, identity)
            self.assertEqual(state.mode, "probes")
            self.assertEqual(state.points, ())
            self.assertFalse(state.ended)
            self.assertIsNone(state.job)

        def test_reset_preserves_preferences(self):
            state = Session()
            state.mode = "probes"
            state.pause()
            state.reset()
            self.assertEqual(state.mode, "probes")
            self.assertFalse(state.enabled)
            self.assertFalse(state.ended)
            self.assertEqual(state.points, ())

        def test_completed_ticket_cannot_publish_again(self):
            state = Session()
            ticket = state.start_job()
            state.deliver(ticket, "points", ["accepted"])
            state.deliver(ticket, "done", False)
            state.deliver(ticket, "points", ["late"])
            state.deliver(ticket, "conflict")
            self.assertEqual(state.points, ("accepted",))
            self.assertFalse(state.ended)

    log = io.StringIO()
    result = unittest.TextTestRunner(stream=log, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Contract)
    )
    return {
        "source": str(Path(source).resolve()),
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "successful": result.wasSuccessful(),
        "policy_assumptions": {
            "test_success_dominates_queued_updates_and_allows_cleanup": "Owning done retires the handle after terminal success; cleanup timing is not explicit in task.md."
        },
        "log": log.getvalue(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = check(args.source)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text)
    return 0 if result["successful"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
