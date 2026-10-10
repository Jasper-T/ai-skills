---
name: algorithm-engineering-workflow
description: Research algorithm requirements, inspect candidate GitHub implementations, compare approaches, and produce modular architecture, phased development and evaluation plans. Use for new algorithm feasibility or engineering design requests; not routine code fixes or generic repository maintenance.
---

# Algorithm Engineering Workflow

Turn algorithm requirements into decisions supported by evidence and a development plan that can be accepted or rejected against measurable criteria.

## Choose depth and establish the contract

- Quick: bounded selection or comparison; inspect the relevant implementation path of recommended candidates and return tradeoffs and evidence gaps.
- Standard: new algorithm requirement; cover research, feasibility, architecture, phases and evaluation.
- Deep: requested source audit or high-cost technical uncertainty; trace critical paths and reproduce representative behavior when available tools, data and authorization permit it.

Honor explicit depth; otherwise default to Standard, use Quick for a bounded comparison and Deep for a requested source audit or critical technical uncertainty. Deep increases evidence depth, not execution authority. Record the inputs, expected outputs, deployment constraints, latency/throughput budget, data availability and failure costs. Ask only about missing facts that materially change the recommendation; mark other assumptions and proceed. Separate achievable first-phase requirements from later capabilities.

## Research before choosing

Read [GitHub research](references/github-research.md) when examining candidates. Inspect primary sources and actual source paths rather than treating README claims or popularity as proof. Record retrieval date, revision, licensing and the evidence level for each material claim. If source access fails, label the candidate unverified and explain how that limits the choice.

Compare candidates on the user's constraints, integration cost and unresolved risks. Give a preferred approach and the experiment that could reverse the decision; include a fallback only when a viable alternative exists. End research when the evidence supports the requested decision and remaining uncertainties have explicit consequences or validation steps. Continue only to resolve a gap that could change the choice; if access prevents that, report the limit rather than repeating unsuccessful searches. Do not claim performance on the user's domain from published benchmarks alone.

## Prove feasibility and design the system

Read [Evaluation and gates](references/evaluation-and-gates.md) before proposing experiments or acceptance criteria. Establish a simple baseline on representative data before making an expensive architecture commitment. With no runnable data or environment, deliver an experiment plan and conditional recommendation, not fabricated validation.

Read [Architecture and phases](references/architecture-and-phases.md) for module boundaries and phase contracts. Keep model outputs separate from business decisions so algorithms can evolve without silently changing product behavior.

## Deliver and iterate

Use [Deliverables](references/deliverables.md) for the requested output and traceability. Scale documents to the task; do not generate a full document suite for a narrow comparison. Report verified facts, assumptions, planned experiments and blockers separately. Revisit the recommendation when measured evidence contradicts it.

For face and uniform analysis, consult [the domain example](references/example-uniform-case.md) only when relevant. It illustrates uncertainty and incremental delivery rather than prescribing a universal product or model.
