from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database.db_manager import engine
from app.models import attendance, biometric_monthly, employee, leave_record, payroll, system_settings  # noqa: F401
from app.models.base import Base
from app.models.system_settings import SystemSetting


DEFAULT_SETTINGS = {
    "standard_work_hours": ("9", "Standard hours after which overtime starts"),
    "overtime_rate": ("200", "Overtime payment per hour"),
    "working_days_per_month": ("26", "Working days used for daily salary"),
    "late_penalty": ("50", "Penalty amount for each late day"),
    "late_penalty_per_hour": ("25", "Penalty amount per late hour"),
    "leave_deduction_mode": ("daily", "daily|none"),
}


def run_migrations(session: Session) -> None:
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns(session)
    for key, (value, description) in DEFAULT_SETTINGS.items():
        exists = session.get(SystemSetting, key)
        if not exists:
            session.add(SystemSetting(key=key, value=value, description=description))
    session.commit()


def _ensure_sqlite_columns(session: Session) -> None:
    # Minimal "migration" support for SQLite: add new columns when upgrading the app.
    try:
        dialect = session.bind.dialect.name  # type: ignore[union-attr]
    except Exception:
        return
    if dialect != "sqlite":
        return

    def existing_cols(table: str) -> set[str]:
        rows = session.execute(text(f"PRAGMA table_info({table})")).fetchall()
        return {str(r[1]) for r in rows}

    def add_missing(table: str, columns: list[tuple[str, str]]) -> None:
        cols = existing_cols(table)
        for name, ddl in columns:
            if name in cols:
                continue
            session.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))

    add_missing(
        "biometric_monthly",
        [
            ("employee_name", "VARCHAR(120) DEFAULT ''"),
            ("total_work_duration_hours", "FLOAT DEFAULT 0.0"),
            ("total_duration_plus_ot_hours", "FLOAT DEFAULT 0.0"),
            ("average_working_hours", "FLOAT DEFAULT 0.0"),
            ("early_by_hours", "FLOAT DEFAULT 0.0"),
            ("early_by_days", "INTEGER DEFAULT 0"),
            ("early_going_hours", "FLOAT DEFAULT 0.0"),
            ("early_going_days", "INTEGER DEFAULT 0"),
            ("weekly_off", "FLOAT DEFAULT 0.0"),
            ("holidays", "FLOAT DEFAULT 0.0"),
            ("leaves_taken", "FLOAT DEFAULT 0.0"),
        ],
    )
    session.commit()
