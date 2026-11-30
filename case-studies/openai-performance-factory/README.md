# OpenAI Performance Factory

A study of the system described in [OpenAI's article](https://openai.com/index/how-openai-performance-factory-keeps-chatgpt-fast/), by Okay Zed and Cyrus Forbes, published November 19, 2026.

**Status:** source review and visual capture completed; a [runnable local reconstruction](../../implementations/minimal-factory/README.md) now demonstrates coordination with simulated execution.

## Reading path

1. [Source summary](source/summary.md) — a short account of the published system.
2. [Source record](source/README.md) — what was captured and what is linked externally.
3. [Diagram gallery](diagrams/README.md) — three original figures and two browser captures.
4. [Architecture](architecture.md) — the published visual and unresolved questions.
5. [Learn by running](../../implementations/minimal-factory/walkthrough.md) — follow one task through the tracker, orchestrator, and execution unit.
6. [Reconstruction](reconstruction.md) — the teaching implementation's design and guarantees.
7. [Tradeoffs](tradeoffs.md) — decisions and further experiments.
8. [References](references.md) — primary source and asset provenance.

![OpenAI's published architecture figure](diagrams/orchestrator-architecture.webp)

Figure: OpenAI. See the [source record](source/README.md).

The original visuals are preserved locally. The full article remains available at the publisher's link; the local summary is not a transcription. The reconstruction's schemas, concurrency controls, and failure handling are our own design choices.
