# Minimal Factory

A runnable teaching implementation with three parts: a task tracker with configurable workflows, an orchestrator, and a replaceable execution unit. Each experiment exposes the saved state so readers can understand how work continues across separate runs.

The coordinator, SQLite persistence, workflow loading, and subscriptions are real code. **Execution is simulated:** predetermined fixtures supply the diagnosis, review, proposed fix, and recovery result. Review and deployment events are entered manually. No model, observability service, GitHub API, or deployment service is called.

This is an original implementation motivated by the [OpenAI Performance Factory case study](../../case-studies/openai-performance-factory/README.md). Its schemas, state names, lease protocol, and transaction boundaries are our design choices.

## Run it

Requires Python 3.11 or later. There are no runtime dependencies or credentials to install.

From the repository root:

```sh
cd implementations/minimal-factory
python3 -m minimal_factory demo
```

The demo uses a temporary database and prints the full path from an alert to a resolved task. To inspect a persistent database while advancing the workflow yourself, follow the [walkthrough](walkthrough.md).

```sh
python3 -m minimal_factory demo --scenario all
python3 -m unittest discover -s tests -v
```

## The three components

| Component | Responsibility | Code |
| --- | --- | --- |
| Task tracker and workflow configuration | Store tasks, attempts, events, evidence, waits, and simulated actions. Load states, transitions, subscriptions, and prompts; retain each task's workflow contents. | [tracker.py](minimal_factory/tracker.py), [workflow.py](minimal_factory/workflow.py), [config.toml](minimal_factory/workflows/regression/config.toml) |
| Orchestrator | Claim ready tasks, invoke execution, validate proposals, recover expired attempts, and resume subscriptions. | [orchestrator.py](minimal_factory/orchestrator.py) |
| Execution unit | Receive the instructions and saved evidence for one step; return a proposed transition and new evidence. | [execution.py](minimal_factory/execution.py) |

```mermaid
flowchart TD
    Config[Workflow configuration and prompts] --> Tracker[Task tracker in SQLite]
    Alert[Simulated alert] --> Orchestrator[Orchestrator]
    Events[Manual review and deployment events] --> Orchestrator
    Orchestrator <-->|Claims, evidence, waits, history| Tracker
    Orchestrator -->|Work snapshot and instructions| Execution[Execution unit]
    Execution -->|Proposal and evidence| Orchestrator
```

Original diagram of this implementation. The orchestrator's dispatch loop chooses work; its subscription handler makes waiting tasks ready when matching events arrive. Execution has no database handle. It returns a proposal that the orchestrator checks against the saved workflow before accepting it.

## Workflow configuration

The bundled [regression workflow](minimal_factory/workflows/regression/config.toml) has three state kinds:

| Kind | What happens |
| --- | --- |
| `work` | Dispatch an execution with this state's Markdown prompt and allowed transitions. |
| `wait` | Save a subscription and look for an event matching its source, kind, and task ID. |
| `terminal` | Stop dispatching the task. |

Its successful path is:

```text
investigating → challenging → proposing_fix
                                  ↓
                            awaiting_review
                                  ↓ review_approved
                            awaiting_deployment
                                  ↓ deployed
                               verifying → resolved
```

Three failed, invalid, or expired attempts across the task lead to `stopped`. Successful attempts do not reset this budget. A subscription wait consumes no attempt. Revision numbers advance on task updates, including claims and releases; they are not counts of completed workflow steps.

Configurations and prompt contents are stored under a content hash. Editing a workflow changes newly created tasks; existing tasks continue with their stored definition. Use `start --workflow path/to/config.toml` to load another definition. The fixture executor understands only the bundled work states; new work behavior requires a corresponding execution unit.

## Dispatch and subscriptions

`step` performs one dispatch. `run` polls repeatedly, processing at most one execution per tick:

```sh
python3 -m minimal_factory run --ticks 30 --interval 1
```

Another process can deliver events to the same database while the loop runs. A single loop executes work synchronously. Multiple local processes can compete for claims, but this is not a distributed worker service.

A claim gives an attempt a token, task revision, and expiry. The execution runs after the claim transaction commits. Completion requires a matching token and revision and an unexpired lease. An expired process may still be computing; its result is rejected, and the next dispatch can replace it. The default lease lasts 30 seconds and has no heartbeat extension.

Events are unique by `(source, external_id)`. Repeated delivery has no additional scheduling effect; reusing an ID with different contents is an error. A wait searches the recorded event sequence after the preceding work state's entry cursor. This catches events delivered during that work, including before its subscription is saved. Matching uses receipt order, not occurrence timestamps. Event storage and wake-up happen in one transaction.

The bundled workflow has one review and deployment cycle, with subscriptions correlated by task ID. A workflow with several changes per task would also need a change or deployment identity to distinguish late events from earlier cycles.

## Failure experiments

Run any row with `python3 -m minimal_factory demo --scenario NAME`.

| Name | What to observe |
| --- | --- |
| `happy` | Four executions share one durable task across two waits. |
| `duplicate` | Repeated alerts create one task. |
| `crash` | A reopened database retains the claim; work resumes after expiry. |
| `stale` | A late worker cannot overwrite its replacement. |
| `early` | An event arriving during execution satisfies a subsequently registered wait. |
| `invalid` | A proposed shortcut is rejected by workflow policy. |
| `budget` | Repeated failures produce an inspectable stopped task. |

The [tests](tests/test_factory.py) additionally cover competing dispatchers, separate CLI processes, event filters, configuration pinning, malformed output, execution errors, and crashes immediately before and after transaction commits. `Tracker(fault=callback)` exposes `start`, `claim`, `complete`, `event`, and `failure` commit boundaries for fault injection.

## Replace the execution unit

Implement `ExecutionUnit.execute(work: Work) -> Proposal` and pass that object to `Orchestrator`. `Work` contains the task ID, subject, current state, revision, pinned instructions, allowed transitions, saved evidence, and optional logical action ID. `Proposal` contains the next state, summary, evidence, and optional simulated action kind.

The bundled executor deliberately returns fixtures rather than interpreting prompts. A real adapter would need to invoke an agent, supply its tools, parse its response, and manage execution time. The coordinator's validation checks workflow structure; it cannot establish whether a diagnosis is true.

The `effects` table records a simulated pull request in the same local transaction as the task update. That does not make an external API transactional. Real actions require a separate delivery mechanism, stable remote idempotency where supported, and reconciliation after uncertain outcomes.

The first workflow covers a successful diagnosis and full recovery. Rejected diagnoses, requested changes, partial recovery, wait deadlines, manual resumption, real telemetry, and authenticated event ingestion remain extensions. The database currently has one schema version and no migration system.
