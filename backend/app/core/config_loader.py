from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from dotenv import load_dotenv

from .class_loader import load_class


@dataclass(frozen=True)
class DimensionSpec:
    name: str
    class_path: str
    weight: float
    params: Dict[str, Any]


@dataclass(frozen=True)
class AgentSpec:
    name: str
    type: str
    class_path: str
    params: Dict[str, Any]


@dataclass(frozen=True)
class FusionSpec:
    class_path: str
    params: Dict[str, Any]


@dataclass(frozen=True)
class AppConfig:
    system: Dict[str, Any]
    nvidia: Dict[str, Any]
    dimensions: List[DimensionSpec]
    agents: List[AgentSpec]
    fusion: FusionSpec


GLOBAL_CONFIG: Optional[AppConfig] = None


def _parse_config_dict(raw: Dict[str, Any]) -> AppConfig:
    system = raw.get("system", {}) or {}
    nvidia = raw.get("nvidia", {}) or {}

    dimensions_raw = raw.get("dimensions", []) or []
    dimensions: List[DimensionSpec] = []
    for d in dimensions_raw:
        dimensions.append(
            DimensionSpec(
                name=d["name"],
                class_path=d["class_path"],
                weight=float(d.get("weight", 1.0)),
                params=d.get("params", {}) or {},
            )
        )

    agents_raw = raw.get("agents", []) or []
    agents: List[AgentSpec] = []
    for a in agents_raw:
        agents.append(
            AgentSpec(
                name=a["name"],
                type=a.get("type", "llm"),
                class_path=a["class_path"],
                params=a.get("params", {}) or {},
            )
        )

    fusion_raw = raw.get("fusion", {}) or {}
    fusion = FusionSpec(
        class_path=fusion_raw["class_path"],
        params=fusion_raw.get("params", {}) or {},
    )

    return AppConfig(system=system, nvidia=nvidia, dimensions=dimensions, agents=agents, fusion=fusion)


def load_app_config(config_path: str, *, load_env: bool = True) -> AppConfig:
    """
    Loads YAML config and (optionally) environment variables from `.env`.
    Also resolves required NVIDIA settings before runtime.
    """
    global GLOBAL_CONFIG

    cfg_path = Path(config_path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    # Load `.env` from the current working directory (or the first one found).
    if load_env:
        load_dotenv()  # searches up from cwd

    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    app_cfg = _parse_config_dict(raw)

    # Resolve NVIDIA settings early so the app fails fast if required credentials
    # are missing.
    nvidia_api_key = (os.getenv("NVIDIA_API_KEY") or str(app_cfg.nvidia.get("api_key", ""))).strip()
    nvidia_base_url = (os.getenv("NVIDIA_BASE_URL") or str(app_cfg.nvidia.get("base_url", ""))).strip()

    if not nvidia_api_key:
        raise ValueError(
            "NVIDIA_API_KEY is required. Set it in your environment or .env file before running the app."
        )

    resolved_nvidia = {**app_cfg.nvidia, "api_key": nvidia_api_key}
    if nvidia_base_url:
        resolved_nvidia["base_url"] = nvidia_base_url

    app_cfg = AppConfig(
        system=app_cfg.system,
        nvidia=resolved_nvidia,
        dimensions=app_cfg.dimensions,
        agents=app_cfg.agents,
        fusion=app_cfg.fusion,
    )

    GLOBAL_CONFIG = app_cfg
    return app_cfg


def get_global_config() -> AppConfig:
    if not GLOBAL_CONFIG:
        raise RuntimeError("Global config not loaded. Call `load_app_config(...)` first.")
    return GLOBAL_CONFIG


def resolve_and_validate_class(class_path: str) -> Any:
    """
    Convenience wrapper around dynamic class loader.
    """
    return load_class(class_path)

