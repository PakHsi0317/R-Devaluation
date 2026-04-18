from __future__ import annotations

from .models import EvaluationCase, EvidenceDocument
from .utils import tokenize


def _document_score(
    query_tokens: set[str],
    document: EvidenceDocument,
    preferred_tags: list[str] | None = None,
) -> float:
    document_tokens = tokenize(
        " ".join([document.title, document.text, " ".join(document.tags)])
    )
    overlap = len(query_tokens & document_tokens)
    tag_bonus = 0.0
    for tag in preferred_tags or []:
        if tag in document.tags:
            tag_bonus += 1.5
    signal_bonus = 0.2 if document.signal in {"opportunity", "risk", "constraint"} else 0.0
    return overlap + tag_bonus + signal_bonus


def retrieve_documents(
    case: EvaluationCase,
    query: str,
    limit: int = 4,
    preferred_tags: list[str] | None = None,
) -> list[EvidenceDocument]:
    query_tokens = tokenize(query)
    scored_documents = sorted(
        (
            (
                _document_score(query_tokens, document, preferred_tags),
                index,
                document,
            )
            for index, document in enumerate(case.evidence_documents)
        ),
        key=lambda item: (-item[0], item[1]),
    )
    selected = [document for score, _, document in scored_documents if score > 0][:limit]
    if selected:
        return selected
    return case.evidence_documents[:limit]


def retrieve_by_themes(
    case: EvaluationCase,
    theme_queries: dict[str, str],
    preferred_tags: dict[str, list[str]] | None = None,
    limit_per_theme: int = 2,
) -> tuple[list[EvidenceDocument], dict[str, list[str]]]:
    collected: list[EvidenceDocument] = []
    trace: dict[str, list[str]] = {}
    seen: set[str] = set()
    for theme, query in theme_queries.items():
        documents = retrieve_documents(
            case,
            query,
            limit=limit_per_theme,
            preferred_tags=(preferred_tags or {}).get(theme, []),
        )
        trace[theme] = [document.doc_id for document in documents]
        for document in documents:
            if document.doc_id in seen:
                continue
            seen.add(document.doc_id)
            collected.append(document)
    return collected, trace
