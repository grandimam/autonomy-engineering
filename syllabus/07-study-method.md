# Teaching Method and Study Schedule

[Curriculum home](README.md)

Use a repeated cycle of explanation, prediction, implementation, failure, and review. The central learning habit is to predict a system's behavior before running it and then explain any disagreement between your prediction and the evidence.

## A complete lesson cycle

1. **Recall.** Spend ten minutes reconstructing the previous lesson without notes. Draw its mechanism and state its most important assumption.
2. **Frame.** Write the current lesson's engineering question and a concrete failure it should help you handle.
3. **Read.** Read the teaching explanation and one assigned source section. Define unfamiliar terms in your own words.
4. **Predict.** Write the expected outcomes of the lab, including what should happen at each failure boundary.
5. **Build.** Implement the smallest experiment that can distinguish your explanations. Keep deterministic fixtures until model behavior is relevant.
6. **Break.** Inject the specified failure, retain the trace, and compare it with your prediction.
7. **Explain.** Produce a one-page account of the mechanism, assumptions, observation, and remaining uncertainty.
8. **Retrieve.** Answer the mastery question the next day and again a week later. Reopen the source only after attempting the answer.

A lesson may require several sessions. Stop at a reproducible state and leave a clear next experiment; do not force a difficult lesson into an arbitrary evening.

## A ten hour study week

| Activity | Time | Expected artifact |
| --- | --- | --- |
| Reading and explanation | 2 hours | Notes with definitions and assumptions |
| Implementation and experiment | 4 hours | Reproducible lab or extension |
| Failure analysis and measurement | 2 hours | Trace, table, or plot with interpretation |
| Recall and synthesis | 1 hour | Answers without notes |
| Project integration and planning | 1 hour | Small project improvement and next question |

Shift time toward the lab when you already understand the theory. Shift time toward the explanation when you can make a framework run but cannot explain its guarantees.

## A reference schedule

This is an example for a working engineer studying about ten focused hours a week. It allocates 68 core weeks, within the estimate in the curriculum home. Add zero to six preparation weeks according to your diagnostic. Module review and local project integration are included in each block; the final block covers integration work beyond the individual labs.

| Core weeks | Focus | Evidence required before advancing |
| --- | --- | --- |
| 1–3 | D1, D6, D9: state, idempotency, ownership | Duplicate and stale-worker counterexamples with repairs |
| 4–6 | D2, D7, D3: consistency, replication, consensus | Histories classified correctly; consensus trace |
| 7–9 | D4, D5: transactions, event sourcing, CQRS | Outbox experiment and rebuilt projection |
| 10–12 | D8, D10 and Part 1 review | Recovery and overload report; distributed-state exam |
| 13–16 | E4, E1, E2, E6: state machines and durability | Restartable workflow with documented crash boundaries |
| 17–20 | E7, E8, E3: replay, events, DAGs | Recorded-history replay and early-event recovery |
| 21–23 | E5, E9, E10: scheduling and planes | Fairness experiment and component ownership diagram |
| 24–25 | E11 and Part 2 review | Cancellation and failed-compensation incident |
| 26–28 | L2, L1, L3: tokenisation and transformers | Tiny attention implementation and shape explanation |
| 29–32 | L4, L8, L6, L5: memory and batching | Memory budget and batching comparison |
| 33–35 | L9, L10, L11, L7, L12 and review | Serving report with cost per accepted outcome |
| 36–39 | A1–A5: loop, context, tools, schemas, planning | Controlled agent with a fixed-plan baseline |
| 40–43 | A6–A9: memory, compaction, retrieval, harness | Context-loss and retrieval evaluation |
| 44–46 | A10–A13 and Part 4 review | Coordination comparison, approval race, MCP contract |
| 47–50 | U1–U5: environment and authority | Threat model and enforced permission boundaries |
| 51–54 | U6–U9: persistence, budgets, goals, verification | Restartable bounded execution and independent verifier |
| 55–58 | U15, U10–U14 and Part 5 review | Stable controller experiment and audit reconstruction |
| 59–62 | Integrated service and failure campaign | Full milestone acceptance matrix |
| 63–66 | Operational experiments and repair | Incident report, regression cases, repeatable benchmark |
| 67–68 | Final assessment and portfolio | Defensible architecture and evidence package |

