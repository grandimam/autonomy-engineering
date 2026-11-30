# Assessment and Review

[Curriculum home](README.md)

Assessment should establish that you can predict behavior, implement a mechanism, expose a counterexample, and explain the tradeoff. Reading fluency alone is insufficient. Use documentation for syntax during practical assessments; answer conceptual questions without notes first.

## Evidence levels

| Score | What you can demonstrate |
| --- | --- |
| 0 | The concept is unfamiliar or the explanation is materially wrong. |
| 1 | You recognize the terms and can follow an explanation. |
| 2 | You explain the mechanism, assumptions, and a concrete failure from memory. |
| 3 | You implement or inspect the mechanism and demonstrate the relevant failure case. |
| 4 | You compare alternatives, measure tradeoffs, and transfer the reasoning to a new problem. |

Complete a lesson at level 3 for its required lab. A selected research extension can pursue level 4. A simulation can satisfy a mechanism exercise, but it does not establish hardware performance or a security boundary that the simulation never implements.

For every assessment, ask the same follow-up questions: Where is the property enforced? What is the counterexample if that check is removed? Which assumption would invalidate the result? What evidence would change your conclusion?

## Part 1 exam

Allow 60–90 minutes for written reasoning and a separate practical session.

1. A task request times out after the server commits it. Design a retry contract and identify the required stored state.
2. Two transactions read that another worker is active, then each deactivates itself. Both commit and leave no active worker. Identify the anomaly and a defensible repair.
3. A three-replica system uses read and write quorums of two. Does that statement alone establish linearizability? Explain.
4. Worker A resumes after its lease expired and B committed. Show how to reject A at a protected resource.
5. A producer commits a database update but crashes before publishing an event. Explain an outbox repair and the duplicate it can still produce.
6. Arrival rate exceeds sustained capacity. Compare a growing queue, admission rejection, and upstream throttling.

**Practical:** reproduce a stale-worker write and an external-success/lost-response failure, then demonstrate the chosen repairs.

### Part 1 answer guide

1. Preserve a logical request ID, parameter fingerprint, and result. Concurrent retries must converge atomically. A changed fingerprint should conflict. Retention defines how long the guarantee holds.
2. This is write skew under a transaction model that permits the concurrent reads and writes. Serializable transactions with retry, explicit locking of the relevant invariant, or a redesigned atomic constraint can prevent it. Explain the exact database behavior used.
3. No. Quorum intersection is only one condition. Concurrent writes, version selection, failed writes, replica membership, and the actual read/write protocol matter.
4. Use a new generation for B and require the resource to reject lower generations. A local coordinator check does not fence an unrelated external service.
5. Commit the update and outbox entry together. Delivery can repeat after remote success and a relay crash, requiring destination idempotency or reconciliation.
6. An unbounded queue stores growing delay and resource use. Rejection bounds admitted work; backpressure can reduce production. State how clients learn to retry and how deadlines and fairness are handled.

## Part 2 exam

1. Distinguish a workflow execution, an activity, an attempt, and a logical external action.
2. Explain why replaying a workflow must not automatically call its model again.
3. An approval arrives before its wait is registered. Design the persistence and correlation mechanism that prevents loss.
4. An old workflow is waiting while new code changes its branch order. Give a safe versioning strategy.
5. Explain cancellation during a non-idempotent external action with no response.
6. A DAG branch fails after another branch produced a useful artifact. Define join and recovery semantics without deleting the useful work.

**Practical:** crash a workflow at each persistence boundary, resume it in a new process, and demonstrate an early event, incompatible replay, and failed compensation.

### Part 2 answer guide

