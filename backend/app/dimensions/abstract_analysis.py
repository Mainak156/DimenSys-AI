from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class AbstractAnalysisDimension:
    name: str = "abstract_analysis"
    max_bullets: int = 6

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).strip()

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        if not sentences:
            sentences = [text] if text else []

        summary = " ".join(sentences[:2]).strip() or "No content provided."

        words = re.findall(r"[A-Za-z][A-Za-z0-9'-]{2,}", text.lower())

        stop = {"the","and","for","with","that","this","from","into","are","was","were","will","can","could","should","would","about","your","you","but","not","have","has","had","they","them","their","there","here","what","why","how","when","then","than","which","while","where","who","may","might","also"}

        freq: Dict[str, int] = {}
        for w in words:
            if w in stop:
                continue
            freq[w] = freq.get(w, 0) + 1

        ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
        top_terms = [w for w, _ in ranked[: max(1, self.max_bullets)]]

        bullets: List[str] = [f"Focus on {term}" for term in top_terms]

        # ✅ NEW STRUCTURE
        confidence = min(1.0, len(sentences) / 5)

        return {
            "value": {
                "summary": summary,
                "bullets": bullets[: self.max_bullets],
            },
            "confidence": round(confidence, 2),
            "explanation": "Extracted summary and key themes using sentence segmentation and keyword frequency.",
            "meta": {
                "text_length": len(text),
                "num_sentences": len(sentences),
                "preview": text[:200],
            },
        }