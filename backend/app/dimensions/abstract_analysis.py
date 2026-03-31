from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List

from .base import Dimension


@dataclass
class AbstractAnalysisDimension:
    """
    Simple, deterministic "abstract analysis" dimension.

    It extracts a short abstract summary and a small list of key bullet points.
    """

    name: str = "abstract_analysis"
    max_bullets: int = 6

    def transform(self, data: Any) -> Dict[str, Any]:
        text = str(data).strip()

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        if not sentences:
            sentences = [text] if text else []

        # Summary: first 1-2 sentences.
        summary_sentences = sentences[:2]
        summary = " ".join(summary_sentences).strip() or "No content provided."

        # Bullets: extract "content-y" phrases based on simple heuristics.
        # We avoid too much NLP to keep this deterministic and dependency-free.
        words = re.findall(r"[A-Za-z][A-Za-z0-9'-]{2,}", text.lower())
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
        }
        freq: Dict[str, int] = {}
        for w in words:
            if w in stop:
                continue
            freq[w] = freq.get(w, 0) + 1

        ranked = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)
        top_terms = [w for w, _ in ranked[: max(1, self.max_bullets)]]

        # Represent bullets as short "themes" rather than raw tokens.
        bullets: List[str] = []
        for term in top_terms:
            bullets.append(f"Focus on {term}")

        return {
            "summary": summary,
            "bullets": bullets[: self.max_bullets],
            "source_text_preview": text[:200],
        }

