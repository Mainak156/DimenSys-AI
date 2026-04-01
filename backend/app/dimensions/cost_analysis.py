from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class CostDimension:
    name: str = "cost_analysis"

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).lower()

        if "cheap" in text or "low cost" in text:
            level = "low"
        elif "expensive" in text:
            level = "high"
        else:
            level = "medium"

        return {
            "value": {
                "cost_level": level,
            },
            "confidence": 0.5,
            "explanation": "Estimated cost sensitivity.",
        }