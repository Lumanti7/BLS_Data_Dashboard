import json
from pathlib import Path

import pandas as pd

from .config import (
    BLS_SUCCESS_STATUS,
    CSV_FLOAT_FORMAT,
    INDICATORS,
    MONTHLY_FREQUENCY,
    PROCESSED_FILE,
    RATE_INDICATORS,
    RAW_FILE,
    SERIES,
    VALID_MONTHS,
)


def calculate_changes(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()

    # Calculate monthly and annual changes
    for indicator in INDICATORS:

        # Absolute monthly change
        df[f"{indicator}_mom_change"] = (
            df[indicator].diff(1)
        )

        # Absolute annual change
        df[f"{indicator}_yoy_change"] = (
            df[indicator].diff(12)
        )

        # Percentage growth for employment and earnings
        if indicator not in RATE_INDICATORS:

            df[f"{indicator}_mom_pct"] = (
                df[indicator].pct_change(
                    periods=1,
                    fill_method=None
                ) * 100
            )

            df[f"{indicator}_yoy_pct"] = (
                df[indicator].pct_change(
                    periods=12,
                    fill_method=None
                ) * 100
            )

    return df


def process_data(raw_file=RAW_FILE, output_file=PROCESSED_FILE):
    raw_file = Path(raw_file)
    output_file = Path(output_file)

    with open(raw_file, "r") as file:
        data = json.load(file)

    if data["status"] != BLS_SUCCESS_STATUS:
        raise ValueError("Invalid BLS response.")

    rows = []

    # Extract observations from nested JSON
    for series in data["Results"]["series"]:

        indicator = SERIES[series["seriesID"]]

        for obs in series["data"]:

            if obs["period"] not in VALID_MONTHS:
                continue  # Skip invalid month codes

            month = obs["period"][1:]

            rows.append({
                "date": f"{obs['year']}-{month}-01",
                "indicator": indicator,
                "value": obs["value"]
            })

    df = pd.DataFrame(rows)

    # Convert date column to pd datetime
    df["date"] = pd.to_datetime(df["date"])

    # Convert value column to numeric
    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    # Validate incoming data
    if df.duplicated(["date", "indicator"]).any():
        raise ValueError("Duplicate observations found.")

    available = set(
        df.loc[df["value"].notna(), "indicator"]
    )

    if available != set(INDICATORS):
        raise ValueError("Missing or empty BLS series.")

    # Convert long format to wide format
    df = df.pivot(
        index="date",
        columns="indicator",
        values="value"
    )

    df = df.reindex(columns=INDICATORS)

    df.columns.name = None

    # Sort chronologically and maintain monthly frequency
    df = df.sort_index().asfreq(MONTHLY_FREQUENCY)

    # Pre-computation for dashboard
    df = calculate_changes(df)

    # Save processed data
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        output_file,
        index_label="date",
        float_format=CSV_FLOAT_FORMAT
    )

    # Print data summary
    print("\nData processing completed successfully.")

    print(f"Number of months: {len(df)}")
    print(f"Number of original indicators: {len(INDICATORS)}")

    print(f"Start date: {df.index.min():%B %Y}")
    print(f"End date: {df.index.max():%B %Y}")

    print("\nMissing values in original indicators:")
    print(df[INDICATORS].isna().sum())

    print("\nLatest three months:")
    print(df[INDICATORS].tail(3))

    print(f"\nProcessed data saved to:\n{output_file}")


if __name__ == "__main__":
    process_data()
