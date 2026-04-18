from __future__ import annotations

from ..models import EvaluationCase, GeneratedClaim, WorkflowResult
from ..retrieval import retrieve_documents
from .base import Workflow


class RAGWorkflow(Workflow):
    name = "rag_baseline"
    input_cost_per_1k = 0.0003
    output_cost_per_1k = 0.0012
    base_latency_ms = 910.0
    step_penalty_ms = 120.0

    def run(self, case: EvaluationCase) -> WorkflowResult:
        query = f"{case.question} {case.objective} recommendation differentiation risks constraints economics operations compliance"
        preferred_tags = {
            "market_entry": ["demand", "competition", "compliance", "operations", "finance"],
            "competitive_intelligence": ["competition", "approval", "pricing", "delivery", "compliance"],
            "customer_retention": ["segment", "onboarding", "automation", "security", "finance"],
        }[case.task_type]
        retrieved_documents = retrieve_documents(
            case,
            query=query,
            limit=5,
            preferred_tags=preferred_tags,
        )
        builder = {
            "market_entry": self._market_entry_claims,
            "competitive_intelligence": self._competitive_claims,
            "customer_retention": self._retention_claims,
        }[case.task_type]
        claims = builder(retrieved_documents)
        trace = {
            "strategy": "retrieve top documents then synthesize",
            "steps_count": 2,
            "retrieved_docs": [document.doc_id for document in retrieved_documents],
        }
        return self.build_result(case, claims, retrieved_documents, trace)

    def _market_entry_claims(self, documents) -> list[GeneratedClaim]:
        demand = self.first_doc(documents, "demand")
        delivery = self.first_doc(documents, "delivery")
        competition = self.first_doc(documents, "competition")
        controls = self.first_doc(documents, "compliance")
        economics = self.first_doc(documents, "finance")
        return [
            self.make_claim(
                "R1",
                "Proceed with a controlled pilot for the AI collections copilot, using the existing workflow engine to validate demand before any broad rollout.",
                [demand.doc_id, delivery.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "R2",
                "Differentiate from BillFlow on ERP write-back and deeper finance-team workflow support rather than copying email drafting alone.",
                [competition.doc_id],
                "evidence",
            ),
            self.make_claim(
                "R3",
                "Gate the rollout on approval controls and audit logs so automation is governed before launch expansion.",
                [controls.doc_id],
                "risks",
            ),
            self.make_claim(
                "R4",
                "Track the pilot against a path to 70 percent gross margin within 12 months while keeping onboarding support efficient.",
                [economics.doc_id],
                "next_steps",
            ),
        ]

    def _competitive_claims(self, documents) -> list[GeneratedClaim]:
        competition = self.first_doc(documents, "competition")
        explainability = self.first_doc(documents, "explainability")
        approvals = self.first_doc(documents, "approval")
        pricing = self.first_doc(documents, "pricing")
        delivery = self.first_doc(documents, "delivery")
        return [
            self.make_claim(
                "R1",
                "Counter with a shadow-mode markdown assistant that analysts review before merchants see live price changes.",
                [competition.doc_id, delivery.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "R2",
                "Differentiate on explainability and enterprise approval workflows, because those are the trust gaps in the competitor offer.",
                [explainability.doc_id, approvals.doc_id],
                "evidence",
            ),
            self.make_claim(
                "R3",
                "Enforce margin guardrails so discounting does not drift beyond the 8 percent level that finance already flagged.",
                [pricing.doc_id],
                "risks",
            ),
            self.make_claim(
                "R4",
                "Ship the response quickly enough to reset the narrative in active deals.",
                [delivery.doc_id],
                "next_steps",
            ),
        ]

    def _retention_claims(self, documents) -> list[GeneratedClaim]:
        segment = self.first_doc(documents, "segment")
        onboarding = self.first_doc(documents, "onboarding")
        automation = self.first_doc(documents, "automation")
        security = self.first_doc(documents, "security")
        finance = self.first_doc(documents, "finance")
        return [
            self.make_claim(
                "R1",
                "Prioritize 50-200 employee clinics in the first 30 days, where slow time-to-value is driving the most preventable churn.",
                [segment.doc_id, onboarding.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "R2",
                "Use automated renewal nudges and health-score alerts on the existing event pipeline instead of adding CSM headcount.",
                [automation.doc_id],
                "evidence",
            ),
            self.make_claim(
                "R3",
                "Keep the outreach PHI-safe so proactive messaging does not violate the security review constraints.",
                [security.doc_id],
                "risks",
            ),
            self.make_claim(
                "R4",
                "Hold the program to payback within 2 quarters before scaling the motion more broadly.",
                [finance.doc_id],
                "next_steps",
            ),
        ]
