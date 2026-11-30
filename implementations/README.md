# Implementations

Implementations make the handbook executable: small programs that expose one mechanism clearly and test how it behaves under failure.

## Available now

| Implementation | What you can run |
| --- | --- |
| [Minimal Factory](minimal-factory/README.md) | A SQLite task tracker, configurable workflows, an orchestrator with dispatch and subscriptions, and a simulated execution unit. |

Start with the [walkthrough](minimal-factory/walkthrough.md) to create a task, advance it across separate processes, deliver review and deployment events, and recover an interrupted execution. The demos and tests exercise duplicate inputs, stale workers, early events, invalid transitions, and retry limits.

The [Performance Factory reconstruction](../case-studies/openai-performance-factory/reconstruction.md) explains the design. Agent findings and external actions are fixtures; the persistence and coordination mechanisms are implemented and tested locally.

## First milestone and next steps

The initial coordinator implements deduplicated inputs, pinned workflow definitions, durable claims, validated worker proposals, event subscriptions, and crash recovery. Its ownership checks protect local task state; they do not make external effects transactional or fence an unrelated service.

Real evidence evaluation, live tool integrations, feedback-generated follow-up work, wait deadlines, and additional review cycles remain extensions. Use the [cumulative project](../syllabus/06-cumulative-project.md) to develop those capabilities incrementally.

## Definition of done

An implementation must have a runnable README, pinned or declared dependencies, executable code, automated checks, and repeatable failure demonstrations. Show duplicate delivery, worker crashes, stale results, invalid transitions, and retry exhaustion where applicable. Distinguish simulated behavior from real integrations and document known limitations.

The longer-term application is a [mission](../missions/README.md). The local coordinator is a teaching implementation, not a claim of production readiness.
