import requests
import json

from datetime import date
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Number of years of data to collect
YEARS = 4

# BLS API URL for time series data
API_URL = (
    "https://api.bls.gov/publicAPI/v1/timeseries/data/"
)

# Mapping of BLS series IDs to descriptive names
SERIES = {
    "CES0000000001": "nonfarm_employment",
    "LNS14000000": "unemployment_rate",
    "LNS11300000": "labor_force_participation",
    "LNS12300000": "employment_population_ratio",
    "CES0500000003": "average_hourly_earnings",
    "CES2000000001": "construction_employment",
    "CES3000000001": "manufacturing_employment",
    "CES6500000001": "education_health_employment",
    "CES7000000001": "leisure_hospitality_employment"
}


def collect_data(file_path=RAW_DIR / "bls_raw.json"):
    
    current_year = date.today().year

    payload = {
        "seriesid": list(SERIES.keys()),
        "startyear": str(current_year - YEARS+1),
        "endyear": str(current_year)
    }

    try:
        response = requests.post(API_URL, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
    except Exception as exc:
        raise RuntimeError(f"BLS API request failed: {exc}") from exc

    if data["status"] != "REQUEST_SUCCEEDED":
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
