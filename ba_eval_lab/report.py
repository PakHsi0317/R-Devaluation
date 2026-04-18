from __future__ import annotations

from collections import defaultdict

from .models import ExperimentResult


def build_report(result: ExperimentResult) -> str:
    lines = [
        "# LLM Business Analyst Eval Lab",
        "",
        f"Dataset: `{result.dataset_name}`",
        "",
        "## Workflow Scoreboard",
        "",
        "| Workflow | Quality | Grounding | Hallucination | Latency (ms) | Cost ($) | Composite | Wins |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for summary in result.workflow_summaries:
        lines.append(
            "| "
            + " | ".join(
                [
                    summary.workflow_name,
                    f"{summary.average_quality:.3f}",
                    f"{summary.average_grounding:.3f}",
                    f"{summary.average_hallucination_rate:.3f}",
                    f"{summary.average_latency_ms:.2f}",
                    f"{summary.average_cost_usd:.6f}",
                    f"{summary.average_composite_score:.3f}",
                    str(summary.wins),
                ]
            )
            + " |"
        )

    lines.extend(["", "## Decision-Ready Takeaways", ""])
    for insight in result.insights:
        lines.append(f"- {insight}")

    case_groups: dict[str, list] = defaultdict(list)
    for evaluation in result.evaluations:
        case_groups[evaluation.case_id].append(evaluation)

    lines.extend(["", "## Case Notes", ""])
    for case_id, evaluations in sorted(case_groups.items()):
        ranked = sorted(
            evaluations,
            key=lambda item: (-item.scorecard.composite_score, item.workflow_name),
        )
        winner = ranked[0]
        lines.append(
            f"- `{case_id}`: `{winner.workflow_name}` won with composite {winner.scorecard.composite_score:.3f}; covered requirements {', '.join(winner.scorecard.covered_requirements) or 'none'}."
        )
    return "\n".join(lines).strip()
