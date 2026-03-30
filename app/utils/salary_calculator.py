from __future__ import annotations

from dataclasses import dataclass

from app.services.rule_engine import RuleSet


@dataclass
class SalaryInput:
    monthly_salary: float
    present_days: float
    leave_days: float
    overtime_hours: float
    late_days: int = 0
    late_hours: float = 0.0


def calculate_salary(inp: SalaryInput, rules: RuleSet) -> dict:
    daily_salary = inp.monthly_salary / rules.working_days_per_month
    # Industry default: pay by present days (present can be half-day like 28.5).
    base_pay = daily_salary * float(inp.present_days)
    leave_deduction = 0.0
    overtime_pay = inp.overtime_hours * rules.overtime_rate
    late_day_penalty = float(inp.late_days) * rules.late_penalty
    late_hour_penalty = float(inp.late_hours) * rules.late_penalty_per_hour
    total = max(0.0, base_pay + overtime_pay - leave_deduction - late_day_penalty - late_hour_penalty)

    return {
        "daily_salary": round(daily_salary, 2),
        "base_pay": round(base_pay, 2),
        "overtime_pay": round(overtime_pay, 2),
        "leave_deduction": round(leave_deduction, 2),
        "late_day_penalty": round(late_day_penalty, 2),
        "late_hour_penalty": round(late_hour_penalty, 2),
        "total_salary": round(total, 2),
    }