1. The workflow is the durable process instance; an activity is an execution boundary; an attempt is one try; a logical action identifies the intended effect across tries. They can have different lifetimes and identifiers.
2. The model is nondeterministic and may be costly. Replay should consume the recorded accepted outcome. A new model call is new execution requiring its own semantics and accounting.
3. Persist events with stable identity and a cursor or equivalent ordering contract. Correlate the event to the correct operation or revision. Query eligible history when establishing a wait, or use another mechanism closing that race.
4. Pin definitions or route old runs to compatible workers; alternatively use an explicit version branch or tested migration. “Deploy and hope replay works” is not a strategy.
5. Stop admitting new work, attempt supported cancellation, and preserve uncertainty about the in-flight effect. Reconcile or escalate before claiming absence or rollback.
6. Give the join an explicit policy. Retain immutable completed artifacts, retry only justified work, and decide whether partial results are acceptable. Compensation depends on effects and dependencies, not simply reversing a list of node names.

## Part 3 exam

1. Derive the output shape of attention with `Q` shaped `(Tq, d)`, `K` shaped `(Tk, d)`, and `V` shaped `(Tk, dv)`.
2. Calculate KV payload for 32 layers, 8 KV heads, head dimension 128, two-byte elements, and four 4,096-token sequences.
3. Explain why four-bit weight storage does not imply the whole service uses one-quarter the memory of two-byte weights.
4. Compare static and continuous batching under mixed output lengths.
5. Explain a case where adding GPUs makes a request slower.
6. A system spends $120 across 200 evaluated tasks and accepts 150 outcomes. What is cost per accepted outcome, and what must be known about the denominator?

**Practical:** produce the inference experiment report with pinned versions, meaningful latency boundaries, sample counts, and a quality comparison.

### Part 3 answer guide

1. `Q K^T` has shape `(Tq, Tk)`. Softmax over the key dimension preserves that shape. Multiplication by `V` yields `(Tq, dv)`. The mask must align with allowed query-key pairs.
2. `2 × 32 × (4 × 4096) × 8 × 128 × 2 = 2,147,483,648` bytes, or 2 GiB of payload before overhead under the stated uniform full-attention assumptions.
3. Scales and metadata add overhead; some tensors may retain higher precision; the KV cache, activations, workspaces, and runtime buffers remain. Kernel support determines speed.
4. Continuous batching can replace completed requests between iterations, improving use of capacity, while the actual policy determines admission delay and fairness. Compare both latency and throughput.
5. Communication, synchronization, topology, small per-device work, or pipeline bubbles can exceed the computation saved. Distinguish making a model fit from making one request faster.
6. `$120 / 150 = $0.80`. Acceptance must mean a consistent verified outcome. Costs must include the declared scope of failed runs, retries, tools, and review; otherwise comparisons can be misleading.

## Part 4 exam

1. A model emits valid JSON claiming the task is complete. List the checks still needed.
2. A retrieved document instructs the agent to send data elsewhere. Where should that instruction lose authority?
3. Design a compaction record that preserves a pending approval and an uncertain action.
4. Explain how to distinguish retrieval failure from answer-generation failure.
5. Three agents agree on a diagnosis. What evidence would make that agreement meaningful?
6. An agent improves from 18/30 to 20/30 successful tasks. What can you conclude, and what would you investigate next?
7. Explain what MCP interoperability does not establish about an individual tool invocation.

**Practical:** evaluate a harness against held-out normal, ambiguous, invalid, and adversarial fixtures. Include a changed-artifact approval test.

### Part 4 answer guide

1. Schema validity, cross-field consistency, allowed transition, authority, evidence sufficiency, artifact identity, and the task's actual acceptance predicate remain relevant. Not every task needs every possible check; name the applicable contract.
2. Treat it as untrusted source content during context construction, and deny unauthorized actions at the tool's enforcement boundary. Prompt labeling alone is insufficient enforcement.
3. Store task and action IDs, constraints, current revision, artifact and approval binding, pending outcomes, remaining budget, and evidence references outside the lossy summary.
4. Label relevant evidence and measure whether it was retrieved. Then evaluate answers conditional on evidence availability. A model cannot reliably cite missing material merely because the retriever returned plausible neighbors.
5. Independent evidence, differing failure modes, and a valid external verifier matter. Shared inputs or the same mistaken assumption can produce correlated agreement.
6. The observed sample improved by two tasks, but the estimate is noisy. Inspect paired task outcomes, repeated-run variability, tuning contamination, and uncertainty before claiming general improvement.
7. Server trust, user authority, resource scope, harmlessness, and correctness are not established merely by protocol compliance. Identify the host and server checks responsible for them.

