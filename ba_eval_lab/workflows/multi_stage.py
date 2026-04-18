from __future__ import annotations

from ..models import EvaluationCase, GeneratedClaim, WorkflowResult
from ..retrieval import retrieve_by_themes
from .base import Workflow


class MultiStageAgentWorkflow(Workflow):
    name = "multi_stage_agent"
    input_cost_per_1k = 0.00055
    output_cost_per_1k = 0.0022
    base_latency_ms = 1320.0
    step_penalty_ms = 185.0

    def run(self, case: EvaluationCase) -> WorkflowResult:
        theme_queries = {
            "market_entry": {
                "demand": "customer demand launch pilot operations",
                "competition": "competitor differentiation write-back workflow",
                "controls": "approval controls audit logs opt-out compliance",
                "economics": "support onboarding gross margin finance",
            },
            "competitive_intelligence": {
                "competition": "competitor launch pricing assistant merchants",
                "controls": "approval workflow explainability human override audit trail",
                "economics": "margin guardrails discount finance",
                "delivery": "ship six weeks setup speed battlecards sales",
            },
            "customer_retention": {
                "segment": "retention clinics first 30 days onboarding",
                "automation": "renewal nudges health-score alerts event pipeline",
                "security": "phi safe outreach security review",
                "economics": "payback two quarters competitor playbooks",
            },
        }[case.task_type]
        preferred_tags = {
            "market_entry": {
                "demand": ["demand", "delivery"],
                "competition": ["competition"],
                "controls": ["compliance"],
                "economics": ["operations", "finance"],
            },
            "competitive_intelligence": {
                "competition": ["competition", "merchant"],
                "controls": ["approval", "explainability", "compliance"],
                "economics": ["pricing"],
                "delivery": ["delivery", "battlecard"],
            },
            "customer_retention": {
                "segment": ["segment", "onboarding"],
                "automation": ["automation", "delivery"],
                "security": ["security"],
                "economics": ["finance", "competition"],
            },
        }[case.task_type]
        retrieved_documents, retrieval_trace = retrieve_by_themes(
            case,
            theme_queries=theme_queries,
            preferred_tags=preferred_tags,
            limit_per_theme=2,
        )
        builder = {
            "market_entry": self._market_entry_claims,
            "competitive_intelligence": self._competitive_claims,
            "customer_retention": self._retention_claims,
        }[case.task_type]
        claims = builder(retrieved_documents)
        claims = [claim for claim in claims if claim.citations or claim.section != "evidence"]
        trace = {
            "strategy": "plan -> themed retrieval -> synthesis -> critic",
            "steps_count": 4,
            "retrieval_trace": retrieval_trace,
            "critic": "Removed any evidence claim that lacked citations.",
        }
        return self.build_result(case, claims, retrieved_documents, trace)

    def _market_entry_claims(self, documents) -> list[GeneratedClaim]:
        demand = self.first_doc(documents, "demand")
        delivery = self.first_doc(documents, "delivery")
        competition = self.first_doc(documents, "competition")
        controls = self.first_doc(documents, "compliance")
        operations = self.first_doc(documents, "operations")
        finance = self.first_doc(documents, "finance")
        return [
            self.make_claim(
                "A1",
                "Run a controlled pilot for the AI collections copilot in the mid-market segment, using the existing workflow engine to validate strong customer demand before any broader launch.",
                [demand.doc_id, delivery.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "A2",
                "Position the offer against BillFlow around ERP write-back, finance-team workflow depth, and faster deployment into real collections operations.",
                [competition.doc_id, operations.doc_id],
                "evidence",
            ),
            self.make_claim(
                "A3",
                "Make approval controls, audit logs, and customer-specific opt-out rules non-negotiable launch gates before expanding automation.",
                [controls.doc_id],
                "risks",
            ),
            self.make_claim(
                "A4",
                "Hold the pilot to a support-light operating model with no manual onboarding dependency and explicit success metrics that show a path to 70 percent gross margin within 12 months.",
                [operations.doc_id, finance.doc_id],
                "next_steps",
            ),
        ]

    def _competitive_claims(self, documents) -> list[GeneratedClaim]:
        competition = self.first_doc(documents, "competition")
        explainability = self.first_doc(documents, "explainability")
        approvals = self.first_doc(documents, "approval")
        pricing = self.first_doc(documents, "pricing")
        delivery = self.first_doc(documents, "delivery")
        battlecard = self.first_doc(documents, "battlecard")
        return [
            self.make_claim(
                "A1",
                "Ship a shadow-mode markdown recommender in roughly 6 weeks so analysts can approve recommendations before any live merchant repricing.",
                [competition.doc_id, delivery.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "A2",
                "Differentiate on explainability, enterprise approval workflows, human override, and audit trail coverage where the competitor still looks thin.",
                [explainability.doc_id, approvals.doc_id],
                "evidence",
            ),
            self.make_claim(
                "A3",
                "Protect economics with explicit margin guardrails so discounting does not slip beyond the 8 percent threshold finance already flagged.",
                [pricing.doc_id],
                "risks",
            ),
            self.make_claim(
                "A4",
                "Give sales competitive battlecards alongside the pilot so active deals hear a control-and-speed narrative, not just feature parity.",
                [battlecard.doc_id, delivery.doc_id],
                "next_steps",
            ),
        ]

    def _retention_claims(self, documents) -> list[GeneratedClaim]:
        segment = self.first_doc(documents, "segment")
        onboarding = self.first_doc(documents, "onboarding")
        automation = self.first_doc(documents, "automation")
        security = self.first_doc(documents, "security")
        finance = self.first_doc(documents, "finance")
        competition = self.first_doc(documents, "competition")
        return [
            self.make_claim(
                "A1",
                "Target 50-200 employee clinics in the first 30 days with a retention motion built around faster onboarding and earlier time-to-value.",
                [segment.doc_id, onboarding.doc_id],
                "recommendation",
            ),
            self.make_claim(
                "A2",
                "Use automated renewal nudges, onboarding playbooks, and health-score alerts on the existing event pipeline instead of adding CSM headcount.",
                [automation.doc_id, competition.doc_id],
                "evidence",
            ),
            self.make_claim(
                "A3",
                "Keep proactive outreach PHI-safe so the program respects the security review while still increasing touch frequency.",
                [security.doc_id],
                "risks",
            ),
            self.make_claim(
                "A4",
                "Scale only if the program pays back within 2 quarters and outperforms the templated onboarding playbooks already visible in the market.",
                [finance.doc_id, competition.doc_id],
                "next_steps",
            ),
        ]
