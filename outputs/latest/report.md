# LLM Business Analyst Eval Lab

Dataset: `business_analyst_cases`

## Workflow Scoreboard

| Workflow | Quality | Grounding | Hallucination | Latency (ms) | Cost ($) | Composite | Wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| multi_stage_agent | 0.892 | 0.904 | 0.000 | 2681.23 | 0.000447 | 0.833 | 3 |
| rag_baseline | 0.681 | 0.767 | 0.000 | 1666.23 | 0.000210 | 0.743 | 0 |
| prompting_baseline | 0.335 | 0.608 | 0.250 | 1188.10 | 0.000100 | 0.565 | 0 |

## Decision-Ready Takeaways

- multi_stage_agent delivered the strongest answer quality across the benchmark.
- multi_stage_agent achieved the best evidence grounding and reliability profile.
- prompting_baseline was the lowest-cost workflow, while prompting_baseline was the fastest.

## Case Notes

- `competitive-intel-retail-pricing`: `multi_stage_agent` won with composite 0.853; covered requirements CI1, CI2, CI3, CI4.
- `customer-retention-clinics`: `multi_stage_agent` won with composite 0.877; covered requirements CR1, CR2, CR3, CR4, CR5.
- `market-entry-ai-collections`: `multi_stage_agent` won with composite 0.768; covered requirements ME1, ME2, ME3, ME4, ME5.