"""Add Use Case page -- 5-question form for each ML workload."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import streamlit as st

from ml_sizing_estimator.costs import (
    WORKLOAD_TYPES,
    SIZE_BUCKETS,
    calculate_monthly_cost,
    load_costs,
    load_rates,
)

if "use_cases" not in st.session_state:
    st.session_state["use_cases"] = []

st.title("Add Use Case")

HOURS_HELP = {
    "Training Runs": "Average hours per training run",
    "Served Models": "Hours per day the endpoint is active",
    "Batch Inference": "Average hours per inference run",
    "Interactive Notebooks": "Average hours per day per cluster",
}

QUANTITY_HELP = {
    "Training Runs": "Number of training runs per month",
    "Served Models": "Number of serving endpoints",
    "Batch Inference": "Number of inference runs per month",
    "Interactive Notebooks": "Number of active clusters / users",
}

with st.form("add_use_case", clear_on_submit=True):
    workload_type = st.selectbox("Workload Type", WORKLOAD_TYPES)
    name = st.text_input("Use Case Name", placeholder="e.g. Churn prediction model training")
    size = st.selectbox("Size Bucket", SIZE_BUCKETS)
    quantity = st.number_input(
        QUANTITY_HELP.get(workload_type, "Quantity per month"),
        min_value=1,
        value=1,
        step=1,
    )
    hours = st.number_input(
        HOURS_HELP.get(workload_type, "Hours per unit"),
        min_value=0.5,
        value=2.0,
        step=0.5,
    )
    team = st.text_input("Team / Department (optional)", placeholder="e.g. Data Science")

    submitted = st.form_submit_button("Add Use Case", type="primary")

if submitted:
    if not name.strip():
        st.error("Please enter a use case name.")
    else:
        costs_df = load_costs()
        rates = load_rates()
        dbu_per_hour = costs_df.loc[size, workload_type]
        dbu_rate = rates[workload_type]
        monthly_cost = calculate_monthly_cost(
            workload_type=workload_type,
            size=size,
            quantity=quantity,
            hours=hours,
            dbu_per_hour=dbu_per_hour,
            dbu_rate=dbu_rate,
        )
        use_case = {
            "name": name.strip(),
            "workload_type": workload_type,
            "size": size,
            "quantity": int(quantity),
            "hours": hours,
            "team": team.strip(),
            "dbu_per_hour": dbu_per_hour,
            "dbu_rate": dbu_rate,
            "monthly_cost": monthly_cost,
        }
        st.session_state["use_cases"].append(use_case)
        st.success(
            f"Added **{name}** -- estimated **${monthly_cost:,.0f}/month**"
        )
        st.rerun()
