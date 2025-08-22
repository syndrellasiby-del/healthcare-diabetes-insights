from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
INTERIM_DIR = Path("data/interim")


INPUT_FILE = RAW_DIR / "dataset_diabetes" / "diabetic_data.csv"


OUTPUT_FILE = INTERIM_DIR / "diabetic_clean.parquet"

COLS_LOWER = [
    "encounter_id","patient_nbr","race","gender","age","weight","admission_type_id",
    "discharge_disposition_id","admission_source_id","time_in_hospital","payer_code",
    "medical_specialty","num_lab_procedures","num_procedures","num_medications",
    "number_outpatient","number_emergency","number_inpatient","diag_1","diag_2","diag_3",
    "number_diagnoses","max_glu_serum","a1cresult","metformin","insulin","change","diabetesmed",
    "readmitted",
]

def load_raw() -> pd.DataFrame:
    df = pd.read_csv(INPUT_FILE)
    df.columns = [c.lower() for c in df.columns]
    return df

def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df[[c for c in COLS_LOWER if c in df.columns]].copy()
    # Remove unknown/invalid genders
    df = df[df["gender"].isin(["Male","Female"])]
    # Normalize readmitted to 30-day flag
    df["readmit_30d"] = (df["readmitted"].astype(str).str.strip() == "<30").astype(int)
    # Coerce numeric
    num_cols = ["time_in_hospital","num_lab_procedures","num_procedures","num_medications",
                "number_outpatient","number_emergency","number_inpatient","number_diagnoses"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # A1c flag
    df["a1c_high"] = df["a1cresult"].isin([">7",">8"]).astype(int)
    # LOS buckets
    df["los_bucket"] = pd.cut(df["time_in_hospital"], bins=[0,2,4,7,14,100], labels=["0-2","3-4","5-7","8-14","15+"])
    return df

def main():
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    df = load_raw()
    df = basic_clean(df)
    df.to_parquet(OUTPUT_FILE, index=False)
    print(f"Wrote {OUTPUT_FILE} with {len(df):,} rows")

if __name__ == "__main__":
    main()
