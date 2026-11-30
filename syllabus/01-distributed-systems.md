# Part 1 Distributed Systems

[Curriculum home](README.md) · [Next part](02-execution-and-orchestration.md)

Distributed systems engineering begins when independently executing components must maintain a useful shared interpretation of reality. The difficulty is partial failure: one component can be healthy while another is unreachable, delayed, or operating on stale information.

The target is to design state and communication so that failure produces a defined outcome. Learn to separate **safety**, meaning that prohibited behavior never occurs, from **liveness**, meaning that useful progress eventually occurs under stated conditions.

**Prerequisites:** F1–F4 or equivalent experience. **Suggested order:** D1, D6, D9, D2, D7, D3, D4, D5, D8, D10. **Main artifact:** a persistent work queue with explicit ownership, idempotent submission, recovery, and bounded overload behavior.

## D1 Distributed state management

**Question.** Where does authoritative state live, and how can competing processes change it safely?

State management is the design of identities, transitions, ownership, and persistence boundaries. A task record is authoritative only if the rest of the system agrees to use it when deciding what may happen next. Caches, messages, worker memory, and dashboards can all contain different versions without all being equally authoritative.

Start with an invariant such as: “Only the attempt holding the current task revision may commit a result.” That requires a conditional write, not a preliminary read followed by an unconditional update. A database transaction can make related changes atomic within its scope; it does not automatically include an external service.

**Study in depth:** entity identity; aggregate boundaries; state versus events; versions and compare-and-swap; optimistic and pessimistic concurrency; transaction scope; snapshots; materialized views; ownership transfer. Learn to draw a state transition as `old state + command + preconditions -> new state + recorded facts`.

**Lab.** Give a task a revision and create two workers that read the same revision. Let both attempt completion. First demonstrate the lost update. Then make the update conditional on the expected revision and check the affected-row count. Save the accepted transition and its history atomically.

**Pass when:** exactly one competing completion is accepted, the rejected attempt is inspectable, and you can identify the precise commit boundary. Explain why separate correctness checks outside that transaction can race.

**Project connection.** Inspect the Minimal Factory tracker. Identify which values establish authority and which values only describe observations.

