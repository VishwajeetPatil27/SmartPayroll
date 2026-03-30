from __future__ import annotations

from app.services.rule_engine import RuleSet


def calculate_overtime(working_hours: float, rules: RuleSet) -> float:
    return round(max(0.0, working_hours - rules.standard_work_hours), 2)
