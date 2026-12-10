import pandas as pd
import plotly.express as px
import streamlit as st

def _render_metrics(latest: pd.Series) -> None:

    st.divider()
    st.header("Industry Employment Overview")

    latest_date = latest["date"]

    st.caption(
        f"{latest_date:%B %Y} | Changes from the previous month"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.container(
        key="panel-construction-metric",
        border=True
    ).metric(
        label="Construction",
        value=f"{latest['construction_employment'] / 1000:.2f} M",
        delta=f"{latest['construction_employment_mom_change'] * 1000:+,.0f} jobs",
    )

    col2.container(
        key="panel-manufacturing-metric",
        border=True
    ).metric(
        label="Manufacturing",
        value=f"{latest['manufacturing_employment'] / 1000:.2f} M",
        delta=f"{latest['manufacturing_employment_mom_change'] * 1000:+,.0f} jobs",
    )

    col3.container(
        key="panel-education-health-metric",
        border=True
    ).metric(
        label="Education and Health",
        value=f"{latest['education_health_employment'] / 1000:.2f} M",
        delta=f"{latest['education_health_employment_mom_change'] * 1000:+,.0f} jobs",
    )

    col4.container(
        key="panel-leisure-hospitality-metric",
        border=True
    ).metric(
        label="Leisure and Hospitality",
        value=f"{latest['leisure_hospitality_employment'] / 1000:.2f} M",
        delta=f"{latest['leisure_hospitality_employment_mom_change'] * 1000:+,.0f} jobs",
    )

    st.caption(
        "Employment is displayed in millions of payroll jobs. "
        "Changes represent the number of jobs gained or lost."
    )

def render_industry_analysis(df: pd.DataFrame) -> None:
    """Render the industry analysis in the current Streamlit container."""
    _render_metrics(df.iloc[-1])
    