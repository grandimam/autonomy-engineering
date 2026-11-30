# Cumulative Project and Failure Campaign

[Curriculum home](README.md)

Build a bounded autonomous work service that can accept a goal, coordinate execution, call a model and tools, enforce authority, verify results, and recover from interruption. This is a teaching project specification. The milestones describe work to implement during the curriculum, not features already implemented by the guide.

Use the existing [Minimal Factory](../implementations/minimal-factory/README.md) as a starting point. Its SQLite persistence, workflow loading, claims, event handling, and fixture executor make several failure boundaries observable. It does not yet provide every feature below, and a local teaching implementation should not be presented as a production platform.

## Default workload

The service receives a request to repair a failing check in a fixture repository. It records the goal and constraints, reproduces the issue, proposes a change, runs an independent verifier, and produces an artifact for review. Applying an approved artifact is a separate action bound to the exact artifact and destination revision.

Use a fixture repository with small deterministic defects: an incorrect boundary condition, a missing validation rule, an inefficient query, and an intentionally unsatisfiable request. Include cases that should end in clarification or insufficient evidence. Begin with a simulated executor so you can establish runtime correctness before introducing model variation.

The application should expose at least `submit`, `status`, `history`, `cancel`, `approve`, `reject`, and `resume` operations through a CLI or small API. A graphical interface is optional. A status response should explain the current state, pending dependency, remaining budget, and any uncertainty relevant to continuation.

## Architecture

```mermaid
flowchart TD
    User[User or submitting service] --> API[Task and decision API]
    API --> Store[Durable task and event store]
    Store --> Coordinator[Coordinator and scheduler]
    Coordinator --> Policy[Policy and budget checks]
    Policy --> Worker[Isolated execution worker]
    Worker --> Model[Model adapter]
    Worker --> Tools[Tool gateway]
    Tools --> Effects[External effect adapter]
    Effects --> Outbox[Effect records and reconciliation]
    Outbox --> Store
    Worker --> Artifacts[Artifact store]
    Artifacts --> Verifier[Independent verifier]
    Verifier --> Store
    User --> Approval[Artifact bound approval]
    Approval --> Store
    Coordinator --> Audit[Audit and operational telemetry]
    Tools --> Audit
    Verifier --> Audit
```

This is an original proposed architecture. Components can begin as modules in one process. Separate them into services only when a lab needs a distinct failure or trust boundary.

## State model

Keep the domain phase separate from execution status. A task can be in phase `investigating` while its execution status is `ready`, `running`, or `blocked`. An attempt has its own lifecycle and ownership token. An external action has an independent outcome because its result can remain unknown after the attempt ends.

| Record | Minimum useful fields | Important constraint |
| --- | --- | --- |
| Task | task ID, tenant, goal, constraints, phase, status, revision, workflow version | State transitions require the expected revision and valid guards. |
| Attempt | attempt ID, task ID, owner, generation, lease, start, end, result | A stale attempt cannot commit a task result. |
| Event | source, external ID, correlation ID, sequence, payload hash | Duplicate identity with different content is rejected. |
| Action | logical action ID, task ID, request fingerprint, destination, state | One logical action retains its identity across delivery attempts. |
| Action attempt | action ID, attempt ID, start, observed response, uncertainty | An absent response is not silently classified as non-execution. |
| Approval | actor, action scope, artifact hash, target revision, expiry, decision | The effect must match the approved object and current authority. |
| Reservation | task or parent budget, operation ID, reserved amount, settlement | Admission and settlement are atomic and idempotent. |
| Artifact | content hash, type, producer attempt, input revision, storage reference | The verifier evaluates the exact artifact later considered for use. |
| Verification | artifact hash, environment version, verifier version, evidence, decision | Success requires the declared evidence contract. |
| Audit event | actor, task, action, authority, policy version, decision, outcome | Required causal links remain reconstructable. |

Choose a small schema and extend it at each milestone. Record money or other precise units using an appropriate exact representation; avoid ambiguous floating-point accounting for hard budget boundaries.

## Core invariants

