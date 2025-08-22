from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.linear_model import LogisticRegression
import joblib

CUR = Path("data/interim/diabetic_clean.parquet")
ART = Path("data/curated")
ART.mkdir(parents=True, exist_ok=True)

def main():
    df = pd.read_parquet(CUR)
    target = "readmit_30d"

    cat = ["gender","age","los_bucket","admission_type_id","discharge_disposition_id"]
    num = ["time_in_hospital","num_lab_procedures","num_medications",
           "number_inpatient","number_emergency","number_outpatient","number_diagnoses","a1c_high"]

    X = df[cat + num]
    y = df[target]

    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
        ("num", "passthrough", num)
    ])

    clf = LogisticRegression(max_iter=200)
    pipe = Pipeline([("pre", pre), ("clf", clf)])

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    pipe.fit(X_tr, y_tr)

    proba = pipe.predict_proba(X_te)[:,1]
    auroc = roc_auc_score(y_te, proba)
    auprc = average_precision_score(y_te, proba)

    print(f"AUROC: {auroc:.3f} | AUPRC: {auprc:.3f}")

    joblib.dump(pipe, ART / "readmit_model.joblib")
    pd.DataFrame({"metric":["AUROC","AUPRC"],"value":[auroc, auprc]}).to_csv(ART / "model_metrics.csv", index=False)
    print("Saved model and metrics to data/curated")

if __name__ == "__main__":
    main()
