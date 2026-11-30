"""Small, reproducible experiments that explain the coordinator's guarantees."""

from pathlib import Path
from tempfile import TemporaryDirectory

from .execution import FixtureExecutionUnit, Proposal
from .orchestrator import Orchestrator
from .tracker import Tracker
from .workflow import Workflow


SCENARIOS = ("happy", "duplicate", "crash", "stale", "early", "invalid", "budget")


def demonstrate(scenario: str) -> None:
    with TemporaryDirectory(prefix="minimal-factory-") as directory:
        path = Path(directory) / "factory.sqlite3"
        clock = [100.0]
        tracker = Tracker(path)
        executor = FixtureExecutionUnit()
        factory = Orchestrator(tracker, executor, clock=lambda: clock[0], lease_seconds=10)
        workflow = Workflow.load()
        print(f"\n--- {scenario}: local simulation ---")

        def show(label):
            task = tracker.task("checkout")
            print(f"{label}: {task['state']} / {task['status']} (revision {task['revision']})")

        try:
            factory.start("checkout", "Checkout became slower", workflow)
            show("Alert creates a durable task")
            if scenario == "happy":
                for _ in range(3):
                    result = factory.run_once("checkout")
                    print(f"Execution: {result.reason}")
                    show("Tracker")
                assert factory.run_once("checkout") is None
                print("Dispatcher has no ready work. No worker runs while review is pending.")
                factory.receive("review-1", "review_approved", "checkout")
                show("Manual review event")
                factory.receive("deploy-1", "deployed", "checkout")
                show("Manual deployment event")
                factory.run_once("checkout")
                show("A new execution checks the recovery fixture")
                assert tracker.task("checkout")["state"] == "resolved"
                print("Lesson: one task survives four separate executions and two waits.")
            elif scenario == "duplicate":
                factory.start("checkout", "Checkout became slower", workflow)
                assert len(tracker.rows("SELECT * FROM tasks")) == 1
                assert len(tracker.rows("SELECT * FROM events")) == 1
                print("The same alert was delivered twice. Stored: one event, one task.")
                print("Lesson: an input has an identity independent of its deliveries.")
            elif scenario == "crash":
                factory.claim("checkout")
                show("Worker disappears after claiming")
                tracker.close()
                tracker = Tracker(path)
                factory = Orchestrator(tracker, executor, clock=lambda: clock[0], lease_seconds=10)
                assert factory.run_once("checkout") is None
                print("After restart, the live lease still prevents another claim.")
                clock[0] += 11
                assert factory.run_once("checkout").accepted
                show("After expiry, a replacement completes the step")
                print("Lesson: the database remembers the task; an expiring lease permits recovery.")
            elif scenario == "stale":
                old = factory.claim("checkout")
                clock[0] += 11
                replacement = factory.claim("checkout")
                assert factory.complete(replacement, executor.execute(replacement.work)).accepted
                stale = factory.complete(old, executor.execute(old.work))
                assert not stale.accepted
                print(f"Old worker returns: {stale.reason}")
                show("Replacement's result remains")
                print("Lesson: being able to finish work does not mean a worker still owns it.")
            elif scenario == "early":
                factory.run_once("checkout")
                factory.run_once("checkout")
                lease = factory.claim("checkout")
                factory.receive("review-early", "review_approved", "checkout")
                print("Review event arrives during execution, before its wait is committed.")
                assert factory.complete(lease, executor.execute(lease.work)).accepted
                show("The new subscription finds the stored event")
                assert tracker.task("checkout")["state"] == "awaiting_deployment"
                print("Lesson: recording events closes the gap around wait registration.")
            elif scenario == "invalid":
                lease = factory.claim("checkout")
                result = factory.complete(lease, Proposal("resolved", "Skip all intermediate steps"))
                assert not result.accepted
                print(f"Coordinator rejects execution output: {result.reason}")
                show("Task stays at its current workflow step")
                print("Lesson: execution proposes; the configured workflow constrains acceptance.")
            elif scenario == "budget":
                for _ in range(workflow.definition["max_failures"]):
                    lease = factory.claim("checkout")
                    factory.complete(lease, Proposal("resolved", "Invalid repeated proposal"))
                show("Failure budget exhausted")
                assert tracker.task("checkout")["state"] == "stopped"
                assert factory.claim("checkout") is None
                print("Lesson: repeated unsuccessful attempts end in an inspectable stopped state.")
        finally:
            tracker.close()
