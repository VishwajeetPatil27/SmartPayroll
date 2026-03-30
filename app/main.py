from __future__ import annotations

import sys
from PySide6.QtWidgets import QApplication

from app.config.config_loader import EXPORT_REPORTS_DIR, EXPORT_SLIPS_DIR, LOG_PATH
from app.config.settings_manager import SettingsManager
from app.controllers.attendance_controller import AttendanceController
from app.controllers.employee_controller import EmployeeController
from app.controllers.login_controller import LoginController
from app.controllers.payroll_controller import PayrollController
from app.controllers.settings_controller import SettingsController
from app.database.db_manager import get_session
from app.database.migrations import run_migrations
from app.repositories.attendance_repository import AttendanceRepository
from app.repositories.biometric_monthly_repository import BiometricMonthlyRepository
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.payroll_repository import PayrollRepository
from app.repositories.settings_repository import SettingsRepository
from app.services.attendance_service import AttendanceService
from app.services.employee_service import EmployeeService
from app.services.payroll_service import PayrollService
from app.services.rule_engine import RuleEngine
from app.ui.dashboard_window import DashboardWindow
from app.ui.login_window import LoginWindow


def ensure_runtime_dirs() -> None:
    EXPORT_SLIPS_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


def load_qss(app: QApplication) -> None:
    try:
        with open("resources/styles/style.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass


def main() -> int:
    ensure_runtime_dirs()

    session = get_session()
    run_migrations(session)

    settings_repo = SettingsRepository(session)
    settings_manager = SettingsManager(settings_repo)
    rule_engine = RuleEngine(settings_manager)

    employee_repo = EmployeeRepository(session)
    attendance_repo = AttendanceRepository(session)
    biometric_monthly_repo = BiometricMonthlyRepository(session)
    payroll_repo = PayrollRepository(session)

    attendance_service = AttendanceService(employee_repo, attendance_repo, biometric_monthly_repo, rule_engine)
    payroll_service = PayrollService(employee_repo, attendance_repo, biometric_monthly_repo, payroll_repo, rule_engine)
    employee_service = EmployeeService(employee_repo)

    attendance_controller = AttendanceController(attendance_service, payroll_service)
    payroll_controller = PayrollController(payroll_service, payroll_repo)
    settings_controller = SettingsController(settings_manager, settings_repo)
    employee_controller = EmployeeController(employee_service, payroll_service)

    app = QApplication(sys.argv)
    load_qss(app)

    login_controller = LoginController()
    dashboard = DashboardWindow(attendance_controller, payroll_controller, settings_controller, employee_controller)

    def on_login(username: str, password: str) -> bool:
        ok = login_controller.authenticate(username, password)
        if ok:
            dashboard.show()
            login_window.close()
        return ok

    login_window = LoginWindow(on_login)
    login_window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
