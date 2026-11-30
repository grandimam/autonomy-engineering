# Part 3 LLM Infrastructure Engineering

[Curriculum home](README.md) · [Previous part](02-execution-and-orchestration.md) · [Next part](04-agentic-engineering.md)

A model call is a computation with a memory footprint, a scheduling policy, a latency distribution, and a cost. Understanding those properties lets you design better agent workloads and distinguish application problems from serving problems.

The emphasis is inference. Learn the training objective well enough to understand the model, but large-scale training, optimization research, and custom GPU kernels are optional extensions.

**Prerequisites:** F4–F5, D10, E5, E9. **Suggested order:** L2, L1, L3, L4, L8, L6, L5, L9, L10, L11, L7, L12. **Main artifact:** an inference experiment report connecting quality, latency, throughput, memory, and cost.

## L1 Transformer architecture

**Question.** How does a sequence of token IDs become a distribution over the next token?

A decoder language model maps token IDs to embeddings, processes them through layers of causal attention and feed-forward computation, and produces vocabulary logits. A decoding rule converts logits into the next token. Repeating this operation extends the sequence.

Understand residual connections, normalization, position information, attention projections, feed-forward layers, and output projection. Shapes are your main debugging tool. The original [Transformer paper](https://arxiv.org/abs/1706.03762) describes an encoder-decoder architecture; contemporary decoder-only models adapt that family of mechanisms rather than copying every original component.

**Study in depth:** embeddings; causal masking; autoregressive factorization; logits; softmax; sampling; temperature; top-k and top-p; end-of-sequence tokens; dense and mixture-of-experts layers at a conceptual level. Distinguish a model's architecture from its learned weights and its decoding configuration.

**Lab.** Inspect a small model's configuration and trace one forward pass. Record the shapes of embeddings, attention inputs, hidden states, and logits. Generate a short sequence under greedy and sampled decoding. Account separately for the input processing and successive generation steps.

**Pass when:** you can draw the path from token IDs to output logits, explain why generation is sequential for ordinary autoregressive decoding, and distinguish inference from training.

## L2 Tokenisation

**Question.** What sequence does the model actually receive?

Tokenisation maps text into discrete symbols. A token is not reliably a word, character, or fixed number of bytes. Languages, code, whitespace, identifiers, and Unicode can produce different token counts for similar-looking text. The tokenizer and chat template are part of the model interface.

Study byte-pair encoding, unigram tokenisation, byte fallback, special tokens, normalization, encode/decode behavior, and role delimiters. A context budget must include instructions, tool schemas, retrieved material, conversation history, and output allowance, not only the user's visible sentence. The [Hugging Face Tokenizers documentation](https://huggingface.co/docs/tokenizers/index) is a practical reference for pipeline components.

**Lab.** Tokenise prose, source code, JSON, Arabic text, emoji, and long identifiers with a pinned tokenizer. Compare characters, bytes, and tokens. Inspect round-trip behavior and special-token handling. Build a context ledger that rejects an over-budget request before it reaches the model.

**Pass when:** your counts use the actual tokenizer and prompt format, and you can explain why a fixed “characters per token” approximation is insufficient for enforcement.

**Project connection.** Record token counts separately for system instructions, tools, retrieved evidence, history, and generated output. Use that breakdown when investigating cost or truncation.

## L3 Attention mechanisms

**Question.** How does one position incorporate information from other positions?

Scaled dot-product attention uses queries and keys to compute weights over values:

```text
Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k) + mask) V
```

The mask prevents access to disallowed positions. Multiple heads allow different learned projections. Multi-query and grouped-query attention reduce the number of key/value heads relative to query heads, affecting cache size and serving behavior.

**Study in depth:** query, key, and value shapes; causal masks; stable softmax; head dimensions; positional information; dense attention cost; local or sliding windows. Distinguish the mathematical attention operation from its memory-efficient implementation.

[FlashAttention](https://arxiv.org/abs/2205.14135) studies exact attention with reduced memory traffic through tiling. This does not make ordinary dense attention's pairwise arithmetic generally linear in sequence length; avoiding a fully materialized score matrix is a different improvement.

**Lab.** Implement attention for a tiny sequence and compare it with a reference implementation within a numerical tolerance. Change a future token and verify that earlier outputs remain unchanged under the causal mask. Compare a deliberately incorrect mask to show leakage.

**Pass when:** you can derive the shape of each intermediate tensor, explain the mask, and distinguish arithmetic complexity, memory footprint, and measured runtime.

## L4 KV caching

**Question.** What computation can be reused when generating the next token?

For ordinary autoregressive decoding, prior keys and values can be retained rather than recomputed at each step. The cache grows with the retained sequence and is separate from model weights. Cache availability and layout affect how many requests can run concurrently.

For a decoder with uniform full-attention layers, an approximate unsharded cache payload is:

```text
KV bytes = 2 × layers × sum(retained tokens per sequence)
             × KV heads × head dimension × bytes per element
```

The leading two represents keys and values. Real allocation adds padding, metadata, fragmentation, and implementation overhead; sliding-window or hybrid architectures change the accounting.

**Worked example.** Assume 32 layers, 8 KV heads, head dimension 128, and two-byte cache elements. Each retained token needs 131,072 bytes, or 128 KiB. An 8,192-token sequence needs 1 GiB of cache payload. Sixteen such sequences need 16 GiB before overhead. These are hypothetical architecture inputs.

**Lab.** Generate with and without caching on a small model. Measure runtime and memory as context grows. Then model a paged allocator and compare allocated capacity with live token payload. Read [PagedAttention](https://arxiv.org/abs/2309.06180) for the connection between allocation and serving efficiency.

**Pass when:** you can estimate cache capacity, explain prefix sharing conditions, and state why a prompt cache and a cache of final answers have different semantics.

## L5 Continuous batching

**Question.** How can a server share computation across requests with different lifetimes?

Static batching groups requests before execution. Continuous batching allows the active set to change between generation iterations, replacing finished requests and admitting new ones. Variable prompt and output lengths make this valuable, but batching also creates contention and waiting.

The [Orca paper](https://www.usenix.org/conference/osdi22/presentation/yu) develops iteration-level scheduling for autoregressive serving. Study that scheduling unit before treating “batch size” as a single configuration knob.

**Study in depth:** prefill versus decode; token budgets; active sequences; padding; completion detection; admission; chunked prefill; memory constraints; latency-throughput tradeoffs. Increased throughput may come with worse latency for individual users.

**Lab.** Simulate static and continuous batching on the same trace of arrivals, prompt lengths, and output lengths. Account for prefill work and decode iterations separately. Include one very long request among many short ones. Then compare with an actual server when suitable hardware is available.

**Pass when:** your report includes time to first token, inter-token latency, completion latency, throughput, and rejected requests. Label simulation results as simulations.

**Project connection.** Explain how a fan-out of agent calls changes serving load even if each individual agent is sequential.

## L6 Model quantisation

**Question.** Which numerical representations reduce resource use without unacceptable quality loss?

Quantisation represents values with fewer bits using a scale and, in some formats, a zero point or other metadata. Weight, activation, and KV-cache quantisation affect different memory and compute components. Reduced storage does not guarantee a proportional speedup: hardware support, kernels, dequantisation, and the workload matter.

Study precision and range, symmetric and asymmetric quantisation, per-tensor and per-channel scales, group size, calibration, outliers, and post-training versus quantisation-aware approaches. [GPTQ](https://arxiv.org/abs/2210.17323) is one concrete post-training weight-quantisation method, not a universal quality guarantee for every model or task.

**Lab.** Quantise a small matrix and measure reconstruction error. Compare an available model in two supported precisions using the same task set. Record weight size, peak memory, latency, and task accuracy, including structured-output validity and tool-selection errors where relevant.

**Pass when:** you can explain the quality criterion used, separate representation savings from measured speed, and include metadata and runtime allocations in the memory budget.

**Worked estimate.** Eight billion weights require about 16 GB at two bytes per weight and 4 GB at a theoretical half-byte per weight. Those are decimal raw payload estimates. Quantisation metadata, non-quantised tensors, cache, and working memory add to the total.

## L7 Distributed inference

**Question.** How does inference operate when execution spans several devices or hosts?

Distributed inference introduces placement, communication, health, and failure coordination around model computation. A replicated serving fleet and a model sharded across devices are different designs. Replicas can handle independent requests; a sharded request can depend on all participating devices.

Study worker initialization, rendezvous, collectives, timeouts, model loading, topology, replica health, partial streaming failures, and recovery. A dropped participant can invalidate an in-flight generation. Retrying that generation is also an application decision if partial output has already triggered downstream work.

**Lab.** Trace an actual multi-device inference run when available. Otherwise simulate the stages and communication delays with explicit labels. Fail one participant during generation. Define whether the client receives a partial result, retryable error, or terminal failure, and how the application avoids treating partial output as a committed action.

**Pass when:** you can identify the failure domain of a request, explain the impact of slow communication, and separate replica scaling from intra-request parallelism.

**Production study.** Use a pinned version of the [vLLM documentation](https://docs.vllm.ai/en/latest/) to inspect supported deployment and serving behavior. Verify hardware and model compatibility for your experiment rather than assuming every advertised mode composes with every other mode.

## L8 GPU memory management

**Question.** Where does memory go, and what actually limits capacity?

A serving process uses memory for weights, KV caches, temporary activations, kernel workspaces, runtime state, and communication buffers. An allocator may reserve more memory than tensors currently occupy. Fragmentation and concurrency can cause failures even when a simple payload sum appears to fit.

Study device memory, host memory, transfer bandwidth, allocation lifetimes, peak memory, reserved versus allocated memory, memory pools, offload, pinned memory, and device synchronization when measuring runtime. Consult the [CUDA memory guide](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/understanding-memory.html) for platform-specific memory behavior.

**Lab.** Create a memory budget before loading a small model. Measure after loading, after prefill, and during decode at several concurrency levels. Compare predicted payload with measured peak use. If using CPU-only execution, perform the accounting exercise and mark GPU-specific measurements as pending hardware validation.

**Pass when:** the budget separates all major components and explains the difference between raw capacity and a practical admission limit with headroom.

**Performance reasoning.** A rough lower bound is the larger of arithmetic work divided by achievable compute throughput and bytes moved divided by achievable bandwidth. It is a simplified bound; communication, launch overhead, synchronization, and inefficient kernels can make runtime higher.

## L9 Inference scheduling

**Question.** Which request or token work should consume the next unit of serving capacity?

Prefill and decode have different work patterns. Long prompt processing can delay generation for active users; prioritizing decode can make new requests wait. Scheduling must balance these phases while respecting memory, fairness, and latency objectives.

Study token-based admission, chunked prefill, decode priority, preemption, cache eviction, recomputation, deadlines, and per-tenant limits. Learn the measurement boundaries of time to first token, inter-token latency, time per output token, and full completion time.

**Lab.** Compare FIFO admission, a token budget, and a policy that chunks large prefills. Use interactive short prompts mixed with batch jobs. Record both aggregate throughput and per-class latency distributions. Include aborted requests and work spent on outputs no client consumed.

**Pass when:** you can defend a scheduling policy against a stated workload and service objective rather than declaring one policy universally fastest.

**Project connection.** Decide how interactive user requests and background autonomous tasks should share a model endpoint. A background queue can tolerate waiting while still requiring a completion deadline and a starvation policy.

## L10 Request routing

**Question.** Which model or replica should receive a request?

Routing selects an execution destination. Useful signals can include queue depth, estimated work, available memory, prefix locality, model capability, tenant policy, and failure state. Round-robin routing is easy to explain but ignores heterogeneous request cost.

Study load balancing, health checks, affinity, cache locality, model fallbacks, capability contracts, queue-aware routing, overload rejection, and circuit breakers. A fallback is not equivalent if it loses required tool support, changes context limits, or violates the data boundary of a request.

**Lab.** Simulate replicas with different queue lengths and cached prefixes. Compare round-robin, least-queued-work, and affinity-aware policies. Fail the preferred replica. Require the router to check capability and data-policy constraints before using a fallback.

**Pass when:** routing improves a measured objective without silently changing the application's contract, and the report includes skewed or stale routing signals.

**Design question.** When does sending work to a busy replica with a useful prefix cache beat an idle cold replica? List the variables, then measure or estimate them rather than choosing by intuition alone.

## L11 Model parallelism

**Question.** How can a model's computation and weights be divided across devices?

Tensor parallelism partitions operations within layers. Pipeline parallelism assigns different layers or stages to devices. Expert parallelism distributes experts in mixture-of-experts models. Data parallel inference replicates a model to serve independent work. These strategies impose different communication, memory, and scheduling costs.

Study all-reduce, all-gather, reduce-scatter, pipeline bubbles, microbatches, topology, activation transfer, and uneven expert load at a conceptual level. [Megatron-LM](https://arxiv.org/abs/1909.08053) is a useful source for intra-layer partitioning, with the important context that the paper studies training.

**Lab.** Partition a matrix multiplication across two simulated devices and reconstruct the result. Estimate bytes communicated. Draw a pipeline schedule for several microbatches and identify idle slots. Where hardware permits, compare measured scaling with the idealized estimate.

**Pass when:** you can explain which tensors are partitioned, which operations communicate, and why additional GPUs can increase single-request latency even when they make a larger model feasible.

**Extension.** Compare tensor and pipeline placement across fast local interconnects and slower host-to-host links. Make the topology assumption explicit in every claim.

## L12 Inference economics

**Question.** What does a verified useful result cost?

Token price is only one part of cost. Include retries, failed runs, cached work, tool execution, retrieval, storage, idle capacity, and human review where relevant. For a self-hosted service, utilization and operating overhead affect the cost per completed request. Compare alternatives under the same quality and latency requirements.

Use an outcome metric:

```text
Cost per accepted outcome = total cost of all evaluated runs
                           / number of accepted outcomes
```

**Worked example.** Assume hypothetical rates of $2 per million input tokens and $8 per million output tokens. A 2,000-input, 500-output call costs $0.008. Eight such calls cost $0.064. If 100 runs each cost that amount and 80 pass verification, model cost per accepted outcome is $6.40 / 80 = $0.08. Tool and review costs are additional. These rates are arithmetic inputs, not current provider prices.

**Lab.** Compare a single stronger-model call, a smaller-model workflow, and a routed fallback policy on the same tasks. Count all attempts, failures, and review interventions. Plot or tabulate the quality, latency, and cost tradeoff. Collect current prices only when executing the experiment.

**Pass when:** a cheaper option is described relative to an acceptance criterion, and you can show whether savings survive retries and verification failures.

## Part 3 integration and assessment

Produce one report for a pinned model, tokenizer, serving version, workload, and environment. Include memory estimates, latency distributions, throughput, quality, and outcome cost. State which results are measured on hardware and which are simulated or calculated.

Connect the report to the project's admission, routing, and budget policies. Take the [Part 3 exam](08-assessment.md#part-3-exam). Your objective is to reason about an inference service as a system you can measure and constrain.
