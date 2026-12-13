from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
STAGING_DIR = DATA_DIR / "staging"

RAW_FILE = RAW_DIR / "bls_raw.json"
PROCESSED_FILE = PROCESSED_DIR / "bls_data.csv"
STAGED_RAW_FILE = STAGING_DIR / "bls_raw_new.json"
STAGED_PROCESSED_FILE = STAGING_DIR / "bls_data_new.csv"
STAGED_MERGED_FILE = STAGING_DIR / "bls_data_merged.csv"

API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
YEARS = 4
REQUEST_TIMEOUT_SECONDS = 60
BLS_SUCCESS_STATUS = "REQUEST_SUCCEEDED"
VALID_MONTHS = frozenset(f"M{month:02d}" for month in range(1, 13))
RELEASE_TIMEZONE = "America/New_York"

SERIES = {
    "CES0000000001": "nonfarm_employment",
    "LNS14000000": "unemployment_rate",
    "LNS11300000": "labor_force_participation",
    "LNS12300000": "employment_population_ratio",
    "CES0500000003": "average_hourly_earnings",
    "CES2000000001": "construction_employment",
    "CES3000000001": "manufacturing_employment",
    "CES6500000001": "education_health_employment",
    "CES7000000001": "leisure_hospitality_employment",
}
INDICATORS = list(SERIES.values())
RATE_INDICATORS = [
    "unemployment_rate",
    "labor_force_participation",
    "employment_population_ratio",
]

MONTHLY_FREQUENCY = "MS"
CSV_FLOAT_FORMAT = "%.6f"
