from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

from .core.engine import load_engine, EngineRunResult


def serialize_result(result: EngineRunResult) -> Dict[str, Any]:
    """
    Convert EngineRunResult into JSON-serializable dict.
    """
    return {
        "dimension_results": result.dimension_results,
        "final_output": result.final_output,
        "explanation": result.explanation,
        "evaluation": result.evaluation,
        "decision": result.decision,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DimenSys AI CLI - Multi-Dimensional Reasoning Engine"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="configs/config.yaml",
        help="Path to config.yaml",
    )

    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="User input text",
    )

    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print only final output (clean view)",
    )

    args = parser.parse_args()

    config_path = args.config

    if not Path(config_path).exists():
        raise FileNotFoundError(f"Config not found: {config_path}")

    # -------------------------
    # Run Engine
    # -------------------------
    engine = load_engine(config_path)
    result = engine.run(args.input)

    # -------------------------
    # Output Modes
    # -------------------------
    if args.summary:
        print("\n=== FINAL OUTPUT ===\n")
        print(result.final_output)
        print("\n=== EXPLANATION ===\n")
        print(result.explanation)
        return

    result_dict = serialize_result(result)

    if args.pretty:
        print(json.dumps(result_dict, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(result_dict, ensure_ascii=False))


if __name__ == "__main__":
    main()