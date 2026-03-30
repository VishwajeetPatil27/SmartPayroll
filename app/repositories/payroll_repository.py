from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payroll import Payroll


class PayrollRepository:
    def __init__(self, session: Session):
        self.session = session

    def upsert(self, employee_id: int, month: str, present_days: int, leave_days: int, overtime_hours: float, total_salary: float) -> Payroll:
        record = self.session.scalar(
            select(Payroll).where(Payroll.employee_id == employee_id, Payroll.month == month)
        )
        if record is None:
            record = Payroll(
                employee_id=employee_id,
                month=month,
                present_days=present_days,
                leave_days=leave_days,
                overtime_hours=overtime_hours,
                total_salary=total_salary,
            )
            self.session.add(record)
        else:
            record.present_days = present_days
            record.leave_days = leave_days
            record.overtime_hours = overtime_hours
            record.total_salary = total_salary
        self.session.commit()
        self.session.refresh(record)
        return record

    def list_month(self, month: str) -> list[Payroll]:
        return list(self.session.scalars(select(Payroll).where(Payroll.month == month).order_by(Payroll.employee_id)))
