"""Tests for cost calculation and data loading functions."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ml_sizing_estimator.costs import (
    calculate_monthly_cost,
    default_costs_df,
    default_rates_df,
    load_costs,
    load_rates,
    save_costs,
    save_rates,
    WORKLOAD_TYPES,
    SIZE_BUCKETS,
)


def test_default_costs_df_shape():
    df = default_costs_df()
    assert list(df.columns) == WORKLOAD_TYPES
    assert list(df.index) == SIZE_BUCKETS


def test_default_rates_df_columns():
    df = default_rates_df()
    assert list(df.columns) == WORKLOAD_TYPES
    assert len(df) == 1


def test_load_costs_returns_defaults_when_no_file(tmp_path):
    df = load_costs(tmp_path / "nonexistent.csv")
    expected = default_costs_df()
    assert df.equals(expected)


def test_save_and_load_costs_roundtrip(tmp_path):
    original = default_costs_df()
    csv_path = tmp_path / "costs.csv"
    save_costs(original, csv_path)
    loaded = load_costs(csv_path)
    assert original.equals(loaded)


def test_save_and_load_rates_roundtrip(tmp_path):
    original = {"Training Runs": 0.20, "Served Models": 0.10, "Batch Inference": 0.20, "Interactive Notebooks": 0.50}
    csv_path = tmp_path / "rates.csv"
    save_rates(original, csv_path)
    loaded = load_rates(csv_path)
    assert loaded == pytest.approx(original)


def test_calculate_training_cost():
    cost = calculate_monthly_cost(
        workload_type="Training Runs",
        size="M",
        quantity=10,
        hours=2.0,
        dbu_per_hour=16,
        dbu_rate=0.15,
    )
    assert cost == pytest.approx(0.15 * 16 * 2.0 * 10)


def test_calculate_serving_cost():
    cost = calculate_monthly_cost(
        workload_type="Served Models",
        size="S",
        quantity=1,
        hours=24.0,
        dbu_per_hour=5,
        dbu_rate=0.07,
    )
    assert cost == pytest.approx(0.07 * 5 * 24.0 * 1 * 30)


def test_calculate_notebook_cost():
    cost = calculate_monthly_cost(
        workload_type="Interactive Notebooks",
        size="M",
        quantity=3,
        hours=8.0,
        dbu_per_hour=32,
        dbu_rate=0.40,
    )
    assert cost == pytest.approx(0.40 * 32 * 8.0 * 3 * 22)


def test_calculate_batch_cost():
    cost = calculate_monthly_cost(
        workload_type="Batch Inference",
        size="L",
        quantity=5,
        hours=3.0,
        dbu_per_hour=64,
        dbu_rate=0.15,
    )
    assert cost == pytest.approx(0.15 * 64 * 3.0 * 5)
