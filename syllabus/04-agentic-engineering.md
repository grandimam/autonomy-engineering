# Part 4 Agentic Engineering

[Curriculum home](README.md) · [Previous part](03-llm-infrastructure.md) · [Next part](05-autonomous-systems.md)

An agentic application uses model outputs to choose or shape actions in an environment. Its reliability depends on the harness around the model: what information it receives, which actions are possible, how results are interpreted, and how the application decides to continue or stop.

Keep three concepts distinct: a model produces outputs, an agent loop chooses actions using those outputs, and the surrounding execution system grants authority and preserves state. A confident answer does not acquire additional permissions.

**Prerequisites:** E1, E4, E7–E11 and L1–L4, L12. **Suggested order:** A1–A13, with an early introduction to U3–U4 when adding tools. **Main artifact:** a tool-using agent with durable state, evaluated context strategies, and bounded actions.

## A1 Agent execution loops

**Question.** What happens between receiving a goal and deciding the work is finished?

A basic loop constructs context, obtains a model output, validates it, selects an allowed action, executes that action, records the observation, and decides whether to continue. The stopping rule belongs to the application contract. It may involve verified success, an exhausted budget, a dependency wait, or a need for human judgment.

The [ReAct paper](https://arxiv.org/abs/2210.03629) is a historical example of interleaving model-directed reasoning and action. In an engineering harness, observable actions and their evidence are the reliable basis for debugging; a model's explanation is not proof that its claim is true.

**Study in depth:** loop state; action schemas; observations; stopping conditions; retries; repeated-action detection; step limits; environment feedback; fixed workflows versus adaptive choice.

**Lab.** Build the smallest loop with two read tools and one controlled local write tool. Use a scripted model adapter first, then a real model if available. Inject invalid actions, repetitive actions, missing observations, and a claimed success that the environment contradicts.

**Pass when:** every exit has a recorded reason, invalid actions never reach a tool, and success requires the relevant external evidence.

## A2 Context engineering

**Question.** What information does the model need for its next decision?

Context engineering is the design of a request's information: objective, constraints, current state, tool contracts, selected evidence, and relevant history. More context can add noise, contradictions, latency, and cost. The right question is whether the necessary decision information is present and interpretable.

Separate trusted instructions from untrusted material such as retrieved pages, logs, repository comments, and tool output. Label provenance and authority. A useful document may contain hostile instructions; its content does not become a system instruction merely because it was retrieved.

**Study in depth:** context budgets; message roles; tool descriptions; evidence selection; recency; ordering; provenance; instruction hierarchy; distractors; prompt injection; stable templates; versioning.

**Lab.** Create tasks whose answers depend on a few specific facts. Compare full history, recent history, and structured state plus selected evidence. Insert contradictory and malicious text into a retrieved document. Measure task success, constraint retention, tokens, and unauthorized action attempts.

**Pass when:** your context strategy has evidence of usefulness, and enforcement outside the prompt prevents a document from granting new authority.

**Project connection.** Build each request from persisted task state. Do not make the conversation transcript the only place where a deadline, permission, or accepted decision exists.

## A3 Tool calling

**Question.** How does a model-selected operation become a valid and authorized application action?

A tool call is a proposed invocation with a name and arguments. The application must validate syntax, semantics, scope, authority, and preconditions before execution. A tool description helps selection but is not an access-control mechanism.

Design tools around meaningful operations. Prefer a narrow resource operation when the workload has a narrow need. Separate reads from writes and distinguish logical action IDs from invocation attempts. Return structured observations that preserve uncertainty rather than converting every failure into a generic string.

**Study in depth:** schemas; argument validation; path and resource normalization; timeouts; cancellation; idempotency; output limits; capability scope; error taxonomy; secret handling; side-effect classification.

**Lab.** Implement `read_artifact`, `run_check`, and `propose_patch` for a fixture repository. Try invalid paths, oversized outputs, repeated requests, stale revisions, and an unknown remote result. Require explicit classifications for rejection, transient failure, and uncertain completion.

**Pass when:** unauthorized arguments are rejected before execution and every effect can be tied to a stable action identity and accepted request.

**Design exercise.** Explain what additional authority a general shell tool grants compared with these narrow operations and which isolation controls would be needed to support it.

## A4 Structured outputs

**Question.** Which properties can a schema establish, and which require further checks?

A structured-output contract can make parsing predictable. It can constrain fields, types, enums, and shape. It does not prove that a diagnosis is true, that a cited source supports a claim, or that an action is permitted. Provider-supported schema subsets can differ, so validate the selected interface as well as the application's own schema.

Study syntax validation, schema validation, semantic validation, cross-field invariants, discriminated unions, optional and nullable values, unknown fields, refusal handling, partial streams, and schema evolution. Use [JSON Schema's object reference](https://json-schema.org/understanding-json-schema/reference/object) to understand required properties and additional-property behavior.

**Lab.** Define a decision object with separate variants for action, wait, completion, and escalation. Validate a corpus containing malformed JSON, valid but unauthorized actions, inconsistent fields, missing evidence, and truncated streaming output. Keep bounded repair attempts separate from execution attempts.

**Pass when:** a well-formed false claim is still rejected by the relevant semantic or evidence check, and partial output cannot trigger an action before it is complete and validated.

## A5 Planning and reasoning

**Question.** When does an explicit plan help, and when should it change?

A useful plan describes subgoals, dependencies, preconditions, expected observations, and completion criteria. It is a revisable hypothesis about how to reach the goal. A polished sequence of steps can still rest on a false assumption or omit a required authority boundary.

Study fixed plans, plan-and-execute loops, reactive execution, hierarchical decomposition, search, replanning, uncertainty reduction, and stopping criteria. Evaluate plans through executable consequences and evidence. You do not need access to a model's hidden reasoning to inspect its proposed actions, assumptions, or results.

**Lab.** Compare a fixed workflow with a model-generated plan on tasks with an unexpected dependency failure. Require each planned step to identify its inputs, expected output, permission needs, and verifier. Introduce contradictory evidence halfway through and measure whether the system revises the relevant assumption.

**Pass when:** replanning is bounded, preserves completed work and user constraints, and improves an evaluated outcome over a simpler baseline.

**Counterexample.** A plan that says “deploy, then ask for approval” is structurally invalid if approval is a precondition. Natural-language plausibility must not override the execution contract.

## A6 Agent memory

**Question.** What should persist between decisions or tasks, and under what conditions should it be recalled?

Separate working state for the current task, episodic records of past events, semantic knowledge, and procedural guidance. They have different owners, lifetimes, trust levels, and update rules. A database row or vector is not useful memory unless the system knows when it is relevant and whether it remains valid.

Study memory schemas, provenance, confidence, expiration, corrections, access boundaries, retrieval, conflicting memories, and contamination. Store a claim with its evidence and scope rather than turning a model-generated summary into an unquestioned fact.

**Lab.** Give the agent a record of a previous task, then change an environmental fact. Compare unqualified memory with versioned and expiring memory. Include two users with similar tasks and require isolation. Correct an earlier false observation and verify that future retrieval uses the correction.

**Pass when:** memory helps a measured task class without crossing user boundaries or persisting disproven facts as current truth.

**Project connection.** Distinguish the durable task database, which defines execution state, from optional learned memory, which supplies fallible context for decisions.

## A7 Context compaction

**Question.** How can execution continue when the full history no longer fits?

Compaction creates a smaller representation of history. It is lossy unless all required information is preserved elsewhere. Preserve the objective, constraints, accepted decisions, evidence references, unresolved questions, active work, pending effects, permissions, and remaining budgets in durable structured state.

A summary can help orient the next model call. It must not redefine authority or erase the uncertainty surrounding an unacknowledged action. Compaction also differs from database history retention: you can remove text from a prompt while retaining the original evidence in storage.

**Study in depth:** rolling summaries; structured checkpoints; retrieval of earlier evidence; provenance; contradiction handling; summary drift; information loss; restart boundaries; token allocation.

**Lab.** Run a long task with important constraints introduced early. Compact at several points and resume with a fresh model context. Compare final behavior with an uncompacted baseline. Include a pending approval and an external effect whose outcome is unknown.

**Pass when:** the compacted run preserves constraints and uncertainty, can retrieve original evidence, and does not repeat a completed action because its narrative history was shortened.

## A8 Retrieval augmented generation

**Question.** How can relevant external evidence be selected and used accurately?

Retrieval-augmented generation supplies external material to a model at inference time. Retrieval and generation have distinct failure modes: the right evidence may never be retrieved, or it may be retrieved and then misused. The original [RAG paper](https://arxiv.org/abs/2005.11401) combines learned generation with non-parametric retrieval; a production retrieval pipeline also needs ingestion, permissions, freshness, and evaluation.

Study chunking, lexical search, dense embeddings, hybrid retrieval, reranking, query rewriting, metadata filters, source authority, versioning, and citation verification. Apply access controls before content reaches the model, and recheck resource authority when executing actions derived from it.

**Lab.** Build a small corpus with current documents, superseded documents, near-duplicates, and unanswerable questions. Label the passages needed for each answer. Compare lexical, dense, and hybrid retrieval where available. Measure retrieval recall separately from answer correctness and citation support.

**Pass when:** missing evidence can produce an explicit “insufficient evidence” outcome, stale material is detectable, and citations refer to supporting passages rather than merely related documents.

**Extension.** Evaluate document-level versus chunk-level splitting so near-duplicate chunks do not leak across development and held-out sets.

## A9 Agent harness engineering

**Question.** Which behavior must remain reliable when the model changes?

The harness owns the loop, tool registry, validation, execution state, context construction, budgets, telemetry, cancellation, and recovery. The model adapter should be replaceable without rewriting authority and persistence rules. A deterministic fixture adapter makes failure cases reproducible.

Study request and result contracts, dependency injection, adapters, tool registries, typed errors, transcript storage, artifact references, replay, version pinning, and lifecycle hooks. Anthropic's [Building effective agents](https://www.anthropic.com/research/building-effective-agents) is a useful historical design discussion; use current interface documentation for actual SDK behavior.

**Lab.** Support a scripted adapter and a live model adapter through the same interface. Replay a recorded interaction with tool execution disabled. Interrupt the agent between a proposed action and an accepted result. Resume using persisted state, then swap the model adapter without changing tool permission enforcement.

**Pass when:** a provider outage or malformed response does not corrupt execution state, and runtime invariants are tested independently of the model's willingness to follow instructions.

**Project connection.** Replace the existing fixture execution unit behind its interface. Add capabilities incrementally, with the scripted adapter remaining the regression baseline.

## A10 Multi agent coordination

**Question.** When does dividing work among agents improve the outcome enough to justify coordination cost?

Multiple agents can specialize, parallelize independent investigations, or challenge a proposal. They also introduce duplicated work, conflicting state, communication overhead, correlated mistakes, and shared budget consumption. Role names alone do not create independent evidence.

Study coordinator-worker structures, blackboards, explicit handoffs, task identity, artifact contracts, ownership, merge conflicts, failure propagation, shared quotas, and independent verification. Separate a reviewer's authority from the worker that produced the artifact.

**Lab.** Compare one agent, one agent with a verification step, and a small team on the same task set. Give each subtask a defined output contract and resource budget. Fail one worker, deliver its result twice, and introduce incompatible conclusions. Measure accepted success, elapsed time, tokens, coordination work, and errors.

**Pass when:** delegation has a demonstrated benefit for a defined task class, conflicting outputs have an explicit resolution policy, and a child cannot exceed the parent's granted authority.

**Decision exercise.** Identify work that can be parallelized without shared writes. Keep sequential dependencies visible instead of manufacturing parallelism around them.

## A11 Agent evaluation

**Question.** How do you know the agent reliably completes the intended task?

Evaluate outcomes, trajectories, and operational constraints. An answer can be correct while the process violated a permission or exceeded a budget. Conversely, a failed task may have been handled correctly by stopping and reporting insufficient evidence.

Study task distributions, development and held-out sets, deterministic verifiers, model-graded judgments, human calibration, repeated runs, confidence intervals, regressions, and contamination. [SWE-bench](https://www.swebench.com/SWE-bench/) is a concrete example of evaluating software changes against an execution harness; it is not a complete measure of every engineering responsibility.

**Lab.** Create at least 30 initial tasks across normal, ambiguous, impossible, and adversarial conditions. Split development and held-out cases before tuning. Record all attempts, run each configuration more than once, and analyze failure categories. Grow the dataset before treating small percentage changes as decisive.

**Pass when:** the report includes accepted success, false-success rate, policy violations, cost, latency, and repeated-run variability. Human or model grading must have a documented rubric and checks against known examples.

**Statistical exercise.** Under independent identical trials with success probability `p`, at least one success in `k` tries has probability `1 - (1-p)^k`; all `k` succeeding has probability `p^k`. Real agent runs can be correlated. Distinguish sampling for one success from reliable repeated performance.

## A12 Human in the loop systems

**Question.** What decision should a person make, and what evidence do they need?

A human intervention should resolve a specific uncertainty or authorize a concrete action. Present the exact artifact, intended effect, destination, cost or scope where relevant, and alternatives. Approval must bind to the object being approved: a changed patch or target can invalidate the original decision.

Study approval identity, authenticated decisions, expiration, revisions, rejection, escalation, timeout, resumability, and revocation. A generic “continue” prompt is weak when the actual effect remains unspecified. Design the waiting state so it consumes no active model loop.

**Lab.** Pause before applying a patch. Record approval for its content hash and target revision. Change the patch while the approval is pending, deliver a late approval, and replay an old one. Require fresh approval when the approved object no longer matches.

**Pass when:** approved scope is concrete, rejection has a useful path, and the system checks approval at the enforcement boundary rather than merely storing a chat message.

**Project connection.** Keep advisory human feedback distinct from authority to execute an external effect.

## A13 Model Context Protocol

**Question.** What does an interoperability protocol standardize, and what remains the host's responsibility?

MCP defines communication between hosts, clients, and servers exposing tools and context. Learn the selected version's request lifecycle, discovery, capability negotiation, resources, prompts, tools, errors, and transport behavior. Use the [official specification](https://modelcontextprotocol.io/specification/latest) and pin the version used in the lab; lifecycle and capability rules can change across revisions.

Protocol compatibility does not establish that a server is trustworthy, that a tool is safe, or that a user authorized a particular action. The host still needs identity, permission checks, data boundaries, validation, and operational limits. Tool annotations and descriptions are metadata, not independent proof of safety.

**Study in depth:** host-client-server roles; JSON-RPC; version compatibility; transport choices; cancellation; pagination; authentication and authorization for the chosen transport; errors; malicious tool output; server identity.

**Lab.** Expose one read tool and one controlled write tool through an MCP server. Connect a client, inspect the negotiated contract, and invoke each operation. Test unsupported capabilities, malformed arguments, timeout, untrusted output, and an unauthorized resource. Use fake credentials in local security tests.

**Pass when:** you can trace a request across the protocol boundary and identify exactly where identity, validation, and permission enforcement occur. Explain which guarantees come from your host rather than MCP itself.

## Part 4 integration and assessment

Run an agent against the fixture repository through the durable workflow. Compare a scripted baseline, a single agent, and one justified coordination variant. Demonstrate compaction, a failed tool call, a rejected action, and a version-bound approval.

Submit the harness contract, context strategy, evaluation dataset, failure taxonomy, and results. Take the [Part 4 exam](08-assessment.md#part-4-exam). The milestone is a system whose behavior you can investigate and constrain even when the model is inconsistent.
