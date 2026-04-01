from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class TimeDimension:
    name: str = "time_analysis"

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).lower()

        if "long term" in text:
            horizon = "long-term"
        elif "short term" in text or "quick" in text:
            horizon = "short-term"
        else:
            horizon = "unspecified"

        return {
            "value": {
                "time_horizon": horizon,
            },
            "confidence": 0.6,
            "explanation": "Estimated time horizon from context.",
        }