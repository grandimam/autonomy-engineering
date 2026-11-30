# Part 2 Execution and Orchestration Engineering

[Curriculum home](README.md) · [Previous part](01-distributed-systems.md) · [Next part](03-llm-infrastructure.md)

An execution system gives work an identity and a lifecycle beyond any one process. It determines what is ready, who may perform it, what has happened, what must be retried, and what evidence makes a transition valid.

This is your central technical specialization. Spend time on the boundaries between durable decisions and nondeterministic effects. A reliable workflow can include an unreliable activity, provided its failure and recovery semantics are explicit.

**Prerequisites:** D1, D4, D6, D8–D10. **Suggested order:** E4, E1, E2, E6, E7, E8, E3, E5, E9, E10, E11. **Main artifact:** a versioned execution engine with durable waits, recovery, scheduling, and cancellation.

## E1 Durable execution

**Question.** What lets a computation continue after the process that started it disappears?

Durability comes from recording enough information to reconstruct execution: its identity, inputs, decisions, completed activities, pending waits, and version. An in-memory call stack does not provide this by itself. The system can use persisted state transitions, event-history replay, checkpoints, or a combination.

Separate orchestration decisions from side effects. An activity that calls a remote service may run more than once if its outcome was not recorded before a crash. Durable execution does not abolish that uncertainty. [Temporal's workflow execution documentation](https://docs.temporal.io/workflow-execution) is a concrete example of execution reconstructed from history.

**Study in depth:** workflow identity; attempts; activity boundaries; durable timers; retries; history; recovery; side-effect recording; task completion acknowledgements. Distinguish resuming a logical execution from continuing the exact original operating-system process.

**Lab.** Build a three-step workflow and stop the process before and after every persistence boundary. Start a new process and continue. Add an activity that succeeds remotely before its completion record is saved. Show which steps replay locally and which effects require idempotency or reconciliation.

**Pass when:** progress survives restart, accepted results are reused appropriately, and an unknown external outcome has an explicit state rather than an assumed failure.

## E2 Workflow engines

**Question.** Which responsibilities should an execution platform own?

A workflow engine typically coordinates definitions, histories, task queues, workers, timers, retries, and visibility. Different engines make different tradeoffs between code-defined workflows, explicit state machines, and data-oriented DAGs. A framework's ability to draw a graph says little about its recovery contract.

Evaluate an engine by submitting concrete questions: Can a waiting workflow survive a deployment? How are activity attempts distinguished? What happens when code changes? Where do histories grow? Which operations are atomic? How are workers drained and old versions retired?

**Study in depth:** workflow definition versus execution; control APIs; task queues; worker pollers; persistence; event history; version routing; visibility indexes; history retention; engine limits; operational ownership.

**Lab.** Reimplement one of your own workflows in a production engine such as Temporal. Preserve the same fault scenarios and acceptance criteria. Compare engine-provided guarantees with guarantees that still belong to your activity implementation. Read the implementation or documentation for one scheduling or recovery path.

**Pass when:** your comparison identifies what code disappeared, what operations became the platform's responsibility, and what failure cases remain yours.

**Architecture exercise.** Write a decision record for adopting an engine versus retaining a small state-machine service. Include deployment, migrations, debugging, recovery, and team experience; avoid a feature-count comparison.

## E3 DAG execution

**Question.** How should independent work run concurrently while dependencies remain correct?

A directed acyclic graph represents precedence constraints. A node is ready when its dependency policy is satisfied. That policy can require all parents to succeed, any parent to succeed, or another explicit condition. A failed parent does not have one universal meaning for its descendants.

Study topological order, cycle detection, fan-out and fan-in, critical paths, retries, dynamic expansion, caching, and partial completion. A DAG cannot directly represent an unbounded cycle; repeated work must be bounded or represented through another execution abstraction.

**Lab.** Implement a scheduler for a graph containing independent branches and a join. Record node states and attempts. Fail one branch, cancel another, and restart during the join. Add cycle detection before execution. Then add caching keyed by all inputs that affect a result, including relevant tool and code versions.

**Pass when:** no node runs before its dependency condition holds; a join is not duplicated by repeated completion events; and a changed input invalidates the relevant cached result.

**Worked reasoning.** With enough workers and no resource contention, the longest dependency path provides a lower bound on completion time. Limited workers and shared resources can make actual completion much slower. Explain why doubling workers does not shorten a purely sequential critical path.

## E4 State machines

**Question.** Which transitions are legal, and who decides?

A state machine makes lifecycle rules explicit. A transition has an input, a source state, a target state, and usually guards and effects. The coordinator enforces those rules; a worker's proposed state is data to validate.

Avoid combining every dimension into one giant enum. A task's domain step might be `investigating`, its scheduling status `ready`, and its latest attempt status `expired`. These are related but different concepts. Define their cross-field invariants so that impossible combinations are rejected.

**Study in depth:** finite-state machines; transition tables; guards; terminal states; orthogonal state; hierarchical state; event-driven transitions; safety and liveness; unreachable states; schema constraints.

**Lab.** Define a workflow with investigation, review, verification, and terminal outcomes. Enumerate valid transitions and invalid shortcuts. Generate sequences of commands, including repeated and out-of-order events, and check the invariants after each one. Include rejection and insufficient-evidence paths.

**Pass when:** every state has a documented meaning, every nonterminal state has a progress or escalation path, and a model cannot bypass a guard by naming a desired destination.

**Project connection.** Explain why “a verification step executed” and “verification succeeded on sufficient evidence” require separate conditions.

## E5 Task scheduling

**Question.** Which eligible task should run next?

Scheduling chooses among work that could run. FIFO is simple but can suffer head-of-line blocking. Priority scheduling can starve low-priority work. Shortest-job policies depend on duration estimates that may be wrong. Fair scheduling trades some throughput for predictable access across users or classes.

Study ready queues, delayed queues, priorities, aging, weighted fair scheduling, deadlines, work stealing, locality, starvation, and preemption. Keep queue wait time separate from service time. A task that missed its usefulness deadline should not necessarily consume capacity merely because it arrived first.

**Lab.** Use a deterministic arrival trace with short, long, urgent, and multi-tenant jobs. Compare FIFO, priority with aging, and a per-tenant fair policy. Record p95 waiting time, deadline misses, throughput, and each tenant's share. Include inaccurate duration estimates.

**Pass when:** you can explain the policy's fairness unit, the behavior of long jobs, and the tradeoff shown by your measurements.

**Project connection.** Distinguish a workflow scheduler selecting an activity from an inference scheduler selecting token-generation work. Their scheduling units and resource constraints differ, even when both manage queues.

## E6 Checkpointing and recovery

**Question.** What state must be saved to recover a valid execution position?

A checkpoint is a recoverable representation of state at a defined boundary. It must include the relationships needed to interpret that state: code or workflow version, input identity, cursor positions, and references to durable artifacts. Saving a result while forgetting its consumed event cursor can cause duplicate work on restart.

Study checkpoint intervals, atomic installation, snapshot-plus-log recovery, incremental checkpoints, retention, validation, schema evolution, and external resource handles. A checkpoint containing a socket or an expired credential does not make that resource valid after recovery.

**Lab.** Save a checkpoint and subsequent events. Corrupt or truncate the newest checkpoint, then recover from the last valid one and its log. Measure recovery time as history grows. Change the state schema and provide either a migration or a deliberate version boundary.

**Pass when:** recovery restores a logically consistent state, detects an unusable checkpoint, and does not silently discard an unrecorded external effect.

**Quantitative exercise.** In a simplified model with uniform failures between checkpoints, an interval of `T` has roughly `T/2` expected lost work per failure. Shorter intervals reduce rework but add checkpoint overhead. Measure both before choosing an interval; the approximation does not include correlated failures or expensive restoration.

## E7 Deterministic replay

**Question.** Can past decisions be reconstructed without repeating past side effects?

Replay evaluates execution logic against recorded inputs and outcomes. Determinism means that the same relevant history leads to compatible decisions under the replay contract. Network responses, model outputs, random values, wall-clock reads, and unordered iteration can violate that contract if used without recording or engine support.

Record nondeterministic outcomes at stable activity boundaries. Replay should consume those records rather than calling the model again. Even a fixed model seed is not a substitute for preserving an accepted result. Code changes can also alter replay behavior, so execution versioning is part of correctness.

**Study in depth:** command-history matching; deterministic clocks and randomness; side effects; serialization; workflow versioning; patching; history compaction; compatibility tests. Read the replay portion of [Temporal's execution model](https://docs.temporal.io/workflow-execution).

**Lab.** Record a run containing time, randomness, a tool call, and a model fixture. Replay it with all external calls disabled. Make an incompatible branch change and require replay to detect it. Introduce versioned behavior that allows old executions to finish while new ones use the new branch.

**Pass when:** replay emits no external side effects, reconstructs the intended decisions, and rejects an incompatible history rather than inventing a continuation.

## E8 Event driven execution

**Question.** How does waiting work resume reliably when the relevant event arrives?

An event is an observation that may be duplicated, delayed, or delivered out of order. A durable subscription describes which observation should resume which execution. Registering a subscription after an event was delivered creates a race unless the design can query persisted history or establish an atomic boundary.

Correlation must be specific enough to distinguish successive operations. A task ID alone is insufficient if the same task performs several deployments. Include the deployment or action identity, and define whether matching uses occurrence time, receipt order, or a source sequence.

**Study in depth:** event identity; inboxes; subscriptions; cursors; correlation; ordering; watermarks; late events; authenticated ingress; durable waits; wait deadlines; event retention.

**Lab.** Deliver an approval before the waiting state is saved. Restart the process, then deliver it twice more. Require exactly one logical transition. Repeat with a late approval for an earlier revision and with an event arriving after the wait deadline.

**Pass when:** early events are found, duplicates are harmless, stale correlations are rejected, and missed deadlines produce a defined outcome.

**Project connection.** Extend the existing event-cursor exercise to multiple review cycles. State the retention condition required for a delayed subscriber to recover.

## E9 Resource allocation

**Question.** Which work can be admitted given finite and shared capacity?

Resource allocation determines whether a task can acquire the resources it needs; scheduling chooses among eligible tasks. Capacity is often multidimensional: CPU, memory, GPU memory, model slots, API quotas, and tenant budgets. A task can fit in one dimension and exceed another.

Study reservations, quotas, bin packing, placement, fragmentation, preemption, admission control, resource estimation, and multi-resource fairness. Consider both declared needs and measured usage. A reservation that survives a worker crash forever can leak capacity even when no physical resource is busy.

**Lab.** Give tasks CPU, memory, and API-slot requirements. Atomically reserve capacity before dispatch and release it through completion or explicit recovery. Crash a worker while it owns resources. Add a task that requests more than any worker can provide and prevent it from blocking feasible work indefinitely.

**Pass when:** concurrent admissions cannot oversubscribe the logical pool, leaked reservations are recoverable, and physical resource limits independently contain an inaccurate estimate.

**Transfer question.** Why is a monetary budget reservation different from a memory reservation? Explain how usage that is reported late affects both accounting and further admission.

## E10 Control plane and execution plane

**Question.** Which component owns intent and policy, and which component performs work?

The control plane stores desired state, grants authority, schedules work, and interprets results. The execution plane performs authorized operations and reports observations. Keeping these responsibilities distinct supports independent scaling and reduces the authority of an individual worker.

Reconciliation compares desired and observed state and takes bounded steps toward convergence. It must tolerate repeated observations and repeated invocations. [Kubernetes controllers](https://kubernetes.io/docs/concepts/architecture/controller/) provide a concrete example of this control-loop approach.

**Study in depth:** desired versus observed state; reconciliation; worker registration; heartbeats; leases; command validation; authority boundaries; version rollout; control-plane availability; drain and shutdown.

**Lab.** Make workers stateless with respect to scheduling authority. Give them only a work snapshot and scoped tools. Restart the controller while workers run, then reconnect and reconcile reports. Send a completion for an old revision and a request for an unauthorized transition.

**Pass when:** the controller can reconstruct work from durable state, rejects stale proposals, and does not rely on a worker's assertion as proof of permission or success.

**Failure exercise.** State which already-running operations may continue during control-plane unavailability and which new operations must wait. This is a policy decision with explicit resource and safety consequences.

## E11 Execution cancellation and compensation

**Question.** What does stopping work mean once part of it has already happened?

Cancellation is a request to stop future work. It is not proof that a running process stopped, that a remote call was never applied, or that past effects were reversed. Represent the request, worker acknowledgement, remaining in-flight operations, and final outcome separately.

Compensation applies a corrective action after a committed step. It can fail and need its own retry, idempotency, and escalation rules. Preserve the original history. An irreversible notification or a published artifact may require a follow-up correction rather than a literal undo.

**Study in depth:** cooperative cancellation; process termination; deadlines; cancellation propagation; child workflows; cleanup; compensation order; irreversible steps; compensation failures; unknown outcomes.

**Lab.** Cancel before dispatch, during a tool call, while waiting for approval, and just after an external commit. Add a multi-step workflow whose third step fails. Execute compensation in a valid dependency order, then force one compensation to fail. Require an inspectable recovery state.

**Pass when:** the system stops admitting new work after cancellation takes effect, records possible in-flight effects, and never reports “rolled back” merely because a worker process was terminated.

## Part 2 integration and assessment

Build a workflow that investigates, branches into parallel checks, proposes an action, waits for a version-bound approval, applies a simulated effect, and verifies the outcome. It must survive a restart at every boundary and expose a recovery path for failed compensation.

Submit the transition table, execution-history format, scheduler report, and cancellation semantics. Take the [Part 2 exam](08-assessment.md#part-2-exam).

Your core achievement is the ability to explain the lifetime of work independently of the lifetime of a worker.
