"""Execution receives a snapshot. It has no database or scheduling authority."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Work:
    task_id: str
    subject: str
    state: str
    revision: int
    workflow_version: str
    instructions: str
    allowed_transitions: tuple[str, ...]
    evidence: tuple[str, ...]
    action_id: str | None


@dataclass(frozen=True)
class Proposal:
    next_state: str
    summary: str
    evidence: tuple[str, ...] = ()
    simulated_action: str | None = None


class ExecutionUnit(Protocol):
    def execute(self, work: Work) -> Proposal: ...


class FixtureExecutionUnit:
    """Predetermined teaching fixtures, not model inference or real telemetry."""

    def execute(self, work: Work) -> Proposal:
        fixtures = {
            "investigating": Proposal(
                "challenging",
                "SIMULATED: repeated settings reads explain the checkout slowdown.",
                ("Fixture trace: four settings reads where the baseline had one.",),
            ),
            "challenging": Proposal(
                "proposing_fix",
                "SIMULATED: the reviewer accepts the fixture diagnosis.",
                ("Fixture comparison: matched requests on the old release stay fast.",),
            ),
            "proposing_fix": Proposal(
                "awaiting_review",
                "SIMULATED: propose reusing settings within one request.",
                ("Fixture patch: reuse one settings result; no cross-request cache.",),
                "pull_request",
            ),
            "verifying": Proposal(
                "resolved",
                "SIMULATED: the fixture reports recovery after deployment.",
                ("Fixture recovery: matched requests return to their baseline.",),
            ),
        }
        if work.state not in fixtures:
            raise ValueError(f"The fixture executor does not implement {work.state}")
        return fixtures[work.state]
