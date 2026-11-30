<p align="center">
  <img src="assets/autonomy-engineering.svg" alt="Autonomy Engineering — build systems that keep working" width="100%">
</p>

<p align="center">
  <strong>A field guide to reliable autonomous systems.</strong><br>
  Engineering fundamentals. Production case studies. Code you can break and understand.
</p>

<p align="center">
  <a href="syllabus/README.md"><img src="https://img.shields.io/badge/core_lessons-61-64D8C0?style=flat-square&amp;labelColor=172332" alt="61 core lessons"></a>
  <a href="syllabus/README.md#curriculum-map"><img src="https://img.shields.io/badge/disciplines-05-AEA4FF?style=flat-square&amp;labelColor=172332" alt="5 disciplines"></a>
  <a href="implementations/minimal-factory/README.md"><img src="https://img.shields.io/badge/lab-runnable-64D8C0?style=flat-square&amp;labelColor=172332" alt="Runnable local lab"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/original_work-MIT-C6D0DB?style=flat-square&amp;labelColor=172332" alt="Original work licensed under MIT"></a>
</p>

<p align="center">
  <a href="#choose-your-starting-point">Start here</a> &nbsp; / &nbsp;
  <a href="#the-learning-path">Learning path</a> &nbsp; / &nbsp;
  <a href="#run-the-first-system">Run the lab</a> &nbsp; / &nbsp;
  <a href="#inside-a-production-system">Case study</a> &nbsp; / &nbsp;
  <a href="#from-capabilities-to-missions">Missions</a> &nbsp; / &nbsp;
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

---

Software that acts needs durable state, clear authority, bounded resources, and evidence that the work succeeded. This repository explores how those pieces fit together—from a worker recovering after a crash to an agent deciding whether it has enough evidence to finish.

The working thesis: **as software generation becomes cheaper, more of the engineering challenge moves to executing, coordinating, securing, and verifying autonomous workloads.**

## Choose your starting point

<table>
  <tr>
    <td width="33%" valign="top">
      <sub>01 &nbsp; / &nbsp; LEARN</sub>
      <h3>Build the foundations</h3>
      <p>A complete teaching guide with explanations, labs, worked examples, and mastery checks.</p>
      <a href="syllabus/README.md"><strong>Explore the syllabus →</strong></a>
    </td>
    <td width="33%" valign="top">
      <sub>02 &nbsp; / &nbsp; BUILD</sub>
      <h3>Run a small system</h3>
      <p>Follow persistent work through dispatch, event waits, failure, and recovery.</p>
      <a href="implementations/minimal-factory/walkthrough.md"><strong>Open the walkthrough →</strong></a>
    </td>
    <td width="33%" valign="top">
      <sub>03 &nbsp; / &nbsp; INVESTIGATE</sub>
      <h3>Study the real thing</h3>
      <p>Inspect published architecture, trace the evidence, and challenge a reconstruction.</p>
      <a href="case-studies/openai-performance-factory/README.md"><strong>Read the case study →</strong></a>
    </td>
  </tr>
</table>

## The learning path

Five disciplines, connected through one cumulative project: a service that accepts a goal, coordinates work, invokes tools, checks authority, and verifies the outcome.

| | Discipline | The question you learn to answer | Lessons |
| :--- | :--- | :--- | :---: |
| **01** | [**Distributed Systems**](syllabus/01-distributed-systems.md) | What remains true when processes disagree or messages fail? | 10 |
| **02** | [**Execution & Orchestration**](syllabus/02-execution-and-orchestration.md) | How does work continue correctly across time and failure? | 11 |
| **03** | [**LLM Infrastructure**](syllabus/03-llm-infrastructure.md) | How do memory, scheduling, and routing shape inference? | 12 |
| **04** | [**Agentic Engineering**](syllabus/04-agentic-engineering.md) | How do model outputs become useful, controlled action? | 13 |
| **05** | [**Autonomous Systems**](syllabus/05-autonomous-systems.md) | How do we grant bounded autonomy and establish its outcomes? | 15 |

Each lesson connects an explanation to an experiment, a failure case, and a standard for demonstrating understanding. The guide also includes five foundation lessons, five exams with answer guidance, and six project milestones.

**Plan your study:** [Entry diagnostic](syllabus/00-foundations.md) · [Study schedule](syllabus/07-study-method.md) · [Cumulative project](syllabus/06-cumulative-project.md) · [Assessments](syllabus/08-assessment.md) · [Progress tracker](syllabus/10-coverage-and-progress.md)

<details>
<summary><strong>How much time should I plan for?</strong></summary>

The core path is estimated at **560–800 focused hours**, with up to 60 hours of preparation according to the diagnostic. The reference schedule spans 68 core weeks at about ten hours per week. These are planning estimates; use the mastery checks to decide when to advance.

Prioritize transferable fundamentals, inspect production systems, and connect the labs to engineering problems in your own work. Study adjacent subjects when a concrete problem calls for them.

</details>

## Run the first system

**Minimal Factory** is a small teaching implementation of durable coordination: a SQLite task tracker, configurable workflows, an orchestrator, and a replaceable execution unit.

Requires **Python 3.11+**. No runtime dependencies or credentials are needed for the demo.

```sh
git clone https://github.com/grandimam/autonomy-engineering.git
cd autonomy-engineering/implementations/minimal-factory
python3 -m minimal_factory demo
```

