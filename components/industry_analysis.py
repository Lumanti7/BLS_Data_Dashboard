import pandas as pd
import plotly.express as px
import streamlit as st

from .panels import render_chart


INDUSTRIES = {
    "construction_employment": "Construction",
    "manufacturing_employment": "Manufacturing",
    "education_health_employment": "Education and Health",
    "leisure_hospitality_employment": "Leisure and Hospitality",
}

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

def _render_trends(df: pd.DataFrame) -> None:

    st.divider()
    st.header("Industry Employment Trends")

    industry_df = df[
        ["date"] + list(INDUSTRIES.keys())
    ].rename(columns=INDUSTRIES)

    fig = px.line(
        industry_df,
        x="date",
        y=list(INDUSTRIES.values()),
        title="Employment Trends by Industry",
        labels={
            "date": "Date",
            "value": "Employment (thousands)",
            "variable": "Industry",
        },
    )

    fig.update_layout(
        legend=dict(orientation="h", y=-0.25)
    )

    render_chart(fig, "industry-trends-chart")

def _render_comparisons(latest: pd.Series) -> None:

    latest_date = latest["date"]

    st.subheader(
        f"Industry Comparison - {latest_date:%B %Y}"
    )

    industry_summary = pd.DataFrame({
        "Industry": list(INDUSTRIES.values()),

        "Employment": [
            latest[industry]
            for industry in INDUSTRIES
        ],

        "Monthly Change": [
            latest[f"{industry}_mom_change"]
            for industry in INDUSTRIES
        ],

        "Annual Growth": [
            latest[f"{industry}_yoy_pct"]
            for industry in INDUSTRIES
        ],
    })

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            industry_summary.sort_values("Employment"),
            x="Employment",
            y="Industry",
            orientation="h",
            title="Employment by Industry",
            labels={
                "Employment": "Employment (thousands)",
            },
        )

        render_chart(fig, "industry-employment-chart")

    with col2:

        fig = px.bar(
            industry_summary,
            x="Industry",
            y="Monthly Change",
            title="Monthly Job Growth by Industry",
            labels={
                "Monthly Change": "Job Change (thousands)",
            },
        )

        fig.update_traces(
            marker_color=[
                "#2563EB" if value >= 0 else "#DC2626"
                for value in industry_summary["Monthly Change"]
            ]
        )

        fig.add_hline(y=0)

        render_chart(fig, "industry-monthly-growth-chart")

    fig = px.bar(
        industry_summary,
        x="Industry",
        y="Annual Growth",
        title="Year-over-Year Employment Growth by Industry",
        labels={
            "Annual Growth": "Annual Growth (%)",
        },
    )

    fig.update_traces(
        marker_color=[
            "#2563EB" if value >= 0 else "#DC2626"
            for value in industry_summary["Annual Growth"]
        ]
    )

    fig.add_hline(y=0)

    render_chart(fig, "industry-annual-growth-chart")

def _render_indexed_growth(df: pd.DataFrame) -> None:

    st.divider()
    st.header("Relative Employment Growth")

    indexed_df = df[
        ["date"] + list(INDUSTRIES.keys())
    ].copy()

    for industry in INDUSTRIES:

        indexed_df[industry] = (
            indexed_df[industry] /
            indexed_df[industry].iloc[0]
        ) * 100

    indexed_df = indexed_df.rename(columns=INDUSTRIES)

    fig = px.line(
        indexed_df,
        x="date",
        y=list(INDUSTRIES.values()),
        title="Indexed Employment Growth by Industry",
        labels={
            "date": "Date",
            "value": "Employment Index",
            "variable": "Industry",
        },
    )

    fig.add_hline(y=100)

    fig.update_layout(
        legend=dict(orientation="h", y=-0.25)
    )

    render_chart(fig, "industry-indexed-growth-chart")

    st.caption(
        f"Employment in {df['date'].iloc[0]:%B %Y} "
        "is set to 100 for each industry."
    )
def render_industry_analysis(df: pd.DataFrame) -> None:
    """Render the industry analysis in the current Streamlit container."""
    _render_metrics(df.iloc[-1])
    _render_trends(df)
    _render_comparisons(df.iloc[-1])
    _render_indexed_growth(df)