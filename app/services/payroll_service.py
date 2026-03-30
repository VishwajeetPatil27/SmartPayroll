from __future__ import annotations

from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.biometric_monthly_repository import BiometricMonthlyRepository
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.payroll_repository import PayrollRepository
from app.services.rule_engine import RuleEngine
from app.utils.salary_calculator import SalaryInput, calculate_salary


class PayrollService:
    def __init__(
        self,
        employee_repo: EmployeeRepository,
        attendance_repo: AttendanceRepository,
        biometric_monthly_repo: BiometricMonthlyRepository,
        payroll_repo: PayrollRepository,
        rule_engine: RuleEngine,
    ):
        self.employee_repo = employee_repo
        self.attendance_repo = attendance_repo
        self.biometric_monthly_repo = biometric_monthly_repo
        self.payroll_repo = payroll_repo
        self.rule_engine = rule_engine

    def calculate_month(self, month: str) -> int:
        rules = self.rule_engine.rules()
        count = 0

        for emp in self.employee_repo.list_all():
            summary_row = self.biometric_monthly_repo.get(emp.id, month)
            if summary_row is not None:
                present_days = float(summary_row.present_days)
                overtime_hours = float(summary_row.overtime_hours)
                leave_days = float(summary_row.absent_days)
                late_days = int(summary_row.late_days)
                late_hours = float(summary_row.late_hours)
            else:
                present_days, overtime_hours = self.attendance_repo.month_stats(emp.id, month)
                present_days = float(present_days)
                leave_days = max(0.0, float(rules.working_days_per_month) - present_days)
                late_days = 0
                late_hours = 0.0

            summary = calculate_salary(
                SalaryInput(
                    monthly_salary=emp.monthly_salary,
                    present_days=present_days,
                    leave_days=leave_days,
                    overtime_hours=overtime_hours,
                    late_days=late_days,
                    late_hours=late_hours,
                ),
                rules,
            )

            # Payroll table stores whole days; calculations above still use fractional days when available.
            present_days_store = int(present_days)
            leave_days_store = int(leave_days)
            self.payroll_repo.upsert(
                employee_id=emp.id,
                month=month,
                present_days=present_days_store,
                leave_days=leave_days_store,
                overtime_hours=overtime_hours,
                total_salary=summary["total_salary"],
            )
            count += 1
        return count

    def calculate_month_for_employees(self, month: str, employee_ids: list[int]) -> int:
        rules = self.rule_engine.rules()
        count = 0

        for employee_id in employee_ids:
            emp = self.employee_repo.get(employee_id)
            if emp is None:
                continue

            summary_row = self.biometric_monthly_repo.get(emp.id, month)
            if summary_row is not None:
                present_days = float(summary_row.present_days)
                overtime_hours = float(summary_row.overtime_hours)
                leave_days = float(summary_row.absent_days)
                late_days = int(summary_row.late_days)
                late_hours = float(summary_row.late_hours)
            else:
                present_days, overtime_hours = self.attendance_repo.month_stats(emp.id, month)
                present_days = float(present_days)
                leave_days = max(0.0, float(rules.working_days_per_month) - present_days)
                late_days = 0
                late_hours = 0.0

            summary = calculate_salary(
                SalaryInput(
                    monthly_salary=emp.monthly_salary,
                    present_days=present_days,
                    leave_days=leave_days,
                    overtime_hours=overtime_hours,
                    late_days=late_days,
                    late_hours=late_hours,
                ),
                rules,
            )

            self.payroll_repo.upsert(
                employee_id=emp.id,
                month=month,
                present_days=int(present_days),
                leave_days=int(leave_days),
                overtime_hours=overtime_hours,
                total_salary=summary["total_salary"],
            )
            count += 1

        return count

    def list_month_details(self, month: str) -> list[dict]:
        rules = self.rule_engine.rules()
        rows: list[dict] = []

        for emp in self.employee_repo.list_all():
            bio = self.biometric_monthly_repo.get(emp.id, month)
            if bio is None:
                continue

            present_days = float(bio.present_days)
            absent_days = float(bio.absent_days)
            overtime_hours = float(bio.overtime_hours)
            late_days = int(bio.late_days)
            late_hours = float(bio.late_hours)

            total_work_duration_hours = float(getattr(bio, "total_work_duration_hours", 0.0))
            total_duration_plus_ot_hours = float(getattr(bio, "total_duration_plus_ot_hours", 0.0))
            average_working_hours = float(getattr(bio, "average_working_hours", 0.0))
            early_by_hours = float(getattr(bio, "early_by_hours", 0.0))
            early_by_days = int(getattr(bio, "early_by_days", 0))
            early_going_hours = float(getattr(bio, "early_going_hours", 0.0))
            early_going_days = int(getattr(bio, "early_going_days", 0))
            weekly_off = float(getattr(bio, "weekly_off", 0.0))
            holidays = float(getattr(bio, "holidays", 0.0))
            leaves_taken = float(getattr(bio, "leaves_taken", 0.0))

            # If report provides a total, prefer it; otherwise estimate.
            total_work_hours = total_duration_plus_ot_hours or (present_days * float(rules.standard_work_hours) + overtime_hours)
            avg_work_hours = average_working_hours or ((total_work_hours / present_days) if present_days > 0 else 0.0)

            summary = calculate_salary(
                SalaryInput(
                    monthly_salary=float(emp.monthly_salary),
                    present_days=present_days,
                    leave_days=absent_days,
                    overtime_hours=overtime_hours,
                    late_days=late_days,
                    late_hours=late_hours,
                ),
                rules,
            )

            rows.append(
                {
                    "employee_id": emp.id,
                    "employee_name": (bio.employee_name or emp.name),
                    "monthly_salary": float(emp.monthly_salary),
                    "present_days": present_days,
                    "absent_days": absent_days,
                    "weekly_off": weekly_off,
                    "holidays": holidays,
                    "leaves_taken": leaves_taken,
                    "total_work_duration_hours": round(total_work_duration_hours, 2),
                    "total_work_hours": round(total_work_hours, 2),
                    "avg_work_hours": round(avg_work_hours, 2),
                    "overtime_hours": overtime_hours,
                    "late_days": late_days,
                    "late_hours": late_hours,
                    "early_by_hours": round(early_by_hours, 2),
                    "early_by_days": early_by_days,
                    "early_going_hours": round(early_going_hours, 2),
                    "early_going_days": early_going_days,
                    "base_pay": summary["base_pay"],
                    "overtime_pay": summary["overtime_pay"],
                    "late_day_penalty": summary["late_day_penalty"],
                    "late_hour_penalty": summary["late_hour_penalty"],
                    "total_salary": summary["total_salary"],
                }
            )

        rows.sort(key=lambda r: r["employee_id"])
        return rows

    def upload_employee_salaries(self, salary_data: list[dict[str, int | float]]) -> None:
        """
        Process uploaded salary data and update employee salaries.
        :param salary_data: List of dictionaries with 'employee_id' and 'monthly_salary'.
        """
        self.employee_repo.bulk_update_salaries(salary_data)
