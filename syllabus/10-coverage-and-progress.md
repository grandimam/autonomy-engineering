# Coverage and Progress

[Curriculum home](README.md)

Every topic from the original syllabus has a dedicated lesson. Mark a row complete only after you can explain the mechanism from memory and produce the required demonstration. Keep the evidence path or experiment identifier in your own study log.

## Distributed systems

| Complete | Original topic | Lesson | Evidence |
| --- | --- | --- | --- |
| [ ] | Distributed state management | [D1](01-distributed-systems.md#d1-distributed-state-management) | Competing conditional updates |
| [ ] | Consistency models | [D2](01-distributed-systems.md#d2-consistency-models) | Classified histories and isolation anomaly |
| [ ] | Consensus algorithms | [D3](01-distributed-systems.md#d3-consensus-algorithms) | Failure trace in a consensus simulator |
| [ ] | Distributed transactions | [D4](01-distributed-systems.md#d4-distributed-transactions) | Outbox and unknown remote outcome |
| [ ] | Event sourcing and CQRS | [D5](01-distributed-systems.md#d5-event-sourcing-and-cqrs) | Rebuilt versioned projection |
| [ ] | Idempotency and delivery guarantees | [D6](01-distributed-systems.md#d6-idempotency-and-delivery-guarantees) | Duplicate and conflicting submissions |
| [ ] | Replication and partitioning | [D7](01-distributed-systems.md#d7-replication-and-partitioning) | Replica-lag and hot-partition experiment |
| [ ] | Fault tolerance | [D8](01-distributed-systems.md#d8-fault-tolerance) | Failure matrix and restored backup |
| [ ] | Distributed locking | [D9](01-distributed-systems.md#d9-distributed-locking) | Stale-owner fencing demonstration |
| [ ] | Backpressure and flow control | [D10](01-distributed-systems.md#d10-backpressure-and-flow-control) | Overload and fairness measurements |

## Execution and orchestration engineering

| Complete | Original topic | Lesson | Evidence |
| --- | --- | --- | --- |
| [ ] | Durable execution | [E1](02-execution-and-orchestration.md#e1-durable-execution) | Restart at each persistence boundary |
| [ ] | Workflow engines | [E2](02-execution-and-orchestration.md#e2-workflow-engines) | Engine comparison and decision record |
| [ ] | DAG execution | [E3](02-execution-and-orchestration.md#e3-dag-execution) | Branch failure and safe join |
| [ ] | State machines | [E4](02-execution-and-orchestration.md#e4-state-machines) | Transition table and invalid sequences |
| [ ] | Task scheduling | [E5](02-execution-and-orchestration.md#e5-task-scheduling) | Scheduler comparison on one trace |
| [ ] | Checkpointing and recovery | [E6](02-execution-and-orchestration.md#e6-checkpointing-and-recovery) | Corrupt checkpoint recovery |
| [ ] | Deterministic replay | [E7](02-execution-and-orchestration.md#e7-deterministic-replay) | Replay without external calls |
| [ ] | Event-driven execution | [E8](02-execution-and-orchestration.md#e8-event-driven-execution) | Early, duplicate, and stale events |
| [ ] | Resource allocation | [E9](02-execution-and-orchestration.md#e9-resource-allocation) | Concurrent reservation and release |
| [ ] | Control plane and execution plane | [E10](02-execution-and-orchestration.md#e10-control-plane-and-execution-plane) | Controller restart and stale report |
| [ ] | Execution cancellation and compensation | [E11](02-execution-and-orchestration.md#e11-execution-cancellation-and-compensation) | Cancellation races and failed repair |

## LLM infrastructure engineering

| Complete | Original topic | Lesson | Evidence |
| --- | --- | --- | --- |
| [ ] | Transformer architecture | [L1](03-llm-infrastructure.md#l1-transformer-architecture) | Forward-pass shape trace |
| [ ] | Tokenisation | [L2](03-llm-infrastructure.md#l2-tokenisation) | Multilingual token and context ledger |
| [ ] | Attention mechanisms | [L3](03-llm-infrastructure.md#l3-attention-mechanisms) | Masked attention implementation |
| [ ] | KV caching | [L4](03-llm-infrastructure.md#l4-kv-caching) | Cache estimate and growth experiment |
| [ ] | Continuous batching | [L5](03-llm-infrastructure.md#l5-continuous-batching) | Static and continuous batch comparison |
| [ ] | Model quantisation | [L6](03-llm-infrastructure.md#l6-model-quantisation) | Quality, memory, and latency comparison |
| [ ] | Distributed inference | [L7](03-llm-infrastructure.md#l7-distributed-inference) | Participant failure and client contract |
| [ ] | GPU memory management | [L8](03-llm-infrastructure.md#l8-gpu-memory-management) | Component memory budget |
| [ ] | Inference scheduling | [L9](03-llm-infrastructure.md#l9-inference-scheduling) | Mixed-workload scheduling report |
| [ ] | Request routing | [L10](03-llm-infrastructure.md#l10-request-routing) | Capability-aware fallback |
| [ ] | Model parallelism | [L11](03-llm-infrastructure.md#l11-model-parallelism) | Partitioned computation and communication estimate |
| [ ] | Inference economics | [L12](03-llm-infrastructure.md#l12-inference-economics) | Cost per accepted outcome |

## Agentic engineering

| Complete | Original topic | Lesson | Evidence |
| --- | --- | --- | --- |
| [ ] | Agent execution loops | [A1](04-agentic-engineering.md#a1-agent-execution-loops) | Controlled loop and exit reasons |
| [ ] | Context engineering | [A2](04-agentic-engineering.md#a2-context-engineering) | Context-strategy comparison |
| [ ] | Tool calling | [A3](04-agentic-engineering.md#a3-tool-calling) | Validated, scoped tool gateway |
| [ ] | Structured outputs | [A4](04-agentic-engineering.md#a4-structured-outputs) | Structural and semantic rejection cases |
| [ ] | Planning and reasoning | [A5](04-agentic-engineering.md#a5-planning-and-reasoning) | Replanning against a fixed baseline |
| [ ] | Agent memory | [A6](04-agentic-engineering.md#a6-agent-memory) | Staleness, correction, and user isolation |
| [ ] | Context compaction | [A7](04-agentic-engineering.md#a7-context-compaction) | Constraint-preserving resumed execution |
| [ ] | Retrieval-augmented generation | [A8](04-agentic-engineering.md#a8-retrieval-augmented-generation) | Retrieval and answer evaluation |
| [ ] | Agent harness engineering | [A9](04-agentic-engineering.md#a9-agent-harness-engineering) | Adapter swap and recorded replay |
| [ ] | Multi-agent coordination | [A10](04-agentic-engineering.md#a10-multi-agent-coordination) | Baseline comparison and conflict handling |
| [ ] | Agent evaluation | [A11](04-agentic-engineering.md#a11-agent-evaluation) | Held-out repeated-run report |
| [ ] | Human-in-the-loop systems | [A12](04-agentic-engineering.md#a12-human-in-the-loop-systems) | Revision-bound approval race |
| [ ] | Model Context Protocol (MCP) | [A13](04-agentic-engineering.md#a13-model-context-protocol) | Versioned server and client contract |

## Autonomous systems engineering

| Complete | Original topic | Lesson | Evidence |
| --- | --- | --- | --- |
| [ ] | Autonomous execution environments | [U1](05-autonomous-systems.md#u1-autonomous-execution-environments) | Recreated workspace and retained artifacts |
| [ ] | Sandboxing and isolation | [U2](05-autonomous-systems.md#u2-sandboxing-and-isolation) | Benign boundary probes |
| [ ] | Capability-based security | [U3](05-autonomous-systems.md#u3-capability-based-security) | Scoped authority and attenuation tests |
| [ ] | Permission management | [U4](05-autonomous-systems.md#u4-permission-management) | Enforced permission matrix |
| [ ] | Credential management | [U5](05-autonomous-systems.md#u5-credential-management) | Fake-secret leak and refresh tests |
| [ ] | Persistent execution state | [U6](05-autonomous-systems.md#u6-persistent-execution-state) | Reconstruction without transcript |
| [ ] | Execution budgets | [U7](05-autonomous-systems.md#u7-execution-budgets) | Atomic hierarchical accounting |
| [ ] | Goal decomposition | [U8](05-autonomous-systems.md#u8-goal-decomposition) | Bounded subgoal contracts |
| [ ] | Outcome verification | [U9](05-autonomous-systems.md#u9-outcome-verification) | Independent artifact verification |
| [ ] | Feedback loops | [U10](05-autonomous-systems.md#u10-feedback-loops) | Delayed-feedback experiment |
| [ ] | Self-correction | [U11](05-autonomous-systems.md#u11-self-correction) | Bounded diagnosis and repair |
| [ ] | Rollback and recovery | [U12](05-autonomous-systems.md#u12-rollback-and-recovery) | Verified restoration and compensation |
| [ ] | Policy enforcement | [U13](05-autonomous-systems.md#u13-policy-enforcement) | Policy-version and bypass tests |
| [ ] | Auditability | [U14](05-autonomous-systems.md#u14-auditability) | Independent run reconstruction |
| [ ] | Control theory fundamentals | [U15](05-autonomous-systems.md#u15-control-theory-fundamentals) | Queue controller and stability explanation |

## Progress record template

Copy this record for each lesson into your own study log:

```text
Lesson:
Date studied:
Readiness score before and after:
Mechanism in my own words:
Invariant or prediction:
Failure injected:
Observed result:
Evidence path and environment version:
Assumption that limits the result:
Unresolved question:
Next-day recall:
One-week recall:
Application to my work:
```

## Module and project gates

- [ ] Foundations diagnostic completed; relevant gaps addressed.
- [ ] Part 1 exam and persistent-work milestone passed.
- [ ] Part 2 exam and durable-workflow milestone passed.
- [ ] Part 3 exam and inference report completed.
- [ ] Part 4 exam and agent evaluation completed.
- [ ] Part 5 exam and authority/verification milestone passed.
- [ ] Integrated failure campaign completed with remaining limits recorded.
- [ ] Final rubric and oral defense completed.
- [ ] A new engineer can reproduce a successful, failed, and recovered run from the project instructions.
