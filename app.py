from pathlib import Path

import pandas as pd
import streamlit as st

from components.national_overview import render_national_overview

from components.panels import apply_panel_styles
from components.industry_analysis import render_industry_analysis
from components.data_explorer import render_data_explorer

from components.sidebar import render_sidebar

st.set_page_config(
    page_title="US Labor Statistics Dashboard",
    layout="wide",
)
apply_panel_styles()

DATA_FILE = Path(__file__).resolve().parent / "data" / "processed" / "bls_data.csv"
df = pd.read_csv(DATA_FILE, parse_dates=["date"])
df = df.sort_values("date").reset_index(drop=True)
df = render_sidebar(df)

st.title("US Labor Statistics Dashboard")

st.caption(
    "Exploring employment, unemployment, wages and "
    "industry trends in the United States."
)

# Dashboard tabs
tab1, tab2, tab3 = st.tabs([
    "National Overview",
    "Industry Analysis",
    "Data Explorer"
])


with tab1:
    render_national_overview(df)


with tab2:
    render_industry_analysis(df)

with tab3:
    render_data_explorer(df)

# Footer
st.caption(
    "Source: US Bureau of Labor Statistics (BLS), "
    "Current Employment Statistics (CES) and "
    "Current Population Survey (CPS)."
)

st.caption(
    "Recent employment estimates may be preliminary "
    "and subject to revision."
)

st.caption(
    "Household survey data for October 2025 "
    "are unavailable due to the lapse in appropriations."
)
