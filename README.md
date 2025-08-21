# Chronic Care Insights: Diabetes Readmission & Quality Dashboard

Portfolio-ready healthcare analytics project using the UCI Diabetes 130‑US hospitals dataset. It delivers:
- Reproducible data pipeline (download → clean → curate)
- KPIs for quality, utilization, and equity
- Readmission risk model with explainability (SHAP)
- Interactive dashboard (Power BI; Plotly Dash fallback)

No PHI. Educational and analytic use only.

## Quickstart
1) Create venv
   - Linux/macOS: python -m venv .venv && source .venv/bin/activate
   - Windows: python -m venv .venv && .venv\Scripts\activate
2) Install: pip install -r requirements.txt
3) Get data: make data
4) Build curated tables: make features
5) Train model: make model
6) Launch notebook: jupyter notebook notebooks/01_eda.ipynb
7) Optional Dash app: python -m src.viz.dash_app

## KPIs (initial)
- Readmission: 30‑day rate
- Utilization: ED visit rate, LOS distribution
- Quality proxies: A1c test flag (if present), number of lab procedures
- Equity: KPIs by age, sex, admission type

## Project layout
See Makefile targets and src/ modules. Dashboards (Power BI .pbix) and screenshots live in dashboards/.
 
