from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from minimal_factory.execution import FixtureExecutionUnit, Proposal
from minimal_factory.orchestrator import Orchestrator
from minimal_factory.tracker import Tracker
from minimal_factory.workflow import Workflow


class Crash(BaseException):
    pass


class FactoryTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "tasks.sqlite3"
        self.clock = [100.0]
        self.executor = FixtureExecutionUnit()
        self.workflow = Workflow.load()
        self.open()

    def open(self):
        self.tracker = Tracker(self.path)
        self.addCleanup(self.tracker.close)
        self.factory = Orchestrator(self.tracker, self.executor, lambda: self.clock[0], 10)

    def start(self):
        return self.factory.start("checkout", "Slow checkout", self.workflow)

    def task(self):
        return self.tracker.task("checkout")

    def reach_proposal(self):
        self.start()
        self.factory.run_once("checkout")
        self.factory.run_once("checkout")

    def await_review(self):
        self.reach_proposal()
        self.factory.run_once("checkout")

    def inject(self, point):
        def fault(actual):
            if actual == point:
                raise Crash(actual)
        self.tracker.fault = fault

    def test_complete_workflow_preserves_handoffs_and_waits(self):
        self.await_review()
        self.assertIsNone(self.factory.run_once("checkout"))
        self.factory.receive("review", "review_approved", "checkout")
        self.assertEqual(self.task()["state"], "awaiting_deployment")
        self.assertIsNone(self.factory.run_once("checkout"))
        self.factory.receive("deploy", "deployed", "checkout")
        self.assertTrue(self.factory.run_once("checkout").accepted)
        result = self.tracker.inspect("checkout")
        self.assertEqual(result["state"], "resolved")
        self.assertEqual(len(result["attempts"]), 4)
        self.assertEqual(len(result["evidence"]), 4)
        self.assertEqual([wait["status"] for wait in result["waits"]], ["satisfied", "satisfied"])
        self.assertEqual(len(result["effects"]), 1)
        self.assertEqual(result["effects"][0]["status"], "simulated")
        self.assertIsNone(self.factory.claim("checkout"))

    def test_duplicate_alert_and_event_have_one_scheduling_effect(self):
        self.await_review()
        before = self.task()
        self.start()
        self.assertEqual(self.task(), before)
        self.factory.receive("review", "review_approved", "checkout")
        after = self.task()
        duplicate = self.factory.receive("review", "review_approved", "checkout")
        self.assertFalse(duplicate["inserted"])
        self.assertEqual(self.task(), after)
        self.assertEqual(len(self.tracker.rows("SELECT * FROM tasks")), 1)

    def test_conflicting_duplicate_input_rolls_back(self):
        self.start()
        with self.assertRaisesRegex(ValueError, "different contents"):
            self.factory.start("checkout", "Different alert", self.workflow)
        self.assertEqual(self.task()["subject"], "Slow checkout")
        self.assertEqual(len(self.tracker.rows("SELECT * FROM events")), 1)

    def test_events_before_wait_registration_and_out_of_order_delivery(self):
        self.reach_proposal()
        lease = self.factory.claim("checkout")
        self.factory.receive("deploy", "deployed", "checkout")
        self.factory.receive("review", "review_approved", "checkout")
        self.assertTrue(self.factory.complete(lease, self.executor.execute(lease.work)).accepted)
        self.assertEqual(self.task()["state"], "verifying")
        self.assertEqual(len(self.tracker.rows("SELECT * FROM waits WHERE status = 'satisfied'")), 2)

    def test_old_or_unrelated_events_cannot_resume_a_wait(self):
        self.factory.receive("old", "review_approved", "checkout")
        self.await_review()
        for source, kind, resource in (
            ("wrong-source", "review_approved", "checkout"),
            ("manual", "unrelated", "checkout"),
            ("manual", "review_approved", "another-task"),
        ):
            self.factory.receive(f"{source}-{kind}-{resource}", kind, resource, source)
        self.assertEqual(self.task()["state"], "awaiting_review")

    def test_restart_recovers_claim_after_expiry(self):
        self.start()
        self.factory.claim("checkout")
        self.tracker.close()
        self.open()
        self.assertIsNone(self.factory.claim("checkout"))
        self.clock[0] += 10  # Expiry is inclusive.
        self.assertTrue(self.factory.run_once("checkout").accepted)
        attempts = self.tracker.inspect("checkout")["attempts"]
        self.assertEqual([attempt["status"] for attempt in attempts], ["expired", "completed"])

    def test_expired_result_is_rejected_even_before_replacement_claim(self):
        self.start()
        lease = self.factory.claim("checkout")
        self.clock[0] += 10
        before = self.task()
        self.assertFalse(self.factory.complete(lease, self.executor.execute(lease.work)).accepted)
        self.assertEqual(self.task(), before)

    def test_lease_is_checked_after_waiting_for_the_database_lock(self):
        self.start()
        lease = self.factory.claim("checkout")
        original = self.tracker.transaction

        @contextmanager
        def delayed_transaction(operation):
            with original(operation):
                self.clock[0] += 11  # Simulate time spent acquiring the write lock.
                yield

        self.tracker.transaction = delayed_transaction
        self.assertFalse(self.factory.complete(lease, self.executor.execute(lease.work)).accepted)
        self.assertEqual(self.task()["state"], "investigating")

    def test_replacement_result_cannot_be_overwritten_by_old_worker(self):
        self.start()
        old = self.factory.claim("checkout")
        self.clock[0] += 11
        replacement = self.factory.claim("checkout")
        self.factory.complete(replacement, self.executor.execute(replacement.work))
        before = self.task()
        self.assertFalse(self.factory.complete(old, self.executor.execute(old.work)).accepted)
        self.assertEqual(self.task(), before)

    def test_wrong_token_or_revision_cannot_commit(self):
        self.start()
        lease = self.factory.claim("checkout")
        wrong_token = replace(lease, token="not-the-owner")
        wrong_revision = replace(lease, work=replace(lease.work, revision=lease.work.revision - 1))
        for forged in (wrong_token, wrong_revision):
            self.assertFalse(self.factory.complete(forged, self.executor.execute(lease.work)).accepted)
        self.assertTrue(self.factory.complete(lease, self.executor.execute(lease.work)).accepted)

    def test_competing_dispatchers_claim_only_one_owner(self):
        self.start()
        barrier = Barrier(2)

        def competing_claim():
            tracker = Tracker(self.path)
            try:
                factory = Orchestrator(tracker, self.executor, lambda: self.clock[0], 10)
                barrier.wait(timeout=5)
                return factory.claim("checkout")
            finally:
                tracker.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(competing_claim) for _ in range(2)]
            leases = [future.result(timeout=10) for future in futures]
        self.assertEqual(sum(lease is not None for lease in leases), 1)

    def test_invalid_proposals_exhaust_a_finite_budget(self):
        self.start()
        for attempt in range(3):
            lease = self.factory.claim("checkout")
            result = self.factory.complete(lease, Proposal("resolved", "Skip review"))
            self.assertFalse(result.accepted)
            self.assertEqual(self.task()["failures"], attempt + 1)
        self.assertEqual(self.task()["state"], "stopped")
        self.assertIsNone(self.factory.claim("checkout"))
        self.assertEqual(len(self.tracker.inspect("checkout")["attempts"]), 3)

    def test_repeated_crashes_also_exhaust_the_budget(self):
        self.start()
        for _ in range(3):
            self.assertIsNotNone(self.factory.claim("checkout"))
            self.clock[0] += 11
        self.assertIsNone(self.factory.claim("checkout"))
        self.assertEqual(self.task()["state"], "stopped")

    def test_unpermitted_action_and_malformed_output_are_rejected(self):
        self.start()
        malformed = [
            Proposal("challenging", "Unpermitted action", simulated_action="deployment"),
            Proposal("challenging", "Bad evidence", evidence="not a tuple"),
            {"next_state": "challenging"},
        ]
        for proposal in malformed:
            lease = self.factory.claim("checkout")
            self.assertFalse(self.factory.complete(lease, proposal).accepted)
        self.assertEqual(self.tracker.rows("SELECT * FROM effects"), [])

    def test_executor_exception_is_recorded_and_retryable(self):
        class Broken:
            def execute(self, work):
                raise RuntimeError("Fixture tool unavailable")

        self.start()
        self.factory.executor = Broken()
        self.assertFalse(self.factory.run_once("checkout").accepted)
        self.assertEqual(self.task()["status"], "ready")
        self.assertIn("unavailable", self.tracker.inspect("checkout")["attempts"][0]["error"])
        self.factory.executor = self.executor
        self.assertTrue(self.factory.run_once("checkout").accepted)

    def test_execution_can_receive_events_through_another_connection(self):
        self.start()
        test = self

        class ConcurrentEvent:
            def execute(self, work):
                test.assertFalse(test.tracker.db.in_transaction)
                other = Tracker(test.path)
                try:
                    Orchestrator(other, test.executor).receive("during-run", "note", "checkout")
                finally:
                    other.close()
                return test.executor.execute(work)

        self.factory.executor = ConcurrentEvent()
        self.assertTrue(self.factory.run_once("checkout").accepted)

    def test_workflow_and_prompt_contents_are_pinned_across_restart(self):
        self.start()
        changed = deepcopy(self.workflow.definition)
        changed["version"] = "2"
        changed["states"]["investigating"]["instructions"] = "New instructions"
        self.factory.start("new-task", "New incident", Workflow(changed))
        self.tracker.close()
        self.open()
        old = self.factory.claim("checkout")
        new = self.factory.claim("new-task")
        self.assertEqual(old.work.workflow_version, "1")
        self.assertNotEqual(old.work.instructions, "New instructions")
        self.assertEqual(new.work.workflow_version, "2")
        self.assertEqual(new.work.instructions, "New instructions")

    def test_crash_before_start_commit_leaves_no_partial_alert(self):
        self.inject("start.before_commit")
        with self.assertRaises(Crash):
            self.start()
        self.assertEqual(self.tracker.rows("SELECT * FROM tasks"), [])
        self.assertEqual(self.tracker.rows("SELECT * FROM events"), [])
        self.tracker.fault = lambda point: None
        self.start()

    def test_crash_after_start_commit_can_safely_redeliver_alert(self):
        self.inject("start.after_commit")
        with self.assertRaises(Crash):
            self.start()
        self.tracker.fault = lambda point: None
        self.start()
        self.assertEqual(len(self.tracker.rows("SELECT * FROM tasks")), 1)

    def test_crash_before_claim_commit_leaves_task_ready(self):
        self.start()
        self.inject("claim.before_commit")
        with self.assertRaises(Crash):
            self.factory.claim("checkout")
        self.assertEqual(self.task()["status"], "ready")
        self.assertEqual(self.tracker.rows("SELECT * FROM attempts"), [])

    def test_crash_after_claim_commit_requires_expiry(self):
        self.start()
        self.inject("claim.after_commit")
        with self.assertRaises(Crash):
            self.factory.claim("checkout")
        self.tracker.fault = lambda point: None
        self.assertIsNone(self.factory.claim("checkout"))
        self.clock[0] += 11
        self.assertTrue(self.factory.run_once("checkout").accepted)

    def test_crash_before_completion_rolls_back_effect_and_subscription(self):
        self.reach_proposal()
        lease = self.factory.claim("checkout")
        self.inject("complete.before_commit")
        with self.assertRaises(Crash):
            self.factory.complete(lease, self.executor.execute(lease.work))
        self.assertEqual(self.task()["state"], "proposing_fix")
        self.assertEqual(self.tracker.rows("SELECT * FROM effects"), [])
        self.assertEqual(self.tracker.rows("SELECT * FROM waits"), [])
        self.tracker.fault = lambda point: None
        self.clock[0] += 11
        self.assertTrue(self.factory.run_once("checkout").accepted)
        self.assertEqual(len(self.tracker.rows("SELECT * FROM effects")), 1)

    def test_crash_after_completion_cannot_repeat_effect(self):
        self.reach_proposal()
        lease = self.factory.claim("checkout")
        self.inject("complete.after_commit")
        with self.assertRaises(Crash):
            self.factory.complete(lease, self.executor.execute(lease.work))
        self.tracker.fault = lambda point: None
        self.assertFalse(self.factory.complete(lease, self.executor.execute(lease.work)).accepted)
        self.assertEqual(len(self.tracker.rows("SELECT * FROM effects")), 1)
        self.assertEqual(len(self.tracker.rows("SELECT * FROM waits")), 1)

    def test_crash_before_event_commit_allows_safe_redelivery(self):
        self.await_review()
        self.inject("event.before_commit")
        with self.assertRaises(Crash):
            self.factory.receive("review", "review_approved", "checkout")
        self.assertEqual(self.task()["state"], "awaiting_review")
        self.assertEqual(len(self.tracker.rows("SELECT * FROM events")), 1)
        self.tracker.fault = lambda point: None
        self.factory.receive("review", "review_approved", "checkout")
        self.assertEqual(self.task()["state"], "awaiting_deployment")

    def test_crash_after_event_commit_does_not_resume_twice(self):
        self.await_review()
        self.inject("event.after_commit")
        with self.assertRaises(Crash):
            self.factory.receive("review", "review_approved", "checkout")
        after = self.task()
        self.tracker.fault = lambda point: None
        self.factory.receive("review", "review_approved", "checkout")
        self.assertEqual(self.task(), after)

    def test_crash_before_recording_failure_leaves_lease_recoverable(self):
        class Broken:
            def execute(self, work):
                raise RuntimeError("tool failed")

        self.start()
        self.factory.executor = Broken()
        self.inject("failure.before_commit")
        with self.assertRaises(Crash):
            self.factory.run_once("checkout")
        self.assertEqual(self.task()["status"], "running")
        self.assertEqual(self.task()["failures"], 0)
        self.tracker.fault = lambda point: None
        self.clock[0] += 11
        self.factory.executor = self.executor
        self.assertTrue(self.factory.run_once("checkout").accepted)

    def test_crash_after_recording_failure_preserves_retry_budget(self):
        class Broken:
            def execute(self, work):
                raise RuntimeError("tool failed")

        self.start()
        self.factory.executor = Broken()
        self.inject("failure.after_commit")
        with self.assertRaises(Crash):
            self.factory.run_once("checkout")
        self.tracker.fault = lambda point: None
        self.assertEqual(self.task()["failures"], 1)
        self.assertEqual(self.task()["status"], "ready")

    def test_wait_cycle_configuration_is_rejected(self):
        changed = deepcopy(self.workflow.definition)
        changed["states"]["awaiting_deployment"]["next"] = "awaiting_review"
        with self.assertRaisesRegex(ValueError, "Wait-only cycles"):
            Workflow(changed).validate()

    def test_prompt_cannot_escape_workflow_directory(self):
        root = Path(self.directory.name) / "workflow"
        root.mkdir()
        config = root / "config.toml"
        config.write_text('[states.work]\nprompt = "../outside.md"\n')
        with self.assertRaisesRegex(ValueError, "inside its workflow"):
            Workflow.load(config)

    def test_cli_process_crash_and_restart(self):
        def cli(at, *args):
            return subprocess.run(
                [sys.executable, "-m", "minimal_factory", "--db", str(self.path),
                 "--at", str(at), "--lease-seconds", "10", *args],
                text=True, capture_output=True, timeout=10,
            )

        self.assertEqual(cli(100, "start", "checkout").returncode, 0)
        self.assertEqual(cli(100, "step", "checkout", "--crash-after-claim").returncode, 75)
        self.assertIn("No ready task", cli(105, "step", "checkout").stdout)
        self.assertEqual(cli(111, "step", "checkout").returncode, 0)
        shown = cli(111, "show", "checkout", "--json")
        self.assertEqual(shown.returncode, 0)
        self.assertEqual(json.loads(shown.stdout)["state"], "challenging")

    def test_cli_bounded_dispatch_loop_reaches_review(self):
        self.start()
        result = subprocess.run(
            [sys.executable, "-m", "minimal_factory", "--db", str(self.path),
             "run", "--ticks", "4", "--interval", "0"],
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.task()["state"], "awaiting_review")
        self.assertIn("No ready task", result.stdout)


if __name__ == "__main__":
    unittest.main()