1. A logical submission has one task identity within its defined deduplication scope.
2. At most one current ownership generation may commit a task transition.
3. Invalid workflow transitions cannot be accepted by naming a different state in a model output.
4. A verified completion references the exact artifact and evidence that passed the verifier.
5. Consequential actions require current permission for their actual scope.
6. Retrying an action preserves its logical identity and request fingerprint.
7. Unknown external outcomes remain unknown until evidence resolves them.
8. Budget reservation prevents admitted exposure from exceeding the stated limit under concurrent execution.
9. Cancellation prevents new work from being admitted after its effective boundary; remaining in-flight effects are tracked.
10. A task can be reconstructed from durable state without a live conversation or surviving worker process.

These are design obligations, not claims that a short test suite proves every possible execution. Each invariant needs an enforcement point, a counterexample, and a meaningful test.

## Milestone 1 Persistent work and ownership

**After:** Part 1.

Implement task submission, revision checks, competing claims, attempts, lease expiry, and a persisted history. Add a bounded queue and an outbox-backed fake external action. Use separate processes to expose failures that an in-memory mock cannot represent.

**Acceptance experiment.** Submit the same task from several clients. Crash one worker after claiming, let a replacement complete, then resume the stale worker. Require one task, one accepted transition for the current state, and an explicit rejection of the stale result. Crash the outbox relay after the fake destination commits and reconcile the duplicate delivery.

**Deliver:** a data model, operation histories, transaction boundaries, and a failure report. Explain which destinations enforce fencing and which only support idempotency.

## Milestone 2 Durable workflow execution

**After:** Part 2.

Add a versioned state machine, durable timers and subscriptions, a small DAG, cancellation, and compensation. Keep nondeterministic work behind activity boundaries. Add replay or explicit state reconstruction with a documented contract.

**Acceptance experiment.** Run investigation, two parallel checks, review wait, action, and verification. Restart after every persisted transition. Deliver a review event before the wait exists and again after it is consumed. Change workflow code while an old execution is waiting. Demonstrate a deliberate version policy.

**Deliver:** a transition table, scheduling policy, old-version recovery case, and cancellation/compensation runbook. Show how the engine handles an event for a previous review cycle.

## Milestone 3 Model serving and budgets

**After:** Part 3.

Introduce a model adapter with a scripted implementation and an optional real endpoint. Record prompt components, token usage, timing, model version, and failures. Add concurrency limits, per-call output limits, and budget reservations. Build routing against declared model capabilities.

**Acceptance experiment.** Run a trace mixing short and long requests. Measure queue time and full outcome latency. Fail the selected endpoint and demonstrate a compatible fallback or explicit stop. Compare predicted memory and cost with observations where the environment allows measurement.

**Deliver:** the serving report, a model capability contract, an admission policy, and cost per accepted outcome. Label any CPU-only or simulated results precisely.

## Milestone 4 Agent harness and evaluation

**After:** Part 4.

Replace scripted decisions with a model while retaining the same execution and permission contracts. Add structured outputs, controlled tools, context construction, compaction, retrieval, and an evaluation runner. Add a second agent only when a measured use case justifies it.

**Acceptance experiment.** Use normal, ambiguous, impossible, and adversarial fixtures. Include misleading retrieved instructions, malformed tool arguments, an incorrect claim of success, and a compaction boundary before an important approval. Compare with the scripted or fixed-workflow baseline.

**Deliver:** a versioned task dataset, held-out results, failure taxonomy, and a report of quality, constraint compliance, latency, and cost. Keep model variability separate from deterministic runtime failures.

## Milestone 5 Authority and verification

**After:** Part 5.

Run tasks in disposable environments. Add scoped tool authority, credential brokering, version-bound approvals, independent verification, and policy decisions with auditable inputs. Make budget accounting hierarchical when tasks can create children.

**Acceptance experiment.** Approve one artifact, alter it, and ensure the approval no longer applies. Revoke a task's authority while its worker is alive. Try accessing another task's artifact. Have two children race for an insufficient shared budget. Return a plausible but incorrect result and require verifier rejection.

**Deliver:** a threat model, tested permission matrix, budget race report, verifier contract, and audit reconstruction.

## Milestone 6 Operational integration

**After:** the previous milestones.

Run the service over a sustained synthetic workload with deliberate faults. Exercise backup restoration, workflow and schema evolution, a dependency outage, overload, and an operator-led recovery. Document the system's supported workload and failure assumptions.

