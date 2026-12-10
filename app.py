import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path






indicators = {
    "nonfarm_employment": "Nonfarm Employment",
    "unemployment_rate": "Unemployment Rate",
    "labor_force_participation": "Labor Force Participation",
    "employment_population_ratio": "Employment-Population Ratio",
    "average_hourly_earnings": "Average Hourly Earnings",
    "construction_employment": "Construction",
    "manufacturing_employment": "Manufacturing",
    "education_health_employment": "Education and Health",
    "leisure_hospitality_employment": "Leisure and Hospitality"
}


industries = [
    "construction_employment",
    "manufacturing_employment",
    "education_health_employment",
    "leisure_hospitality_employment"
]



st.set_page_config(
    page_title="US Labor Statistics Dashboard",
    layout="wide"
)


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "processed" / "bls_data.csv"


df = pd.read_csv(DATA_FILE, parse_dates=["date"])

df = df.sort_values("date").reset_index(drop=True)


st.title("US Labor Statistics Dashboard")

st.caption(
    "Exploring employment, unemployment, wages and "
    "industry trends in the United States."
)

