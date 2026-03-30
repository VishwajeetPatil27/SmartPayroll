from __future__ import annotations

from app.services.attendance_service import AttendanceService
from app.services.payroll_service import PayrollService


class AttendanceController:
    def __init__(self, service: AttendanceService, payroll_service: PayrollService):
        self.service = service
        self.payroll_service = payroll_service

    def import_file(self, path: str, *, replace_existing: bool = False) -> tuple[str, str | None]:
        kind, imported, skipped, pdf_month, employee_ids, months = self.service.import_file(path, replace_existing=replace_existing)

        total_calculated = 0
        if employee_ids:
            if kind == "pdf" and pdf_month:
                total_calculated = self.payroll_service.calculate_month_for_employees(pdf_month, employee_ids)
            elif kind == "excel" and months:
                for m in months:
                    total_calculated += self.payroll_service.calculate_month_for_employees(m, employee_ids)

        zero_salary_ids = self.service.employees_with_zero_salary(employee_ids) if employee_ids else []
        zero_salary_note = ""
        if zero_salary_ids:
            zero_salary_note = f" Set Monthly Salary for IDs: {', '.join(map(str, zero_salary_ids))}."

        if kind == "pdf":
            month_text = pdf_month or "unknown"
            return (
                f"PDF month: {month_text}. Imported employees: {imported}, skipped: {skipped}. "
                f"Payroll calculated: {total_calculated}.{zero_salary_note}",
                pdf_month,
            )

        months_text = ", ".join(months) if months else "unknown"
        # For Excel, month can vary by row; return None and keep the payroll month unchanged.
        return (
            f"Excel imported rows: {imported}, skipped: {skipped}. Months: {months_text}. "
            f"Payroll calculated: {total_calculated}.{zero_salary_note}",
            None,
        )
