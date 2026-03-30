# SmartPayroll — First-time Setup & Run (Terminal)

This project is a local desktop app (PySide6) with a SQLite database (SQLAlchemy).

## Copy-paste run (Windows PowerShell)

Paste this into **PowerShell** from the project root folder:

```powershell
if (-not (Test-Path ".\.venv\Scripts\python.exe")) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m app.main
```

## Prerequisites

- Python 3.11+ installed and on PATH

Verify:

```powershell
python --version
```

## 1) Create a virtual environment

From the project root:

```powershell
python -m venv .venv
```

## 2) Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
```

## 3) Run the app

Run from the project root (so `resources/` paths resolve correctly):

```powershell
.\.venv\Scripts\python.exe -m app.main
```

## Login

- Username: `admin`
- Password: `admin123`

## What happens on first run

- Creates `database/payroll.db` if missing
- Creates tables + seeds default settings
- Creates output folders:
  - `exports/salary_slips/`
  - `exports/reports/`
  - `logs/` (writes `logs/system.log`)

## Optional: start with a fresh database

Close the app, then delete:

- `database/payroll.db`

Next run recreates it automatically.

## Notes

- Salary upload accepts a CSV with headers like `employee_id` (or `emp_id`) and `monthly_salary` (also accepts the common typo `mounthly_salary`).

## macOS / Linux (alternative)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
python -m app.main
```

## Copy-paste run (macOS / Linux)

Paste this from the project root:

```bash
test -x .venv/bin/python || python3 -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
pip install -r requirements.txt
python -m app.main
```