```text
investigate → challenge → propose a fix → wait for review
                                               ↓
   resolved ← verify recovery ← wait for deployment
```

Persistence and coordination are implemented. Findings, pull requests, and deployments are simulated fixtures. The lab makes the recovery mechanics visible without requiring external integrations.

| Break it | What to inspect |
| :--- | :--- |
| Deliver the same input twice. | One logical task survives duplicate delivery. |
| Stop a worker after it claims work. | The task becomes eligible again after lease expiry. |
| Resume a stale worker. | Its result cannot overwrite its replacement. |
| Deliver an event before the wait exists. | Recorded history lets the later wait find it. |
| Propose an invalid transition. | The coordinator enforces the workflow. |

<details>
<summary><strong>Run every failure scenario and the test suite</strong></summary>

From `implementations/minimal-factory`:

```sh
python3 -m minimal_factory demo --scenario all
python3 -m unittest discover -s tests -v
```

For individual steps, persistent databases, and saved evidence, follow the [walkthrough](implementations/minimal-factory/walkthrough.md). See the [implementation guide](implementations/minimal-factory/README.md) for guarantees, limits, and the execution-unit interface.

</details>

## Inside a production system

### Case study 001 · OpenAI Performance Factory

Study the system described in [OpenAI's engineering article](https://openai.com/index/how-openai-performance-factory-keeps-chatgpt-fast/): inspect the published architecture, follow the evidence, and explore coordination through an original local reconstruction.

[**Read the study →**](case-studies/openai-performance-factory/README.md) &nbsp; [Architecture](case-studies/openai-performance-factory/architecture.md) · [Reconstruction](case-studies/openai-performance-factory/reconstruction.md) · [Tradeoffs](case-studies/openai-performance-factory/tradeoffs.md)

<details>
<summary><strong>View the published architecture</strong></summary>

<p>
  <a href="case-studies/openai-performance-factory/architecture.md">
    <img src="case-studies/openai-performance-factory/diagrams/orchestrator-architecture.webp" alt="OpenAI's published Performance Factory architecture" width="100%">
  </a>
</p>

Original figure: **OpenAI**. [Source and capture notes](case-studies/openai-performance-factory/source/README.md) · [Full visual gallery](case-studies/openai-performance-factory/diagrams/README.md)

</details>

The study separates published facts from interpretation and implementation choices. The reconstruction is teaching code; its schemas and protocols are not claims about OpenAI's internals.

## How we study a system

**Observe → Explain → Reconstruct → Challenge**

Start with a primary source. Identify the components, assumptions, and unanswered questions. Build the smallest implementation that exposes the mechanism. Then test it against duplicate inputs, lost workers, stale results, and uncertain outcomes.

> What makes this system keep working after the first successful demo?

## Explore the repository

| Area | What you will find |
| :--- | :--- |
| [**Syllabus**](syllabus/README.md) | The complete teaching guide, exercises, assessments, and progress tracker. |
| [**Case studies**](case-studies/README.md) | Evidence, architecture, and analysis. The first study covers Performance Factory. |
| [**Implementations**](implementations/README.md) | Runnable teaching systems. Start with Minimal Factory. |
| [**Missions**](missions/README.md) | End-to-end applications of the mechanisms. Discover and build is the first proposed mission. |
| [**Concepts**](concepts/README.md) | A topic outline for explanations shared across studies. |
| [**Patterns**](patterns/README.md) | Candidate coordination and recovery patterns to investigate. |
| [**Reading list**](syllabus/09-primary-sources.md) | Papers, official documentation, and a purpose for each reading. |
| [**Source index**](resources/README.md) | Publications supporting the case studies. |

## From capabilities to missions

**Concept → Pattern → Implementation → Experiment → Application**

The five disciplines develop the engineering foundation. The [capability map](concepts/README.md) connects that knowledge to objectives, triggers, durable work, execution, memory, verification, feedback, recovery, oversight, and autonomous operations.

A **mission** combines those capabilities around an objective over time. The first proposed mission, [Discover and build](missions/discover-and-build/README.md), follows software opportunities from public evidence through research, an approved product direction, original implementation, and evaluation of usefulness.

**Status: proposed.** The mission is not an operating product factory. Minimal Factory provides a runnable coordination exercise; live discovery, product building, and outcome feedback remain further work. Substantial products belong in their own repositories, with reusable mechanisms and evidence documented here.

<details>
<summary><strong>How this connects to Jove and Grandimam</strong></summary>

| Layer | Role |
| :--- | :--- |
| **Autonomy Engineering** | The knowledge layer: a field guide useful across tools and vendors. |
| **Jove** | A potential execution layer that can apply the mechanisms. The guide remains useful without it. |
| **Grandimam** | The application and public content layer: original products, engineering experiments, and documented outcomes. |

An investigation can become an explanation, a runnable experiment, a technical video, or a component in a product. Measure technical and business outcomes separately; generating code is one step in that process.

</details>

## Contribute

Bring a useful primary source, a clearer explanation, a counterexample, or a small experiment that exposes how a system behaves. The [contribution guide](CONTRIBUTING.md) covers evidence, source capture, and implementation standards.

---

<p align="center">
  <strong>Understand the mechanism. Test the guarantee.</strong><br>
  <sub>Original work is <a href="LICENSE">MIT licensed</a>. Referenced publications and third-party visuals retain their respective rights.</sub>
</p>
