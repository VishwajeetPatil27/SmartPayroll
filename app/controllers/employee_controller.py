from __future__ import annotations

from app.services.employee_service import EmployeeService
from app.services.payroll_service import PayrollService


class EmployeeController:
    def __init__(self, service: EmployeeService, payroll_service: PayrollService):
        self.service = service
        self.payroll_service = payroll_service

    def list_for_month(self, month: str):
        return self.payroll_service.list_month_details(month)

    def create(self, name: str, monthly_salary: float, department: str = "General", phone: str = ""):
        return self.service.create(name=name, monthly_salary=monthly_salary, department=department, phone=phone)

    def update_salary(self, employee_id: int, monthly_salary: float) -> None:
        self.service.update_salary(employee_id, monthly_salary=monthly_salary)
