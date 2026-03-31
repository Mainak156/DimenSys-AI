from __future__ import annotations

from typing import Any, Dict, Protocol


class Fusion(Protocol):
    """
    Fusion combines outputs from multiple agents/dimensions.
    """

    def fuse(self, dimension_results: Dict[str, Any], weights: Dict[str, float]) -> Dict[str, Any]:
        ...

