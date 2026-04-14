"""ML Sizing Estimator -- Databricks workload cost estimator."""

import streamlit as st

st.set_page_config(
    page_title="ML Sizing Estimator",
    page_icon="$",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "use_cases" not in st.session_state:
    st.session_state["use_cases"] = []


def _render_sidebar():
    with st.sidebar:
        st.header("Use Cases")
        cases = st.session_state["use_cases"]
        if not cases:
            st.caption("No use cases added yet. Go to **Add Use Case** to get started.")
            return
        st.metric("Total Use Cases", len(cases))
        total_cost = sum(c["monthly_cost"] for c in cases)
        st.metric("Estimated Monthly Total", f"${total_cost:,.0f}")
        st.divider()
        for i, uc in enumerate(cases):
            with st.expander(f"{i+1}. {uc['name']}", expanded=False):
                st.text(f"Type: {uc['workload_type']}")
                st.text(f"Size: {uc['size']}")
                st.text(f"Cost: ${uc['monthly_cost']:,.0f}/mo")


_render_sidebar()

st.title("ML Sizing Estimator")
st.markdown(
    """
    Estimate monthly Databricks DBU costs for your ML workloads.
    Use the pages in the sidebar to:

    1. **Add Use Case** -- describe each workload in 5 quick questions
    2. **Cost Configuration** -- view and edit DBU rates
    3. **Review & Export** -- see totals and download results as CSV
    """
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Training Runs", sum(1 for c in st.session_state["use_cases"] if c["workload_type"] == "Training Runs"))
col2.metric("Served Models", sum(1 for c in st.session_state["use_cases"] if c["workload_type"] == "Served Models"))
col3.metric("Batch Inference", sum(1 for c in st.session_state["use_cases"] if c["workload_type"] == "Batch Inference"))
col4.metric("Notebooks", sum(1 for c in st.session_state["use_cases"] if c["workload_type"] == "Interactive Notebooks"))
