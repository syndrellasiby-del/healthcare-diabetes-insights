import os
from pathlib import Path
import requests
from tqdm import tqdm
import zipfile
import shutil

DATA_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00296/dataset_diabetes.zip"
RAW_DIR = Path("data/raw")
ZIP_PATH = RAW_DIR / "dataset_diabetes.zip"
EXPECTED_CSV = RAW_DIR / "diabetic_data.csv"

def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with open(dest, "wb") as f, tqdm(total=total, unit="B", unit_scale=True) as bar:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    bar.update(len(chunk))

def main():
    if not ZIP_PATH.exists():
        print(f"Downloading to {ZIP_PATH} ...")
        download_file(DATA_URL, ZIP_PATH)
        print("Download complete.")
    else:
        print("Zip already exists, skipping download.")

    # Unzip
    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        z.extractall(RAW_DIR)
    print(f"Extracted to {RAW_DIR.resolve()}")

    # Rename extracted CSV to expected name
    csv_found = False
    for file in RAW_DIR.iterdir():
        if file.suffix == ".csv":
            if file != EXPECTED_CSV:
                file.rename(EXPECTED_CSV)
            csv_found = True
            break

    if csv_found:
        print(f"CSV file ready at {EXPECTED_CSV}")
    else:
        print("Warning: No CSV file found inside the ZIP!")

if __name__ == "__main__":
    main()
