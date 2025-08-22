import pandas as pd
from pathlib import Path
from dash import Dash, dcc, html
import plotly.express as px

CUR = Path("data/curated")
app = Dash(__name__)

df = pd.read_csv(CUR / "kpi_cohort.csv")
summary = pd.read_csv(CUR / "kpi_summary.csv")

fig_readmit_by_age = px.bar(summary, x="age", y="readmit_rate", color="gender", barmode="group", title="30-day Readmission by Age & Gender")
fig_a1c = px.bar(summary, x="age", y="a1c_high_rate", color="gender", barmode="group", title="A1c High Rate by Age & Gender")

app.layout = html.Div([
    html.H2("Chronic Care Insights (Lite)"),
    dcc.Graph(figure=fig_readmit_by_age),
    dcc.Graph(figure=fig_a1c)
])

if __name__ == "__main__":
    app.run_server(debug=True)
