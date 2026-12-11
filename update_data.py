import argparse

from pathlib import Path
from collect_data import collect_data
from process_data import process_data


BASE_DIR = Path(__file__).resolve().parent

STAGING_DIR = BASE_DIR / "data" / "staging"

NEW_RAW_FILE = STAGING_DIR / "bls_raw_new.json"
NEW_PROCESSED_FILE = STAGING_DIR / "bls_data_new.csv"


def update_data(
    raw_file=NEW_RAW_FILE,
    output_file=NEW_PROCESSED_FILE
):

    raw_file = Path(raw_file)
    output_file = Path(output_file)

    print("Collecting new BLS data...")

    collect_data(file_path=raw_file)

    print("\nProcessing new BLS data...")

    process_data(
        raw_file=raw_file,
        output_file=output_file
    )

    print("\nData collection and processing completed.")
    print(f"Raw data: {raw_file}")
    print(f"Processed data: {output_file}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Collect and process BLS labor statistics."
    )

    parser.add_argument(
        "--raw-file",
        type=Path,
        default=NEW_RAW_FILE,
        help="Path to save the raw JSON data."
    )

    parser.add_argument(
        "--output-file",
        type=Path,
        default=NEW_PROCESSED_FILE,
        help="Path to save the processed CSV data."
    )

    args = parser.parse_args()

    update_data(
        raw_file=args.raw_file,
        output_file=args.output_file
    )