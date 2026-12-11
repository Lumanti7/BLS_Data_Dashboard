import json
import pandas as pd

from pathlib import Path
from collect_data import SERIES


BASE_DIR = Path(__file__).resolve().parent

RAW_FILE = BASE_DIR / "data" / "raw" / "bls_raw.json"

OUTPUT_FILE = BASE_DIR / "data" / "processed" / "bls_data.csv"

# Names of all nine indicators
INDICATORS = list(SERIES.values())

# Indicators already expressed as percentages
RATE_INDICATORS = [
    "unemployment_rate",
    "labor_force_participation",
    "employment_population_ratio"
]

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


def process_data(raw_file=RAW_FILE, output_file=OUTPUT_FILE):
    raw_file = Path(raw_file)
    output_file = Path(output_file)

    with open(raw_file, "r") as file:
        data = json.load(file)

    if data["status"] != "REQUEST_SUCCEEDED":
        raise ValueError("Invalid BLS response.")

    rows = []

    valid_months = [f"M{i:02d}" for i in range(1, 13)]

    # Extract observations from nested JSON
    for series in data["Results"]["series"]:

        indicator = SERIES[series["seriesID"]]

        for obs in series["data"]:

            if obs["period"] not in valid_months:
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
    df = df.sort_index().asfreq("MS")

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
        float_format="%.6f"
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