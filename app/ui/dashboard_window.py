from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QListWidget,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.ui.attendance_window import AttendanceWindow
from app.ui.employee_window import EmployeeWindow
from app.ui.payroll_window import PayrollWindow
from app.ui.settings_window import SettingsWindow


class DashboardWindow(QMainWindow):
    def __init__(self, attendance_controller, payroll_controller, settings_controller, employee_controller):
        super().__init__()
        self.setWindowTitle("SmartPayroll")
        self.resize(1100, 700)

        root = QWidget()
        outer = QHBoxLayout(root)

        self.nav = QListWidget()
        self.nav.setFixedWidth(220)
        self.nav.addItems(["Dashboard", "Employees", "Attendance Import", "Payroll", "Settings"])
        self.nav.currentRowChanged.connect(self._switch_page)

        self.stack = QStackedWidget()

        payroll_page = PayrollWindow(payroll_controller.calculate, payroll_controller.list_month)
        dashboard_employee_page = EmployeeWindow(employee_controller.list_for_month, employee_controller.update_salary)
        employee_page = EmployeeWindow(employee_controller.list_for_month, employee_controller.update_salary)

        def show_payroll(month: str) -> None:
            payroll_page.show_month(month)
            dashboard_employee_page.show_month(month)
            employee_page.show_month(month)
            self.nav.setCurrentRow(3)  # Payroll tab

        dashboard_page = QWidget()
        dash_layout = QVBoxLayout(dashboard_page)
        dash_layout.addWidget(dashboard_employee_page)
        attendance_page = AttendanceWindow(attendance_controller.import_file, on_after_import=show_payroll)
        settings_page = SettingsWindow(
            settings_controller.all_settings,
            settings_controller.save_setting,
            payroll_controller.service,
        )

        self.stack.addWidget(dashboard_page)
        self.stack.addWidget(employee_page)
        self.stack.addWidget(attendance_page)
        self.stack.addWidget(payroll_page)
        self.stack.addWidget(settings_page)

        outer.addWidget(self.nav)
        outer.addWidget(self.stack)
        outer.setStretch(1, 1)

        root.setAttribute(Qt.WA_StyledBackground, True)
        self.setCentralWidget(root)

        self.nav.setCurrentRow(0)

    def _switch_page(self, index: int):
        if 0 <= index < self.stack.count():
            self.stack.setCurrentIndex(index)