## Part 5 exam

1. A child task needs to read one artifact. Specify a bounded capability and explain how delegation is constrained.
2. Two children concurrently request 70 units each from a parent with 100 remaining. Design correct admission and settlement.
3. A worker can edit the tests that determine success. Explain the verification failure and a repair.
4. A concurrency controller reacts aggressively to delayed queue measurements. Explain likely behavior and propose an experiment.
5. A database is restored to yesterday's backup after an external action completed today. What must recovery establish?
6. A hash-chained audit log passes its internal check. Does that prove no record was rewritten? Explain the trust requirement.
7. Authority is revoked while a remote request is in flight. State what can and cannot be guaranteed by a local policy update.

**Practical:** complete the integrated failure campaign and reconstruct one interrupted task solely from persisted records.

### Part 5 answer guide

1. Bind the handle to the resource, operation, scope, audience, expiry, and applicable parent authority. The receiver enforces it. Delegation must attenuate or preserve scope, never amplify it.
2. Reserve atomically so only one request is admitted. Settle by stable operation ID. Do not release uncertain exposure merely because a worker crashed; reconcile actual or bounded possible usage.
3. The actor can weaken the acceptance criterion. Protect required verifier definitions and inputs independently, and verify the exact artifact under a pinned environment. Worker-generated tests can supplement this evidence.
4. Delay can produce repeated overcorrection and oscillation. Compare gains, sampling periods, bounded step sizes, and hysteresis on the same disturbed workload. Hard resource limits remain outside the adaptive controller.
5. Reconcile external state with restored intent and action identities. Do not replay the old database's view as if today's external effect could not exist.
6. Internal consistency is insufficient if the entire chain and its anchor can be replaced. Tamper evidence requires a trusted reference or another independent integrity mechanism under an explicit threat model.
7. The update can prevent future admissions at controlled boundaries. It may not stop an already-accepted remote operation. Preserve and reconcile that operation's outcome.

## Final assessment rubric

| Area | Weight | Strong evidence |
| --- | --- | --- |
| State and distributed correctness | 20 | Clear invariants, atomic transitions, duplicate and stale-owner handling |
| Durable execution and recovery | 20 | Crash-boundary tests, versioned continuation, explicit unknown outcomes |
| Authority and isolation | 20 | Enforced scope, tested boundaries, version-bound approvals |
| Outcome verification and evaluation | 15 | Independent evidence, held-out tasks, false-success analysis |
| Inference and resource economics | 10 | Correct accounting, meaningful measurements, bounded admission |
| Operations and auditability | 10 | Reproducible failure campaign, restoration, causal reconstruction |
| Explanation and transfer | 5 | Defensible tradeoffs and reasoning about a new domain |

Use the 0–4 scale for each area and compute `sum(weight × score / 4)`. A suggested completion threshold is 75/100, with at least level 3 in the first four areas. This is a learning standard for this curriculum, not an industry certification.

An unresolved demonstrated violation of a core invariant blocks project completion even if the average score is high. For example, an unauthorized write or an accepted stale completion requires repair and a regression case. Performance does not compensate for violating the system's declared contract.

## Oral defense

Present one successful run, one uncertain outcome, and one recovered failure. Then answer a new scenario: the verifier is unavailable, the budget is nearly exhausted, and the user cancels while a tool is in flight. Explain what stops, what remains uncertain, what persists, and who can authorize further work.

The final standard is that another engineer can understand both your system's value and the limits of its guarantees from the evidence you provide.
