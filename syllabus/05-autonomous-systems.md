# Part 5 Autonomous Systems Engineering

[Curriculum home](README.md) · [Previous part](04-agentic-engineering.md) · [Cumulative project](06-cumulative-project.md)

Autonomy is permission to select and perform actions within an objective, an environment, and a set of limits. Reliable autonomy requires those limits to remain enforceable when the model is wrong, a worker crashes, evidence is incomplete, or the environment changes.

This part treats the system as a whole: execution substrate, authority, state, economics, feedback, verification, and recovery. The practical objective is a service that can continue when justified, stop when necessary, and explain what happened.

**Prerequisites:** Parts 1–4, with particular attention to D9, E11, A11–A12. **Suggested order:** U1–U9, U15, U10–U14. **Main artifact:** an operationally bounded service with a threat model, enforced budgets, independent verification, and an audit trail.

## U1 Autonomous execution environments

**Question.** What environment does a task need, and how is its lifecycle controlled?

An execution environment includes the runtime, filesystem, dependencies, tools, network access, identity, and resource limits available to work. Its construction is part of reproducibility. A successful task on an undocumented developer machine is difficult to reproduce or safely resume elsewhere.

Study environment specifications, immutable images, dependency pinning, startup, workspace creation, artifact import and export, cleanup, warm pools, and reproducibility. Distinguish durable task state from a disposable execution workspace. A workspace can disappear while accepted evidence and task history remain available.

**Lab.** Create a fresh environment for each fixture task. Mount an explicit input snapshot, execute a check, export a content-addressed artifact, and destroy the workspace. Recreate the environment after interruption and resume from durable state.

**Pass when:** the task declares its inputs and runtime version, artifacts remain accessible after cleanup, and one task cannot accidentally inherit another task's writable workspace.

**Design exercise.** Compare a warm pool with fresh startup. Measure latency and identify which state must be reset before reuse. Faster startup is not useful if stale files or credentials cross task boundaries.

## U2 Sandboxing and isolation

**Question.** Which boundaries remain intact if the executing code is buggy or hostile?

Isolation restricts what a workload can observe or affect. Processes, containers, user-space kernels, and virtual machines offer different boundaries and operational costs. A container shares important host-kernel mechanisms; choosing it requires a threat model rather than an assumption of complete isolation.

