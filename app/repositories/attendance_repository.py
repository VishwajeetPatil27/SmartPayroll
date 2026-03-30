from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.models.attendance import Attendance


class AttendanceRepository:
    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _to_time(value: time | str) -> time:
        if isinstance(value, time):
            return value
        return datetime.strptime(value, "%H:%M").time()

    def add(self, employee_id: int, day: date, check_in: time | str, check_out: time | str, working_hours: float, overtime_hours: float) -> None:
        item = Attendance(
            employee_id=employee_id,
            date=day,
            check_in=self._to_time(check_in),
            check_out=self._to_time(check_out),
            working_hours=working_hours,
            overtime_hours=overtime_hours,
        )
        self.session.add(item)
        self.session.commit()

    def month_stats(self, employee_id: int, month: str) -> tuple[int, float]:
        present_days = self.session.scalar(
            select(func.count(Attendance.id)).where(
                and_(Attendance.employee_id == employee_id, func.strftime("%Y-%m", Attendance.date) == month)
            )
        ) or 0
        overtime_hours = self.session.scalar(
            select(func.coalesce(func.sum(Attendance.overtime_hours), 0.0)).where(
                and_(Attendance.employee_id == employee_id, func.strftime("%Y-%m", Attendance.date) == month)
            )
        ) or 0.0
        return int(present_days), float(overtime_hours)
