from __future__ import annotations

import json
from pathlib import Path

from .models import EvaluationCase


def load_cases(path: str | Path) -> list[EvaluationCase]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return [EvaluationCase.from_dict(item) for item in payload.get("cases", [])]