Study namespaces, cgroups, filesystem mounts, non-root execution, syscall filtering, network policy, process limits, and virtualization. [gVisor](https://gvisor.dev/docs/) and the [Firecracker paper](https://www.usenix.org/conference/nsdi20/presentation/agache) provide two concrete approaches to stronger execution boundaries. Their deployment requirements and tradeoffs differ.

**Lab.** In a disposable test environment, attempt to read a denied fixture file, write outside the workspace, contact a denied local endpoint, and exceed a configured process or memory limit. Use benign probes and synthetic data. Record which layer blocks each operation.

**Pass when:** the allowed resource set is explicit, the probes produce the expected denials, and you can explain residual shared resources and untested threat classes.

**Platform note.** Linux-specific isolation experiments require an appropriate Linux environment. A process running on the host is not equivalent evidence of a sandbox merely because the application calls it one.

## U3 Capability based security

**Question.** How can authority be explicit, limited, and delegated without becoming global?

A capability combines designation of a resource with authority to perform specified operations on it. In practical service designs, a scoped handle or token can represent part of this idea. Security depends on the unforgeability and enforcement of that authority, not on a field named `capability` in model output.

Study least authority, attenuation, delegation, expiry, revocation, audience binding, resource binding, and the confused-deputy problem. Separate identity—who is acting—from authority—what this action is allowed to do. Avoid handing a worker a universal credential when it needs one operation on one resource.

**Lab.** Issue a capability for reading artifact A and proposing a patch to task B. Try another artifact, another task, a broader operation, an expired capability, and delegated authority beyond the parent's scope. Enforce checks in the service receiving the request.

**Pass when:** a child cannot amplify its parent's authority, possession of one handle does not unlock unrelated resources, and revocation behavior is documented under caching and in-flight requests.

**Project connection.** Bind a worker's tools to task and attempt context supplied by the trusted coordinator, not identifiers supplied solely by the model.

## U4 Permission management

**Question.** How does policy become an enforced decision at the moment of action?

Permissions combine actor, action, resource, context, and constraints. Role-based rules can be useful, but many autonomous actions also depend on task scope, artifact revision, approval, time, and budget. Policy decisions need enforcement points that cannot be bypassed by selecting a different tool path.

Study RBAC, ABAC, capabilities, policy decision and enforcement points, default denial, approval binding, time-of-check/time-of-use races, revocation, and emergency shutdown. Keep mandatory checks outside model-generated instructions.

**Lab.** Define a permission matrix for reading, proposing, applying, publishing, and deleting. Test every allowed and denied cell against the actual tool interface. Change a resource between authorization and execution, then require a revision check or fresh decision. Simulate policy-service unavailability.

**Pass when:** the chosen behavior on policy failure is explicit, authorization is checked at the effect boundary, and the audit record identifies the rule and inputs used.

**Reasoning exercise.** An approval is valid for patch hash H on revision R. Explain why a semantically similar patch H2 or a new target revision R2 may require a new decision even if the model describes it as the same task.

## U5 Credential management

**Question.** How can execution authenticate without receiving unnecessary long-lived secrets?

Credentials prove or convey authority. Prefer short-lived, narrowly scoped credentials and brokered operations where appropriate. The agent often needs the result of an authenticated operation, not the underlying secret. Avoid placing credentials in prompts, artifacts, logs, or general-purpose environment dumps.

Study workload identity, secret delivery, token audience, expiry, rotation, revocation, credential brokers, transport security, and redaction. [SPIFFE's overview](https://spiffe.io/docs/latest/spiffe-about/overview/) introduces workload identity; identity still needs an authorization policy for the requested resource.

**Lab.** Use fake secrets to test accidental propagation through exceptions, subprocess environments, logs, and tool output. Implement a broker that gives a task only the required operation or short-lived scope. Expire a credential during execution and test bounded refresh. Revoke the task's authority and ensure refresh does not restore it.

**Pass when:** ordinary model context contains no raw secret, logs can be inspected safely, and refresh respects current permission rather than only prior possession.

**Project connection.** Persist credential references and identity metadata, not live secret values, in task checkpoints.

## U6 Persistent execution state

**Question.** What must survive for another process to continue safely and explain past work?

Persist the goal, constraints, workflow version, accepted plan, attempts, action identities, observations, approvals, budget reservations, artifacts, and verification decisions. A transcript alone is too ambiguous to serve as the authoritative execution record.

Distinguish intent, attempted execution, reported result, and verified outcome. Preserve uncertainty: an action may have been requested and may have succeeded remotely while its local outcome remains unknown. State recovery must not turn that into permission to issue an unrelated duplicate.

**Study in depth:** durable identities; schema evolution; transactional boundaries; content-addressed artifacts; referential integrity; retention; tombstones; provenance; restore; reconciliation.

**Lab.** Shut down every process after an action request but before its result is recorded. Start a new coordinator with no conversational history. Require it to reconstruct the task, determine what is uncertain, and take the correct reconciliation path. Then restore an older backup and repeat.

**Pass when:** continuation depends on explicit durable facts, and backup restoration cannot silently erase knowledge of possibly executed external effects without a reconciliation procedure.

## U7 Execution budgets

**Question.** How does the system limit consumption when work expands, retries, or runs concurrently?

Budgets can constrain tokens, money, tool calls, elapsed time, active workers, and retries. Some are cumulative usage limits; others are instantaneous capacity limits. A prompt asking an agent to be economical does not enforce either kind.

Use atomic reservations before admitting work. Settle reservations against measured usage and account for delayed or uncertain billing. Parent and child tasks share a defined budget relationship; decomposition must not create new spending authority. A hard monetary ceiling requires bounded per-action exposure or a conservative reserve, not merely retrospective accounting.

**Lab.** Give two concurrent children access to one remaining budget. Reproduce overspending with read-then-write accounting, then repair it with atomic reservation. Crash after reservation and after external consumption. Introduce usage reported late and keep an explicit uncertainty reserve.

**Pass when:** admitted worst-case exposure stays within the defined bound, duplicate settlement is harmless, and cancellation does not release a reservation for a call that may still incur cost.

**Worked example.** A task has 100 units left. Two children each require a 70-unit reservation. Exactly one may be admitted under a hard shared limit. Letting both observe “100 remaining” before writing is a race.

## U8 Goal decomposition

**Question.** How can a broad objective become bounded work with testable completion criteria?

A goal states a desired outcome. A task states a bounded unit of work. An action changes or observes the environment. Decomposition should expose dependencies, uncertainty, required authority, and verification rather than simply generate a longer checklist.

Study goal contracts, success predicates, non-goals, assumptions, subgoal dependencies, allocation of budgets, ownership, escalation, and termination. Define what evidence can establish completion and what would show that the task is infeasible or requires clarification.

**Lab.** Decompose “repair this failing repository check” into investigation, reproduction, proposed change, verification, and review. Add an ambiguous failure with several plausible causes. Require a bounded information-gathering step before committing to a fix. Reject subgoals that exceed the parent's resource or permission envelope.

**Pass when:** every child has inputs, an output contract, a verifier, a budget, and an owner; the parent can determine completion without trusting a collection of optimistic summaries.

**Transfer question.** Which subgoal is valuable because it reduces uncertainty rather than directly modifying the environment? Explain how you would decide whether its cost was justified.

## U9 Outcome verification

**Question.** What evidence establishes that the intended result actually happened?

Verification evaluates the environment against a success criterion. A tool's successful HTTP response can establish receipt while saying little about the business outcome. A passing test suite establishes only the properties that its tests cover. Match the verifier to the claim.

Study deterministic checks, independent observations, acceptance tests, evidence freshness, baseline selection, false positives, false negatives, calibration, and adversarially incomplete evidence. Separate the actor that proposes a change from control of the acceptance criterion. A worker should not be able to redefine success to fit its output.

**Lab.** Create candidate fixes that pass a narrow visible test but violate another required behavior. Keep an independent verification suite and required invariants outside the worker's writable scope. Include an inconclusive result and require a distinct outcome from success or failure.

**Pass when:** success cites concrete evidence tied to the artifact and environment version, insufficient evidence remains visible, and the verifier cannot be silently replaced by the acting agent.

**Project connection.** Record the patch hash, base revision, test environment, check results, and verifier version for every accepted outcome.

## U10 Feedback loops

**Question.** How do observations change future actions without destabilizing the system?

A feedback loop compares a measured outcome with a target and adjusts an action. It contains an observation delay, measurement noise, and a limit on what the action can change. Repeatedly asking a model to improve an answer is only useful feedback if the critique supplies relevant evidence.

Study controlled variables, actuators, disturbances, sampling intervals, delay, saturation, hysteresis, and feedback quality. Separate fast operational loops, such as concurrency control, from slower learning loops, such as changing a prompt after an evaluation cycle.

**Lab.** Control worker concurrency using measured queue delay. Add delayed observations and a dependency slowdown. Observe oscillation under aggressive changes, then add bounded adjustments and hysteresis. Compare against a fixed-concurrency baseline.

**Pass when:** the controller improves the defined objective under tested disturbances, stays within hard limits, and has a safe behavior when measurements disappear.

**Agent exercise.** Give a failed attempt a specific test failure and compare repair with a generic “try again” instruction. Measure whether the new observation changes the relevant behavior.

## U11 Self correction

**Question.** When should the system attempt a repair, change strategy, or stop?

Self-correction needs a detected discrepancy, a diagnosis or new hypothesis, an allowed repair, and another evaluation. Repeating the same action with the same evidence can consume budget without adding information. A model's self-critique is another fallible output unless checked against external evidence.

Study error classification, bounded repair loops, alternative strategies, hypothesis tracking, regression checks, escalation, and termination. Keep earlier evidence even when the plan changes, so the system does not repeatedly rediscover or forget the same failure.

**Lab.** Build three fault classes: a transient tool error, a wrong diagnosis, and an impossible task. Assign retry, re-investigation, and stop/escalation paths. Limit attempts by both count and cost. Add a repair that fixes one test while breaking another and require regression detection.

**Pass when:** different failures lead to different responses, repeated unproductive attempts terminate, and claimed improvement is supported by the verifier.

**Design exercise.** Define the evidence needed to justify another attempt. The decision can be heuristic, but its inputs and budget consequences must remain inspectable.

## U12 Rollback and recovery

**Question.** How does the system regain a valid state after a bad or incomplete action?

Rollback restores an earlier controlled state when the operation supports it. Compensation creates a corrective effect. Recovery restores the ability to continue safely, which may require reconciliation or human intervention. These are different outcomes and should have different status labels.

Study snapshots, reversible operations, staged changes, canaries, compensation, roll-forward repair, restore testing, irreversible actions, and incident procedures. A database restore does not undo a message already sent or a resource created in another service.

**Lab.** Apply a change in a disposable environment, fail verification, and restore the previous artifact. Then simulate an irreversible notification and perform a corrective follow-up. Fail the compensation itself and preserve a state that an operator can understand and resume.

**Pass when:** the record distinguishes local restoration from external repair, identifies unresolved effects, and shows evidence for the recovered state.

**Project connection.** Reuse the cancellation and saga labs from E11, now including permissions, budgets, and verification of the recovery action.

## U13 Policy enforcement

**Question.** How do system rules remain consistent across tools, workers, and policy changes?

Policy defines allowed behavior under context. Enforcement connects that decision to the actual operation. A policy engine can centralize decision logic, but it cannot protect an operation that bypasses its enforcement point. [Open Policy Agent](https://www.openpolicyagent.org/docs) is a useful implementation to study for policy-as-code and decision APIs.

Study policy versions, deterministic inputs, rule testing, conflict resolution, staged rollout, decision logs, cached decisions, emergency rules, and policy-service failure. Some changes should affect new work only; revocation of dangerous authority may need to affect existing work immediately. State the distinction explicitly.

**Lab.** Implement rules for approved artifact hashes, permitted destinations, maximum action cost, and allowed hours in a synthetic environment. Change a rule while work is running. Test both policy evaluation and the actual tool path, including an attempted bypass through another tool.

**Pass when:** equivalent operations receive equivalent enforcement, decisions can be reproduced from versioned inputs, and an unavailable or stale policy source has a defined behavior.

## U14 Auditability

**Question.** Can another person reconstruct who authorized an action, what happened, and why the result was accepted?

An audit trail links goal, task, attempt, action, actor, authority, policy decision, evidence, and outcome. Operational telemetry helps diagnose timing and failure; audit records establish accountability and provenance. A trace ID alone does not supply all of that context.

Study correlation IDs, trace propagation, append-oriented records, access control, retention, redaction, artifact hashes, time ordering, and tamper evidence. A hash chain can reveal modification only relative to a trusted anchor; it cannot prevent an attacker with control of the whole log and anchor from rewriting both. [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) supply useful observability concepts.

**Lab.** Given only persisted records, reconstruct a task that retried, waited for approval, used a replacement worker, and failed verification. Identify any missing link. Attempt to modify a record in a controlled copy and test your integrity check.

**Pass when:** the reconstruction distinguishes observation from inference, includes relevant policy and artifact versions, and does not expose credentials or unnecessary sensitive content.

## U15 Control theory fundamentals

**Question.** What makes a feedback-controlled system converge, oscillate, or become unstable?

Learn state, input, output, disturbance, equilibrium, stability, transient response, gain, delay, and saturation. Begin with discrete-time models because software controllers act at intervals. Observability concerns whether internal state can be inferred from outputs; controllability concerns whether inputs can move the system through the needed states.

Use [Feedback Systems by Åström and Murray](https://fbsbook.org/) for selected introductory material. Study proportional and integral control conceptually before attempting a full controller. Integral action can remove steady-state error but can also accumulate while an actuator is saturated, requiring anti-windup handling.

**Lab.** Model a queue as `q[t+1] = max(0, q[t] + arrivals[t] - completions[t])`. Let a controller adjust a bounded worker count. Introduce startup delay, noisy measurements, and a maximum capacity. Compare conservative and aggressive gains, then inspect settling time and oscillation.

**Pass when:** you can explain a controller's behavior from the model and measurements, and state where the model is too simple to justify a production guarantee.

**Boundary of the analogy.** An LLM choosing actions in an open-ended environment is not automatically a classical controller with a known stable plant. Use control theory to reason about measurable loops, delays, and bounded actuators; do not claim a stability proof from a feedback-shaped diagram.

## Part 5 integration and assessment

Run a complete task under a scoped capability and shared budget in an isolated environment. Revoke authority midway, inject an uncertain tool outcome, restart the coordinator, and demand independent outcome verification. Reconstruct the run from durable records.

Submit the threat model, permission matrix, budget accounting, verification contract, and recovery runbook. Take the [Part 5 exam](08-assessment.md#part-5-exam), then complete the final failure campaign in the cumulative project.
