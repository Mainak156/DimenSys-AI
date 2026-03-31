from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Protocol


class Agent(Protocol):
    """
    Agent processes one dimension representation into an actionable output.
    """

    name: str

    def process(self, dimension_output: Any) -> Dict[str, Any]:
        ...


@dataclass(frozen=True)
class AgentResult:
    dimension_name: str
    agent_name: str
    output: str
    raw: Dict[str, Any]

