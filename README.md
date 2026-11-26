# Egypt Retail Executive BI Dashboard

BIDM Section 5, Assignment 3: an interactive Streamlit and Plotly dashboard.

**Live app:** _add the Streamlit Cloud URL here after deployment_

> **Data note:** `data/egypt_retail_sales.csv` is **synthetic**, created by `generate_data.py`
> (900 monthly rows, Jan 2025 – Jun 2026). Some patterns were planted on purpose.
> The insights below show how to use the dashboard; they are not facts about a real company.

## Features
- Filters: month range, branch, category and channel, with empty-selection handling
- 5 KPI cards with YoY change (when a full prior-year period exists) or targets
- Plotly visuals: revenue/margin trend, category comparison, marketing scatter with OLS line, sunburst drill-down
- Automated alerts, branch scorecard with sparklines, filtered CSV download
- Cached data loading, relative paths and a custom theme

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Screenshots
_Add screenshots of the running dashboard here._

## Business insights and recommendations (H1 2026, synthetic data)
Revenue was EGP 20.32M, up 17.8% on H1 2025, with a 24.3% profit margin (target: 24%).

1. **Investigate Giza Electronics.** In Q1 2026 its margin was 13.3% and its rating 3.63.
   Both recovered in Q2 (18.8% and 4.42). Check Q1 pricing, discounts, fulfillment and warranty
   records to find the cause and prevent a repeat. The dataset does not contain the cause.
2. **Test a shift in product mix toward higher margins.** Beauty & Care (about 42%) and Fashion
   (about 36%) earn far higher margins than Electronics (about 19%) and Groceries (about 13%).
   Pilot promotions or bundles and check that total profit rises.
3. **Build on online growth.** Online revenue grew about 24% year over year, compared with about 13%
   for in-store, at a similar overall margin. Plan stock and delivery capacity for it, and monitor ratings.

## Project structure
```
app.py                  Dashboard
generate_data.py        Synthetic data generator
data/                   CSV dataset
requirements.txt        Dependencies
.streamlit/config.toml  Theme
.gitignore
```
