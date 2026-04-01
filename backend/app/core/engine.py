from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple

from .config_loader import AppConfig, load_app_config
from ..dimensions.base import DimensionResult
from ..fusion.base import Fusion
from .class_loader import load_class

# NEW
from .evaluator import Evaluator
from .decision import DecisionMaker


@dataclass(frozen=True)
class EngineRunResult:
    dimension_results: Dict[str, Any]
    final_output: str
    explanation: str
    evaluation: Dict[str, Any]
    decision: Dict[str, Any]


class Engine:
    """
    Orchestrates:
      1) run all dimensions on input
      2) send dimension outputs to all agents
      3) evaluate results (NEW)
      4) decision making (NEW)
      5) fusion (existing)
    """

    def __init__(self, config: AppConfig):
        self.config = config

        # -------------------------
        # Dimensions
        # -------------------------
        self.dimensions: List[Any] = []
        for spec in config.dimensions:
            cls = load_class(spec.class_path)
            kwargs = dict(spec.params)

            if "name" not in kwargs and hasattr(cls, "__annotations__"):
                kwargs["name"] = spec.name

            self.dimensions.append(cls(**kwargs))

        # -------------------------
        # Agents
        # -------------------------
        self.agents: List[Any] = []
        for spec in config.agents:
            cls = load_class(spec.class_path)
            kwargs = dict(spec.params)

            if spec.type == "llm":
                kwargs.setdefault("api_key", config.nvidia.get("api_key"))
                kwargs.setdefault("base_url", config.nvidia.get("base_url", "https://integrate.api.nvidia.com/v1"))

                if config.nvidia.get("model"):
                    kwargs.setdefault("model", config.nvidia["model"])
                if config.nvidia.get("temperature") is not None:
                    kwargs.setdefault("temperature", config.nvidia["temperature"])
                if config.nvidia.get("max_tokens") is not None:
                    kwargs.setdefault("max_tokens", config.nvidia["max_tokens"])

            if "name" not in kwargs and hasattr(cls, "__annotations__"):
                kwargs["name"] = spec.name

            self.agents.append(cls(**kwargs))

        # -------------------------
        # Fusion (existing)
        # -------------------------
        fusion_cls = load_class(config.fusion.class_path)
        self.fusion: Fusion = fusion_cls(**(config.fusion.params or {}))

        # -------------------------
        # NEW: Evaluation + Decision
        # -------------------------
        self.evaluator = Evaluator()
        self.decision_maker = DecisionMaker()

        # -------------------------
        # Dimension weights
        # -------------------------
        self.dimension_weights: Dict[str, float] = {
            d.name: d_weight for d, d_weight in self._iter_dimension_weights()
        }

    def _iter_dimension_weights(self) -> List[Tuple[Any, float]]:
        out: List[Tuple[Any, float]] = []
        by_name = {spec.name: spec.weight for spec in self.config.dimensions}

        for dim in self.dimensions:
            out.append((dim, by_name.get(getattr(dim, "name", ""), 1.0)))

        return out

    def _maybe_parallel_map(self, items: List[Any], fn: Callable[[Any], Any]) -> List[Any]:
        if not self.config.system.get("parallel", False) or len(items) <= 1:
            return [fn(i) for i in items]

        max_workers = int(self.config.system.get("max_workers", 8))

        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futures = [ex.submit(fn, item) for item in items]
            results: List[Any] = [None] * len(items)  # type: ignore

            for idx, fut in enumerate(futures):
                results[idx] = fut.result()

            return results

    def run(self, data: Any) -> EngineRunResult:

        # -------------------------
        # 1) Run Dimensions
        # -------------------------
        def run_dim(dim: Any) -> DimensionResult:
            representation = dim.transform(data)

            return DimensionResult(
                dimension_name=dim.name,
                representation={
                    "data": representation,
                },
            )

        dimension_outputs: List[DimensionResult] = self._maybe_parallel_map(
            self.dimensions, run_dim
        )

        # -------------------------
        # 2) Run Agents per Dimension
        # -------------------------
        def run_agent_for_dimension(dim_out: DimensionResult) -> Tuple[str, Dict[str, Any]]:
            per_agent: Dict[str, Any] = {}

            for agent in self.agents:
                try:
                    res = agent.process(dim_out.representation)
                    per_agent[agent.name] = res.get("output", "")
                except Exception as e:
                    per_agent[agent.name] = f"[ERROR] {str(e)}"

            return (
                dim_out.dimension_name,
                {
                    "representation": dim_out.representation,
                    "agent_outputs": per_agent,
                },
            )

        results: List[Tuple[str, Dict[str, Any]]] = self._maybe_parallel_map(
            dimension_outputs, run_agent_for_dimension
        )

        dimension_results: Dict[str, Any] = {k: v for k, v in results}

        # -------------------------
        # 3) Evaluation Layer (NEW)
        # -------------------------
        scores = self.evaluator.score_dimensions(dimension_results)
        conflicts = self.evaluator.detect_conflicts(dimension_results)
        normalized_scores = self.evaluator.normalize(scores)

        evaluation_output = {
            "scores": scores,
            "normalized_scores": normalized_scores,
            "conflicts": conflicts,
        }

        # -------------------------
        # 4) Decision Layer (NEW)
        # -------------------------
        aggregated = self.decision_maker.aggregate(
            dimension_results,
            self.dimension_weights,
            scores
        )

        optimized = self.decision_maker.optimize(aggregated)
        best = self.decision_maker.select(optimized)

        decision_output = {
            "aggregated": aggregated,
            "optimized": optimized,
            "selected": best,
        }

        # -------------------------
        # 5) Fusion (EXISTING)
        # -------------------------
        fusion_out = self.fusion.fuse(dimension_results, self.dimension_weights)

        return EngineRunResult(
            dimension_results=dimension_results,
            final_output=fusion_out.get("final_output", ""),
            explanation=fusion_out.get("explanation", ""),
            evaluation=evaluation_output,
            decision=decision_output,
        )


def load_engine(config_path: str) -> Engine:
    cfg = load_app_config(config_path)
    return Engine(cfg)