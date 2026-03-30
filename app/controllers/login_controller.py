from __future__ import annotations


class LoginController:
    def authenticate(self, username: str, password: str) -> bool:
        return username == "admin" and password == "admin123"
