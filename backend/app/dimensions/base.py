from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol


class Dimension(Protocol):
    """
    Dimension transforms raw input into a structured, explainable representation.
    """

    name: str

    def transform(self, data: Any) -> Dict[str, Any]:
        """
        Must return a structured dictionary with at least:
        - value: main extracted result
        - confidence: (0-1)
        - explanation: human-readable reasoning
        - meta: optional additional info
        """
        ...


@dataclass(frozen=True)
class DimensionOutput:
    """
    Standard structured output of a dimension.
    """

    value: Any
    confidence: float
    explanation: str
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DimensionResult:
    """
    Container used by engine after transformation.
    """

    dimension_name: str
    representation: Dict[str, Any]