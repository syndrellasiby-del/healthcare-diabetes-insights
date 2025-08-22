# Windows/PowerShell fully interactive Makefile with auto-venv activation
PY=.hosp\Scripts\python.exe
PIP=.hosp\Scripts\pip.exe
DATA_DIR=data
RAW=$(DATA_DIR)/raw
CUR=$(DATA_DIR)/curated
SQL_FILE=sql/create_curated_views.sql
ENV_FILE=.env

.PHONY: all help setup data clean features model dashboard test lint format sql check_env check_venv check_sqlcmd

# Default target: fully interactive pipeline
all: check_env check_venv check_sqlcmd data clean features model dashboard sql

help:
	@echo "Targets: all | setup | data | clean | features | model | dashboard | test | lint | format | sql"

# Check and create virtual environment if missing, auto-activate if not active
check_venv:
	@powershell -Command ^
	"if (-not (Test-Path '.hosp\Scripts\Activate.ps1')) { ^
		Write-Host 'Creating virtual environment .hosp...'; ^
		python -m venv .hosp; ^
	} else { ^
		Write-Host 'Virtual environment .hosp already exists.'; ^
	}; ^
	if (-not $env:VIRTUAL_ENV) { ^
		Write-Host 'Activating virtual environment...'; ^
		. .\.hosp\Scripts\Activate.ps1; ^
	} else { ^
		Write-Host 'Virtual environment already active.'; ^
	}; ^
	Write-Host 'Installing/upgrading dependencies...'; ^
	.hosp\Scripts\pip.exe install --upgrade pip; ^
	.hosp\Scripts\pip.exe install -r requirements.txt"

# Check and create .env with placeholders if missing
check_env:
	if not exist "$(ENV_FILE)" ( ^
		echo Creating placeholder .env file... && ^
		echo DB_SERVER=LAPTOP-8TAU5VJQ\SQLEXPRESS > $(ENV_FILE) && ^
		echo DB_NAME=diabetes >> $(ENV_FILE) && ^
		echo Opening Notepad to edit $(ENV_FILE)... && ^
		start notepad $(ENV_FILE) && ^
		echo Please update .env with your database info and save the file. && ^
		pause ^
	) else ( ^
		echo .env exists. Please confirm it is updated before continuing. && ^
		set /p CONFIRM="Press Enter to continue..." ^
	)

# Check if sqlcmd is available
check_sqlcmd:
	@where sqlcmd >nul 2>&1 || ( ^
		echo ERROR: sqlcmd not found in PATH. Please install SQL Server Command Line Tools (sqlcmd) and add to PATH. && ^
		echo https://learn.microsoft.com/en-us/sql/tools/sqlcmd-utility?view=sql-server-ver16 && ^
		pause && exit 1 ^
	)

# Download raw data
data:
	@echo Running data download...
	@$(PY) -m src.data.download

# Clean raw data into interim parquet
clean:
	@echo Cleaning data...
	@$(PY) -m src.data.clean

# Generate curated features
features:
	@echo Generating features...
	@$(PY) -m src.data.features

# Train model
model:
	@echo Training model...
	@$(PY) -m src.models.train_readmission

# Export dashboard data
dashboard:
	@echo Exporting dashboard data...
	@$(PY) -m src.viz.export_dashboard_data

# Run tests
test:
	pytest -q

# Lint code
lint:
	flake8 src

# Format code
format:
	black src notebooks

# Run SQL file (creates DB if missing)
sql: check_env check_sqlcmd
	@echo Loading environment variables from $(ENV_FILE)
	@powershell -Command "Get-Content '$(ENV_FILE)' | ForEach-Object { if (\$_ -match '^\s*([^=]+)\s*=\s*(.+)\s*$$') { [Environment]::SetEnvironmentVariable(\$matches[1], \$matches[2], 'Process') } }"
	@echo Checking if database %DB_NAME% exists...
	sqlcmd -S %DB_SERVER% -Q "IF DB_ID('%DB_NAME%') IS NULL CREATE DATABASE [%DB_NAME%];"
	@echo Database %DB_NAME% is ready.
	@echo Running SQL script: $(SQL_FILE)
	sqlcmd -S %DB_SERVER% -d %DB_NAME% -i $(SQL_FILE)
