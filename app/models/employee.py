from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    department: Mapped[str] = mapped_column(String(80), default="General")
    phone: Mapped[str] = mapped_column(String(20), default="")
    monthly_salary: Mapped[float] = mapped_column(Float, nullable=False)
    joining_date: Mapped[date] = mapped_column(Date, nullable=False)
