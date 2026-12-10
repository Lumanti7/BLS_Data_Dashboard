import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path

indicators = {
    "nonfarm_employment": "Nonfarm Employment",
    "unemployment_rate": "Unemployment Rate",
    "labor_force_participation": "Labor Force Participation",
    "employment_population_ratio": "Employment-Population Ratio",
    "average_hourly_earnings": "Average Hourly Earnings",
    "construction_employment": "Construction",
    "manufacturing_employment": "Manufacturing",
    "education_health_employment": "Education and Health",
    "leisure_hospitality_employment": "Leisure and Hospitality"
}


industries = [
    "construction_employment",
    "manufacturing_employment",
    "education_health_employment",
    "leisure_hospitality_employment"
]



st.set_page_config(
    page_title="US Labor Statistics Dashboard",
    layout="wide"
)


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "processed" / "bls_data.csv"


df = pd.read_csv(DATA_FILE, parse_dates=["date"])

df = df.sort_values("date").reset_index(drop=True)


st.title("US Labor Statistics Dashboard")

st.caption(
    "Exploring employment, unemployment, wages and "
    "industry trends in the United States."
)


# National Overiew cards

st.divider()

st.header("National Labor Market Overview")

# Extract the most recent observation
latest = df.iloc[-1]

latest_date = latest["date"]

st.caption(
    f"{latest_date:%B %Y} | Changes from the previous month"
)

# Create five columns for the summary cards
col1, col2, col3, col4, col5 = st.columns(5)


# Nonfarm employment
col1.metric(
    label="Nonfarm Employment",
    value=f"{latest['nonfarm_employment'] / 1000:.2f} M",
    delta=f"{latest['nonfarm_employment_mom_change'] * 1000:+,.0f} jobs",
    border=True
)


# Unemployment rate
col2.metric(
    label="Unemployment Rate",
    value=f"{latest['unemployment_rate']:.1f}%",
    delta=f"{latest['unemployment_rate_mom_change']:+.1f} pp",
    delta_color="inverse",
    border=True
)


# Labor force participation
col3.metric(
    label="Labor Force Participation",
    value=f"{latest['labor_force_participation']:.1f}%",
    delta=f"{latest['labor_force_participation_mom_change']:+.1f} pp",
    border=True
)


# Employment-population ratio
col4.metric(
    label="Employment-Population Ratio",
    value=f"{latest['employment_population_ratio']:.1f}%",
    delta=f"{latest['employment_population_ratio_mom_change']:+.1f} pp",
    border=True
)


# Average hourly earnings
col5.metric(
    label="Average Hourly Earnings",
    value=f"${latest['average_hourly_earnings']:.2f}",
    delta=f"{latest['average_hourly_earnings_mom_change']:+.2f} USD",
    border=True
)


st.caption(
    "Source: US Bureau of Labor Statistics | "
    "Seasonally adjusted monthly data | "
    "pp = percentage points"
)

# Plots of national overview section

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
            "nonfarm_employment": "Employment (thousands)"
        }
    )

    st.plotly_chart(fig)


with col2:

    fig = px.line(
        df,
        x="date",
        y="unemployment_rate",
        title="Unemployment Rate",
        labels={
            "date": "Date",
            "unemployment_rate": "Unemployment Rate (%)"
        }
    )

    st.plotly_chart(fig)

col1, col2 = st.columns(2)

with col1:

    participation_df = df.rename(columns=indicators)

    fig = px.line(
        participation_df,
        x="date",
        y=[
            "Labor Force Participation",
            "Employment-Population Ratio"
        ],
        title="Labor Market Participation",
        labels={
            "date": "Date",
            "value": "Percentage (%)",
            "variable": "Indicator"
        }
    )

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.25
        )
    )

    st.plotly_chart(fig)


with col2:

    fig = px.line(
        df,
        x="date",
        y="average_hourly_earnings",
        title="Average Hourly Earnings",
        labels={
            "date": "Date",
            "average_hourly_earnings": "Hourly Earnings ($)"
        }
    )

    st.plotly_chart(fig)

job_growth = df.dropna(
    subset=["nonfarm_employment_mom_change"]
).copy()

job_growth["Employment Change"] = (
    job_growth["nonfarm_employment_mom_change"] >= 0
).map({
    True: "Gain or no change",
    False: "Loss"
})


fig = px.bar(
    job_growth,
    x="date",
    y="nonfarm_employment_mom_change",
    color="Employment Change",
    color_discrete_map={
        "Gain or no change": "#2563EB",
        "Loss": "#DC2626"
    },
    title="Monthly Change in Nonfarm Employment",
    labels={
        "date": "Date",
        "nonfarm_employment_mom_change": "Job Change (thousands)"
    }
)

fig.add_hline(y=0)

st.plotly_chart(fig)