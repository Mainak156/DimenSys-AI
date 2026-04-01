from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class PriorityDimension:
    name: str = "priority_analysis"

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).lower()

        urgent_words = ["urgent", "immediately", "asap", "quick", "now"]
        score = sum(1 for w in urgent_words if w in text)

        level = "low"
        if score >= 2:
            level = "high"
        elif score == 1:
            level = "medium"

        return {
            "value": {
                "priority": level,
            },
            "confidence": round(min(1.0, score / 2), 2),
            "explanation": "Evaluated urgency of the request.",
        }