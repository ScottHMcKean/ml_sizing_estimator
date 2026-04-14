"""Cost lookup tables and calculation functions for Databricks ML workload sizing."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd

WORKLOAD_TYPES = ["Training Runs", "Served Models", "Batch Inference", "Interactive Notebooks"]
SIZE_BUCKETS = ["S", "M", "L", "Deep Learning", "LLM"]

WorkloadType = Literal[
    "Training Runs", "Served Models", "Batch Inference", "Interactive Notebooks"
]
SizeBucket = Literal["S", "M", "L", "Deep Learning", "LLM"]

DEFAULT_DBU_PER_HOUR: dict[str, dict[str, float]] = {
    "S":             {"Training Runs": 4,   "Served Models": 5,   "Batch Inference": 4,   "Interactive Notebooks": 8},
    "M":             {"Training Runs": 16,  "Served Models": 10,  "Batch Inference": 16,  "Interactive Notebooks": 32},
    "L":             {"Training Runs": 64,  "Served Models": 20,  "Batch Inference": 64,  "Interactive Notebooks": 64},
    "Deep Learning": {"Training Runs": 112, "Served Models": 112, "Batch Inference": 112, "Interactive Notebooks": 112},
    "LLM":           {"Training Runs": 628, "Served Models": 628, "Batch Inference": 538, "Interactive Notebooks": 538},
}

DEFAULT_DBU_RATES: dict[str, float] = {
    "Training Runs": 0.15,
    "Served Models": 0.07,
    "Batch Inference": 0.15,
    "Interactive Notebooks": 0.40,
}

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def default_costs_df() -> pd.DataFrame:
    """Build a DataFrame of default DBU/hour rates indexed by size bucket."""
    return pd.DataFrame(DEFAULT_DBU_PER_HOUR).T.rename_axis("Size")[WORKLOAD_TYPES]


def default_rates_df() -> pd.DataFrame:
    """Build a single-row DataFrame of $/DBU rates by workload type."""
    return pd.DataFrame([DEFAULT_DBU_RATES]).rename(columns=lambda c: c)


def load_costs(path: Path | None = None) -> pd.DataFrame:
    """Load DBU/hour costs from CSV, falling back to built-in defaults."""
    csv_path = path or DATA_DIR / "default_costs.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path, index_col=0)
        df.index.name = "Size"
        return df
    return default_costs_df()


def load_rates(path: Path | None = None) -> dict[str, float]:
    """Load $/DBU rates from CSV, falling back to built-in defaults."""
    csv_path = path or DATA_DIR / "dbu_rates.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        return df.iloc[0].to_dict()
    return dict(DEFAULT_DBU_RATES)


def save_costs(df: pd.DataFrame, path: Path | None = None) -> None:
    csv_path = path or DATA_DIR / "default_costs.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path)


def save_rates(rates: dict[str, float], path: Path | None = None) -> None:
    csv_path = path or DATA_DIR / "dbu_rates.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([rates]).to_csv(csv_path, index=False)


def calculate_monthly_cost(
    workload_type: str,
    size: str,
    quantity: float,
    hours: float,
    dbu_per_hour: float,
    dbu_rate: float,
) -> float:
    """Calculate estimated monthly dollar cost for a single use case.

    For serving, hours means hours/day (multiplied by 30 days).
    For notebooks, hours means hours/day per cluster (multiplied by 22 working days).
    For training/batch, hours means hours/run (multiplied by quantity directly).
    """
    if workload_type == "Served Models":
        return dbu_rate * dbu_per_hour * hours * quantity * 30
    elif workload_type == "Interactive Notebooks":
        return dbu_rate * dbu_per_hour * hours * quantity * 22
    else:
        return dbu_rate * dbu_per_hour * hours * quantity
