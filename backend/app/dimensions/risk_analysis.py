from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class RiskAnalysisDimension:
    name: str = "risk_analysis"

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).lower()

        risk_keywords = ["risk", "loss", "failure", "danger", "afraid", "uncertain"]
        score = sum(1 for k in risk_keywords if k in text)

        confidence = min(1.0, score / 3)

        level = "low"
        if score >= 3:
            level = "high"
        elif score >= 1:
            level = "medium"

        return {
            "value": {
                "risk_level": level,
                "risk_score": score,
            },
            "confidence": round(confidence, 2),
            "explanation": "Detected risk-related signals in input.",
        }