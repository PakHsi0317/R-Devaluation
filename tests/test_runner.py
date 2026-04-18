from __future__ import annotations

from pathlib import Path
import unittest

from ba_eval_lab.dataset import load_cases
from ba_eval_lab.runner import run_experiment


class EvalLabRunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.cases = load_cases(root / "data" / "business_analyst_cases.json")

    def test_experiment_runs_all_cases_and_workflows(self) -> None:
        result = run_experiment(self.cases)
        self.assertEqual(len(result.evaluations), len(self.cases) * 3)
        self.assertEqual(len(result.workflow_summaries), 3)

    def test_relative_workflow_order_is_reasonable(self) -> None:
        result = run_experiment(self.cases)
        summary = {item.workflow_name: item for item in result.workflow_summaries}

        self.assertGreater(
            summary["multi_stage_agent"].average_quality,
            summary["rag_baseline"].average_quality,
        )
        self.assertGreater(
            summary["rag_baseline"].average_grounding,
            summary["prompting_baseline"].average_grounding,
        )
        self.assertGreater(
            summary["prompting_baseline"].average_hallucination_rate,
            0.0,
        )


if __name__ == "__main__":
    unittest.main()
