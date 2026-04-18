# LLM Business Analyst Eval Lab

LLM Business Analyst Eval Lab is a portfolio-ready R&D project for benchmarking LLM-style and agentic workflows on business analysis tasks such as market entry, competitive intelligence, and customer retention.

The lab is designed to mirror the kind of applied AI experimentation you would do in a GRA setting:

- define a structured benchmark dataset
- compare prompting, retrieval-grounded, and multi-stage agent workflows
- score quality, evidence grounding, hallucination risk, latency, and cost
- turn raw experiment output into a decision-ready report

## What is included

```text
ba_eval_lab/
  cli.py
  dataset.py
  metrics.py
  models.py
  report.py
  retrieval.py
  runner.py
  workflows/
data/
  business_analyst_cases.json
tests/
  test_metrics.py
  test_runner.py
app.py
```

## Benchmark setup

The starter dataset includes three business-analysis scenarios:

1. `market_entry`: launch recommendation for an AI collections copilot
2. `competitive_intelligence`: competitive response to an AI pricing assistant
3. `customer_retention`: churn reduction program for SMB clinics

Each case contains:

- a business question and objective
- evidence documents with tags and signal types
- a weighted rubric with required answer components
- anti-patterns that represent bad or risky recommendations

## Workflows under test

- `prompting_baseline`: a single-pass answer with limited visible context
- `rag_baseline`: retrieval plus synthesis over the top ranked evidence
- `multi_stage_agent`: themed retrieval, synthesis, and an internal critic step

## Metrics

- `answer_quality`: weighted rubric coverage across required points
- `evidence_grounding`: blend of supported-claim rate and gold evidence coverage
- `hallucination_rate`: share of claims that lack valid citations
- `latency_ms`: modeled latency proxy based on workflow steps and token volume
- `cost_usd`: token-based cost estimate using per-workflow pricing assumptions
- `composite_score`: weighted decision score that balances quality, reliability, speed, and cost

The latency and cost values are modeled proxies so you can run controlled experiments offline without live API calls. If you later plug in a real model provider, the same runner and report pipeline still apply.

## Run the lab

```bash
python app.py --output-dir outputs/latest
```

The run writes:

- `outputs/latest/report.md`
- `outputs/latest/scoreboard.json`

## Why this is strong for the GRA role

- It shows evaluation thinking, not just app building.
- It focuses on business-facing AI workflows instead of generic chat tasks.
- It demonstrates measurement around reliability and efficiency, not only answer generation.
- It is easy to extend with real APIs, LangGraph, or the adjacent business research agent project.

## Easy next upgrades

- Add a live provider interface for OpenAI, Anthropic, or local models.
- Plug the adjacent `business_research_agent` workflow in as another benchmarked system.
- Add richer claim-level grounding checks using a judge model.
- Track experiment history across different prompts, retrievers, and datasets.
