from __future__ import annotations

from app.repositories.payroll_repository import PayrollRepository
from app.services.payroll_service import PayrollService


class PayrollController:
    def __init__(self, service: PayrollService, payroll_repo: PayrollRepository):
        self.service = service
        self.payroll_repo = payroll_repo

    def calculate(self, month: str) -> int:
        return self.service.calculate_month(month)

    def list_month(self, month: str):
        return self.service.list_month_details(month)
