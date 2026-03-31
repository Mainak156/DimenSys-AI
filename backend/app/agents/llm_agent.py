from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from ..services.nvidia_client import NVIDIAChatClient


@dataclass
class LLMAgent:
    """
    LLM-backed agent using NVIDIA integrate API.

    Expects dimension_output to be converted into a user prompt.
    """

    name: str = "nvidia_llm"
    system_prompt: str = ""
    model: str = "openai/gpt-oss-120b"
    temperature: float = 0.2
    max_tokens: int = 512
    api_key: str = ""
    base_url: str = "https://integrate.api.nvidia.com/v1"

    def __post_init__(self) -> None:
        if not self.api_key.strip():
            raise ValueError("LLMAgent requires NVIDIA_API_KEY. Configure it before starting the app.")

    def _build_user_prompt(self, dimension_output: Any) -> str:
        return (
            "Dimension representation (JSON):\n"
            f"{dimension_output}\n\n"
            "Task: Write a concise, high-quality answer using only the information in the dimension representation."
        )

    def process(self, dimension_output: Any) -> Dict[str, Any]:
        client = NVIDIAChatClient(api_key=self.api_key, base_url=self.base_url)

        messages = []
        if self.system_prompt.strip():
            messages.append({"role": "system", "content": self.system_prompt.strip()})
        messages.append({"role": "user", "content": self._build_user_prompt(dimension_output)})

        result = client.create_chat_completion(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )

        # OpenAI-compatible shape.
        content = (
            result.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )

        return {
            "output": content,
            "raw": result,
        }

