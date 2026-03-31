from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

from .core.engine import load_engine


def main() -> None:
    parser = argparse.ArgumentParser(description="Dimension-Oriented Agent Framework CLI")
    parser.add_argument("--config", type=str, default="configs/config.yaml", help="Path to config.yaml")
    parser.add_argument("--input", type=str, required=True, help="User input text")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args()

    config_path = args.config
    if not Path(config_path).exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    engine = load_engine(config_path)
    out: Dict[str, Any] = engine.run(args.input)

    if args.pretty:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()

