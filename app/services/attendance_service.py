from __future__ import annotations

import re
from datetime import date
from sqlalchemy import delete

from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.biometric_monthly_repository import BiometricMonthlyRepository
from app.repositories.employee_repository import EmployeeRepository
from app.services.overtime_service import calculate_overtime
from app.services.rule_engine import RuleEngine
from app.utils.time_calculator import hours_between
from app.utils.biometric_pdf_reader import parse_biometric_monthly_pdf


class AttendanceService:
    def __init__(
        self,
        employee_repo: EmployeeRepository,
        attendance_repo: AttendanceRepository,
        biometric_monthly_repo: BiometricMonthlyRepository,
        rule_engine: RuleEngine,
    ):
        self.employee_repo = employee_repo
        self.attendance_repo = attendance_repo
        self.biometric_monthly_repo = biometric_monthly_repo
        self.rule_engine = rule_engine

    def import_file(self, path: str, *, replace_existing: bool) -> tuple[str, int, int, str | None, list[int], list[str]]:
        lowered = path.lower().strip()
        if lowered.endswith(".pdf"):
            imported, skipped, month, employee_ids = self.import_pdf(path, replace_existing=replace_existing)
            return "pdf", imported, skipped, month, employee_ids, []

        imported, skipped, employee_ids, months = self.import_excel(path, replace_existing=replace_existing)
        return "excel", imported, skipped, None, employee_ids, months

    @staticmethod
    def _parse_employee_id(raw_id) -> int | None:
        if raw_id is None:
            return None
        token = str(raw_id).strip()
        if not token:
            return None
        if token.isdigit():
            return int(token)
        match = re.search(r"\d+", token)
        if match:
            return int(match.group(0))
        return None

    def _import_excel_df(self, df, rules, *, replace_existing: bool) -> tuple[int, int, list[int], list[str]]:
        if replace_existing:
            self.clear_import_data()

        employees = {e.id: e for e in self.employee_repo.list_all()}
        inserted = 0
        skipped = 0
        touched_employee_ids: list[int] = []
        months: set[str] = set()

        for _, row in df.iterrows():
            emp_id = self._parse_employee_id(row.get("EmployeeID"))
            emp_name = str(row.get("EmployeeName") or "").strip()
            if emp_id is None:
                skipped += 1
                continue

            existing = employees.get(emp_id)
            if existing is None:
                # Create employee strictly from file info (ID + Name). Salary is not guaranteed to exist in Excel.
                self.employee_repo.create_with_id(
                    employee_id=emp_id,
                    name=emp_name or f"Employee {emp_id}",
                    department="Default",
                    phone="",
                    monthly_salary=0.0,
                    joining_date=date.today(),
                )
                employees = {e.id: e for e in self.employee_repo.list_all()}
            else:
                if emp_name and existing.name != emp_name:
                    self.employee_repo.update(emp_id, name=emp_name)

            work_hours = hours_between(row["CheckIn"], row["CheckOut"])
            overtime = calculate_overtime(work_hours, rules)

            self.attendance_repo.add(
                employee_id=emp_id,
                day=row["Date"],
                check_in=row["CheckIn"],
                check_out=row["CheckOut"],
                working_hours=work_hours,
                overtime_hours=overtime,
            )
            inserted += 1
            touched_employee_ids.append(emp_id)
            try:
                months.add(row["Date"].strftime("%Y-%m"))
            except Exception:
                pass

        return inserted, skipped, sorted(set(touched_employee_ids)), sorted(months)

    def import_excel(self, path: str, *, replace_existing: bool = False) -> tuple[int, int, list[int], list[str]]:
        from app.utils.excel_reader import read_biometric_excel

        df = read_biometric_excel(path)
        rules = self.rule_engine.rules()
        return self._import_excel_df(df, rules, replace_existing=replace_existing)

    def clear_import_data(self) -> None:
        # Clear imported/derived data, but keep the employee master (salary data).
        from app.models.attendance import Attendance
        from app.models.biometric_monthly import BiometricMonthly
        from app.models.leave_record import LeaveRecord
        from app.models.payroll import Payroll

        session = self.employee_repo.session
        session.execute(delete(BiometricMonthly))
        session.execute(delete(Payroll))
        session.execute(delete(Attendance))
        session.execute(delete(LeaveRecord))
        session.commit()

    def employees_with_zero_salary(self, employee_ids: list[int]) -> list[int]:
        out: list[int] = []
        for employee_id in employee_ids:
            emp = self.employee_repo.get(employee_id)
            if emp is not None and float(emp.monthly_salary) <= 0.0:
                out.append(employee_id)
        return out

    def import_pdf(self, path: str, *, replace_existing: bool) -> tuple[int, int, str, list[int]]:
        rules = self.rule_engine.rules()
        rows = parse_biometric_monthly_pdf(path, standard_work_hours=rules.standard_work_hours)

        if replace_existing:
            self.clear_import_data()

        employees = {e.id: e for e in self.employee_repo.list_all()}
        imported = 0
        skipped = 0
        month = rows[0].month
        imported_employee_ids: list[int] = []
        month_year, month_num = month.split("-", 1)
        join_date = date(int(month_year), int(month_num), 1)

        for row in rows:
            # Create/update employees strictly from the file: Emp. Code -> Employee.id, Name -> Employee.name.
            token = str(row.employee_code).strip()
            if not token.isdigit():
                skipped += 1
                continue
            emp_id = int(token)
            emp_name = row.employee_name.strip()
            existing = employees.get(emp_id)
            if existing is None:
                new_emp = self.employee_repo.create_with_id(
                    employee_id=emp_id,
                    name=emp_name or f"Employee {emp_id}",
                    department="",
                    phone="",
                    monthly_salary=0.0,
                    joining_date=join_date,
                )
                employees[new_emp.id] = new_emp
            # Keep employee master name/salary as-is; store the file's name in biometric_monthly instead.

            self.biometric_monthly_repo.upsert(
                employee_id=emp_id,
                employee_name=emp_name,
                month=row.month,
                present_days=row.present_days,
                absent_days=row.absent_days,
                total_work_duration_hours=row.total_work_duration_hours,
                overtime_hours=row.overtime_hours,
                total_duration_plus_ot_hours=row.total_duration_plus_ot_hours,
                average_working_hours=row.average_working_hours,
                late_days=row.late_days,
                late_hours=row.late_hours,
                early_by_hours=row.early_by_hours,
                early_by_days=row.early_by_days,
                early_going_hours=row.early_going_hours,
                early_going_days=row.early_going_days,
                weekly_off=row.weekly_off,
                holidays=row.holidays,
                leaves_taken=row.leaves_taken,
                source_file=row.source_file,
            )
            imported += 1
            imported_employee_ids.append(emp_id)

        return imported, skipped, month, sorted(set(imported_employee_ids))

    def detect_month_from_pdf(self, path: str) -> str:
        rules = self.rule_engine.rules()
        rows = parse_biometric_monthly_pdf(path, standard_work_hours=rules.standard_work_hours)
        return rows[0].month

    @staticmethod
    def _resolve_employee_id(raw_id, raw_name, employees, employees_by_name) -> int | None:
        if raw_id is not None:
            token = str(raw_id).strip()
            if token:
                if token.isdigit():
                    candidate = int(token)
                    if candidate in employees:
                        return candidate
                else:
                    match = re.search(r"\d+", token)
                    if match:
                        candidate = int(match.group(0))
                        if candidate in employees:
                            return candidate

        if raw_name is not None:
            name_key = str(raw_name).strip().lower()
            if name_key in employees_by_name:
                return employees_by_name[name_key]

        return None
