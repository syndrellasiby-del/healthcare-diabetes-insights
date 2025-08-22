from pathlib import Path
import pandas as pd

def test_curated_files_exist():
    for f in ["kpi_cohort.csv","kpi_summary.csv"]:
        assert Path("data/curated", f).exists()
