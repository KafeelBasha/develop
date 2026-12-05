"""Streamlit entry-point for the template project."""

from __future__ import annotations

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Template Project", layout="wide")
st.title("Template Project Dashboard")

st.info(
    "This app shares `project_pkg` with the Databricks jobs. "
    "Replace the sample data below with a call to `run_transform` via a Spark-enabled backend."
)

# Static preview – in production wire this to a Databricks SQL or REST endpoint.
st.subheader("Sample output (static preview)")
sample = pd.DataFrame({"id": [1, 2], "value": ["hello", "world"]})
st.dataframe(sample, use_container_width=True)
