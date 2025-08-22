# run_pipeline.py
import os
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
VENV_DIR = PROJECT_ROOT / ".hosp"
ENV_FILE = PROJECT_ROOT / ".env"
SQL_FILE = PROJECT_ROOT / "sql" / "create_curated_views.sql"

DB_NAME = "diabetes"

def run(cmd, check=True, shell=True):
    print(f"\n> Running: {cmd}")
    result = subprocess.run(cmd, shell=shell)
    if check and result.returncode != 0:
        print(f"Command failed: {cmd}")
        sys.exit(1)

def ensure_env_file():
    if not ENV_FILE.exists():
        print(f"\n.env file not found. Creating {ENV_FILE} with placeholders.")
        ENV_FILE.write_text("DB_SERVER=LAPTOP-XXXXXXX\\SQLEXPRESS\nDB_NAME=diabetes\n")
        print("Opening .env in Notepad...")
        run(f"notepad {ENV_FILE}", check=False)
        input("Edit the .env file as needed, then press Enter to continue...")

def load_env():
    env_vars = {}
    with open(ENV_FILE) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, val = line.strip().split("=", 1)
                env_vars[key] = val
    os.environ.update(env_vars)
    return env_vars

def ensure_venv():
    if "VIRTUAL_ENV" in os.environ:
        print("Virtual environment already active.")
    elif not VENV_DIR.exists():
        print(f"\nVirtual environment not found. Creating {VENV_DIR} ...")
        run(f"{sys.executable} -m venv {VENV_DIR}")
        print(f"Activate it using: {VENV_DIR}\\Scripts\\activate")
        input("Press Enter after activating the virtual environment to continue...")
    else:
        print(f"Virtual environment exists: {VENV_DIR}")

def install_requirements():
    run(f"{VENV_DIR / 'Scripts' / 'pip'} install -r requirements.txt")

def run_sql(env_vars):
    sqlcmd_path = shutil.which("sqlcmd")
    if sqlcmd_path is None:
        print("sqlcmd not found. Please install SQL Server Command Line Tools.")
        return
    db_server = env_vars.get("DB_SERVER")
    db_name = env_vars.get("DB_NAME", DB_NAME)
    # Create DB if missing
    run(f'sqlcmd -S "{db_server}" -Q "IF DB_ID(\'{db_name}\') IS NULL CREATE DATABASE [{db_name}];"')
    # Run SQL file
    run(f'sqlcmd -S "{db_server}" -d "{db_name}" -i "{SQL_FILE}"')

def main():
    ensure_env_file()
    env_vars = load_env()
    ensure_venv()
    install_requirements()

    # Run all steps sequentially
    run(f"{VENV_DIR / 'Scripts' / 'python'} -m src.data.download")
    run(f"{VENV_DIR / 'Scripts' / 'python'} -m src.data.clean")
    run(f"{VENV_DIR / 'Scripts' / 'python'} -m src.data.features")
    run(f"{VENV_DIR / 'Scripts' / 'python'} -m src.models.train_readmission")
    run(f"{VENV_DIR / 'Scripts' / 'python'} -m src.viz.export_dashboard_data")
    run_sql(env_vars)
    print("\nPipeline completed successfully!")

if __name__ == "__main__":
    import shutil
    main()
