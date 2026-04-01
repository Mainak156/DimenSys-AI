from __future__ import annotations

from typing import Any, Dict, Protocol


class Fusion(Protocol):
    """
    Fusion combines outputs from multiple dimensions/agents.

    Expected input:
    {
        "dimension_name": {
            "representation": {...},
            "agent_outputs": {...}
        }
    }
    """

    def fuse(
        self,
        dimension_results: Dict[str, Any],
        weights: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Must return:
        {
            "final_output": str,
            "explanation": str,
            "details": optional
        }
        """
        ...