# Primary Sources and Reading Path

[Curriculum home](README.md)

Read to answer the current lesson's question. You do not need to finish every paper or documentation set before starting the labs. The explanations and assignments in this curriculum are an original teaching synthesis; the sources below supply foundational definitions, published mechanisms, and concrete production references.

For a paper, begin with the problem, assumptions, mechanism, and one execution or experiment. For documentation, use the version that matches your lab. Record the version or commit in your experiment notes. Source links were checked while preparing this guide on 1 December 2026; moving documentation URLs should not be treated as version pins.

## Preparation and course reference

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [Operating Systems Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/), Remzi and Andrea Arpaci-Dusseau | F1–F2 | Select concurrency and persistence chapters corresponding to your diagnostic gaps. Explain one race and one crash boundary. |
| [MIT 6.5840 Distributed Systems](https://pdos.csail.mit.edu/6.5840/) | Part 1 extension | Use its lectures, readings, and labs as a deeper university-level path. Choose an assignment matching the mechanism you are studying. |
| [Leslie Lamport's TLA+ resources](https://lamport.azurewebsites.net/tla/tla.html) | D3, E4 extension | Model one small state machine and inspect a counterexample. Keep the model's assumptions explicit. |

## Distributed state and failure

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [Time Clocks and the Ordering of Events in a Distributed System](https://lamport.azurewebsites.net/pubs/time-clocks.pdf), Lamport | D1–D2 | Work through happened-before and logical clocks. Draw two concurrent events and explain why a timestamp alone does not establish causality. |
| [Linearizability A Correctness Condition for Concurrent Objects](https://cs.brown.edu/people/mph/HerlihyW90/p463-herlihy.pdf), Herlihy and Wing | D2 | Study operation histories and the correctness definition. Classify one history from your queue. |
| [Perspectives on the CAP Theorem](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf), Gilbert and Lynch | D2 | Identify the precise consistency, availability, and partition assumptions. Distinguish the theorem from a product-selection slogan. |
| [PostgreSQL Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) | D2, D4 | Compare the documented isolation behavior with your two-session experiment. Record the database version and retry handling. |
| [Impossibility of Distributed Consensus with One Faulty Process](https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf), Fischer, Lynch, and Paterson | D3 | Read the model and theorem before the proof. State what the result assumes and what it does not rule out. |
| [In Search of an Understandable Consensus Algorithm](https://raft.github.io/raft.pdf), Ongaro and Ousterhout | D3 | Study elections, log replication, and safety. Trace a leadership change with an uncommitted suffix. Membership and snapshot details are a second pass. |
| [Sagas](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf), Garcia-Molina and Salem | D4, E11 | Explain how interleaved committed steps and compensating transactions differ from one long atomic transaction. |
| [Event Sourcing Pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing), Microsoft | D5 | Focus on reconstruction, event evolution, query projections, and reasons not to adopt the pattern. |
| [Making Retries Safe with Idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/), AWS Builders' Library | D6 | Identify how client intent, request identity, and retries interact. Apply the reasoning to the remote-effect lab. |
| [Dynamo Amazon's Highly Available Key Value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf), DeCandia and colleagues | D7 | Connect placement, replication, conflict handling, and repair. Keep the historical system distinct from later services. |
| [How to Do Distributed Locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html), Martin Kleppmann | D9 | Read the paused-client and fencing argument. Identify the destination that must reject an old owner. |
| [Handling Overload](https://sre.google/sre-book/handling-overload/), Google SRE | D8, D10, E5 | Study overload responses and their consequences. Apply one mechanism to your load experiment. |

## Durable execution and control

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [Temporal Workflow Execution](https://docs.temporal.io/workflow-execution) | E1–E2, E7 | Study execution identity, replay, commands, and history. Use the selected SDK's versioned guidance when implementing. |
| [Kubernetes Controllers](https://kubernetes.io/docs/concepts/architecture/controller/) | E10, U10 | Follow desired state, observed state, and reconciliation. Explain what makes repeated reconciliation useful. |
| [Minimal Factory](../implementations/minimal-factory/README.md) and [walkthrough](../implementations/minimal-factory/walkthrough.md) | D1, D6, D9, E4, E8 | Trace claims, accepted proposals, subscriptions, and stale-result rejection through code and persisted state. |
| [Performance Factory case study](../case-studies/openai-performance-factory/README.md) | E10, A9, U9 | Separate published source facts from the repository's proposed reconstruction. Identify one mechanism the source leaves unspecified. |

The local case study is a learning companion containing attribution and interpretation; it is not a substitute for the original publication linked within it. The Minimal Factory is original teaching code with simulated execution findings.

## Inference architecture and serving

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani and colleagues | L1, L3 | Follow attention, residual paths, and the original encoder-decoder architecture. Reproduce tensor shapes before studying results. |
| [Hugging Face Tokenizers](https://huggingface.co/docs/tokenizers/index) | L2 | Inspect the tokenisation pipeline and your pinned tokenizer's behavior on the lab corpus. |
| [FlashAttention](https://arxiv.org/abs/2205.14135), Dao and colleagues | L3, L8 | Explain how tiling changes memory traffic. Distinguish exact dense attention from approximations and sparse variants. |
| [PagedAttention](https://arxiv.org/abs/2309.06180), Kwon and colleagues | L4–L5, L8 | Connect cache allocation, fragmentation, sharing, and serving capacity. Treat published gains as workload-specific results. |
| [Orca](https://www.usenix.org/conference/osdi22/presentation/yu), Yu and colleagues | L5, L9 | Study iteration-level scheduling and selective batching. Compare its scheduling unit with a whole-request scheduler. |
| [GPTQ](https://arxiv.org/abs/2210.17323), Frantar and colleagues | L6 | Study the quantisation target and calibration assumptions. Use your own evaluation to establish acceptable quality. |
| [CUDA Unified and System Memory](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/understanding-memory.html), NVIDIA | L8 | Understand memory placement and access on the platform used in your experiment. Follow relevant versioned guide sections for measurement details. |
| [Megatron-LM](https://arxiv.org/abs/1909.08053), Shoeybi and colleagues | L11 | Work through intra-layer partitioning and its communication. The paper's training results do not directly predict inference latency. |
| [vLLM Documentation](https://docs.vllm.ai/en/latest/) | L7, L9–L10 | Inspect serving, distributed execution, features, and benchmarking for your pinned release. Confirm model and hardware support before experiments. |

No particular model, GPU purchase, or provider subscription is required by the curriculum. The required distinction is between measured behavior, an analytical estimate, and a simulation.

## Agent design and evaluation

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [ReAct](https://arxiv.org/abs/2210.03629), Yao and colleagues | A1, A5 | Study the interaction between model decisions and environment observations. Compare with your fixed-workflow baseline. |
| [Retrieval Augmented Generation for Knowledge Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), Lewis and colleagues | A8 | Understand the distinction between parametric model knowledge and retrieved external memory. Then inspect the extra operational needs of your pipeline. |
| [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents), Anthropic | A5, A9–A10 | Study the workflow and agent design patterns as a historical engineering discussion. Evaluate a simpler baseline before adding orchestration complexity. |
| [JSON Schema Object Reference](https://json-schema.org/understanding-json-schema/reference/object) | A4 | Learn object properties, required fields, and additional-property behavior. Identify semantic checks that lie outside schema validation. |
| [SWE-bench Documentation](https://www.swebench.com/SWE-bench/) | A11 | Inspect task construction, execution environments, and the evaluation harness. Identify which dimensions of engineering work are outside that benchmark. |
| [MCP Specification](https://modelcontextprotocol.io/specification/latest) | A13 | Pin a version and study its discovery, request lifecycle, features, and transport contracts. |
| [MCP Authorization specification dated 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) | A13, U4–U5 | Read the authorization requirements for this specific revision. Match implementation guidance to the protocol version used in your lab. |

## Execution security and system control

| Source | Use for | Reading assignment |
| --- | --- | --- |
| [gVisor Documentation](https://gvisor.dev/docs/) | U1–U2 | Follow the security and resource model. Identify the boundary and compatibility costs relevant to your workload. |
| [Firecracker Lightweight Virtualization for Serverless Applications](https://www.usenix.org/conference/nsdi20/presentation/agache), Agache and colleagues | U1–U2 | Study the isolation and efficiency problem and the microVM approach. Compare its assumptions with your environment. |
| [SPIFFE Overview](https://spiffe.io/docs/latest/spiffe-about/overview/) | U5 | Explain workload identity and how it differs from permission to act on a particular resource. |
| [Open Policy Agent Documentation](https://www.openpolicyagent.org/docs) | U4, U13 | Study policy decisions, input data, testing, and integration. Identify the application's enforcement point. |
| [OpenTelemetry Traces](https://opentelemetry.io/docs/concepts/signals/traces/) | U14 | Follow spans and context propagation. Add the authority and provenance records that an operational trace alone does not supply. |
| [Feedback Systems](https://fbsbook.org/), Karl Åström and Richard Murray | U10, U15 | Select introductory modeling, feedback, and stability material. Apply it to the queue controller before pursuing advanced control design. |

## A manageable first reading sequence

Start with the local walkthrough, then the idempotent API article and the fencing discussion. Read the relevant PostgreSQL isolation section while running D2. Move to Raft after you have drawn concrete failure histories. Study Temporal's execution model after building your first restartable workflow.

For inference, begin with tokenisation and a small forward pass, then attention, KV accounting, and batching. For agents, study one controlled loop before adding memory, retrieval, or coordination. For autonomy, let the project's threat model and verification failures determine which security and control references deserve a deeper pass.
