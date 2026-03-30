from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "database" / "payroll.db"
EXPORT_SLIPS_DIR = BASE_DIR / "exports" / "salary_slips"
EXPORT_REPORTS_DIR = BASE_DIR / "exports" / "reports"
LOG_PATH = BASE_DIR / "logs" / "system.log"
