"""Dispatch ready work and resume subscriptions. Execute outside transactions."""

from dataclasses import asdict, dataclass
import json
import math
import time
from typing import Callable, Iterator
from uuid import uuid4

from .execution import ExecutionUnit, Proposal, Work
from .tracker import Tracker
from .workflow import Workflow


@dataclass(frozen=True)
class Lease:
    attempt_id: str
    token: str
    work: Work


@dataclass(frozen=True)
class Outcome:
    accepted: bool
    reason: str
    state: str
    task_id: str


class Orchestrator:
    def __init__(self, tracker: Tracker, executor: ExecutionUnit,
                 clock: Callable[[], float] = time.time, lease_seconds: float = 30):
        if not math.isfinite(lease_seconds) or lease_seconds <= 0:
            raise ValueError("lease_seconds must be finite and positive")
        self.tracker = tracker
        self.executor = executor
        self.clock = clock
        self.lease_seconds = lease_seconds

    def now(self) -> float:
        now = self.clock()
        if not math.isfinite(now):
            raise ValueError("The clock must return a finite timestamp")
        return now

    def start(self, task_id: str, subject: str, workflow: Workflow) -> dict:
        if not task_id.strip() or not subject.strip():
            raise ValueError("Task ID and subject must be nonempty")
        with self.tracker.transaction("start"):
            now = self.now()
            # The input identity, rather than the current workflow contents,
            # identifies a repeated alert. Existing tasks retain their version.
            seq, inserted = self.tracker.record_event(
                "alert", task_id, "regression", task_id, {"subject": subject}, now,
            )
            if inserted:
                self.tracker.save_workflow(workflow)
                self.tracker.create_task(task_id, subject, workflow, seq, now)
        return self.tracker.task(task_id)

    def receive(self, external_id: str, kind: str, resource: str,
                source: str = "manual", payload: dict | None = None,
                occurred_at: float | None = None) -> dict:
        if any(not value.strip() for value in (external_id, kind, resource, source)):
            raise ValueError("Event identity and filter fields must be nonempty")
        if occurred_at is not None and not math.isfinite(occurred_at):
            raise ValueError("occurred_at must be finite")
        with self.tracker.transaction("event"):
            now = self.now()
            seq, inserted = self.tracker.record_event(
                source, external_id, kind, resource, payload or {}, now, occurred_at,
            )
            # Recording and waking share one commit. A later wait also checks
            # this log, covering delivery before subscription registration.
            for task in self.tracker.rows(
                "SELECT * FROM tasks WHERE id = ? AND status = 'waiting'", (resource,)
            ):
                self._resume(task, now)
        return {"seq": seq, "inserted": inserted}

    def claim(self, task_id: str | None = None) -> Lease | None:
        lease = None
        with self.tracker.transaction("claim"):
            now = self.now()
            expired = self.tracker.rows(
                "SELECT * FROM attempts WHERE status = 'active' AND expires_at <= ?", (now,)
            )
            for attempt in expired:
                task = self.tracker.task(attempt["task_id"])
                if task["active_attempt"] == attempt["id"]:
                    self._fail(task, attempt["id"], "expired", "Worker lease expired", now)
            if task_id is not None:
                task = self.tracker.task(task_id)
                candidates = [task] if task["status"] == "ready" else []
            else:
                candidates = self.tracker.rows(
                    "SELECT * FROM tasks WHERE status = 'ready' ORDER BY created_at, id LIMIT 1"
                )
            if candidates:
                task = candidates[0]
                workflow = self.tracker.workflow(task["workflow"])
                state = workflow.definition["states"][task["state"]]
                attempt_id, token = uuid4().hex, uuid4().hex
                self.tracker.update_task(task["id"], now, status="running", active_attempt=attempt_id)
                revision = task["revision"] + 1
                self.tracker.db.execute(
                    "INSERT INTO attempts(id,task_id,token,revision,expires_at,status) "
                    "VALUES (?,?,?,?,?,'active')",
                    (attempt_id, task["id"], token, revision, now + self.lease_seconds),
                )
                work = Work(
                    task["id"], task["subject"], task["state"], revision,
                    workflow.definition["version"], state["instructions"],
                    tuple(state["transitions"]), self.tracker.evidence(task["id"]),
                    f"{task['id']}:{task['state']}:{task['cursor']}" if state.get("action") else None,
                )
                lease = Lease(attempt_id, token, work)
                self.tracker.log(task["id"], now, "claimed", {
                    "attempt": attempt_id, "state": task["state"],
                    "revision": revision, "expires_at": now + self.lease_seconds,
                })
        return lease

    def complete(self, lease: Lease, proposal: Proposal) -> Outcome:
        with self.tracker.transaction("complete"):
            # Read time after acquiring the write lock: contention may outlast
            # the lease between the request arriving and this transaction.
            now = self.now()
            task = self.tracker.task(lease.work.task_id)
            if not self._owns(task, lease, now):
                self.tracker.log(task["id"], now, "stale_result", {"attempt": lease.attempt_id})
                return Outcome(False, "Stale or expired attempt rejected", task["state"], task["id"])
            workflow = self.tracker.workflow(task["workflow"])
            state = workflow.definition["states"][task["state"]]
            error = self._validate_proposal(proposal, state)
            if error:
                self._fail(task, lease.attempt_id, "rejected", error, now)
                return Outcome(False, error, self.tracker.task(task["id"])["state"], task["id"])
            self.tracker.db.execute(
                "UPDATE attempts SET status = 'completed', result = ? WHERE id = ?",
                (json.dumps(asdict(proposal)), lease.attempt_id),
            )
            if proposal.simulated_action:
                # This is a local record only. No external request is made.
                action_id = lease.work.action_id
                self.tracker.db.execute(
                    "INSERT OR IGNORE INTO effects VALUES (?,?,?,'simulated',?)",
                    (action_id, task["id"], proposal.simulated_action, f"simulated:{action_id}"),
                )
            self.tracker.log(task["id"], now, "completed", {
                "attempt": lease.attempt_id, "summary": proposal.summary,
                "evidence": proposal.evidence,
            })
            task = self._enter(task, proposal.next_state, now)
            self._resume(task, now)
            return Outcome(True, proposal.summary, self.tracker.task(task["id"])["state"], task["id"])

    def run_once(self, task_id: str | None = None) -> Outcome | None:
        lease = self.claim(task_id)
        if lease is None:
            return None
        try:
            # No database transaction is open while the execution unit runs.
            proposal = self.executor.execute(lease.work)
        except Exception as error:
            with self.tracker.transaction("failure"):
                now = self.now()
                task = self.tracker.task(lease.work.task_id)
                if self._owns(task, lease, now):
                    self._fail(task, lease.attempt_id, "failed", str(error), now)
                    return Outcome(False, str(error), self.tracker.task(task["id"])["state"], task["id"])
                return Outcome(False, "Failure returned from an expired attempt", task["state"], task["id"])
        return self.complete(lease, proposal)

    def dispatch_loop(self, ticks: int = 10, interval: float = 1) -> Iterator[Outcome | None]:
        """Poll for ready work. Each tick executes at most one step synchronously."""
        if type(ticks) is not int or ticks < 1 or not 0 <= interval <= 60:
            raise ValueError("ticks must be positive; interval must be between 0 and 60 seconds")
        for tick in range(ticks):
            yield self.run_once()
            if tick + 1 < ticks:
                time.sleep(interval)

    @staticmethod
    def _validate_proposal(proposal, state: dict) -> str | None:
        if not isinstance(proposal, Proposal):
            return "Execution must return a Proposal"
        if proposal.next_state not in state["transitions"]:
            return f"Transition to {proposal.next_state!r} is not permitted"
        if not isinstance(proposal.summary, str) or not proposal.summary.strip():
            return "A nonempty summary is required"
        if not isinstance(proposal.evidence, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in proposal.evidence
        ):
            return "Evidence must be a tuple of nonempty strings"
        if proposal.simulated_action != state.get("action"):
            return "The proposed action does not match the workflow's permitted action"
        return None

    def _owns(self, task: dict, lease: Lease, now: float) -> bool:
        rows = self.tracker.rows("SELECT * FROM attempts WHERE id = ?", (lease.attempt_id,))
        if not rows:
            return False
        attempt = rows[0]
        return (
            attempt["task_id"] == task["id"] and attempt["token"] == lease.token
            and attempt["status"] == "active" and attempt["expires_at"] > now
            and task["status"] == "running" and task["active_attempt"] == lease.attempt_id
            and task["revision"] == attempt["revision"] == lease.work.revision
        )

    def _fail(self, task, attempt_id, status, error, now):
        self.tracker.db.execute(
            "UPDATE attempts SET status = ?, error = ? WHERE id = ?", (status, error, attempt_id),
        )
        failures = task["failures"] + 1
        budget = self.tracker.workflow(task["workflow"]).definition["max_failures"]
        stopped = failures >= budget
        self.tracker.update_task(
            task["id"], now, failures=failures, active_attempt=None,
            state="stopped" if stopped else task["state"],
            status="terminal" if stopped else "ready",
        )
        self.tracker.log(task["id"], now, status, {
            "attempt": attempt_id, "error": error, "failures": failures, "stopped": stopped,
        })

    def _enter(self, task, target, now):
        state = self.tracker.workflow(task["workflow"]).definition["states"][target]
        kind = state["kind"]
        status = {"work": "ready", "wait": "waiting", "terminal": "terminal"}[kind]
        # Waiting retains the cursor from the preceding work step. Events that
        # arrive during execution remain visible even before the wait is saved.
        cursor = self.tracker.cursor() if kind == "work" else task["cursor"]
        self.tracker.update_task(task["id"], now, state=target, status=status,
                                 active_attempt=None, cursor=cursor)
        if kind == "wait":
            self.tracker.db.execute(
                "INSERT INTO waits(task_id,state,source,kind,resource,after_seq) VALUES (?,?,?,?,?,?)",
                (task["id"], target, state["source"], state["event"], task["id"], cursor),
            )
        self.tracker.log(task["id"], now, "transition", {"from": task["state"], "to": target})
        return self.tracker.task(task["id"])

    def _resume(self, task, now):
        while task["status"] == "waiting":
            wait = self.tracker.rows(
                "SELECT * FROM waits WHERE task_id = ? AND status = 'waiting'", (task["id"],)
            )[0]
            matches = self.tracker.rows(
                "SELECT seq FROM events WHERE source = ? AND kind = ? AND resource = ? "
                "AND seq > ? ORDER BY seq LIMIT 1",
                (wait["source"], wait["kind"], wait["resource"], wait["after_seq"]),
            )
            if not matches:
                return
            seq = matches[0]["seq"]
            self.tracker.db.execute(
                "UPDATE waits SET status = 'satisfied', event_seq = ? WHERE id = ?", (seq, wait["id"]),
            )
            self.tracker.log(task["id"], now, "resumed", {"event_seq": seq, "state": task["state"]})
            target = self.tracker.workflow(task["workflow"]).definition["states"][task["state"]]["next"]
            task = self._enter(task, target, now)
