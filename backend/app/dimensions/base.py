from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class Dimension(Protocol):
    """
    Dimension transforms raw input into a dimension-specific representation.
    """

    name: str

    def transform(self, data: Any) -> Any:
        ...


@dataclass(frozen=True)
class DimensionResult:
    """
    Standard container returned by the engine for each dimension.
    """

    dimension_name: str
    representation: Any

