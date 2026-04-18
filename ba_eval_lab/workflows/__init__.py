from .multi_stage import MultiStageAgentWorkflow
from .prompting import PromptingWorkflow
from .rag import RAGWorkflow


def default_workflows():
    return [PromptingWorkflow(), RAGWorkflow(), MultiStageAgentWorkflow()]
