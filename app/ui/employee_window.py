from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class EmployeeWindow(QWidget):
    def __init__(self, on_list_for_month, on_update_salary):
        super().__init__()
        self.on_list_for_month = on_list_for_month
        self.on_update_salary = on_update_salary

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Employees (From Imported File)"))

        top = QHBoxLayout()
        self.month_inp = QLineEdit("")
        self.month_inp.setPlaceholderText("Month (YYYY-MM) e.g. 2026-01")
        refresh_btn = QPushButton("Load Month")
        refresh_btn.clicked.connect(self._load)
        self.summary = QLabel("")
        top.addWidget(QLabel("Month:"))
        top.addWidget(self.month_inp)
        top.addWidget(refresh_btn)
        top.addWidget(self.summary)
        layout.addLayout(top)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID (File)", "Name (File)", "Fixed Salary (Master)", "Calculated Salary (Calc)"])
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        save_btn = QPushButton("Save Salary")
        save_btn.clicked.connect(self._save)
        actions.addWidget(save_btn)
        self.status = QLabel("")
        actions.addWidget(self.status)
        layout.addLayout(actions)

        self.setLayout(layout)
        # Do not show any employees until a month is loaded (import sets the month automatically on Payroll tab).

    def _load(self):
        month = self.month_inp.text().strip()
        if not month:
            self.table.setRowCount(0)
            self.summary.setText("")
            return
        rows = self.on_list_for_month(month)
        self.table.setRowCount(len(rows))
        total_calc = 0.0
        for i, emp in enumerate(rows):
            total_calc += float(emp.get("total_salary", 0.0))

            id_item = QTableWidgetItem(str(emp["employee_id"]))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 0, id_item)
            name_item = QTableWidgetItem(str(emp.get("employee_name", "")))
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 1, name_item)

            self.table.setItem(i, 2, QTableWidgetItem(str(emp.get("monthly_salary", 0.0))))

            calc_item = QTableWidgetItem(str(emp.get("total_salary", 0.0)))
            calc_item.setFlags(calc_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(i, 3, calc_item)

        self.summary.setText(f"Total calculated: {round(total_calc, 2)}")

    def _save(self):
        try:
            for i in range(self.table.rowCount()):
                emp_id = int(self.table.item(i, 0).text())
                salary_text = (self.table.item(i, 2).text() if self.table.item(i, 2) else "0").strip()
                salary = float(salary_text or "0")
                self.on_update_salary(emp_id, salary)
            self.status.setText("Salary saved")
            self._load()
        except Exception as ex:
            self.status.setText(str(ex))

    def show_month(self, month: str) -> None:
        self.month_inp.setText(month)
        self._load()
