<p align="center">
<img width="924" height="290" alt="image" src="https://github.com/user-attachments/assets/51a31b97-4fe5-4f93-805e-9933c1fb98e4" />
</p>

# opik-examples
Examples and utilities for working with [Opik](https://www.comet.com/site/products/opik/), Comet's LLM evaluation and observability platform.

## Structure

```
opik-examples/
├── integrations/   # Adding Opik to a specific framework or library
├── guides/         # How-to examples for Opik workflows and patterns
├── use-cases/      # End-to-end applications and domain workflows
├── scripts/        # Utility automations and API helpers
├── templates/      # Starter templates (use-case-template, script-template)
└── community/      # Curated index of community-built projects (links only)
```

## Integrations

Examples for teams using a specific framework who want to add Opik.

| | Description |
|---|---|
| [integrations/google_adk/agentic_rag](integrations/google_adk/agentic_rag/) | Trace a Google ADK Agentic RAG router with Opik |
| [integrations/otel/offline_evaluation](integrations/otel/offline_evaluation/) | OTel tracing alongside Opik's offline evaluation workflow |
| [integrations/otel/distributed_tracing](integrations/otel/distributed_tracing/) | Stitch out-of-process tool call spans into a single trace |

## Guides

Task-oriented examples for specific Opik workflows and patterns.

| | Description |
|---|---|
| [guides/annotation_queues_with_context](guides/annotation_queues_with_context/) | Structure RAG traces for Opik annotation queues — clean answer in output, context in metadata, full detail in child spans |
| [guides/coding_agent_skill_evals](guides/coding_agent_skill_evals/) | Test coding-agent skills (`SKILL.md`) with Opik test suites — one `evals.yaml` of plain-sentence assertions per skill, a pass/fail exit code to gate pull requests |
| [guides/end_to_end_agent_evaluation](guides/end_to_end_agent_evaluation/) | Evaluate an agent across its lifecycle: offline experiments and a release gate, judges aligned with humans, the same judges reused online |
| [guides/eval_in_ci](guides/eval_in_ci/) | Run Opik evals on every PR, promote the prompt on merge, and let the optimizer and a coding agent propose changes (experiments, prompt environments, test suites, online rules) |
| [guides/gpu_capacity_planning](guides/gpu_capacity_planning/) | Comet MCP-driven GPU capacity planning - pull Comet EM system metrics via the Comet MCP server, generate LLM rightsizing recommendations, trace it all in Opik |
| [guides/multimodal_online_evaluation](guides/multimodal_online_evaluation/) | Online LLM-as-judge evaluation over multimodal (text + image) traces, created both in the UI and via the SDK |
| [guides/tracing_finetuned_models](guides/tracing_finetuned_models/) | Fine-tune a model, register it to the CometML Model Registry, then fetch and trace inference in Opik |
| [guides/tracing_three_ways](guides/tracing_three_ways/) | Log the same agent flow three ways (Python SDK, LLM integration, OpenTelemetry) and compare the traces in Opik: a first look at how data gets in |

## Use Cases

End-to-end applications and domain-specific workflows.

| | Description |
|---|---|
| [use-cases/call_summarizer](use-cases/call_summarizer/) | Streamlit app that summarises customer calls using an LLM, traced with Opik |
| [use-cases/f1_radio_rag](use-cases/f1_radio_rag/) | Typer CLI walking the full Opik loop over F1 team-radio messages: RAG (ChromaDB) → eval dataset + test suite → optimization studio → prompt library |
| [use-cases/governance_observability](use-cases/governance_observability/) | Instrument agents with governance metadata, derive composite metrics, and extract scores for oversight reporting |

## Scripts

Standalone scripts for automating and managing Opik resources.

| | Description |
|---|---|
| [scripts/trace_management](scripts/trace_management/) | Inspect and delete traces by date range, tags, or TTL policies |
| [scripts/automate_annotation_queue](scripts/automate_annotation_queue/) | Route traces into annotation queues via batch or real-time assignment |
| [scripts/usage_stats](scripts/usage_stats/) | Fetch trace and span counts per project and visualise trends |
| [scripts/leaderboard_dashboard](scripts/leaderboard_dashboard/) | Create an Experiment Leaderboard dashboard via the REST API |
| [scripts/score_traces](scripts/score_traces/) | Score existing production traces offline with stock SDK judges/metrics, logging feedback back under the same names an online rule would use |
| [scripts/visualize_thread_feedback_scores](scripts/visualize_thread_feedback_scores/) | Plot turn-by-turn feedback scores across a multi-turn conversation thread |

## Community

A curated index of projects the open-source community has built with Opik.
It is links-only — each project lives in its author's repository. Unlike the
buckets above, these entries are **community-contributed and not
maintainer-verified**.

Browse the table in [community/](community/), or add your own project with a
single block in `projects.yaml` — see
[community/CONTRIBUTING.md](community/CONTRIBUTING.md).

## Contributing

Planned examples are tracked in [Issues](https://github.com/comet-ml/opik-examples/issues) — browse open ones to see what's wanted, or propose your own with the **Example proposal** template. Comment to claim an issue before you start.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution guide and example template.
