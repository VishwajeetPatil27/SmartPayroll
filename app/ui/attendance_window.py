from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class AttendanceWindow(QWidget):
    def __init__(self, on_import, on_after_import=None):
        super().__init__()
        self.on_import = on_import
        self.on_after_import = on_after_import
        self.path = ""

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Attendance Import"))
        layout.addWidget(
            QLabel(
                "Recommended: import 'Monthly Status Report (Detailed Work Duration)' or '(Four Punch)' PDF.\n"
                "Basic Work Duration PDF may miss Late/OT totals, so salary deductions can be incomplete."
            )
        )
        self.replace_existing = QCheckBox("Replace imported month data with this file (keeps employee salaries)")
        self.replace_existing.setChecked(True)
        layout.addWidget(self.replace_existing)

        row = QHBoxLayout()
        browse = QPushButton("Choose File")
        browse.clicked.connect(self._choose_file)
        self.path_label = QLabel("No file selected")
        row.addWidget(browse)
        row.addWidget(self.path_label)
        layout.addLayout(row)

        run = QPushButton("Import")
        run.clicked.connect(self._import)
        self.status = QLabel("")
        layout.addWidget(run)
        layout.addWidget(self.status)

        self.setLayout(layout)

    def _choose_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Attendance File",
            "",
            "Attendance Files (*.pdf *.xlsx *.xls);;PDF Files (*.pdf);;Excel Files (*.xlsx *.xls)",
        )
        if path:
            self.path = path
            self.path_label.setText(path)

    def _import(self):
        if not self.path:
            self.status.setText("Select a file first")
            return
        try:
            result = self.on_import(self.path, replace_existing=self.replace_existing.isChecked())
            if isinstance(result, tuple) and len(result) == 2:
                message, month = result
                self.status.setText(str(message))
                if month and self.on_after_import is not None:
                    self.on_after_import(str(month))
            else:
                self.status.setText(str(result))
        except Exception as ex:
            self.status.setText(str(ex))
