from __future__ import annotations

from datetime import date

from app.repositories.employee_repository import EmployeeRepository


class EmployeeService:
    def __init__(self, employee_repo: EmployeeRepository):
        self.employee_repo = employee_repo

    def list_all(self):
        return self.employee_repo.list_all()

    def create(self, name: str, monthly_salary: float, department: str = "General", phone: str = ""):
        if not name.strip():
            raise ValueError("Employee name is required")
        return self.employee_repo.create(
            name=name.strip(),
            department=department.strip() or "General",
            phone=phone.strip(),
            monthly_salary=float(monthly_salary),
            joining_date=date.today(),
        )

    def update(self, employee_id: int, *, name: str, department: str, phone: str, monthly_salary: float) -> None:
        self.employee_repo.update(
            employee_id,
            name=name.strip(),
            department=department.strip() or "General",
            phone=phone.strip(),
            monthly_salary=float(monthly_salary),
        )

    def update_salary(self, employee_id: int, *, monthly_salary: float) -> None:
        self.employee_repo.update(employee_id, monthly_salary=float(monthly_salary))
