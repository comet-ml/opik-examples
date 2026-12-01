# Guides

Task-oriented examples for doing something specific with Opik — combining Opik features, using Comet ecosystem tools together, or solving a non-obvious workflow problem.

| Guide | Description |
|---|---|
| [annotation_queues_with_context/](./annotation_queues_with_context/) | Structure RAG traces for Opik annotation queues — clean answer in output, context in metadata, full detail in child spans |
| [coding_agent_skill_evals/](./coding_agent_skill_evals/) | Test coding-agent skills (`SKILL.md`) with Opik test suites — one `evals.yaml` of plain-sentence assertions per skill, a pass/fail exit code to gate pull requests |
| [end_to_end_agent_evaluation/](./end_to_end_agent_evaluation/) | Evaluate an agent across its lifecycle: trace, baseline from error analysis, define judges once, align them with humans, gate the release, reuse the same judges online, close the loop |
| [eval_in_ci/](./eval_in_ci/) | Run Opik evals on every PR, promote the prompt on merge, and let the optimizer and a coding agent propose changes (experiments, prompt environments, test suites, online rules) |
| [gpu_capacity_planning/](./gpu_capacity_planning/) | Comet MCP-driven GPU capacity planning - pull Comet EM system metrics via the Comet MCP server, flag under-utilized hardware, generate LLM rightsizing recommendations, trace it all in Opik |
| [multimodal_online_evaluation/](./multimodal_online_evaluation/) | Run an online LLM-as-judge eval over multimodal (text + image) traces — create the rule in the UI and with the SDK |
| [prompt_agent_optimization/](./prompt_agent_optimization/) | A-to-Z guide to prompt & agent optimization with Opik — one escalating RAG example, from an exact-match metric to LLM-judge, multi-objective, and agent/tool optimization; doubles as a live workshop (Part 1) |
| [tracing_finetuned_models/](./tracing_finetuned_models/) | Fine-tune a model, register it to the CometML Model Registry, then fetch and trace inference in Opik |
| [tracing_three_ways/](./tracing_three_ways/) | Log the same agent flow three ways (Python SDK, LLM integration, OpenTelemetry) and compare the traces in Opik: a first look at how data gets in |

[Contribute one](../CONTRIBUTING.md).
