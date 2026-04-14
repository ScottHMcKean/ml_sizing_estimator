"""Review & Export page -- summary table, CSV download, and save to volume."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import streamlit as st
import pandas as pd

from ml_sizing_estimator.costs import DATA_DIR

if "use_cases" not in st.session_state:
    st.session_state["use_cases"] = []

st.title("Review & Export")

cases = st.session_state["use_cases"]

if not cases:
    st.info("No use cases yet. Go to **Add Use Case** to add some.")
    st.stop()

df = pd.DataFrame(cases)

display_cols = {
    "name": "Use Case",
    "workload_type": "Workload Type",
    "size": "Size",
    "quantity": "Quantity/mo",
    "hours": "Hours",
    "team": "Team",
    "dbu_per_hour": "DBU/hr",
    "dbu_rate": "$/DBU",
    "monthly_cost": "Monthly Cost ($)",
}
display_df = df.rename(columns=display_cols)[list(display_cols.values())]

st.subheader("All Use Cases")
st.dataframe(
    display_df.style.format({"Monthly Cost ($)": "${:,.0f}", "$/DBU": "${:.2f}"}),
    use_container_width=True,
    hide_index=True,
)

st.divider()

col1, col2, col3 = st.columns(3)

total = df["monthly_cost"].sum()
col1.metric("Total Monthly Estimate", f"${total:,.0f}")
col2.metric("Total Annual Estimate", f"${total * 12:,.0f}")
col3.metric("Use Cases", len(cases))

st.divider()

st.subheader("Export")

csv_data = display_df.to_csv(index=False)
st.download_button(
    label="Download CSV",
    data=csv_data,
    file_name="sizing_results.csv",
    mime="text/csv",
)

if st.button("Save to data/ folder", type="primary"):
    output_path = DATA_DIR / "sizing_results.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    display_df.to_csv(output_path, index=False)
    st.success(f"Saved to `{output_path}`")

st.divider()

st.subheader("Manage Use Cases")

delete_idx = st.number_input(
    "Remove use case by row number (1-based)",
    min_value=1,
    max_value=max(len(cases), 1),
    value=1,
    step=1,
)

if st.button("Remove"):
    idx = int(delete_idx) - 1
    if 0 <= idx < len(cases):
        removed = cases.pop(idx)
        st.success(f"Removed **{removed['name']}**")
        st.rerun()

if st.button("Clear All Use Cases"):
    st.session_state["use_cases"] = []
    st.rerun()
