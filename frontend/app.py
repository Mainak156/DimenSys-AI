from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st


# Ensure backend is importable
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.core.engine import load_engine


# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="DimenSys AI",
    layout="wide",
    page_icon="🧠"
)

# -------------------------
# HEADER
# -------------------------
st.markdown("""
# 🧠 DimenSys AI  
### *Multi-Dimensional AI Reasoning Framework*
""")

st.markdown("---")


# -------------------------
# SIDEBAR
# -------------------------
with st.sidebar:
    st.header("⚙️ Configuration")

    config_path = st.text_input("Config YAML", value="configs/config.yaml")
    parallel = st.toggle("⚡ Parallel Execution", value=True)

    st.markdown("---")
    st.caption("Built for Explainable AI & Decision Intelligence")


# -------------------------
# INPUT SECTION
# -------------------------
st.markdown("## 📝 Enter Input")

user_input = st.text_area(
    "User Input",
    height=120,
    placeholder="Describe what you want analyzed...",
    label_visibility="collapsed"
)

run = st.button("🚀 Run Analysis", use_container_width=True)


# -------------------------
# RUN ENGINE
# -------------------------
if run and user_input.strip():
    try:
        if not Path(config_path).exists():
            st.error(f"❌ Config not found: {config_path}")
            st.stop()

        engine = load_engine(config_path)
        engine.config.system["parallel"] = parallel

        with st.spinner("🧠 Processing through DimenSys AI pipeline..."):
            result = engine.run(user_input)

        st.markdown("---")

        # =========================
        # FINAL OUTPUT
        # =========================
        st.markdown("## 🎯 Final Output")

        st.markdown("### 💡 Recommendation")

        for dim_name, payload in result.dimension_results.items():
            agent_outputs = payload.get("agent_outputs", {})

            for agent, text in agent_outputs.items():
                if text:
                    st.markdown(text)
                    break

        with st.expander("💡 Explanation"):
            st.write(result.explanation)

        st.markdown("---")

        # =========================
        # DIMENSION ANALYSIS
        # =========================
        st.markdown("## 🧩 Dimension Analysis")

        dim_results = result.dimension_results or {}

        # 🔷 GROUPING
        groups = {
            "Core Understanding": ["abstract_analysis"],
            "Intent & Context": ["pattern_analysis"],
            "Decision Factors": [
                "risk_analysis",
                "priority_analysis",
                "time_analysis",
                "cost_analysis",
            ],
        }

        # 🎨 ICONS
        icons = {
            "abstract_analysis": "🧠",
            "pattern_analysis": "🎯",
            "risk_analysis": "⚠️",
            "priority_analysis": "⚡",
            "time_analysis": "⏳",
            "cost_analysis": "💰",
        }

        for group, dims in groups.items():
            st.markdown(f"### 🔷 {group}")

            cols = st.columns(len(dims))

            for i, dim in enumerate(dims):
                payload = dim_results.get(dim)

                if not payload:
                    continue

                with cols[i]:
                    rep = payload.get("representation", {}).get("data", {})
                    value = rep.get("value", {})

                    nice_name = dim.replace("_", " ").title()
                    icon = icons.get(dim, "🔹")

                    st.markdown(f"#### {icon} {nice_name}")

                    # Confidence
                    confidence = rep.get("confidence", 0)
                    st.progress(min(max(confidence, 0.0), 1.0))
                    st.caption(f"Confidence: {confidence:.2f}")

                    # Clean display
                    if dim == "abstract_analysis":
                        st.markdown(f"**Insight:** {value.get('summary', '')}")

                    elif dim == "pattern_analysis":
                        st.markdown(f"**Intent:** {value.get('pattern_type', 'general')}")

                    elif dim == "risk_analysis":
                        st.markdown(f"**Risk Level:** {value.get('risk_level', 'medium')}")

                    elif dim == "priority_analysis":
                        st.markdown(f"**Priority:** {value.get('priority', 'medium')}")

                    elif dim == "time_analysis":
                        st.markdown(f"**Time Horizon:** {value.get('time_horizon', 'moderate')}")

                    elif dim == "cost_analysis":
                        st.markdown(f"**Cost Sensitivity:** {value.get('cost_level', 'medium')}")

                    # Optional keywords
                    if "keywords" in value:
                        st.markdown("**Keywords:**")
                        st.write(", ".join(value["keywords"]))

        st.markdown("---")

        # =========================
        # EVALUATION
        # =========================
        st.markdown("## 📊 Evaluation Layer")

        evaluation = result.evaluation or {}

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Scores")
            st.bar_chart(evaluation.get("scores", {}))

            st.markdown("### Normalized")
            st.bar_chart(evaluation.get("normalized_scores", {}))

        with col2:
            st.markdown("### ⚠️ Conflicts")
            conflicts = evaluation.get("conflicts", [])

            if conflicts:
                for c in conflicts:
                    st.warning(c)
            else:
                st.success("No conflicts detected")

        st.markdown("---")

        # =========================
        # DECISION
        # =========================
        st.markdown("## 🧠 Decision Layer")

        decision = result.decision or {}

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Aggregated Scores")
            st.bar_chart(decision.get("aggregated", {}))

        with col2:
            st.markdown("### 🏆 Selected Dimension")

            selected = decision.get("selected", None)

            if selected:
                nice_selected = selected[0].replace("_", " ").title()
                st.success(f"{nice_selected} (Score: {selected[1]:.2f})")
            else:
                st.info("No selection made")

        st.markdown("---")

        # =========================
        # DETAILS
        # =========================
        st.markdown("## 🔍 Detailed Breakdown")

        for dim_name, payload in dim_results.items():
            nice_name = dim_name.replace("_", " ").title()

            with st.expander(f"📌 {nice_name}"):
                st.markdown("### 🧠 Representation")
                st.json(payload.get("representation", {}))

                st.markdown("### 🤖 Agent Outputs")
                st.json(payload.get("agent_outputs", {}))

        # =========================
        # RAW DEBUG
        # =========================
        with st.expander("🧾 Raw Output (Debug)"):
            st.json(result.__dict__)

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")