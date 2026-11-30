# Local reconstruction

**Status: implemented as a local teaching system.** [Minimal Factory](../../implementations/minimal-factory/README.md) implements the coordination mechanisms below with simulated execution. It is not OpenAI source code or a verified reproduction of its internals. The [published evidence](source/README.md) motivates the case study; these mechanisms are our design choices.

## Implementation boundaries

The code separates a **task tracker with workflow configuration**, an **orchestrator with dispatch and subscriptions**, and an **execution unit**. Follow the [walkthrough](../../implementations/minimal-factory/walkthrough.md) to see each responsibility in a running system.

## Start with a deterministic simulation

The first version uses SQLite, a command-line interface, and an execution unit that returns predetermined results. Each dispatch loop runs synchronously; separate CLI processes share the database. This makes failure behavior inspectable before adding model calls, a queue, or external integrations. Pull requests and deployments are simulated.

Build around a small set of durable records:

| Record | Suggested fields | Invariant |
| --- | --- | --- |
| Task | ID, workflow content hash, state, scheduling status, revision, event cursor | Each accepted update advances the revision. |
| Attempt | ID, task ID, ownership token, expiry, result | Only the current owner may commit a result. |
| Event | Source, external ID, resource key, occurrence time, receipt time | The source and external ID form a unique pair. |
| Wait | Task ID, event filter, starting cursor, status | A recorded matching event can satisfy the wait. |
| Effect | Task ID, logical action ID, status, external reference | Retries reuse the same logical action identity. |

## Execution protocol

1. Ingest a simulated input into the event table. Enforce uniqueness before scheduling work.
2. Claim one eligible task in a short transaction. Record its attempt and ownership token, then release the database transaction before doing work.
3. Give the fake worker a snapshot containing the task revision and permitted outputs. Treat its response as a proposal to the coordinator.
4. Validate the proposed transition against the pinned workflow definition. Commit only if the task revision and ownership token still match and the lease has not expired.
5. Register a wait and its event cursor in the same transaction as the task update. Check already-recorded events before sleeping, so an early event remains discoverable.
6. When an event satisfies a wait, consume the wait and make the task eligible atomically. Repeated deliveries must not create additional attempts for the same transition.
7. If an attempt expires, allow a replacement attempt with a new token. Reject any later result submitted under the old token.

These rules protect database state. They do not make an external API call transactional. A later integration would need an outbox, a stable idempotency key where supported, and reconciliation when a remote result is uncertain.

## Failure scenarios to demonstrate

| Scenario | Expected result |
| --- | --- |
| The same input arrives twice | One logical event and one intended scheduling effect. |
| The process stops after claiming work | The task can become eligible again after expiry. |
| An expired worker returns after its replacement | The stale result is rejected. |
| A matching event arrives just before wait registration | The stored event satisfies the new wait. |
| A worker proposes an invalid transition | The workflow step stays unchanged, the attempt records rejection, and the task becomes ready for retry or stops when its failure budget is exhausted. |
| A task repeatedly fails | A finite retry budget leads to an explicit stopped state. |

The implementation uses an injected clock for expiry checks and explicit fault-injection points before and after each orchestration transaction commit. The [test suite](../../implementations/minimal-factory/tests/test_factory.py) exercises these boundaries, including competing dispatchers and process restart.

## Scope of the first implementation

A reader can create a task, inspect its history, interrupt execution, restart it, and observe a terminal outcome using local fixtures. Workflow contents and Markdown prompts are stored with a content hash so existing tasks retain their definitions after files change.

The first workflow models one proposed fix and full recovery. It does not yet model rejected diagnoses, requested changes, partial recovery, wait deadlines, or manual resumption. Its fixture executor does not evaluate evidence or call an agent. See the [implementation limits and extension boundary](../../implementations/minimal-factory/README.md#replace-the-execution-unit) before adding external services.
