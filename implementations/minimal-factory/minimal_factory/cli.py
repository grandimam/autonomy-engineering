"""A CLI for running and inspecting each part of the teaching system."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
import sys
import time

from .demo import SCENARIOS, demonstrate
from .execution import FixtureExecutionUnit
from .orchestrator import Orchestrator
from .tracker import Tracker
from .workflow import DEFAULT_WORKFLOW, Workflow


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Durable workflows with SIMULATED execution; no external calls.")
    result.add_argument("--db", default="factory.sqlite3", help="SQLite file (default: factory.sqlite3)")
    result.add_argument("--at", type=float, help="Use a fixed clock, in seconds, for a repeatable experiment")
    result.add_argument("--lease-seconds", type=float, default=30)
    commands = result.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="Create a task from an idempotent simulated alert")
    start.add_argument("task_id")
    start.add_argument("--subject", default="Checkout became slower")
    start.add_argument("--workflow", type=Path, default=DEFAULT_WORKFLOW)
    step = commands.add_parser("step", help="Dispatch and execute at most one step")
    step.add_argument("task_id", nargs="?")
    step.add_argument("--crash-after-claim", action="store_true", help="Exit with code 75 before executing")
    run = commands.add_parser("run", help="Run a bounded dispatch loop; events may arrive in another process")
    run.add_argument("--ticks", type=int, default=10)
    run.add_argument("--interval", type=float, default=1)
    event = commands.add_parser("event", help="Deliver a simulated external event")
    event.add_argument("task_id")
    event.add_argument("kind", choices=("review_approved", "deployed"))
    event.add_argument("--id", required=True, help="Stable ID reused when delivering the same event again")
    event.add_argument("--source", default="manual")
    show = commands.add_parser("show", help="Inspect tasks and their durable history")
    show.add_argument("task_id", nargs="?")
    show.add_argument("--json", action="store_true")
    demo = commands.add_parser("demo", help="Run experiments in isolated, temporary databases")
    demo.add_argument("--scenario", choices=(*SCENARIOS, "all"), default="happy")
    return result


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    tracker = None
    try:
        if args.command == "demo":
            for scenario in SCENARIOS if args.scenario == "all" else (args.scenario,):
                demonstrate(scenario)
            return 0
        tracker = Tracker(args.db)
        factory = Orchestrator(
            tracker, FixtureExecutionUnit(),
            clock=time.time if args.at is None else lambda: args.at,
            lease_seconds=args.lease_seconds,
        )
        if args.command == "start":
            task = factory.start(args.task_id, args.subject, Workflow.load(args.workflow))
            print(f"Task {task['id']}: {task['state']} / {task['status']}")
        elif args.command == "step":
            if args.crash_after_claim:
                lease = factory.claim(args.task_id)
                if lease:
                    print(f"SIMULATED CRASH: claimed {lease.work.task_id}, then exited before execution.")
                    print("The task can be reclaimed after its lease expires.")
                    return 75
                print("No ready task.")
                return 0
            outcome = factory.run_once(args.task_id)
            print(json.dumps(asdict(outcome), indent=2) if outcome else "No ready task.")
            if outcome and not outcome.accepted:
                return 1
        elif args.command == "run":
            for outcome in factory.dispatch_loop(args.ticks, args.interval):
                print(json.dumps(asdict(outcome)) if outcome else "No ready task.", flush=True)
        elif args.command == "event":
            event = factory.receive(args.id, args.kind, args.task_id, source=args.source)
            print(f"Event {event['seq']}: {'recorded' if event['inserted'] else 'duplicate ignored'}")
        elif args.command == "show":
            if args.task_id:
                task = tracker.inspect(args.task_id)
                if args.json:
                    print(json.dumps(task, indent=2))
                else:
                    print(f"{task['id']}: {task['subject']}")
                    print(f"State: {task['state']} | Status: {task['status']} | Revision: {task['revision']}")
                    print(f"Workflow: {task['workflow_definition']['name']} v{task['workflow_definition']['version']}")
                    print(f"Failed attempts: {task['failures']}")
                    for entry in task["history"]:
                        print(f"  {entry['seq']:>3} {entry['kind']}: {json.dumps(entry['detail'])}")
            else:
                tasks = tracker.rows("SELECT id, subject, state, status, revision FROM tasks ORDER BY created_at, id")
                print(json.dumps(tasks, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    finally:
        if tracker is not None:
            tracker.close()
