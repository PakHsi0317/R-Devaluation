from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class EvidenceDocument:
    doc_id: str
    title: str
    text: str
    tags: list[str] = field(default_factory=list)
    signal: str = "context"

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "EvidenceDocument":
        return cls(
            doc_id=payload["doc_id"],
            title=payload["title"],
            text=payload["text"],
            tags=payload.get("tags", []),
            signal=payload.get("signal", "context"),
        )


@dataclass
class Requirement:
    requirement_id: str
    description: str
    weight: float
    keywords: list[str]
    supporting_doc_ids: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Requirement":
        return cls(
            requirement_id=payload["requirement_id"],
            description=payload["description"],
            weight=float(payload["weight"]),
            keywords=payload.get("keywords", []),
            supporting_doc_ids=payload.get("supporting_doc_ids", []),
        )


@dataclass
class EvaluationCase:
    case_id: str
    task_type: str
    company: str
    question: str
    objective: str
    decision_maker: str
    evidence_documents: list[EvidenceDocument]
    requirements: list[Requirement]
    anti_patterns: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "EvaluationCase":
        return cls(
            case_id=payload["case_id"],
            task_type=payload["task_type"],
            company=payload["company"],
            question=payload["question"],
            objective=payload["objective"],
            decision_maker=payload["decision_maker"],
            evidence_documents=[
                EvidenceDocument.from_dict(item)
                for item in payload.get("evidence_documents", [])
            ],
            requirements=[
                Requirement.from_dict(item)
                for item in payload.get("requirements", [])
            ],
            anti_patterns=payload.get("anti_patterns", []),
        )

    @property
    def doc_map(self) -> dict[str, EvidenceDocument]:
        return {document.doc_id: document for document in self.evidence_documents}


@dataclass
class GeneratedClaim:
    claim_id: str
    text: str
    citations: list[str] = field(default_factory=list)
    section: str = "analysis"


@dataclass
class TokenUsage:
    input_tokens: int
    output_tokens: int


@dataclass
class WorkflowResult:
    workflow_name: str
    case_id: str
    answer: str
    claims: list[GeneratedClaim]
    retrieved_doc_ids: list[str]
    cited_doc_ids: list[str]
    token_usage: TokenUsage
    latency_ms: float
    cost_usd: float
    trace: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScoreCard:
    answer_quality: float
    evidence_grounding: float
    hallucination_rate: float
    latency_ms: float
    cost_usd: float
    composite_score: float = 0.0
    covered_requirements: list[str] = field(default_factory=list)
    missing_requirements: list[str] = field(default_factory=list)
    unsupported_claims: list[str] = field(default_factory=list)
    anti_pattern_hits: list[str] = field(default_factory=list)


@dataclass
class CaseEvaluation:
    case_id: str
    task_type: str
    workflow_name: str
    answer: str
    cited_doc_ids: list[str]
    retrieved_doc_ids: list[str]
    scorecard: ScoreCard
    trace: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowSummary:
    workflow_name: str
    average_quality: float
    average_grounding: float
    average_hallucination_rate: float
    average_latency_ms: float
    average_cost_usd: float
    average_composite_score: float
    wins: int


@dataclass
class ExperimentResult:
    dataset_name: str
    evaluations: list[CaseEvaluation]
    workflow_summaries: list[WorkflowSummary]
    insights: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
