from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class PatternAnalysisDimension:
    """
    Simple, deterministic pattern analysis.

    It computes a top-k keyword list and a lightweight "pattern summary"
    (e.g., whether the text looks question-like or directive-like).
    """

    name: str = "pattern_analysis"
    top_k: int = 8

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).strip()
        lowered = text.lower()

        # Keyword frequency (letters/numbers only, avoid heavy NLP deps).
        tokens = re.findall(r"[A-Za-z][A-Za-z0-9'-]{2,}", lowered)
        stop = {
            "the",
            "and",
            "for",
            "with",
            "that",
            "this",
            "from",
            "into",
            "are",
            "was",
            "were",
            "will",
            "can",
            "could",
            "should",
            "would",
            "about",
            "your",
            "you",
            "but",
            "not",
            "have",
            "has",
            "had",
            "they",
            "them",
            "their",
            "there",
            "here",
            "what",
            "why",
            "how",
            "when",
            "then",
            "than",
            "which",
            "while",
            "where",
            "who",
            "may",
            "might",
            "also",
            "make",
            "makes",
            "reduce",
            "reduce",
            "get",
            "using",
            "use",
        }

        freq: Dict[str, int] = {}
        for t in tokens:
            if t in stop:
                continue
            freq[t] = freq.get(t, 0) + 1

        ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
        keywords = [w for w, _ in ranked[: self.top_k]]

        # Lightweight pattern signals.
        signals: List[str] = []
        if "?" in text:
            signals.append("question-like")
        if any(text.lower().startswith(prefix) for prefix in ("explain", "how", "why", "what", "when", "where", "who")):
            signals.append("instruction-like")
        if any(kw in lowered for kw in ("because", "so that", "therefore")):
            signals.append("reasoning-linked")
        if any(kw in lowered for kw in ("reduce", "improve", "mitigate", "prevent", "fix")):
            signals.append("containment-oriented")

        pattern_summary = " + ".join(signals) if signals else "general"

        return {
            "keywords": keywords,
            "pattern_summary": pattern_summary,
            "text_length": len(text),
            "source_text_preview": text[:200],
        }

