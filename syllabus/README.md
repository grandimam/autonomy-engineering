# Autonomous Systems Engineering Teaching Guide

This is a curriculum for becoming an engineer who can build, operate, and explain reliable autonomous systems. It develops five connected disciplines: distributed systems, execution and orchestration, LLM infrastructure, agentic engineering, and autonomous systems engineering. The destination is the ability to turn an uncertain goal into bounded, recoverable execution with credible evidence of the outcome.

Your technical thesis supplies the direction: as generating software becomes cheaper, executing, coordinating, securing, and verifying autonomous workloads becomes increasingly valuable. Treat this as a career hypothesis to test through your work. The curriculum remains useful wherever persistent state, unreliable dependencies, expensive computation, and consequential actions meet.

The guide assumes that you can already write and debug a small application. It does not assume expertise in distributed systems, machine learning, GPUs, or security. Use the foundations diagnostic to identify the preparation you actually need.

## What you should be able to do

By completion, you should be able to:

1. Specify a system's state, invariants, failure assumptions, and consistency requirements before choosing its components.
2. Build a durable execution service that survives process crashes, duplicate delivery, stale workers, and uncertain external outcomes.
3. Explain how a language model generates tokens and how memory, batching, scheduling, and routing affect serving performance.
4. Build an agent harness that controls tools, context, memory, budgets, and evaluation independently of the model's suggestions.
5. Enforce permissions outside model-generated text, isolate execution, and connect every consequential action to its authority and evidence.
6. Diagnose an incident from persisted history and traces, recover safely, and explain which guarantees remain conditional.
7. Compare your implementation with a production system using measured evidence and explicit tradeoffs.

## Curriculum map

| Part | Teaching guide | Main engineering question | Estimated focused hours |
| --- | --- | --- | --- |
| Preparation | [Foundations and diagnostic](00-foundations.md) | Can I reason about concurrency, persistence, measurement, and basic mathematics? | 0–60, according to diagnostic |
| 1 | [Distributed systems](01-distributed-systems.md) | What remains true when processes disagree or messages fail? | 100–140 |
| 2 | [Execution and orchestration](02-execution-and-orchestration.md) | How does work continue correctly across time and failure? | 110–150 |
| 3 | [LLM infrastructure](03-llm-infrastructure.md) | What does inference consume, and how do we serve it efficiently? | 80–120 |
| 4 | [Agentic engineering](04-agentic-engineering.md) | How do we turn model outputs into useful, controlled action? | 90–130 |
| 5 | [Autonomous systems](05-autonomous-systems.md) | How do we grant bounded autonomy and establish its outcomes? | 100–140 |
| Integration | [Cumulative project](06-cumulative-project.md) | Can the complete system survive realistic failures? | 80–120 beyond module labs |

The five parts contain **61 lessons**, one for every topic in your original syllabus. Five optional foundation lessons bring the total to 66. Hours are planning estimates, including reading, implementation, experiments, and review; they are not promises of mastery. The core path is 560–800 hours, plus up to 60 hours of preparation. Optional research extensions are additional.

At ten focused hours per week, that is roughly 56–86 active study weeks. Allow calendar space for work obligations and topics that require a second pass. A coherent eighteen-month effort is more useful than racing through the names of sixty-one topics.

Supporting guides:

- [Teaching method and study schedule](07-study-method.md): how to run a lesson, read a paper, use AI assistance, and connect study to employment.
- [Assessment and review](08-assessment.md): diagnostic questions, module exams, worked answers, and a final rubric.
- [Primary sources](09-primary-sources.md): a curated reading path, with a specific purpose for each source.
- [Coverage and progress](10-coverage-and-progress.md): all original topics mapped to lessons and evidence.

## Sequence and dependencies

Study Part 1 before Part 2. Once you understand persistent task state and recovery, Part 3 explains the model-serving dependency and Part 4 explains the agent using it. Part 5 joins these pieces into a system that can act within explicit authority.

```mermaid
flowchart TD
    F[Targeted foundations] --> D[Distributed systems]
    D --> E[Execution and orchestration]
    E --> L[LLM infrastructure]
    L --> A[Agentic engineering]
    A --> U[Autonomous systems]
    D --> P[Cumulative project]
    E --> P
    L --> P
    A --> P
    U --> P
    P --> V[Operational review and final assessment]
```

