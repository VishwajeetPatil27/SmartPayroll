from __future__ import annotations

from app.repositories.settings_repository import SettingsRepository


class SettingsManager:
    def __init__(self, repo: SettingsRepository):
        self.repo = repo

    def get_float(self, key: str, default: float) -> float:
        raw = self.repo.get_value(key)
        if raw is None:
            return default
        try:
            return float(raw)
        except ValueError:
            return default

    def get_int(self, key: str, default: int) -> int:
        raw = self.repo.get_value(key)
        if raw is None:
            return default
        try:
            return int(float(raw))
        except ValueError:
            return default

    def get_str(self, key: str, default: str) -> str:
        raw = self.repo.get_value(key)
        return raw if raw is not None else default

    def upsert(self, key: str, value: str, description: str = "") -> None:
        self.repo.upsert(key, value, description)
