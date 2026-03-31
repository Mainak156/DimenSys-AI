# Dimension-Oriented Agent Framework

A generalized framework where:

- **Dimensions** transform raw user input into structured representations.
- **Agents** (e.g., an LLM agent via NVIDIA) process dimension outputs.
- A **Fusion layer** combines agent results into a final answer.

This repo includes a working example with two sample dimensions and one NVIDIA-backed LLM agent, plus a simple Streamlit UI.

## Project layout

```
project_root/
  backend/
    app/
      core/
      dimensions/
      agents/
      services/
      fusion/
      main.py
    config/
    tests/
  frontend/
    app.py
    components/
  configs/
    config.yaml
  .env.example
  requirements.txt
  README.md
```

## Quickstart

### 1) Create and activate a virtual environment (Windows PowerShell)

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure environment variables

- Copy `.env.example` to `.env`
- Set `NVIDIA_API_KEY`

Optional:
- Set `NVIDIA_BASE_URL` to override the default `https://integrate.api.nvidia.com/v1`

### 4) Run the backend pipeline (CLI)

```bash
python -m backend.app.main --config configs/config.yaml --input "Explain why test flakiness happens in CI and how to reduce it." --pretty
```

### 5) Run the Streamlit frontend

From project root:
```bash
streamlit run frontend/app.py
```

Or, from inside `frontend/`:
```bash
streamlit run app.py
```

## Configuration

All runtime configuration lives in `configs/config.yaml`.

- **`dimensions`**: list of dimension plugins to run
  - `name`: stable identifier (used as key in outputs)
  - `class_path`: import path to the Dimension class
  - `weight`: used by fusion
  - `params`: kwargs passed to the class constructor
- **`agents`**: list of agents to run for each dimension output
  - `class_path`: import path to the Agent class
  - `params`: kwargs passed to the class constructor
- **`fusion`**: fusion implementation and parameters

## How to add a new Dimension

1) Create a new file in `backend/app/dimensions/`, for example `backend/app/dimensions/my_dimension.py` with a class that implements:

- `name: str`
- `transform(data) -> Any`

2) Register it in `configs/config.yaml`:

```yaml
dimensions:
  - name: "my_dimension"
    class_path: "backend.app.dimensions.my_dimension.MyDimension"
    weight: 1.0
    params: {}
```

## How to add a new Agent

1) Create a new file in `backend/app/agents/`, for example `backend/app/agents/my_agent.py` with a class that implements:

- `name: str`
- `process(dimension_output) -> dict`

2) Register it in `configs/config.yaml` under `agents`.

## Notes

- The NVIDIA API is called using an OpenAI-compatible `chat/completions` request shape at:
  - Base URL: `https://integrate.api.nvidia.com/v1`
- The framework is designed for dynamic registration via config-driven class paths.
- NVIDIA-backed execution is required. The app fails fast during config loading if `NVIDIA_API_KEY` is missing.

## Troubleshooting

- **Streamlit says `frontend\\app.py` does not exist**
  - If you already did `cd frontend`, run `streamlit run app.py` (no `frontend/` prefix).
- **PowerShell parse error when running the venv python directly**
  - Use the call operator: `& ".\\.venv\\Scripts\\python.exe" -m backend.app.main ...`

