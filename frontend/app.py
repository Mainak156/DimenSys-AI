from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

import streamlit as st


# Ensure `backend` is importable when running `streamlit run frontend/app.py`.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.engine import load_engine  # noqa: E402


st.set_page_config(page_title="Dimension-Oriented Agent Framework", layout="wide")
st.title("DimenSys AI")

with st.sidebar:
    st.header("Configuration")
    config_path = st.text_input("Config YAML", value="configs/config.yaml")
    parallel = st.checkbox("Enable parallel execution", value=True)
    st.caption("Parallelization affects dimension + agent execution (thread pool).")

user_input = st.text_area("Input", height=120, placeholder="Describe what you want analyzed...")

run = st.button("Run", type="primary", disabled=not bool(user_input.strip()))


def _maybe_patch_parallel_in_config(engine_input: Dict[str, Any], enable_parallel: bool) -> None:
    # This is a small UI convenience: we don't rewrite the YAML file.
    system = engine_input.get("system") or {}
    system["parallel"] = enable_parallel
    engine_input["system"] = system


if run:
    try:
        if not Path(config_path).exists():
            st.error(f"Config not found: {config_path}")
            st.stop()

        engine = load_engine(config_path)
        # UI override: parallel flag
        engine.config.system["parallel"] = parallel  # type: ignore[attr-defined]

        result = engine.run(user_input)

        st.subheader("Final Output")
        st.write(result.get("final_output", ""))
        st.caption(result.get("explanation", ""))

        st.subheader("Per-Dimension Results")
        dim_results = result.get("dimension_results") or {}
        for dim_name, payload in dim_results.items():
            with st.expander(f"Dimension: {dim_name}", expanded=False):
                st.markdown("**Representation**")
                st.json(payload.get("representation") or {})
                st.markdown("**Agent Outputs**")
                st.json(payload.get("agent_outputs") or {})

        st.subheader("Raw Response")
        st.json(result)
    except Exception as e:
        st.error(str(e))

