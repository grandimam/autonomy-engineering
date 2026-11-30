"""SQLite storage. The orchestrator groups these operations into transactions."""

from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from typing import Callable

from .workflow import Workflow


SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS workflows (
    fingerprint TEXT PRIMARY KEY, definition TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL, external_id TEXT NOT NULL,
    kind TEXT NOT NULL, resource TEXT NOT NULL, payload TEXT NOT NULL,
    occurred_at REAL NOT NULL, received_at REAL NOT NULL,
    UNIQUE(source, external_id)
);
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY, subject TEXT NOT NULL,
    workflow TEXT NOT NULL REFERENCES workflows(fingerprint),
    trigger_seq INTEGER NOT NULL UNIQUE REFERENCES events(seq),
    state TEXT NOT NULL, status TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 0, cursor INTEGER NOT NULL,
    failures INTEGER NOT NULL DEFAULT 0, active_attempt TEXT,
    created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(id),
    token TEXT NOT NULL, revision INTEGER NOT NULL,
    expires_at REAL NOT NULL, status TEXT NOT NULL,
    result TEXT, error TEXT
);
CREATE TABLE IF NOT EXISTS waits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL REFERENCES tasks(id), state TEXT NOT NULL,
    source TEXT NOT NULL, kind TEXT NOT NULL, resource TEXT NOT NULL,
    after_seq INTEGER NOT NULL, event_seq INTEGER REFERENCES events(seq),
    status TEXT NOT NULL DEFAULT 'waiting'
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_wait
    ON waits(task_id) WHERE status = 'waiting';
CREATE INDEX IF NOT EXISTS event_match ON events(source, kind, resource, seq);
CREATE TABLE IF NOT EXISTS effects (
    id TEXT PRIMARY KEY, task_id TEXT NOT NULL REFERENCES tasks(id),
    kind TEXT NOT NULL, status TEXT NOT NULL, reference TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS history (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL REFERENCES tasks(id),
    at REAL NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL
);
"""


class Tracker:
    def __init__(self, path: str | Path, fault: Callable[[str], None] | None = None):
        self.db = sqlite3.connect(str(path), isolation_level=None, timeout=5)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.fault = fault or (lambda point: None)

    def close(self) -> None:
        self.db.close()

    @contextmanager
    def transaction(self, operation: str):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.fault(f"{operation}.before_commit")
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        # A crash here leaves a durable commit, even though the caller saw no reply.
        self.fault(f"{operation}.after_commit")

    def rows(self, sql: str, params: tuple = ()) -> list[dict]:
        return [dict(row) for row in self.db.execute(sql, params)]

    def task(self, task_id: str) -> dict:
        rows = self.rows("SELECT * FROM tasks WHERE id = ?", (task_id,))
        if not rows:
            raise ValueError(f"Unknown task: {task_id}")
        return rows[0]

    def workflow(self, fingerprint: str) -> Workflow:
        row = self.db.execute(
            "SELECT definition FROM workflows WHERE fingerprint = ?", (fingerprint,)
        ).fetchone()
        return Workflow(json.loads(row["definition"]))

    def save_workflow(self, workflow: Workflow) -> None:
        workflow.validate()
        self.db.execute(
            "INSERT OR IGNORE INTO workflows VALUES (?, ?)",
            (workflow.fingerprint, workflow.serialize()),
        )

    def cursor(self) -> int:
        return self.db.execute("SELECT COALESCE(MAX(seq), 0) FROM events").fetchone()[0]

    def record_event(self, source, external_id, kind, resource, payload, now, occurred_at=None):
        encoded = json.dumps(payload, sort_keys=True)
        previous = self.rows(
            "SELECT * FROM events WHERE source = ? AND external_id = ?",
            (source, external_id),
        )
        if previous:
            event = previous[0]
            if (event["kind"], event["resource"], event["payload"]) != (kind, resource, encoded):
                raise ValueError("An event ID was reused with different contents")
            return event["seq"], False
        cursor = self.db.execute(
            "INSERT INTO events(source,external_id,kind,resource,payload,occurred_at,received_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (source, external_id, kind, resource, encoded, now if occurred_at is None else occurred_at, now),
        )
        return cursor.lastrowid, True

    def create_task(self, task_id, subject, workflow, trigger_seq, now):
        self.db.execute(
            "INSERT INTO tasks(id,subject,workflow,trigger_seq,state,status,cursor,created_at,updated_at) "
            "VALUES (?,?,?,?,?,'ready',?,?,?)",
            (task_id, subject, workflow.fingerprint, trigger_seq,
             workflow.definition["initial"], trigger_seq, now, now),
        )
        self.log(task_id, now, "created", {"state": workflow.definition["initial"]})

    def update_task(self, task_id: str, now: float, **changes) -> None:
        allowed = {"state", "status", "cursor", "failures", "active_attempt"}
        if not changes or not changes.keys() <= allowed:
            raise ValueError("Invalid task update")
        assignments = ", ".join(f"{key} = ?" for key in changes)
        self.db.execute(
            f"UPDATE tasks SET {assignments}, revision = revision + 1, updated_at = ? WHERE id = ?",
            (*changes.values(), now, task_id),
        )

    def log(self, task_id, now, kind, detail):
        self.db.execute(
            "INSERT INTO history(task_id,at,kind,detail) VALUES (?,?,?,?)",
            (task_id, now, kind, json.dumps(detail, sort_keys=True)),
        )

    def evidence(self, task_id: str) -> tuple[str, ...]:
        evidence = []
        for row in self.rows(
            "SELECT result FROM attempts WHERE task_id = ? AND status = 'completed' ORDER BY rowid",
            (task_id,),
        ):
            evidence.extend(json.loads(row["result"])["evidence"])
        return tuple(evidence)

    def inspect(self, task_id: str) -> dict:
        task = self.task(task_id)
        task["workflow_definition"] = self.workflow(task["workflow"]).definition
        for table in ("attempts", "waits", "effects", "history"):
            task[table] = self.rows(f"SELECT * FROM {table} WHERE task_id = ? ORDER BY rowid", (task_id,))
        for entry in task["history"]:
            entry["detail"] = json.loads(entry["detail"])
        task["evidence"] = self.evidence(task_id)
        return task
