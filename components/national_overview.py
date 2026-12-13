import pandas as pd
import plotly.express as px
import streamlit as st

from .panels import render_chart, render_metric


def render_national_overview(df: pd.DataFrame) -> None:
    """Render the national overview in the current Streamlit container."""
    _render_metrics(df.iloc[-1])
    _render_trends(df)


def _render_metrics(latest: pd.Series) -> None:
    st.divider()
    st.header("National Labor Market Overview")

    latest_date = latest["date"]
    st.caption(
        f"{latest_date:%B %Y} | Changes from the previous month"
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        render_metric(
            "nonfarm",
            "Nonfarm Employment",
            latest["nonfarm_employment"] / 1000,
            latest["nonfarm_employment_mom_change"] * 1000,
            value_format="{:.2f} M",
            delta_format="{:+,.0f} jobs",
        )

    with col2:
        render_metric(
            "unemployment",
            "Unemployment Rate",
            latest["unemployment_rate"],
            latest["unemployment_rate_mom_change"],
            value_format="{:.1f}%",
            delta_format="{:+.1f} pp",
            delta_color="inverse",
        )

    with col3:
        render_metric(
            "participation",
            "Labor Force Participation",
            latest["labor_force_participation"],
            latest["labor_force_participation_mom_change"],
            value_format="{:.1f}%",
            delta_format="{:+.1f} pp",
        )

    with col4:
        render_metric(
            "employment-ratio",
            "Employment-Population Ratio",
            latest["employment_population_ratio"],
            latest["employment_population_ratio_mom_change"],
            value_format="{:.1f}%",
            delta_format="{:+.1f} pp",
        )

    with col5:
        render_metric(
            "earnings",
            "Average Hourly Earnings",
            latest["average_hourly_earnings"],
            latest["average_hourly_earnings_mom_change"],
            value_format="${:.2f}",
            delta_format="{:+.2f} USD",
        )

    st.caption(
        "Source: US Bureau of Labor Statistics | "
        "Seasonally adjusted monthly data | "
        "pp = percentage points"
    )


def _render_trends(df: pd.DataFrame) -> None:
    st.divider()
    st.header("National Labor Market Trends")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            df,
            x="date",
            y="nonfarm_employment",
            title="Nonfarm Payroll Employment",
            labels={
                "date": "Date",
                "nonfarm_employment": "Employment (thousands)",
            },
        )
        render_chart(fig, "nonfarm-chart")

    with col2:
        fig = px.line(
            df,
            x="date",
            y="unemployment_rate",
            title="Unemployment Rate",
            labels={
                "date": "Date",
                "unemployment_rate": "Unemployment Rate (%)",
            },
        )
        render_chart(fig, "unemployment-chart")

    col1, col2 = st.columns(2)

    with col1:
        participation_df = df.rename(
            columns={
                "labor_force_participation": "Labor Force Participation",
                "employment_population_ratio": "Employment-Population Ratio",
            },
        )

        fig = px.line(
            participation_df,
            x="date",
            y=[
                "Labor Force Participation",
                "Employment-Population Ratio",
            ],
            title="Labor Market Participation",
            labels={
                "date": "Date",
                "value": "Percentage (%)",
                "variable": "Indicator",
            },
        )

        fig.update_layout(legend=dict(orientation="h", y=-0.25))
        render_chart(fig, "participation-chart")

    with col2:
        fig = px.line(
            df,
            x="date",
            y="average_hourly_earnings",
            title="Average Hourly Earnings",
            labels={
                "date": "Date",
                "average_hourly_earnings": "Hourly Earnings ($)",
            },
        )
        render_chart(fig, "earnings-chart")

    job_growth = df.dropna(subset=["nonfarm_employment_mom_change"]).copy()
    job_growth["Employment Change"] = (
        job_growth["nonfarm_employment_mom_change"] >= 0
    ).map({
        True: "Gain or no change",
        False: "Loss",
    })

    fig = px.bar(
        job_growth,
        x="date",
        y="nonfarm_employment_mom_change",
        color="Employment Change",
        color_discrete_map={
            "Gain or no change": "#2563EB",
            "Loss": "#DC2626",
        },
        title="Monthly Change in Nonfarm Employment",
        labels={
            "date": "Date",
            "nonfarm_employment_mom_change": "Job Change (thousands)",
        },
    )
    fig.add_hline(y=0)
    render_chart(fig, "job-growth-chart")

    fig = px.line(
        df,
        x="date",
        y="average_hourly_earnings_yoy_pct",
        title="Year-over-Year Wage Growth",
        labels={
            "date": "Date",
            "average_hourly_earnings_yoy_pct": "Annual Wage Growth (%)",
        },
    )
    render_chart(fig, "wage-growth-chart")

    st.caption(
        "Average hourly earnings are nominal and "
        "are not adjusted for inflation."
    )
