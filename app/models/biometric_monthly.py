from __future__ import annotations

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class BiometricMonthly(Base):
    __tablename__ = "biometric_monthly"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), nullable=False)
    employee_name: Mapped[str] = mapped_column(String(120), default="")
    month: Mapped[str] = mapped_column(String(7), nullable=False)  # YYYY-MM

    present_days: Mapped[float] = mapped_column(Float, default=0.0)
    absent_days: Mapped[float] = mapped_column(Float, default=0.0)

    total_work_duration_hours: Mapped[float] = mapped_column(Float, default=0.0)
    overtime_hours: Mapped[float] = mapped_column(Float, default=0.0)
    total_duration_plus_ot_hours: Mapped[float] = mapped_column(Float, default=0.0)
    average_working_hours: Mapped[float] = mapped_column(Float, default=0.0)

    late_days: Mapped[int] = mapped_column(Integer, default=0)
    late_hours: Mapped[float] = mapped_column(Float, default=0.0)
    early_by_hours: Mapped[float] = mapped_column(Float, default=0.0)
    early_by_days: Mapped[int] = mapped_column(Integer, default=0)
    early_going_hours: Mapped[float] = mapped_column(Float, default=0.0)
    early_going_days: Mapped[int] = mapped_column(Integer, default=0)

    weekly_off: Mapped[float] = mapped_column(Float, default=0.0)
    holidays: Mapped[float] = mapped_column(Float, default=0.0)
    leaves_taken: Mapped[float] = mapped_column(Float, default=0.0)

    source_file: Mapped[str] = mapped_column(String(260), default="")
