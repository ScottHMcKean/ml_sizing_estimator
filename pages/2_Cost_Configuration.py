"""Cost Configuration page -- view and edit DBU rates."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import streamlit as st
import pandas as pd

from ml_sizing_estimator.costs import (
    WORKLOAD_TYPES,
    load_costs,
    load_rates,
    save_costs,
    save_rates,
    default_costs_df,
    DEFAULT_DBU_RATES,
)

st.title("Cost Configuration")
st.markdown("Edit DBU rates below. Changes are saved to the `data/` folder and persist across sessions.")

st.subheader("DBU per Hour by Size and Workload Type")
st.caption("These represent the cluster / endpoint size in DBUs consumed per hour.")

costs_df = load_costs()
edited_costs = st.data_editor(
    costs_df,
    use_container_width=True,
    num_rows="fixed",
    key="costs_editor",
)

st.subheader("Dollar Rate per DBU by Workload Type")
st.caption("The $/DBU rate for each compute type (Jobs, Serving, All-Purpose).")

rates = load_rates()
rates_df = pd.DataFrame([rates], index=["$/DBU"])
edited_rates = st.data_editor(
    rates_df,
    use_container_width=True,
    num_rows="fixed",
    key="rates_editor",
)

col1, col2 = st.columns(2)

with col1:
    if st.button("Save Changes", type="primary"):
        save_costs(edited_costs)
        save_rates(edited_rates.iloc[0].to_dict())
        st.success("Cost configuration saved.")

with col2:
    if st.button("Reset to Defaults"):
        save_costs(default_costs_df())
        save_rates(dict(DEFAULT_DBU_RATES))
        st.success("Reset to default values. Refresh the page to see changes.")
        st.rerun()
