from datetime import date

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


class PayrollWindow(QWidget):
    def __init__(self, on_calculate, on_load):
        super().__init__()
        self.on_calculate = on_calculate
        self.on_load = on_load

        layout = QVBoxLayout()

        row = QHBoxLayout()
        self.month_input = QLineEdit(date.today().strftime("%Y-%m"))
        calc_btn = QPushButton("Calculate")
        calc_btn.clicked.connect(self._calculate)
        load_btn = QPushButton("Refresh")
        load_btn.clicked.connect(self._load)
        self.status = QLabel("")
        row.addWidget(QLabel("Month (YYYY-MM):"))
        row.addWidget(self.month_input)
        row.addWidget(calc_btn)
        row.addWidget(load_btn)
        row.addWidget(self.status)
        layout.addLayout(row)

        layout.addWidget(QLabel("Note: (File) columns are from the imported biometric report; (Calc) are computed by SmartPayroll."))

        self.table = QTableWidget(0, 5)
        self.table.setColumnCount(21)
        self.table.setHorizontalHeaderLabels(
            [
                "Employee ID (File)",
                "Name (File)",
                "Monthly Salary (Master)",
                "Present (File)",
                "Absent (File)",
                "WeeklyOff (File)",
                "Holidays (File)",
                "Leaves Taken (File)",
                "Total Work Duration Hrs (File)",
                "Total Work Hrs (Calc)",
                "Avg Work Hrs (File/Calc)",
                "OT Hrs (File)",
                "Late Days (File)",
                "Late Hrs (File)",
                "Early By Hrs (File)",
                "Early By Days (File)",
                "Early Going Hrs (File)",
                "Early Going Days (File)",
                "OT Pay (Calc)",
                "Late Cut (Calc)",
                "Total Salary (Calc)",
            ]
        )
        layout.addWidget(self.table)

        self.setLayout(layout)
        # Do not load historical data on startup; show rows only after an import or explicit refresh.

    def _calculate(self):
        month = self.month_input.text().strip()
        count = self.on_calculate(month)
        self.status.setText(f"Calculated {count} employees")
        self._load()

    def _load(self):
        month = self.month_input.text().strip()
        if not month:
            self.table.setRowCount(0)
            return
        rows = self.on_load(month)
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(r["employee_id"])))
            self.table.setItem(i, 1, QTableWidgetItem(str(r["employee_name"])))
            self.table.setItem(i, 2, QTableWidgetItem(str(r["monthly_salary"])))
            self.table.setItem(i, 3, QTableWidgetItem(str(r["present_days"])))
            self.table.setItem(i, 4, QTableWidgetItem(str(r["absent_days"])))
            self.table.setItem(i, 5, QTableWidgetItem(str(r.get("weekly_off", 0))))
            self.table.setItem(i, 6, QTableWidgetItem(str(r.get("holidays", 0))))
            self.table.setItem(i, 7, QTableWidgetItem(str(r.get("leaves_taken", 0))))
            self.table.setItem(i, 8, QTableWidgetItem(str(r.get("total_work_duration_hours", 0))))
            self.table.setItem(i, 9, QTableWidgetItem(str(r["total_work_hours"])))
            self.table.setItem(i, 10, QTableWidgetItem(str(r["avg_work_hours"])))
            self.table.setItem(i, 11, QTableWidgetItem(str(r["overtime_hours"])))
            self.table.setItem(i, 12, QTableWidgetItem(str(r["late_days"])))
            self.table.setItem(i, 13, QTableWidgetItem(str(r["late_hours"])))
            self.table.setItem(i, 14, QTableWidgetItem(str(r.get("early_by_hours", 0))))
            self.table.setItem(i, 15, QTableWidgetItem(str(r.get("early_by_days", 0))))
            self.table.setItem(i, 16, QTableWidgetItem(str(r.get("early_going_hours", 0))))
            self.table.setItem(i, 17, QTableWidgetItem(str(r.get("early_going_days", 0))))
            self.table.setItem(i, 18, QTableWidgetItem(str(r["overtime_pay"])))
            late_cut = float(r["late_day_penalty"]) + float(r["late_hour_penalty"])
            self.table.setItem(i, 19, QTableWidgetItem(str(round(late_cut, 2))))
            self.table.setItem(i, 20, QTableWidgetItem(str(r["total_salary"])))

    def show_month(self, month: str) -> None:
        self.month_input.setText(month)
        self._load()
