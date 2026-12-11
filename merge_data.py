import argparse
import pandas as pd

from pathlib import Path
from process_data import INDICATORS, calculate_changes


BASE_DIR = Path(__file__).resolve().parent

OLD_FILE = BASE_DIR / "data" / "processed" / "bls_data.csv"

NEW_FILE = BASE_DIR / "data" / "staging" / "bls_data_new.csv"

MERGED_FILE = BASE_DIR / "data" / "staging" / "bls_data_merged.csv"


def merge_data(
    old_file=OLD_FILE,
    new_file=NEW_FILE,
    output_file=MERGED_FILE
):

    old_file = Path(old_file)
    new_file = Path(new_file)
    output_file = Path(output_file)

    # Protect input files during merging
    if output_file.resolve() in [old_file.resolve(), new_file.resolve()]:
        raise ValueError("Output file must be different from the input files.")

    # Load both datasets
    old_df = pd.read_csv(old_file, parse_dates=["date"])
    new_df = pd.read_csv(new_file, parse_dates=["date"])

    # Keep only the original indicators
    columns = ["date"] + INDICATORS

    old_df = old_df[columns].copy()
    new_df = new_df[columns].copy()

    # Validate input datasets
    for df in [old_df, new_df]:

        if df.empty:
            raise ValueError("Input dataset is empty.")

        if df["date"].isna().any():
            raise ValueError("Missing dates found.")

        if df["date"].duplicated().any():
            raise ValueError("Duplicate dates found.")

        if not df["date"].dt.is_month_start.all():
            raise ValueError("Invalid monthly dates found.")

    # Set date as index
    old_df = old_df.set_index("date").sort_index()
    new_df = new_df.set_index("date").sort_index()

    # Identify overlapping and new months
    overlapping_dates = old_df.index.intersection(new_df.index)

    new_dates = new_df.index.difference(old_df.index)

    old_overlap = old_df.loc[overlapping_dates]
    new_overlap = new_df.loc[overlapping_dates]

    # Protect existing valid observations from missing updates
    unexpected_missing = (old_overlap.notna() & new_overlap.isna())

    if unexpected_missing.any().any():
        raise ValueError(
            "Incoming data contains missing values where "
            "valid historical observations already exist."
        )

    # Identify revised observations
    revisions = (old_overlap.ne(new_overlap) & (old_overlap.notna() | new_overlap.notna()))

    revision_count = revisions.sum().sum()

    merged_df = pd.concat([old_df, new_df])

    # Prefer newly collected observations
    merged_df = merged_df[~merged_df.index.duplicated(keep="last")]

    merged_df = merged_df.sort_index().asfreq("MS")

    merged_df = calculate_changes(merged_df)

    # Validate merged data
    if not old_df.index.isin(merged_df.index).all():
        raise ValueError("Historical dates were lost.")

    if merged_df.index.duplicated().any():
        raise ValueError("Duplicate dates after merging.")

    if merged_df[INDICATORS].iloc[-1].isna().any():
        raise ValueError("Latest month contains missing observations.")

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    merged_df.to_csv(
        output_file,
        index_label="date",
        float_format="%.6f"
    )

    # Print summary
    print("\nData merging completed successfully.")

    print(f"Existing months: {len(old_df)}")
    print(f"Incoming months: {len(new_df)}")
    print(f"Overlapping months: {len(overlapping_dates)}")
    print(f"New months added: {len(new_dates)}")
    print(f"Revised observations: {revision_count}")
    print(f"Total months after merging: {len(merged_df)}")

    print(f"Start date: {merged_df.index.min():%B %Y}")
    print(f"End date: {merged_df.index.max():%B %Y}")

    print(f"\nMerged data saved to:\n{output_file}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Merge historical and newly collected BLS data."
    )

    parser.add_argument(
        "--old-file",
        type=Path,
        default=OLD_FILE
    )

    parser.add_argument(
        "--new-file",
        type=Path,
        default=NEW_FILE
    )

    parser.add_argument(
        "--output-file",
        type=Path,
        default=MERGED_FILE
    )

    args = parser.parse_args()

    merge_data(
        old_file=args.old_file,
        new_file=args.new_file,
        output_file=args.output_file
    )