This is an original curriculum dependency diagram. The project grows throughout the course; integration is not postponed until the last week.

Some local reordering is useful. Study state machines before durable execution. Study GPU memory before model parallelism. Introduce permission boundaries when you first add tools, even though their full treatment comes later. Lesson identifiers preserve your original topic grouping; each part gives its recommended internal order.

## How deep to go

Use three levels of depth:

| Level | Evidence of understanding | Expected use |
| --- | --- | --- |
| Explain | Define the mechanism, state its assumptions, and walk through a counterexample. | Every lesson |
| Implement and measure | Build a small version, trigger failure, inspect its state, and compare alternatives. | Every core lab |
| Investigate | Read implementation internals, extend a model, or reproduce a paper's experiment. | Selected specialties |

Your strongest implementation depth should accumulate in distributed state, durable execution, coordination, permission enforcement, and outcome verification. Learn enough inference engineering to reason about memory, latency, throughput, and economics. GPU kernel research and training large models are optional specializations.

You do not need to build a production consensus system or a production inference engine yourself. A small implementation makes the mechanism visible; a production code study reveals the engineering surrounding it. Keep those two claims separate.

## The cumulative project

Build a **bounded autonomous work service**. It accepts a goal, stores an explicit execution plan, dispatches work, invokes a model and tools, waits for approvals when required, checks outcomes, and recovers from interruption.

Use a repository maintenance task as the default workload: inspect a local fixture repository, diagnose a failing check, propose a patch, run verification, and produce a reviewable result. Early stages use deterministic fixtures. Later stages introduce a model behind the same interface. Consequential external effects remain simulated until their authorization and reconciliation mechanisms have been designed.

Start with the existing [Minimal Factory](../implementations/minimal-factory/README.md) and its [walkthrough](../implementations/minimal-factory/walkthrough.md). Its persistence and coordinator are implemented; its execution findings and external effects are simulated. Your exercises extend these mechanics deliberately. The curriculum's proposed features are assignments, not claims about features already present in that code.

The [project specification](06-cumulative-project.md) defines milestones, data contracts, failure cases, and acceptance criteria. You can substitute another domain if you preserve its difficult properties: durable work, external effects, uncertain observations, limited authority, and measurable outcomes.

## Your working environment

Choose one primary implementation language. Python is a convenient default because the existing reconstruction uses it and the inference ecosystem supplies useful libraries. Go is a reasonable alternative for concurrency work if you already know it. Avoid learning several languages at once.

Start with a local database, separate processes, a fake clock, a fault injector, and structured logs. Add PostgreSQL when transaction isolation or competing workers justify it. Add a workflow engine only after you have implemented enough machinery to ask precise questions of it. Pin the versions used in every reproducible experiment.

Most of the curriculum works on a laptop. Use small CPU models or deterministic simulators for initial inference labs. Actual GPU measurements require suitable hardware; simulated throughput is not evidence of GPU performance. A brief GPU experiment can answer a specific question without turning the curriculum into a hardware purchasing project. Record provider costs at the time you run it rather than relying on a fixed price in this guide.

## The evidence you keep

For each lesson, retain a short explanation, an executable experiment or recorded trace, its observed result, and one unresolved question. For each part, retain an architecture decision record and a failure analysis.

An evidence entry should answer:

- What property did I claim, and under which assumptions?
- What experiment could have contradicted it?
- What did I observe, including failures and outliers?
- Which part of the result transfers to another system?

Track completion in [Coverage and progress](10-coverage-and-progress.md). A lesson is complete when you can explain and demonstrate it after a delay, not when you finish reading its source.

## The first study session

1. Complete the diagnostic in [Foundations](00-foundations.md).
2. Run the Minimal Factory happy-path and stale-worker scenarios from its README.
3. Draw the difference between a task, an attempt, an event, and an external effect.
4. Write three invariants that the coordinator must preserve.
5. Begin D1 with the question: **Which state is authoritative, and who is allowed to change it?**

The first useful milestone is an explanation you can defend of why a late worker must not overwrite its replacement. That one problem connects persistence, concurrency, ownership, security, and recovery across the entire curriculum.
