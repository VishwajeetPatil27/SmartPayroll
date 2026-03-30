from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.biometric_monthly import BiometricMonthly


class BiometricMonthlyRepository:
    def __init__(self, session: Session):
        self.session = session

    def get(self, employee_id: int, month: str) -> BiometricMonthly | None:
        return self.session.scalar(
            select(BiometricMonthly).where(BiometricMonthly.employee_id == employee_id, BiometricMonthly.month == month)
        )

    def upsert(
        self,
        employee_id: int,
        employee_name: str,
        month: str,
        present_days: float,
        absent_days: float,
        total_work_duration_hours: float,
        overtime_hours: float,
        total_duration_plus_ot_hours: float,
        average_working_hours: float,
        late_days: int,
        late_hours: float,
        early_by_hours: float,
        early_by_days: int,
        early_going_hours: float,
        early_going_days: int,
        weekly_off: float,
        holidays: float,
        leaves_taken: float,
        source_file: str,
    ) -> BiometricMonthly:
        record = self.get(employee_id, month)
        if record is None:
            record = BiometricMonthly(
                employee_id=employee_id,
                employee_name=employee_name,
                month=month,
                present_days=present_days,
                absent_days=absent_days,
                total_work_duration_hours=total_work_duration_hours,
                overtime_hours=overtime_hours,
                total_duration_plus_ot_hours=total_duration_plus_ot_hours,
                average_working_hours=average_working_hours,
                late_days=late_days,
                late_hours=late_hours,
                early_by_hours=early_by_hours,
                early_by_days=early_by_days,
                early_going_hours=early_going_hours,
                early_going_days=early_going_days,
                weekly_off=weekly_off,
                holidays=holidays,
                leaves_taken=leaves_taken,
                source_file=source_file,
            )
            self.session.add(record)
        else:
            record.employee_name = employee_name
            record.present_days = present_days
            record.absent_days = absent_days
            record.total_work_duration_hours = total_work_duration_hours
            record.overtime_hours = overtime_hours
            record.late_days = late_days
            record.late_hours = late_hours
            record.total_duration_plus_ot_hours = total_duration_plus_ot_hours
            record.average_working_hours = average_working_hours
            record.early_by_hours = early_by_hours
            record.early_by_days = early_by_days
            record.early_going_hours = early_going_hours
            record.early_going_days = early_going_days
            record.weekly_off = weekly_off
            record.holidays = holidays
            record.leaves_taken = leaves_taken
            record.source_file = source_file
        self.session.commit()
        self.session.refresh(record)
        return record
