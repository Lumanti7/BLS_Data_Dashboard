import json
from datetime import date
from pathlib import Path

import requests

from .config import (
    API_URL,
    BLS_SUCCESS_STATUS,
    RAW_FILE,
    REQUEST_TIMEOUT_SECONDS,
    SERIES,
    YEARS,
)


def collect_data(file_path=RAW_FILE):
    current_year = date.today().year

    payload = {
        "seriesid": list(SERIES.keys()),
        "startyear": str(current_year - YEARS + 1),
        "endyear": str(current_year)
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        data = response.json()
    except Exception as exc:
        raise RuntimeError(f"BLS API request failed: {exc}") from exc

    if data["status"] != BLS_SUCCESS_STATUS:
        raise RuntimeError(data.get("message"))

    returned_series = data["Results"]["series"]

    received_ids = {
        item["seriesID"]
        for item in returned_series
        if item["data"]
    }

    if received_ids != set(SERIES):
        raise RuntimeError("One or more BLS series are missing.")

    file_path = Path(file_path)

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)

    print(f"Data successfully saved to {file_path}")


if __name__ == "__main__":
    collect_data()
