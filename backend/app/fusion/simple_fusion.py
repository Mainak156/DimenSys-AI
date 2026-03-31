from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from .base import Fusion


@dataclass
class SimpleFusion:
    """
    A small fusion layer.

    Strategy `weighted_concat`:
    - Each dimension's agent output is labeled and concatenated.
    - The weight is included as a multiplier hint to the explanation.
    """

    name: str = "simple_fusion"
    strategy: str = "weighted_concat"

    def fuse(self, dimension_results: Dict[str, Any], weights: Dict[str, float]) -> Dict[str, Any]:
        if self.strategy != "weighted_concat":
            raise ValueError(f"Unknown fusion strategy: {self.strategy}")

        parts: list[str] = []
        for dim_name, dim_payload in dimension_results.items():
            w = weights.get(dim_name, 1.0)

            # Engine produces:
            #   { representation: ..., agent_outputs: {agent_name: "..."} }
            agent_outputs = dim_payload.get("agent_outputs") or {}
            if isinstance(agent_outputs, dict):
                # Prefer concatenating all agent outputs for this dimension.
                joined = "\n\n".join(
                    [str(v).strip() for _, v in agent_outputs.items() if str(v).strip()]
                ).strip()
            else:
                joined = str(agent_outputs).strip()

            if joined:
                parts.append(f"[{dim_name} | weight={w:.2f}]\n{joined}")

        final_output = "\n\n".join(parts).strip() or "No agent outputs were produced."

        weight_summary = ", ".join([f"{k}={weights.get(k, 1.0):.2f}" for k in dimension_results.keys()])
        explanation = (
            "Fusion via weighted concatenation of per-dimension agent responses. "
            f"Dimension weights used: {weight_summary}."
        )

        return {
            "dimension_results": dimension_results,
            "final_output": final_output,
            "explanation": explanation,
        }

