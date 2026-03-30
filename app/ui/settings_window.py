import csv
import re

from PySide6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SettingsWindow(QWidget):
    def __init__(self, load_settings, save_setting, payroll_service):
        super().__init__()
        self.payroll_service = payroll_service
        self.load_settings = load_settings
        self.save_setting = save_setting
        self.inputs = {}

        layout = QVBoxLayout()
        grid = QGridLayout()

        settings = self.load_settings()
        for i, s in enumerate(settings):
            grid.addWidget(QLabel(s.key), i, 0)
            inp = QLineEdit(s.value)
            self.inputs[s.key] = inp
            grid.addWidget(inp, i, 1)

        layout.addLayout(grid)
        btn = QPushButton("Save")
        btn.clicked.connect(self._save)
        upload_btn = QPushButton("Upload Salaries")
        upload_btn.clicked.connect(self._upload_salaries)
        self.status = QLabel("")
        layout.addWidget(btn)
        layout.addWidget(self.status)
        layout.addWidget(upload_btn)
        self.setLayout(layout)

    def _save(self):
        for key, inp in self.inputs.items():
            self.save_setting(key, inp.text().strip())
        self.status.setText("Settings saved")

    def _upload_salaries(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open Salary File", "", "CSV Files (*.csv)")
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
                    reader = csv.DictReader(file)
                    fieldnames = reader.fieldnames or []

                    def normalize(name: str) -> str:
                        return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")

                    normalized = {normalize(n): n for n in fieldnames}

                    employee_key = None
                    for k in ("employee_id", "employeeid", "emp_id", "empid"):
                        if k in normalized:
                            employee_key = normalized[k]
                            break

                    salary_key = None
                    for k in ("monthly_salary", "monthlysalary", "mounthly_salary", "mounthlysalary", "salary"):
                        if k in normalized:
                            salary_key = normalized[k]
                            break

                    if employee_key is None or salary_key is None:
                        raise ValueError(
                            "CSV must contain columns for employee id and monthly salary. "
                            f"Found: {', '.join(fieldnames) or '(no headers)'}; "
                            "accepted examples: employee_id + monthly_salary."
                        )

                    salary_data = []
                    for row in reader:
                        employee_id_raw = (row.get(employee_key) or "").strip()
                        monthly_salary_raw = (row.get(salary_key) or "").strip()
                        if not employee_id_raw and not monthly_salary_raw:
                            continue
                        salary_data.append(
                            {"employee_id": int(employee_id_raw), "monthly_salary": float(monthly_salary_raw)}
                        )
                self.payroll_service.upload_employee_salaries(salary_data)
                self.status.setText("Salaries uploaded successfully")
            except Exception as e:
                self.status.setText(f"Error: {str(e)}")
