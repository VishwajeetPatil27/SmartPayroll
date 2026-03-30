from __future__ import annotations

from dataclasses import dataclass

from app.config.settings_manager import SettingsManager


@dataclass
class RuleSet:
    standard_work_hours: float
    overtime_rate: float
    working_days_per_month: int
    late_penalty: float
    late_penalty_per_hour: float
    leave_deduction_mode: str


class RuleEngine:
    def __init__(self, settings_manager: SettingsManager):
        self.settings = settings_manager

    def rules(self) -> RuleSet:
        return RuleSet(
            standard_work_hours=self.settings.get_float("standard_work_hours", 8.0),
            overtime_rate=self.settings.get_float("overtime_rate", 200.0),
            working_days_per_month=self.settings.get_int("working_days_per_month", 26),
            late_penalty=self.settings.get_float("late_penalty", 50.0),
            late_penalty_per_hour=self.settings.get_float("late_penalty_per_hour", 25.0),
            leave_deduction_mode=self.settings.get_str("leave_deduction_mode", "daily"),
        )
