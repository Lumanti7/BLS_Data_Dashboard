import pandas as pd
import streamlit as st


INDICATORS = {
    "nonfarm_employment": "Nonfarm Employment",
    "unemployment_rate": "Unemployment Rate",
    "labor_force_participation": "Labor Force Participation",
    "employment_population_ratio": "Employment-Population Ratio",
    "average_hourly_earnings": "Average Hourly Earnings",
    "construction_employment": "Construction",
    "manufacturing_employment": "Manufacturing",
    "education_health_employment": "Education and Health",
    "leisure_hospitality_employment": "Leisure and Hospitality",
}


RATE_INDICATORS = [
    "unemployment_rate",
    "labor_force_participation",
    "employment_population_ratio",
]


def _render_data_table(
    df: pd.DataFrame,
    selected: list,
    include_absolute: bool,
    include_percentage: bool
) -> None:

    columns = ["date"]
    column_names = {"date": "Month"}

    for indicator in selected:

        name = INDICATORS[indicator]

        # Define units
        if indicator in RATE_INDICATORS:
            unit = "%"
            change_unit = "pp"

        elif indicator == "average_hourly_earnings":
            unit = "$/hour"
            change_unit = "$/hour"

        else:
            unit = "thousands"
            change_unit = "thousands"

        columns.append(indicator)
        column_names[indicator] = f"{name} ({unit})"

        # Include absolute monthly and annual changes
        if include_absolute:

            mom = f"{indicator}_mom_change"
            yoy = f"{indicator}_yoy_change"

            columns.extend([mom, yoy])

            column_names[mom] = f"{name} MoM ({change_unit})"
            column_names[yoy] = f"{name} YoY ({change_unit})"


        # Include percentage growth for non-rate indicators
        if include_percentage and indicator not in RATE_INDICATORS:

            mom_pct = f"{indicator}_mom_pct"
            yoy_pct = f"{indicator}_yoy_pct"

            columns.extend([mom_pct, yoy_pct])

            column_names[mom_pct] = f"{name} MoM (%)"
            column_names[yoy_pct] = f"{name} YoY (%)"
    # Prepare selected data
    display_df = df[columns].copy()

    display_df = display_df.sort_values(
        "date",
        ascending=False
    )

    display_df["date"] = (
        display_df["date"].dt.strftime("%Y-%m")
    )

    display_df = display_df.rename(columns=column_names)

    st.subheader("Historical Data")

    st.caption(
        f"Showing {len(display_df)} months and "
        f"{len(selected)} selected indicators."
    )

    with st.container(key="panel-data-explorer", border=True):

        st.dataframe(
            display_df,
            hide_index=True,
            height=450,
        )

        st.download_button(
            label="Download CSV",
            data=display_df.to_csv(index=False),
            file_name="bls_labor_statistics.csv",
            mime="text/csv",
            key="download-bls-data",
        )

    st.caption(
        "MoM = Month-over-Month | "
        "YoY = Year-over-Year | "
        "pp = Percentage Points"
    )

    st.caption(
        "Missing observations are retained as unavailable "
        "and exported as empty CSV cells."
    )


def render_data_explorer(df: pd.DataFrame) -> None:
    """Render the data explorer in the current Streamlit container."""

    st.divider()
    st.header("Explore Labor Statistics")

    st.write(
        "Select labor market indicators to explore "
        "historical observations and download the data."
    )

    selected = st.multiselect(
        label="Select indicators",
        options=list(INDICATORS.keys()),
        default=[
            "nonfarm_employment",
            "unemployment_rate",
            "average_hourly_earnings",
        ],
        format_func=lambda x: INDICATORS[x],
        key="explorer-indicators",
    )

    include_changes = st.checkbox(
        "Include monthly and annual changes",
        value=False,
        key="explorer-include-changes",
    )

    include_absolute = False
    include_percentage = False

    if include_changes:

        change_type = st.radio(
            "Select change type",
            options=[
                "Absolute changes",
                "Percentage growth",
                "Both",
            ],
            horizontal=True,
            key="explorer-change-type",
        )

        include_absolute = change_type in [
            "Absolute changes", "Both"
        ]

        include_percentage = change_type in [
            "Percentage growth", "Both"
        ]

    if not selected:
        st.info("Please select at least one indicator.")
        return

    _render_data_table(
        df,
        selected,
        include_absolute,
        include_percentage
    )