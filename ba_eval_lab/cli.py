from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .dataset import load_cases
from .report import build_report
from .runner import run_experiment
from .workflows import default_workflows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the LLM Business Analyst Eval Lab benchmark."
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=Path("data/business_analyst_cases.json"),
        help="Path to the benchmark dataset JSON file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/latest"),
        help="Directory to store the report and raw scores.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cases = load_cases(args.dataset)
    result = run_experiment(
        cases=cases,
        workflows=default_workflows(),
        dataset_name=args.dataset.stem,
    )
    report = build_report(result)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "report.md").write_text(report, encoding="utf-8")
    (args.output_dir / "scoreboard.json").write_text(
        json.dumps(asdict(result), indent=2),
        encoding="utf-8",
    )

    print("LLM Business Analyst Eval Lab")
    print(f"Dataset: {args.dataset}")
    print(f"Report: {(args.output_dir / 'report.md').resolve()}")
    print()
    for summary in result.workflow_summaries:
        print(
            f"{summary.workflow_name}: quality={summary.average_quality:.3f}, "
            f"grounding={summary.average_grounding:.3f}, "
            f"hallucination={summary.average_hallucination_rate:.3f}, "
            f"latency_ms={summary.average_latency_ms:.2f}, "
            f"cost_usd={summary.average_cost_usd:.6f}, "
            f"composite={summary.average_composite_score:.3f}"
        )
