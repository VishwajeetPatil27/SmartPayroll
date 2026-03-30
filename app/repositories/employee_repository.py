from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee


class EmployeeRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_all(self) -> list[Employee]:
        return list(self.session.scalars(select(Employee).order_by(Employee.id)))

    def get(self, employee_id: int) -> Employee | None:
        return self.session.get(Employee, employee_id)

    def create(self, name: str, department: str, phone: str, monthly_salary: float, joining_date: date) -> Employee:
        emp = Employee(
            name=name,
            department=department,
            phone=phone,
            monthly_salary=monthly_salary,
            joining_date=joining_date,
        )
        self.session.add(emp)
        self.session.commit()
        self.session.refresh(emp)
        return emp

    def create_with_id(self, employee_id: int, name: str, department: str, phone: str, monthly_salary: float, joining_date: date) -> Employee:
        emp = Employee(
            id=employee_id,
            name=name,
            department=department,
            phone=phone,
            monthly_salary=monthly_salary,
            joining_date=joining_date,
        )
        self.session.add(emp)
        self.session.commit()
        self.session.refresh(emp)
        return emp

    def update(self, employee_id: int, *, name: str | None = None, department: str | None = None, phone: str | None = None, monthly_salary: float | None = None) -> None:
        emp = self.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee {employee_id} not found")
        if name is not None:
            emp.name = name
        if department is not None:
            emp.department = department
        if phone is not None:
            emp.phone = phone
        if monthly_salary is not None:
            emp.monthly_salary = float(monthly_salary)
        self.session.commit()

    def bulk_update_salaries(self, salary_data: list[dict[str, int | float]]) -> None:
        """
        Update salaries for employees in bulk.
        :param salary_data: List of dictionaries with 'employee_id' and 'monthly_salary'.
        """
        for data in salary_data:
            try:
                employee_id = int(data["employee_id"])
                monthly_salary = float(data["monthly_salary"])
            except (KeyError, TypeError, ValueError) as e:
                raise ValueError(f"Invalid salary row: {data!r}") from e

            emp = self.get(employee_id)
            if emp is not None:
                emp.monthly_salary = monthly_salary
        self.session.commit()
