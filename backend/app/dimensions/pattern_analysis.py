from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class PatternAnalysisDimension:
    name: str = "pattern_analysis"
    top_k: int = 8

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).strip()
        lowered = text.lower()

        tokens = re.findall(r"[A-Za-z][A-Za-z0-9'-]{2,}", lowered)

        stop = {
            "the","and","for","with","that","this","from","into","are","was","were",
            "will","can","could","should","would","about","your","you","but","not",
            "have","has","had","they","them","their","there","here","what","why",
            "how","when","then","than","which","while","where","who","may","might",
            "also","make","makes","reduce","get","using","use"
        }

        # -------------------------
        # Keyword Extraction
        # -------------------------
        freq: Dict[str, int] = {}
        for t in tokens:
            if t in stop:
                continue
            freq[t] = freq.get(t, 0) + 1

        ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
        keywords = [w for w, _ in ranked[: self.top_k]]

        # -------------------------
        # Pattern Signals
        # -------------------------
        signals: List[str] = []

        if "?" in text:
            signals.append("question-like")

        if any(text.lower().startswith(p) for p in ("explain", "how", "why", "what")):
            signals.append("instruction-like")

        if any(k in lowered for k in ("because", "therefore")):
            signals.append("reasoning-linked")

        if any(k in lowered for k in ("reduce", "improve", "fix", "suggest")):
            signals.append("decision-seeking")

        pattern_summary = " + ".join(signals) if signals else "general"

        # -------------------------
        # ✅ FIXED CONFIDENCE
        # -------------------------
        confidence = min(1.0, len(keywords) / max(1, self.top_k))

        # -------------------------
        # RETURN STRUCTURE
        # -------------------------
        return {
            "value": {
                "keywords": keywords,
                "pattern_type": pattern_summary,
            },
            "confidence": round(confidence, 2),
            "explanation": "Detected patterns using keyword frequency and heuristic signal detection.",
            "meta": {
                "text_length": len(text),
                "num_keywords": len(keywords),
                "preview": text[:200],
            },
        }