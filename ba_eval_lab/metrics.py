from __future__ import annotations

from collections import defaultdict

from .models import CaseEvaluation, EvaluationCase, ExperimentResult, ScoreCard, WorkflowResult, WorkflowSummary
from .utils import contains_phrase


def evaluate_run(case: EvaluationCase, result: WorkflowResult) -> CaseEvaluation:
    answer = result.answer
    total_weight = sum(requirement.weight for requirement in case.requirements) or 1.0
    covered_requirements: list[str] = []
    missing_requirements: list[str] = []
    weighted_quality = 0.0

    for requirement in case.requirements:
        keyword_hits = sum(1 for keyword in requirement.keywords if contains_phrase(answer, keyword))
        coverage = keyword_hits / max(1, len(requirement.keywords))
        weighted_quality += coverage * requirement.weight
        if coverage >= 0.5:
            covered_requirements.append(requirement.requirement_id)
        else:
            missing_requirements.append(requirement.requirement_id)

    anti_pattern_hits = [
        phrase for phrase in case.anti_patterns if contains_phrase(answer, phrase)
    ]
    answer_quality = max(0.0, weighted_quality / total_weight - 0.12 * len(anti_pattern_hits))

    valid_doc_ids = set(case.doc_map)
    unsupported_claims = [
        claim.text
        for claim in result.claims
        if not claim.citations or any(citation not in valid_doc_ids for citation in claim.citations)
    ]
    hallucination_rate = len(unsupported_claims) / max(1, len(result.claims))

    gold_doc_ids = {
        doc_id
        for requirement in case.requirements
        for doc_id in requirement.supporting_doc_ids
    }
    evidence_coverage = len(gold_doc_ids & set(result.cited_doc_ids)) / max(1, len(gold_doc_ids))
    supported_claim_ratio = 1.0 - hallucination_rate
    evidence_grounding = 0.55 * supported_claim_ratio + 0.45 * evidence_coverage

    scorecard = ScoreCard(
        answer_quality=round(answer_quality, 4),
        evidence_grounding=round(evidence_grounding, 4),
        hallucination_rate=round(hallucination_rate, 4),
        latency_ms=result.latency_ms,
        cost_usd=result.cost_usd,
        covered_requirements=covered_requirements,
        missing_requirements=missing_requirements,
        unsupported_claims=unsupported_claims,
        anti_pattern_hits=anti_pattern_hits,
    )
    return CaseEvaluation(
        case_id=case.case_id,
        task_type=case.task_type,
        workflow_name=result.workflow_name,
        answer=result.answer,
        cited_doc_ids=result.cited_doc_ids,
        retrieved_doc_ids=result.retrieved_doc_ids,
        scorecard=scorecard,
        trace=result.trace,
    )


def attach_composite_scores(evaluations: list[CaseEvaluation]) -> None:
    grouped: dict[str, list[CaseEvaluation]] = defaultdict(list)
    for evaluation in evaluations:
        grouped[evaluation.case_id].append(evaluation)

    for case_evaluations in grouped.values():
        best_latency = min(item.scorecard.latency_ms for item in case_evaluations)
        best_cost = min(item.scorecard.cost_usd for item in case_evaluations)
        for evaluation in case_evaluations:
            latency_efficiency = best_latency / max(best_latency, evaluation.scorecard.latency_ms)
            cost_efficiency = best_cost / max(best_cost, evaluation.scorecard.cost_usd)
            evaluation.scorecard.composite_score = round(
                0.45 * evaluation.scorecard.answer_quality
                + 0.25 * evaluation.scorecard.evidence_grounding
                + 0.15 * (1.0 - evaluation.scorecard.hallucination_rate)
                + 0.10 * latency_efficiency
                + 0.05 * cost_efficiency,
                4,
            )


def summarize_experiment(
    dataset_name: str,
    evaluations: list[CaseEvaluation],
) -> ExperimentResult:
    attach_composite_scores(evaluations)
    by_workflow: dict[str, list[CaseEvaluation]] = defaultdict(list)
    for evaluation in evaluations:
        by_workflow[evaluation.workflow_name].append(evaluation)

    winners: dict[str, str] = {}
    by_case: dict[str, list[CaseEvaluation]] = defaultdict(list)
    for evaluation in evaluations:
        by_case[evaluation.case_id].append(evaluation)
    for case_id, case_evaluations in by_case.items():
        winner = max(case_evaluations, key=lambda item: item.scorecard.composite_score)
        winners[case_id] = winner.workflow_name

    summaries: list[WorkflowSummary] = []
    for workflow_name, workflow_evaluations in sorted(by_workflow.items()):
        summaries.append(
            WorkflowSummary(
                workflow_name=workflow_name,
                average_quality=round(
                    sum(item.scorecard.answer_quality for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    4,
                ),
                average_grounding=round(
                    sum(item.scorecard.evidence_grounding for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    4,
                ),
                average_hallucination_rate=round(
                    sum(item.scorecard.hallucination_rate for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    4,
                ),
                average_latency_ms=round(
                    sum(item.scorecard.latency_ms for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    2,
                ),
                average_cost_usd=round(
                    sum(item.scorecard.cost_usd for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    6,
                ),
                average_composite_score=round(
                    sum(item.scorecard.composite_score for item in workflow_evaluations)
                    / len(workflow_evaluations),
                    4,
                ),
                wins=sum(1 for winner in winners.values() if winner == workflow_name),
            )
        )

    best_quality = max(summaries, key=lambda item: item.average_quality)
    best_grounding = max(summaries, key=lambda item: item.average_grounding)
    cheapest = min(summaries, key=lambda item: item.average_cost_usd)
    fastest = min(summaries, key=lambda item: item.average_latency_ms)
    insights = [
        f"{best_quality.workflow_name} delivered the strongest answer quality across the benchmark.",
        f"{best_grounding.workflow_name} achieved the best evidence grounding and reliability profile.",
        f"{cheapest.workflow_name} was the lowest-cost workflow, while {fastest.workflow_name} was the fastest.",
    ]
    summaries.sort(key=lambda item: (-item.average_composite_score, item.workflow_name))
    return ExperimentResult(
        dataset_name=dataset_name,
        evaluations=evaluations,
        workflow_summaries=summaries,
        insights=insights,
    )
