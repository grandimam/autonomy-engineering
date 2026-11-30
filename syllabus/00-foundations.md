# Foundations and Diagnostic

[Curriculum home](README.md)

Use this part to repair specific gaps. It is preparation for the five disciplines, not a separate computer science degree. Aim for enough fluency to explain a failure, implement a small experiment, and interpret its measurements.

## Entry diagnostic

Attempt these tasks without a tutorial. Documentation for library syntax is allowed.

| Task | Evidence you are ready | Study if needed |
| --- | --- | --- |
| Run two workers updating the same counter. | Reproduce a lost update and repair it with a defensible synchronization mechanism. | F1 |
| Stop a process halfway through updating two related records. | Explain which state is committed and which can disappear. | F2 |
| Call a service that processes a request but drops the response. | Explain why the caller cannot infer failure from a timeout. | F3 |
| Summarize 1,000 request durations. | Report median and p95, sample count, units, and measurement boundaries. | F4 |
| Multiply a 3 by 4 matrix by a 4 by 2 matrix. | Derive the output shape and explain a weighted sum. | F5 |
| Read an unfamiliar small codebase. | Identify its entry point, state owner, failure handling, and one meaningful test. | Practise on Minimal Factory |

Mark each answer as explain, demonstrate, or uncertain. Study only the uncertain areas first. Recheck them through the actual module labs.

## F1 Processes and concurrency

**Learning objective.** Explain how work can overlap and how shared state becomes inconsistent.

A process has its own address space and resources; threads within a process share memory. An asynchronous task can release execution while waiting for I/O, but that alone does not imply simultaneous CPU execution. These distinctions determine what can race, what a crash interrupts, and where cancellation must propagate.

Study scheduling, synchronization, mutexes, semaphores, condition variables, message passing, deadlock, starvation, and bounded worker pools. Learn to identify a critical section and its linearization point. Explain why a lock protects only participants that actually honor it.

**Lab.** Implement a worker pool that increments a shared logical counter and processes cancellable jobs. Introduce a yield between reading and writing the counter. Reproduce a lost update, then repair it. Add a bounded queue and compare behavior when submissions exceed capacity. Finally, cancel a job while it is waiting and while it is running.

**Mastery check.** Can you explain the difference between cancellation of a waiting coroutine, termination of its process, and prevention of an already-issued external request?

**Read.** Select the concurrency chapters of [Operating Systems Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/). Focus on the mechanism your experiment exposed.

## F2 Persistence and database fundamentals

**Learning objective.** Distinguish data in memory, data committed to a database, and data recoverable after failure.

An application's successful return is meaningful only relative to a persistence contract. Buffered writes, filesystem durability, database logging, transaction commit, and replication acknowledgements establish different boundaries. A process crash and a machine losing power test different assumptions.

Study transactions, primary and unique keys, foreign keys, indexes, write-ahead logging, atomic commit, isolation, and schema migration. Learn to inspect query plans for a task-selection query. A table that is fast with ten rows may become the scheduler's bottleneck with a million.

**Lab.** Create tasks and attempts with referential integrity. Save a task update and history record in one transaction. Inject failure before commit and after commit, then reopen the database. Add a uniqueness constraint for a logical request identifier. Make a deliberately invalid update and show which constraint rejects it.

**Mastery check.** If a process crashes after committing but before replying, what can the client know? How can a later query distinguish completed work from work that never began?

**Read.** The persistence chapters of [OSTEP](https://pages.cs.wisc.edu/~remzi/OSTEP/) and the introduction to [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

## F3 Networks and service boundaries

**Learning objective.** Model a remote call as an uncertain interaction between independently failing processes.

A request has several stages: local preparation, connection establishment, transmission, remote execution, remote commit, response transmission, and local receipt. A timeout does not tell you which stage was reached. TCP's ordered byte stream does not provide an application-level guarantee that a business action happened once.

Study HTTP status classes, request identifiers, deadlines, connection pools, DNS, TLS at a conceptual level, serialization, size limits, and cancellation propagation. Distinguish transport errors from application rejections and from unknown outcomes.

**Lab.** Build a local service with configurable delay, response loss after commit, duplicate delivery, and malformed responses. Give every request a logical ID. Record the server's state and the client's observation separately. Classify each failure as safe to retry, unsafe to retry without deduplication, or requiring reconciliation.

**Mastery check.** Your client saw no response. List at least three possible server histories consistent with that observation.

## F4 Measurement probability and experimental reasoning

**Learning objective.** Make claims that the experiment actually supports.

A mean describes one feature of a distribution; it can hide a small set of extremely slow requests. Tail latency, queue delay, service time, and end-to-end latency answer different questions. A sample of successful requests alone can hide all the work that timed out.

Study percentiles, variance, conditional probability, confidence intervals, paired comparisons, sample selection, warm-up, and reproducibility. Learn the difference between correlation and an intervention. Keep request-level records so you can change your analysis without rerunning the system.

**Lab.** Generate a latency distribution with a slow tail. Compare mean, median, p95, p99, and timeout rate. Then compare two schedulers on the same arrival trace. Include unfinished and rejected requests. Repeat across several seeds and explain whether the measured difference is convincing.

**Mastery check.** Why can throughput increase while user experience deteriorates? Why is a p99 from a tiny sample unstable?

## F5 Mathematics for inference and control

**Learning objective.** Read the equations used later without treating them as decoration.

Learn vectors, matrices, dot products, norms, transposes, matrix multiplication, exponentials, logarithms, derivatives, and basic discrete-time recurrence relations. For inference, shapes and units are especially useful: many incorrect explanations fail a simple dimensional check.

Study softmax as a mapping from scores to normalized positive weights. Learn why subtracting the maximum score before exponentiation preserves the result while improving numerical stability. Treat a recurrence such as `q[t+1] = max(0, q[t] + arrivals[t] - completions[t])` as an executable model of a queue.

**Lab.** Implement stable softmax and a tiny attention calculation using ordinary arrays. Verify that attention weights sum approximately to one. Simulate a queue with changing arrivals and bounded service capacity. Plot or tabulate the state over time and explain when it grows.

**Mastery check.** Can you derive an attention output shape and convert parameter counts and bytes per parameter into a memory estimate without mixing GB and GiB?

## Foundation exit exercise

Build a persistent local job runner with two worker processes, bounded submission, a deadline, and structured events. Crash a worker after it writes a result but before it acknowledges completion. Present the exact stored state and the uncertainty facing the caller.

This does not need a polished interface. Its purpose is to expose the problems that Part 1 will solve. Keep the failure as a regression case instead of hiding it behind an unconditional retry.
