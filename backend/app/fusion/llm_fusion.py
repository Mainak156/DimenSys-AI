from __future__ import annotations

import json
from typing import Any, Dict


class LLMFusion:
    """
    Uses NVIDIA LLM to intelligently combine dimension outputs.
    """

    def __init__(self, llm_client):
        self.llm = llm_client

    def fuse(self, dimension_results: Dict[str, Any], weights: Dict[str, float]) -> Dict[str, Any]:

        structured_input = []

        for dim, data in dimension_results.items():
            rep = data.get("representation", {}).get("data", {})

            structured_input.append({
                "dimension": dim,
                "value": rep.get("value"),
                "confidence": rep.get("confidence"),
                "weight": weights.get(dim, 1.0),
                "explanation": rep.get("explanation")
            })

        prompt = f"""
You are an intelligent reasoning system.

Combine the following multi-dimensional analyses into ONE final answer.

Data:
{json.dumps(structured_input, indent=2)}

Instructions:
- Consider importance (weight)
- Consider confidence
- Resolve conflicts
- Produce a clear final answer

Output format:
Final Answer:
Explanation:
"""

        response = self.llm.process(prompt)

        return {
            "final_output": response.get("output", ""),
            "explanation": "LLM-based fusion using structured reasoning."
        }