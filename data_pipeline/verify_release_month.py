import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from .config import INDICATORS, RELEASE_TIMEZONE, STAGED_PROCESSED_FILE


def verify_release_month(file_path=STAGED_PROCESSED_FILE):
    today = datetime.now(ZoneInfo(RELEASE_TIMEZONE))

    expected_month = (
        pd.Timestamp(today.date()).to_period("M") - 1
    ).to_timestamp()

    df = pd.read_csv(
        file_path,
        parse_dates=["date"]
    )

    latest_month = df["date"].max()

    print(f"Expected month: {expected_month:%B %Y}")
    print(f"Latest month: {latest_month:%B %Y}")

    if latest_month != expected_month:
        raise ValueError("Expected monthly data is unavailable.")

    if df.loc[
        df["date"] == expected_month, INDICATORS
    ].isna().any().any():
        raise ValueError("Expected month contains missing observations.")

    print("Expected monthly data verified successfully.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Verify that the expected monthly BLS data is available."
    )

    parser.add_argument(
        "--data-file",
        type=str,
        default=STAGED_PROCESSED_FILE,
        help="Path to the processed CSV data."
    )

    verify_release_month(parser.parse_args().data_file)
