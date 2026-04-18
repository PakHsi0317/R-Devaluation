from __future__ import annotations

from abc import ABC, abstractmethod
from collections import OrderedDict

from ..models import EvaluationCase, EvidenceDocument, GeneratedClaim, TokenUsage, WorkflowResult
from ..utils import estimate_tokens, render_citations, unique_list


SECTION_TITLES = OrderedDict(
    [
        ("recommendation", "Recommendation"),
        ("evidence", "Supporting Evidence"),
        ("risks", "Risks And Guardrails"),
        ("next_steps", "Next Steps"),
    ]
)


class Workflow(ABC):
    name = "workflow"
    input_cost_per_1k = 0.0
    output_cost_per_1k = 0.0
    base_latency_ms = 500.0
    step_penalty_ms = 80.0

    @abstractmethod
    def run(self, case: EvaluationCase) -> WorkflowResult:
        raise NotImplementedError

    def make_claim(
        self,
        claim_id: str,
        text: str,
        citations: list[str],
        section: str,
    ) -> GeneratedClaim:
        return GeneratedClaim(
            claim_id=claim_id,
            text=text,
            citations=unique_list(citations),
            section=section,
        )

    def first_doc(self, documents: list[EvidenceDocument], *tags: str) -> EvidenceDocument:
        for tag in tags:
            for document in documents:
                if tag in document.tags:
                    return document
        return documents[0]

    def build_result(
        self,
        case: EvaluationCase,
        claims: list[GeneratedClaim],
        context_documents: list[EvidenceDocument],
        trace: dict,
    ) -> WorkflowResult:
        answer = self.render_answer(case, claims)
        cited_doc_ids = unique_list(
            [doc_id for claim in claims for doc_id in claim.citations]
        )
        input_payload = " ".join(
            [
                case.question,
                case.objective,
                " ".join(document.text for document in context_documents),
            ]
        )
        input_tokens = estimate_tokens(input_payload)
        output_tokens = estimate_tokens(answer)
        steps_count = int(trace.get("steps_count", 1))
        cost_usd = round(
            (input_tokens / 1000.0) * self.input_cost_per_1k
            + (output_tokens / 1000.0) * self.output_cost_per_1k,
            6,
        )
        latency_ms = round(
            self.base_latency_ms
            + steps_count * self.step_penalty_ms
            + input_tokens * 1.6
            + output_tokens * 2.1,
            2,
        )
        return WorkflowResult(
            workflow_name=self.name,
            case_id=case.case_id,
            answer=answer,
            claims=claims,
            retrieved_doc_ids=[document.doc_id for document in context_documents],
            cited_doc_ids=cited_doc_ids,
            token_usage=TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens),
            latency_ms=latency_ms,
            cost_usd=cost_usd,
            trace=trace,
        )

    def render_answer(self, case: EvaluationCase, claims: list[GeneratedClaim]) -> str:
        grouped: dict[str, list[GeneratedClaim]] = {section: [] for section in SECTION_TITLES}
        for claim in claims:
            grouped.setdefault(claim.section, []).append(claim)

        lines = [
            f"# {case.company} | {self.name}",
            "",
            f"Question: {case.question}",
        ]
        for section, title in SECTION_TITLES.items():
            section_claims = grouped.get(section, [])
            if not section_claims:
                continue
            lines.extend(["", f"## {title}"])
            for claim in section_claims:
                lines.append(f"- {claim.text}{render_citations(claim.citations)}")
        return "\n".join(lines).strip()
