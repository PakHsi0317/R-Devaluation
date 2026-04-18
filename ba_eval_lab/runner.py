from __future__ import annotations

from .metrics import evaluate_run, summarize_experiment
from .models import EvaluationCase, ExperimentResult
from .workflows import default_workflows


def run_experiment(
    cases: list[EvaluationCase],
    workflows=None,
    dataset_name: str = "business_analyst_cases",
) -> ExperimentResult:
    selected_workflows = workflows or default_workflows()
    evaluations = []
    for case in cases:
        for workflow in selected_workflows:
            result = workflow.run(case)
            evaluations.append(evaluate_run(case, result))
    return summarize_experiment(dataset_name=dataset_name, evaluations=evaluations)
