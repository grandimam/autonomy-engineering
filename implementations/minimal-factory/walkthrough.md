# Understand the factory by running it

Follow one fictional checkout slowdown through the three components. All investigation findings are fixtures. The saved state and coordination behavior are produced by the implementation.

Run these commands from `implementations/minimal-factory`. Use a fresh database path for each walkthrough; repeating an input deliberately reuses the existing task.

## Create a task

```sh
python3 -m minimal_factory --db lesson.sqlite3 start checkout
python3 -m minimal_factory --db lesson.sqlite3 show checkout
```

The task is `investigating / ready`. `investigating` identifies its workflow step; `ready` tells the orchestrator that an execution can begin. Creating the task also saves the workflow definition and its prompts. No worker has run yet.

A **workflow** describes a reusable process. A **task** is one instance of that process. An **attempt** is one execution trying to advance that task. Several attempts can belong to one task, including replacements for attempts that never finished.

Look at [config.toml](minimal_factory/workflows/regression/config.toml): `investigating` names a prompt and permits a transition to `challenging`. The configuration supplies the rules; the execution unit supplies a result.

## Execute one step

```sh
python3 -m minimal_factory --db lesson.sqlite3 step checkout
python3 -m minimal_factory --db lesson.sqlite3 show checkout
```

The task is now `challenging / ready`. Its history shows a claim, a completed execution, and a transition. The fixture says that repeated settings reads caused the slowdown. That statement is predetermined test data, not a discovered fact.

Inside [Orchestrator.run_once](minimal_factory/orchestrator.py), the sequence is:

1. Save an attempt with temporary ownership of the task.
2. End the transaction and pass a work snapshot to the execution unit.
3. Receive a proposal containing findings and a requested next state.
4. Check ownership and workflow rules, then save the accepted result.

The execution unit could be replaced without moving the responsibility for task ownership into it. Conversely, changing the worker's answer cannot give it permission to skip required workflow stages.

## Pass evidence to another execution

```sh
python3 -m minimal_factory --db lesson.sqlite3 step checkout
python3 -m minimal_factory --db lesson.sqlite3 step checkout
python3 -m minimal_factory --db lesson.sqlite3 show checkout --json
```

These two executions challenge the diagnosis and propose a fix. The task is now `awaiting_review / waiting`. Inspect `attempts`, `evidence`, `waits`, and `effects` in the JSON output. Each new execution receives the earlier accepted evidence. The effect is explicitly marked `simulated`; no pull request exists on GitHub.

Every command above ran in a separate process. Continuity comes from the task record and saved evidence. The next process can resume work without the preceding execution remaining alive.

## Wait without running an agent

```sh
python3 -m minimal_factory --db lesson.sqlite3 step checkout
```

The output is `No ready task.` The task still exists, but the next action depends on a review. Its subscription records the expected event source, kind, resource, and starting cursor. Here the resource is the task ID `checkout`.

Enter the fictional engineer's decision:

```sh
python3 -m minimal_factory --db lesson.sqlite3 event checkout review_approved --id review-1
python3 -m minimal_factory --db lesson.sqlite3 show checkout
```

The subscription handler consumes the matching event and moves the task to `awaiting_deployment / waiting`. This is another wait, so there is still no execution to dispatch.

Run the same event command again. It reports `duplicate ignored`; the task does not advance a second time. The event's stable identity represents one decision even when delivery is repeated.

## Resume and check the result

```sh
python3 -m minimal_factory --db lesson.sqlite3 event checkout deployed --id deploy-1
python3 -m minimal_factory --db lesson.sqlite3 show checkout
python3 -m minimal_factory --db lesson.sqlite3 step checkout
python3 -m minimal_factory --db lesson.sqlite3 show checkout
```

The deployment event makes the task `verifying / ready`. It does not resolve it. A final execution must supply a recovery result before the task becomes `resolved / terminal`.

The fixture supplies that result automatically. Real recovery verification would need measurements, an appropriate baseline, and rules for insufficient or conflicting evidence. The coordinator can enforce that a verification step occurred; the execution and its evaluation must establish whether it was meaningful.

## Interrupt an execution

Use a separate database and an injected clock to avoid waiting in real time:

```sh
python3 -m minimal_factory --db crash-lesson.sqlite3 --at 100 start checkout
python3 -m minimal_factory --db crash-lesson.sqlite3 --at 100 --lease-seconds 10 step checkout --crash-after-claim
```

The second command intentionally exits with code **75** after saving its claim. Run the following commands separately so a shell configured to stop on errors does not skip them:

```sh
python3 -m minimal_factory --db crash-lesson.sqlite3 --at 105 step checkout
python3 -m minimal_factory --db crash-lesson.sqlite3 --at 111 step checkout
python3 -m minimal_factory --db crash-lesson.sqlite3 --at 111 show checkout
```

At time 105 the lease still belongs to the missing worker. At time 111 the orchestrator records its expiry and lets a replacement run. The history preserves both attempts. A lease is permission to commit a result until a deadline; its expiry does not terminate a process.

Explore the remaining boundaries with:

```sh
python3 -m minimal_factory demo --scenario stale
python3 -m minimal_factory demo --scenario early
python3 -m minimal_factory demo --scenario invalid
```

These experiments explain why ownership checks, a recorded event history, and transition validation belong in the orchestrator even when execution can produce plausible answers.

## Connect the observations to the components

| What you observed | Component responsible |
| --- | --- |
| A later process can inspect the task and evidence. | Task tracker |
| Investigation cannot jump directly to resolution. | Workflow configuration, enforced by the orchestrator |
| A ready step receives instructions and saved evidence. | Orchestrator dispatch |
| A proposed finding or fix comes back. | Execution unit |
| A matching event advances waiting work. | Orchestrator subscriptions |
| A missing worker is replaced without accepting its late result. | Orchestrator ownership checks and tracker transactions |

For the source system's published facts, return to the [case study](../../case-studies/openai-performance-factory/README.md). For the choices behind our local guarantees, read the [reconstruction](../../case-studies/openai-performance-factory/reconstruction.md).