If a block exceeds its estimate, shrink the implementation's surface area before sacrificing its failure cases. A correct two-state workflow teaches more than an elaborate interface around an unreliable core.

## Reading a paper

Use three passes. First identify the problem, assumptions, mechanism, and headline evidence. Second work through one concrete execution or figure. Third examine the limitation most relevant to your lab.

Write a paper note containing:

- The problem and what earlier approach made it difficult.
- The failure and workload assumptions.
- The proposed mechanism in one diagram or short execution trace.
- The property the authors establish, and whether the evidence is a proof, benchmark, case study, or observation.
- One result whose conditions you would need to reproduce.
- One implication for your own system and one claim the paper does not establish.

Do not copy a paper's benchmark gain into a prediction for different hardware, models, or traffic. A historic production design is evidence of a design under its published conditions, not a complete account of a service today.

## Reading production code

Begin at a boundary: receiving a request, committing state, claiming work, allocating memory, or checking a permission. Trace one operation through its happy path and one failure path. Find the test that captures the intended invariant.

Record the version or commit, entry point, authoritative state, concurrency mechanism, error handling, and operational metric. Compare these with your small implementation. Ask what the production code handles that your experiment intentionally omitted.

For the existing repository, follow `Orchestrator.run_once`, the tracker transaction, and the `ExecutionUnit` interface. Use the [walkthrough](../implementations/minimal-factory/walkthrough.md) to connect the code to observed state.

## Using an AI tutor

Use AI assistance to vary examples, challenge a proposed invariant, explain unfamiliar notation, and review an experiment. Retain ownership of the prediction and the result.

A useful tutoring prompt is:

> Teach lesson D9 using a paused worker and an expired lease. First ask me to predict the failure. Give hints one at a time. After I propose a repair, challenge the assumptions at the resource receiving the write. Finish with a different example that tests transfer.

For implementation, ask for a review of your state transitions or test design before asking for a complete solution. If generated code is used, explain it without looking, alter one assumption, and predict which test should fail. Fluent explanation from a model is not evidence that either you or the implementation has established correctness.

For oral assessment, ask for concrete counterexamples and require explanations of observable actions, evidence, and assumptions. You do not need a model's private reasoning trace to evaluate its output or the system around it.

## Connecting study to employment

Use ordinary engineering work as a source of questions. A queue backlog becomes a D10 and E5 exercise. A duplicate webhook becomes D6 and E8. A slow model endpoint becomes L4, L5, and L9. A permission incident becomes U3, U4, and U13.

Prefer a small improvement that your team can measure: fewer duplicate effects, a clearer recovery procedure, bounded retries, a reproducible performance comparison, or better evidence for release decisions. Record the mechanism and the measured result. Keep employer data and unpublished architecture within their authorized environment; use synthetic examples for a public portfolio.

During a quarterly review, choose one practical specialization based on the problems you are repeatedly trusted to solve. Possible directions include durable workflow platforms, agent runtimes, inference serving, or execution security. These are directions for further depth rather than guaranteed job titles or career outcomes.

## Learning adjacent subjects on demand

| Trigger in your work | Study next | Stop when |
| --- | --- | --- |
| You cannot explain a race. | Concurrency and memory models | You can reproduce and eliminate the relevant race. |
| A scheduler becomes slow. | Indexes and query planning | You can identify and remove the measured bottleneck. |
| GPU utilization is low. | Profiling and memory bandwidth | You can attribute time and memory movement correctly. |
| A permission check is insufficient. | Identity, capabilities, and threat modeling | The required boundary is explicit and tested. |
| A controller oscillates. | Discrete-time dynamics and stability | You can explain and reduce the oscillation. |
| Evaluation results are inconclusive. | Experimental design and statistics | The comparison has a defensible interpretation. |

## Review and adjustment

At the end of each month, demonstrate one mechanism from memory, rerun one failure experiment, and revise one earlier explanation. At the end of each part, take its exam before reviewing the answer guide.

If you repeatedly fail the same assessment, identify the missing prerequisite. If you can already demonstrate a lesson convincingly, retain the evidence and move on. Progress should follow evidence of understanding, not equal time spent on every heading.
