# ML Sizing Estimator

Estimate monthly Databricks DBU costs for ML workloads. Covers four workload types (training, serving, batch inference, notebooks) across five size buckets (S, M, L, Deep Learning, LLM).

## Quick Start

```bash
uv sync --all-extras
uv run streamlit run app.py
```

## Running Tests

```bash
uv run pytest
```

## Project Structure

- `app.py` -- Streamlit entry point
- `pages/` -- multi-page app (Add Use Case, Cost Config, Review & Export)
- `src/ml_sizing_estimator/` -- cost calculation logic
- `data/` -- CSV files for cost defaults and saved results (volume-backed on Databricks)
- `app.yaml` -- Databricks Apps deployment config
