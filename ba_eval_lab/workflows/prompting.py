from __future__ import annotations

from ..models import EvaluationCase, GeneratedClaim, WorkflowResult
from .base import Workflow


class PromptingWorkflow(Workflow):
    name = "prompting_baseline"
    input_cost_per_1k = 0.00015
    output_cost_per_1k = 0.0006
    base_latency_ms = 640.0
    step_penalty_ms = 70.0

    def run(self, case: EvaluationCase) -> WorkflowResult:
        visible_documents = case.evidence_documents[:4]
        builder = {
            "market_entry": self._market_entry_claims,
            "competitive_intelligence": self._competitive_claims,
            "customer_retention": self._retention_claims,
        }[case.task_type]
        claims = builder(visible_documents)
        trace = {
            "strategy": "single-pass prompt baseline",
            "steps_count": 1,
            "visible_docs": [document.doc_id for document in visible_documents],
        }
        return self.build_result(case, claims, visible_documents, trace)

    def _market_entry_claims(self, documents) -> list[GeneratedClaim]:
        demand = self.first_doc(documents, "demand")
        competition = self.first_doc(documents, "competition")
        controls = self.first_doc(documents, "compliance")
        velocity = self.first_doc(documents, "delivery")
        return [
            self.make_claim(
                "P1",
                "Proceed with a focused pilot for the AI collections copilot instead of a broad launch, because customer demand is already visible and the team can move quickly.",
                [demand.doc_id, velocity.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "P2",
                "Differentiate on ERP write-back and finance-team workflow depth rather than matching BillFlow on email drafting alone.",
                [competition.doc_id],
                "evidence",
            ),
            self.make_claim(
                "P3",
                "Keep approval controls and audit logs in the pilot gate before automation is enabled.",
                [controls.doc_id],
                "risks",
            ),
            self.make_claim(
                "P4",
                "Category demand risk appears limited because adoption should stay straightforward once the pilot lands.",
                [],
                "next_steps",
            ),
        ]

    def _competitive_claims(self, documents) -> list[GeneratedClaim]:
        competition = self.first_doc(documents, "competition")
        controls = self.first_doc(documents, "approval")
        demand = self.first_doc(documents, "merchant")
        speed = self.first_doc(documents, "setup")
        return [
            self.make_claim(
                "P1",
                "Respond with an analyst-assisted markdown assistant instead of autonomous repricing, because the competitor created urgency but merchant guardrails still matter.",
                [competition.doc_id, demand.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "P2",
                "Differentiate around explainability and enterprise approval workflows where the competitor remains weaker.",
                [controls.doc_id],
                "evidence",
            ),
            self.make_claim(
                "P3",
                "Use faster setup as the commercial wedge because slow analyst onboarding is already costing deals.",
                [speed.doc_id],
                "next_steps",
            ),
            self.make_claim(
                "P4",
                "The pricing category is unlikely to trigger a major price war if Meridian reacts this quarter.",
                [],
                "risks",
            ),
        ]

    def _retention_claims(self, documents) -> list[GeneratedClaim]:
        segment = self.first_doc(documents, "segment")
        onboarding = self.first_doc(documents, "onboarding")
        automation = self.first_doc(documents, "automation")
        capacity = self.first_doc(documents, "capacity")
        return [
            self.make_claim(
                "P1",
                "Focus the retention program on 50-200 employee clinics during the first 30 days, where time-to-value issues are most acute.",
                [segment.doc_id, onboarding.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "P2",
                "Use automated renewal nudges and lightweight health-based triggers instead of adding CSM capacity.",
                [automation.doc_id, capacity.doc_id],
                "evidence",
            ),
            self.make_claim(
                "P3",
                "Keep the program operationally light because the team cannot add headcount this quarter.",
                [capacity.doc_id],
                "risks",
            ),
            self.make_claim(
                "P4",
                "Broader expansion motions can wait until the renewal trend stabilizes across the book of business.",
                [],
                "next_steps",
            ),
        ]
