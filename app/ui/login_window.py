from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class LoginWindow(QWidget):
    def __init__(self, on_login):
        super().__init__()
        self.on_login = on_login
        self.setWindowTitle("SmartPayroll Login")

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Username"))
        self.username = QLineEdit()
        layout.addWidget(self.username)

        layout.addWidget(QLabel("Password"))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password)

        row = QHBoxLayout()
        self.status = QLabel("")
        btn = QPushButton("Login")
        btn.clicked.connect(self._submit)
        row.addWidget(btn)
        row.addWidget(self.status)
        layout.addLayout(row)

        self.setLayout(layout)

    def _submit(self):
        ok = self.on_login(self.username.text().strip(), self.password.text().strip())
        self.status.setText("Success" if ok else "Invalid credentials")
