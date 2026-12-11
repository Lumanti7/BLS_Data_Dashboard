import pandas as pd
import streamlit as st


def render_sidebar(df: pd.DataFrame) -> pd.DataFrame:
    """Render the sidebar and return the filtered DataFrame."""

    st.sidebar.header("Dashboard Filters")

    # Available dates in the dataset
    dates = df["date"].dt.date.tolist()

    # Date range selection
    start_date, end_date = st.sidebar.select_slider(
        "Select date range",
        options=dates,
        value=(
            dates[max(0, len(dates) - 36)],
            dates[-1]
        ),
        format_func=lambda d: d.strftime("%b %Y"),
        key="dashboard-date-range",
    )

    # Filter the dataset
    filtered_df = df[
        (df["date"] >= pd.Timestamp(start_date)) &
        (df["date"] <= pd.Timestamp(end_date))
    ].copy()

    st.sidebar.caption(
        f"Selected months: {len(filtered_df)}"
    )

    st.sidebar.divider()

    # Data information
    st.sidebar.header("Data Information")

    st.sidebar.write(
        f"**Latest available data:** "
        f"{df['date'].max():%B %Y}"
    )

    st.sidebar.write("**Frequency:** Monthly")

    st.sidebar.write("**Seasonally adjusted:** Yes")

    st.sidebar.markdown(
        "**Source:** [US Bureau of Labor Statistics]"
        "(https://www.bls.gov/)"
    )

    st.sidebar.divider()

    # Project information
    st.sidebar.header("About")

    st.sidebar.write(
        "An interactive dashboard for monitoring "
        "labor market conditions in the United States."
    )

    st.sidebar.caption("ECON 8320 - Tools for Data Analysis")
    st.sidebar.caption("Semester Project")
    st.sidebar.caption("Developed by Lumanti Shakya")

    return filtered_df