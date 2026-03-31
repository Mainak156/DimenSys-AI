import os
import unittest
from unittest.mock import patch

from backend.app.core.config_loader import load_app_config
from backend.app.core.engine import Engine
from backend.app.agents.llm_agent import LLMAgent


class TestEngineRequiresNVIDIA(unittest.TestCase):
    def _config_path(self) -> str:
        # backend/tests/... -> project root is parents[2]
        from pathlib import Path

        return str(Path(__file__).resolve().parents[2] / "configs" / "config.yaml")

    def test_engine_runs_with_nvidia_configuration(self) -> None:
        old = os.environ.get("NVIDIA_API_KEY")
        try:
            os.environ["NVIDIA_API_KEY"] = "test_key_123"
            cfg = load_app_config(self._config_path(), load_env=False)
            cfg.system["parallel"] = False  # reduce complexity/variability in tests

            engine = Engine(cfg)
            with patch.object(LLMAgent, "process", return_value={"output": "stubbed NVIDIA response"}):
                out = engine.run("Explain why test flakiness happens in CI and how to reduce it.")

            self.assertIn("dimension_results", out)
            self.assertIn("final_output", out)
            self.assertIn("explanation", out)

            self.assertIn("[abstract_analysis | weight=0.55]", out["final_output"])
            self.assertIn("[pattern_analysis | weight=0.45]", out["final_output"])
            self.assertIn("stubbed NVIDIA response", out["final_output"])
        finally:
            if old is None:
                os.environ.pop("NVIDIA_API_KEY", None)
            else:
                os.environ["NVIDIA_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()