**Further reasoning.** A wall-clock timestamp is not a complete account of causality. If process A sends a message that B receives, the send happened before the receive. Independent events can remain concurrent even when their timestamps differ. Logical clocks preserve implications of this causal order, but a smaller Lamport timestamp does not by itself prove causation. Read [Time Clocks and the Ordering of Events](https://lamport.azurewebsites.net/pubs/time-clocks.pdf), then annotate one task history with message dependencies as well as receipt times.

## D2 Consistency models

**Question.** Which histories may a client observe?

A consistency model describes allowed observations. Linearizability makes an operation appear to take effect at one point between invocation and response, respecting the order of non-overlapping operations. Sequential consistency preserves each client's program order within some global order but does not require that real-time order. Causal consistency preserves causal dependencies; concurrent events can remain unordered. Eventual consistency requires convergence under its delivery and update assumptions, but supplies no general freshness deadline. Read the original [linearizability paper](https://cs.brown.edu/people/mph/HerlihyW90/p463-herlihy.pdf) for the precise operation-history model.

Transaction isolation asks a related but different question. Serializability makes committed transactions equivalent to a serial execution; strict serializability also respects real-time order. Avoid treating serializability and linearizability as interchangeable labels. Database implementations have specific behavior, illustrated by [PostgreSQL's isolation documentation](https://www.postgresql.org/docs/current/transaction-iso.html).

**Study in depth:** invocation and response intervals; stale reads; read-your-writes; monotonic reads; write skew; snapshot isolation; session guarantees; consistency at the object, transaction, and application boundaries.

**Lab.** Draw four histories: a completed write followed by a stale read; overlapping writes; a client reading its own write; and two transactions that jointly violate a cross-row constraint. Classify each under explicit models. Then reproduce a write-skew example with two database sessions.

**Pass when:** you can name the weakest guarantee sufficient for task ownership, a dashboard, and a user's approval screen, with a concrete counterexample for each weaker alternative.

**Misconception to resolve.** CAP is about the conflict between its formal consistency and availability requirements during partitions. It is not a general instruction to select any two desirable properties, and its consistency is not the C in ACID. Read Gilbert and Lynch's [Perspectives on the CAP Theorem](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf) for the assumptions behind that tradeoff.

## D3 Consensus algorithms

**Question.** How do replicas agree on an ordered state history despite failures?

Consensus concerns agreement on values under a failure model. Replicated state machines use an agreed command sequence to keep deterministic replicas aligned. In [Raft](https://raft.github.io/raft.pdf), study terms, elections, log matching, commit rules, and leader completeness. Majority intersection contributes to safety, but majority votes alone are not the complete protocol. A five-voter group can make progress with three communicating healthy voters under suitable timing conditions.

The [FLP result](https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf) rules out guaranteed termination for deterministic consensus in a fully asynchronous model with even one crash failure. It does not say practical consensus is impossible. Practical systems state timing and failure assumptions; distinguish safety from the conditions needed for progress.

**Study in depth:** crash versus Byzantine failures; persistent protocol state; election restrictions; split votes; quorum loss; uncommitted entries; membership changes; snapshots; read safety. Learn Paxos at the level of proposals, promises, and accepted values after understanding one Raft execution.

**Lab.** Implement a three-node simulator with a controllable message queue and durable node state. Reorder and drop messages, partition a node, and restart a leader. Begin with a bounded subset and label omitted protocol features. Compare a trace against the full protocol's requirements.

**Pass when:** you can explain why an old leader must not decide independently, why a committed prefix must survive leadership changes, and which failures your simulator actually covers.

**Extension.** Model a small protocol in TLA+ or another state-space tool. Treat bounded exploration as evidence about that model, not a proof of arbitrary production code.

## D4 Distributed transactions

**Question.** How do several pieces of state change together, and what happens when atomicity is unavailable?

A local transaction can protect several rows in one database. Across independent systems, two-phase commit coordinates a prepare decision and a final commit or abort decision. Participants may retain locks or prepared state while waiting; coordinator recovery is part of the design. Consensus and atomic commit solve different problems even when a system combines them.

A saga divides work into committed steps with compensating actions. Compensation expresses a business repair; it need not erase history or restore the exact original world. The original [Sagas paper](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf) develops this approach for long-lived work.

**Study in depth:** atomic commit; prepared transactions; blocking; isolation anomalies; sagas; transactional outbox; consumer inbox; reconciliation; irrevocable effects. Draw the difference between “not sent,” “sent but unacknowledged,” and “confirmed applied.”

**Lab.** Update a task and create an outbox record in one transaction. A relay sends the record to a fake external service. Crash the relay after the external commit but before marking delivery. Show the duplicate on retry, then add a stable remote idempotency key. Repeat with a destination that lacks deduplication and design reconciliation instead.

**Pass when:** you can explain why an outbox closes the local database-to-publication gap but does not alone guarantee a single external effect.

**Design exercise.** Write a compensating workflow for reserving capacity, provisioning a resource, and notifying a user. Identify the step that cannot literally be undone and define an acceptable repair.

## D5 Event sourcing and CQRS

**Question.** When should history be the source of truth, and when should reads have their own representation?

Event sourcing stores domain events as the authoritative history from which state is derived. CQRS separates the command model from query representations. Either can exist without the other. An append-only audit table beside mutable records is not automatically an event-sourced system. Microsoft's [event sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) is useful for its tradeoffs around reconstruction and schema evolution.

Think carefully about facts and requests. `TaskCompleted` records an accepted fact; `CompleteTask` requests a transition that may be rejected. Projection code must account for ordering, duplicate delivery, and historical event versions. A snapshot accelerates reconstruction but does not replace the meaning of the underlying history.

**Study in depth:** aggregate streams; expected versions; event schemas; upcasting; projections; projection checkpoints; replay; snapshots; corrections; deletion and retention requirements; read-model lag.

**Lab.** Build a task projection from events. Deliver each event twice, stop midway, resume, then delete and rebuild the projection. Add a new event version and make old history readable. Show the effect of applying an event out of sequence.

**Pass when:** rebuilding yields the same logical state, duplicate processing does not distort it, and you can explain the user-visible consequences of projection lag.

**Decision exercise.** Compare a mutable task table plus audit history with full event sourcing for the project. Choose based on actual replay, query, retention, and evolution needs. Complexity is a cost that needs a concrete benefit.

## D6 Idempotency and delivery guarantees

**Question.** What happens when the same logical operation is delivered several times?

An idempotent operation preserves the intended effect under repetition. That property belongs to an operation and its scope, not to the word “retry.” At-most-once delivery can lose work; at-least-once delivery can duplicate attempts. Any exactly-once claim must specify the boundary: broker processing, database mutation, or an observable external effect.

Use a stable logical action ID across attempts. Store the request fingerprint and outcome so that the same ID with different intent is rejected. Deduplication has a retention horizon; a late retry after expiry can become new work. AWS's [idempotent API article](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) illustrates the relationship between client intent and retry safety.

**Study in depth:** logical actions versus attempts; key scope; request fingerprints; concurrent duplicates; deduplication retention; cached responses; acknowledgement timing; poison messages; retry budgets.

**Lab.** Submit one logical task concurrently from several processes. Require one task and a stable response. Reuse the ID with changed parameters and require a conflict. Drop a response after commit and retry. Finally, expire the deduplication entry and document what guarantee ends.

**Pass when:** you can demonstrate duplicate delivery without duplicate business effects within your stated boundary, and explain why generating a new idempotency key on every attempt defeats the mechanism.

**Transfer question.** A tool creates a pull request successfully but loses its response. Which identifier or lookup contract would let the agent reconcile the result before trying again?

## D7 Replication and partitioning

**Question.** How do we spread data and responsibility while retaining a meaningful read and write contract?

Replication places copies of data in several locations. Partitioning divides responsibility for different data. The first can improve resilience and read capacity; the second can increase capacity while introducing placement and cross-partition coordination problems.

Study leader-follower replication, synchronous and asynchronous acknowledgement, quorum reads and writes, leaderless replication, conflict resolution, hash and range partitioning, hot keys, rebalancing, and repair. The [Dynamo paper](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) is a historical case study in combining partitioning, replication, and availability choices. It describes Dynamo, not every behavior of the current DynamoDB service.

**Lab.** Simulate three replicas with delayed delivery. Compare reads after one acknowledgement and after a majority acknowledgement. Then partition task IDs across workers and introduce a tenant responsible for most traffic. Measure load imbalance and the cost of moving partitions.

**Pass when:** you can distinguish replica lag from data loss, explain a failover that loses acknowledged data under a weak contract, and propose a partition key based on the actual access pattern.

**Worked reasoning.** With `N = 3`, `W = 2`, and `R = 2`, read and write sets overlap. That intersection alone does not establish linearizability: version ordering, concurrent writes, failed writes, membership, and read protocols still matter.

**Project connection.** Decide whether tasks should be partitioned by tenant, task ID, or workflow. Explain what happens to a task's events and ownership when placement changes.

## D8 Fault tolerance

**Question.** Which failures can the system absorb, and which require stopping or human recovery?

Fault tolerance is a collection of specific responses to a stated failure model. A retry can repair a transient failure, amplify overload, or duplicate an effect. Redundancy helps only when copies do not share the same failure. A backup helps only if restoration works and its recovery point is acceptable.

Study timeouts, deadlines, bounded retries, exponential backoff with jitter, circuit breakers, bulkheads, health signals, correlated failures, recovery point objectives, recovery time objectives, and disaster recovery. Separate detecting a problem from repairing its consequences.

**Lab.** Inject worker crashes, database unavailability, slow dependencies, malformed results, and permanent rejection. Assign a response to each class. Add a dependency outage and observe whether nested retries multiply traffic. Then restore a backup into a separate environment and reconcile work that may have happened after the backup.

**Pass when:** your system exposes an inspectable state for exhausted retries and unknown outcomes; it does not silently convert uncertainty into success. Measure recovery time and state loss under the experiment's assumptions.

**Reasoning exercise.** Three layers each allowing three attempts can produce up to 27 downstream attempts for one top-level request. Establish a total deadline and a retry owner instead of independently multiplying budgets.

**Project connection.** Build a failure matrix with the fault, detection signal, persisted state, retry policy, possible external effect, and recovery procedure.

## D9 Distributed locking

**Question.** How do we prevent a former owner from continuing to act after ownership changes?

A lock grants coordination rights among participants. A lease limits those rights in time. Neither automatically stops a paused process from resuming after expiry. The dangerous execution is: worker A acquires ownership, pauses, worker B takes over, then A resumes and writes old state.

A fencing token is a monotonically increasing ownership generation. The protected resource atomically records the highest accepted generation and rejects operations carrying a lower one. Issuing a newer token elsewhere does not itself update that resource. If authority must change before the new owner's first write, the protocol must install the new generation at the resource or otherwise validate current ownership there. A coordinator's local stale-result check does not fence an unrelated external service. Kleppmann's [distributed locking analysis](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) develops the paused-client counterexample.

**Study in depth:** leases; renewals; clock assumptions; pauses; fencing; conditional writes; advisory locks; lock scope; reentrancy; deadlock; ownership transfer. Use a monotonic local clock for elapsed durations, but do not compare unrelated machines' monotonic timestamps as a shared clock.

**Lab.** Pause A past its lease, let B commit, then resume A. Demonstrate corruption without fencing. Add a generation check at the actual write destination. Repeat with a destination that cannot check generations and explain what weaker guarantee remains.

**Pass when:** an older owner cannot commit after the resource accepts the newer generation, and you can identify every destination that enforces the condition. Explain separately how current ownership is established before that point.

**Project connection.** The existing Minimal Factory rejects stale completions. Explain why that does not, by itself, prevent a real executor from issuing an external request after its lease expires.

## D10 Backpressure and flow control

**Question.** How does the system behave when work arrives faster than it can finish?

A queue stores delay; it does not create processing capacity. An unbounded queue converts overload into growing latency and memory use. Backpressure makes downstream capacity affect upstream admission or production. Rate limits, concurrency limits, queue limits, and deadlines constrain different parts of the problem.

Study bounded queues, admission control, token buckets, credits, per-tenant quotas, batching, load shedding, queue age, retry storms, and fairness. Google's [Handling Overload](https://sre.google/sre-book/handling-overload/) supplies production examples of why overload handling belongs in the design.

For a stable system with consistent measurement boundaries, Little's law is `L = λW`: average in-system work equals throughput times average time in the system. If throughput is 20 jobs per second and average total time is 5 seconds, average in-system work is 100 jobs. This is an accounting relationship, not a guarantee of stability or a queue-sizing formula for arbitrary bursts.

**Lab.** Drive a worker service below, near, and above capacity. Compare unbounded buffering, bounded rejection, and producer throttling. Record queue age, completion throughput, rejection rate, memory, and p95 end-to-end latency. Include bursty and long-running jobs.

**Pass when:** overload produces a defined and bounded response, one tenant cannot consume all capacity, and rejected work is included in the report.

## Part 1 integration and assessment

Implement idempotent task submission, conditional ownership, persistent attempts, an outbox, and a bounded queue. Inject a crash after remote success but before local acknowledgement. Show how the system identifies and reconciles the uncertainty.

Submit a state diagram, two operation histories, the failure matrix, and an experiment report. Take the [Part 1 exam](08-assessment.md#part-1-exam) before reading its answer guide.

Your central explanation should now be: **what the system guarantees, where that guarantee is enforced, and what must be assumed about failures and dependencies.**
