from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class SimpleFusion:
    """
    Enhanced fusion layer.

    Strategy `weighted_concat`:
    - Uses dimension weight + confidence
    - Includes structured dimension insights
    - Produces explainable output
    """

    name: str = "simple_fusion"
    strategy: str = "weighted_concat"

    def fuse(self, dimension_results: Dict[str, Any], weights: Dict[str, float]) -> Dict[str, Any]:
        if self.strategy != "weighted_concat":
            raise ValueError(f"Unknown fusion strategy: {self.strategy}")

        parts: List[str] = []
        explanations: List[str] = []

        for dim_name, dim_payload in dimension_results.items():
            weight = weights.get(dim_name, 1.0)

            # -------------------------
            # Extract structured dimension output
            # -------------------------
            rep = dim_payload.get("representation", {}).get("data", {})

            value = rep.get("value", {})
            confidence = rep.get("confidence", 0.5)
            dim_explanation = rep.get("explanation", "")

            score = round(weight * confidence, 3)

            # -------------------------
            # Agent Outputs
            # -------------------------
            agent_outputs = dim_payload.get("agent_outputs") or {}

            if isinstance(agent_outputs, dict):
                joined = "\n\n".join(
                    [str(v).strip() for _, v in agent_outputs.items() if str(v).strip()]
                ).strip()
            else:
                joined = str(agent_outputs).strip()

            # -------------------------
            # Build section
            # -------------------------
            section_parts = []

            if value:
                section_parts.append(f"🔍 Insight: {value}")

            if joined:
                section_parts.append(f"🤖 Agent:\n{joined}")

            section_text = "\n".join(section_parts).strip()

            if section_text:
                parts.append(
                    f"[{dim_name.upper()} | weight={weight:.2f} | confidence={confidence:.2f} | score={score}]\n{section_text}"
                )

            explanations.append(
                f"{dim_name}: weight={weight:.2f}, confidence={confidence:.2f}, score={score}"
            )

        # -------------------------
        # Final Output
        # -------------------------
        final_output = "\n\n".join(parts).strip() or "No meaningful outputs generated."

        # -------------------------
        # Explanation Layer
        # -------------------------
        weight_summary = ", ".join(
            [f"{k}={weights.get(k, 1.0):.2f}" for k in dimension_results.keys()]
        )

        explanation = (
            "Fusion performed using weighted concatenation with confidence-aware scoring.\n"
            f"Dimension weights: {weight_summary}.\n"
            f"Scoring details: {' | '.join(explanations)}"
        )

        return {
            "dimension_results": dimension_results,
            "final_output": final_output,
            "explanation": explanation,
            "fusion_meta": {
                "strategy": self.strategy,
                "num_dimensions": len(dimension_results),
            },
        }