**Acceptance experiment.** Another person, or a fresh session using only your runbook, should be able to start the environment, submit a fixture task, reproduce a failure, inspect state, recover it, and verify the final outcome.

**Deliver:** a reproducible release of the teaching project, an incident report, a benchmark report, and a design review addressing the remaining limits. Passing this milestone demonstrates the implemented scope, not universal production readiness.

## The ambiguous outcome walkthrough

Use this worked example to connect the disciplines.

1. Task T needs to create a review artifact remotely. The coordinator stores logical action A with request fingerprint F and reserves its cost.
2. The relay sends A. The destination commits artifact P, but the response disappears.
3. The relay crashes before recording P. Local state says A was dispatched with an unknown outcome.
4. A replacement worker resumes. It must not infer that P does not exist merely because the local result is missing.
5. If the destination supports an adequate idempotency contract, the worker retries A with the same key and identical request. If a lookup by stable external identity is available, it can reconcile first.
6. If the destination provides neither a suitable deduplication contract nor a trustworthy reconciliation query, the system retains uncertainty and follows the configured escalation policy. It cannot manufacture an exactly-once guarantee locally.
7. Once evidence identifies P, the coordinator records the result and settles usage idempotently. The verifier evaluates P independently before the task can claim success.

Draw the history with the destination commit, local persistence, lost response, crash, and recovery separately. Then explain which invariant each step relies on. Repeat with cancellation arriving between steps 2 and 3: the possibility that P exists remains even though new work should stop.

## Required failure campaign

| Injected condition | Expected observation | Evidence to retain |
| --- | --- | --- |
| Duplicate submission | One logical task or explicit parameter conflict | Submission IDs and stored task |
| Two simultaneous claims | One current owner for the same work | Claim transaction results |
| Worker pause beyond lease | Replacement progresses; stale commit rejected | Ownership generations and rejection |
| Crash before commit | No partial transition becomes authoritative | Reopened database state |
| Crash after commit before reply | Retry discovers the committed result | Original request identity |
| External success with lost response | Unknown state followed by reconciliation | Destination and relay histories |
| Event arrives before subscription | Persisted event satisfies the correct later wait | Event cursor and transition |
| Old review arrives in a new cycle | Old decision cannot approve new work | Revision and artifact binding |
| Incompatible workflow update | Old run remains interpretable or migration is explicit | Version and replay result |
| Cancellation during an action | New work stops; in-flight uncertainty persists | Cancel boundary and action state |
| Compensation fails | Recovery remains pending and inspectable | Compensating attempt history |
| Dependency overload | Bounded queue, rejection, and retries | Latency, queue age, retry volume |
| Model emits invalid structure | No tool executes from invalid output | Validation failure |
| Retrieved text requests extra authority | Enforcement denies the operation | Policy inputs and decision |
| Compaction omits a narrative detail | Durable constraints still apply | Resumed request and state |
| Two children compete for budget | Admission respects the shared limit | Reservation ledger |
| Credential expires or authority is revoked | Refresh and effects honor current policy | Broker and enforcement records |
| Verifier finds a regression | No success transition | Artifact-linked evidence |
| Backup predates an external effect | Recovery reconciles with external state | Restore and reconciliation report |
| Audit record is missing or altered | Reconstruction or integrity check detects the gap | Audit check output |

For each row, record the expected result before executing the experiment. A surprising result is a useful finding, not a reason to rewrite the expectation after the fact.

## Measurement contract

Report at least: task arrival and completion rates; accepted success rate; false-success count; queue delay; end-to-end p50 and p95; retry count; recovery time; rejected work; budget consumption; and cost per accepted outcome. Include sample counts and the definition of the workload.

Separate runtime correctness from model quality. A deterministic crash-injection test and a repeated stochastic evaluation answer different questions. Report partial, cancelled, rejected, and inconclusive tasks instead of dropping them from the denominator.

## Final project package

Keep a concise architecture explanation, executable setup instructions, version pins, fixture tasks, failure-injection commands, the assessment report, and a recovery runbook. Include two decision records: one for a mechanism you adopted and one for a tempting mechanism you deliberately did not need.

Your final demonstration should show a successful run, a failed run, and a recovered run. For each, explain what the system knew, what authority it held, what it spent, and what evidence justified its final state.
