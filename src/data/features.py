from pathlib import Path
import duckdb
import pandas as pd

INTERIM = Path("data/interim/diabetic_clean.parquet")
CUR = Path("data/curated")
CUR.mkdir(parents=True, exist_ok=True)

def main():
    con = duckdb.connect()
    con.execute(f"CREATE OR REPLACE VIEW v_clean AS SELECT * FROM read_parquet('{INTERIM.as_posix()}');")

    # Curated cohort table for BI
    df_kpi = con.execute("""
        SELECT
            gender, age, admission_type_id, discharge_disposition_id,
            CAST(readmit_30d AS INT) AS readmit_30d,
            num_lab_procedures, num_medications, number_inpatient,
            number_emergency, number_outpatient, time_in_hospital,
            a1c_high, los_bucket
        FROM v_clean
    """).df()
    df_kpi.to_csv(CUR / "kpi_cohort.csv", index=False)

    # Aggregates for dashboard
    df_summary = con.execute("""
        SELECT
            gender, age,
            AVG(readmit_30d) AS readmit_rate,
            AVG(a1c_high) AS a1c_high_rate,
            AVG(time_in_hospital) AS avg_los,
            AVG(number_emergency) AS avg_ed_visits
        FROM v_clean
        GROUP BY 1,2
    """).df()
    df_summary.to_csv(CUR / "kpi_summary.csv", index=False)

    print("Exported curated CSVs to data/curated")

if __name__ == "__main__":
    main()
