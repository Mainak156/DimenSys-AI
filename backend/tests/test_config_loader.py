import os
import unittest
from pathlib import Path


from backend.app.core.config_loader import load_app_config


class TestConfigLoader(unittest.TestCase):
    @staticmethod
    def _config_path() -> str:
        # backend/tests/... -> project root is parents[2]
        return str(Path(__file__).resolve().parents[2] / "configs" / "config.yaml")

    def test_injects_nvidia_api_key_from_env_when_present(self) -> None:
        old = os.environ.get("NVIDIA_API_KEY")
        try:
            os.environ["NVIDIA_API_KEY"] = "test_key_123"
            cfg = load_app_config(self._config_path(), load_env=False)
            self.assertIn("api_key", cfg.nvidia)
            self.assertEqual(cfg.nvidia["api_key"], "test_key_123")
        finally:
            if old is None:
                os.environ.pop("NVIDIA_API_KEY", None)
            else:
                os.environ["NVIDIA_API_KEY"] = old

    def test_requires_nvidia_api_key_when_missing(self) -> None:
        old = os.environ.get("NVIDIA_API_KEY")
        try:
            os.environ.pop("NVIDIA_API_KEY", None)
            with self.assertRaisesRegex(ValueError, "NVIDIA_API_KEY is required"):
                load_app_config(self._config_path(), load_env=False)
        finally:
            if old is None:
                os.environ.pop("NVIDIA_API_KEY", None)
            else:
                os.environ["NVIDIA_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()

