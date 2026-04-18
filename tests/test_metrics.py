from __future__ import annotations

from pathlib import Path
import unittest

from ba_eval_lab.dataset import load_cases
from ba_eval_lab.metrics import evaluate_run
from ba_eval_lab.models import GeneratedClaim, TokenUsage, WorkflowResult


class MetricsTests(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.case = load_cases(root / "data" / "business_analyst_cases.json")[0]

    def test_metrics_penalize_unsupported_claims(self) -> None:
        result = WorkflowResult(
            workflow_name="test",
            case_id=self.case.case_id,
            answer=(
                "Controlled pilot with approval controls, audit logs, BillFlow ERP write-back "
                "differentiation, support headcount caution, and a 70 percent gross margin target."
            ),
            claims=[
                GeneratedClaim(
                    claim_id="C1",
                    text="Use a controlled pilot with approval controls and audit logs.",
                    citations=["M3"],
                    section="recommendation",
                ),
                GeneratedClaim(
                    claim_id="C2",
                    text="Demand risk is negligible in every customer segment.",
                    citations=[],
                    section="risks",
                ),
            ],
            retrieved_doc_ids=["M1", "M3"],
            cited_doc_ids=["M3"],
            token_usage=TokenUsage(input_tokens=100, output_tokens=80),
            latency_ms=1000.0,
            cost_usd=0.001,
            trace={},
        )
        evaluation = evaluate_run(self.case, result)
        self.assertGreater(evaluation.scorecard.answer_quality, 0.5)
        self.assertEqual(evaluation.scorecard.hallucination_rate, 0.5)
        self.assertEqual(len(evaluation.scorecard.unsupported_claims), 1)


if __name__ == "__main__":
    unittest.main()
