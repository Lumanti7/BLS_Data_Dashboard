# US Labor Statistics Dashboard

An interactive dashboard for monitoring the US labor market using monthly data from the US Bureau of Labor Statistics (BLS). Developed by Lumanti Shakya for ECON 8320, Tools for Data Analysis.

[Open the live dashboard on Streamlit Community Cloud](https://bls-data-dashboard.streamlit.app/)

## Dashboard

- **National Overview** shows total nonfarm payroll employment, the unemployment rate, the labor force participation rate, the employment-population ratio, and average hourly earnings.
- **Industry Analysis** compares employment levels and job growth in construction, manufacturing, private education and health services, and leisure and hospitality.
- **Data Explorer** lets you select indicators, include month-over-month and year-over-year changes, and download the filtered data as CSV.

The sidebar date range applies to all three tabs. Summary cards show the last month in the selected range and its change from the previous calendar month.

## Data and methodology

The dashboard uses seasonally adjusted monthly series from the Current Employment Statistics and Current Population Survey programs. The initial dataset covers January 2023 through November 2026, a total of 47 months. The app reads the processed CSV from the repository. [BLS Public Data API](https://www.bls.gov/developers/home.htm) · [Processed dataset](data/processed/bls_data.csv)

The CSV reports payroll employment in thousands of jobs and earnings in nominal dollars per hour. Changes in rates are measured in percentage points. Employment and earnings also have percentage growth calculations.

BLS did not collect household survey data for October 2025 during the federal shutdown. Missing observations and changes that depend on them appear as **Unavailable** on summary cards and as empty cells in CSV exports. [BLS notes on October 2025](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm)

## Run locally

From the repository root with Python 3.12, create a virtual environment and install the pinned dependencies. The app can start from the checked-in CSV.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501` if Streamlit does not open a browser automatically. For notebook work, the optional [Conda environment](environment-local.yml) also installs JupyterLab. The notebooks cover [API exploration](notebooks/BLS_API.ipynb) and [exploratory data analysis](notebooks/BLS_EDA.ipynb).

## Refresh the data

The [Update BLS Data workflow](.github/workflows/update_data.yml) is scheduled for 9:15 a.m. Eastern on the 2027 Employment Situation release dates. Scheduled runs verify that the previous calendar month is available for all nine indicators, then commit the raw JSON and processed CSV to the default branch when the processed data changes. Update the cron dates when BLS publishes the next annual schedule. [BLS release calendar](https://www.bls.gov/schedule/news_release/empsit.htm)

The pipeline fetches the current calendar year and the prior three calendar years. It checks for missing series and duplicate observations, merges new months and revised values into the repository history, and recalculates month-over-month and year-over-year changes.

To preview a refresh locally, run these commands from the repository root.

```sh
python -m data_pipeline.update_data
python -m data_pipeline.merge_data
```

Review the outputs in `data/staging/`. To preview a refresh in GitHub Actions, run **Update BLS Data** manually with **Publish updated data to production** unchecked and inspect the `bls-data-test` artifact.
