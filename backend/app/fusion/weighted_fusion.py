from __future__ import annotations

from typing import Any, Dict


class WeightedFusion:
    """
    Rule-based intelligent fusion using:
    - dimension weights
    - confidence scores
    """

    def fuse(self, dimension_results: Dict[str, Any], weights: Dict[str, float]) -> Dict[str, Any]:

        combined_text = []
        explanations = []

        for dim, data in dimension_results.items():
            rep = data.get("representation", {}).get("data", {})

            value = rep.get("value", {})
            confidence = rep.get("confidence", 0.5)

            weight = weights.get(dim, 1.0)
            score = weight * confidence

            combined_text.append(f"[{dim.upper()} | score={round(score,2)}] → {value}")
            explanations.append(f"{dim}: weight={weight}, confidence={confidence}")

        final_output = "\n".join(combined_text)

        return {
            "final_output": final_output,
            "explanation": "Weighted fusion based on dimension importance and confidence.",
            "details": {
                "weights": weights,
                "dimensions_used": list(dimension_results.keys())
            }
        }