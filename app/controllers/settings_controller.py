from __future__ import annotations

from app.config.settings_manager import SettingsManager
from app.repositories.settings_repository import SettingsRepository


class SettingsController:
    def __init__(self, manager: SettingsManager, repo: SettingsRepository):
        self.manager = manager
        self.repo = repo

    def all_settings(self):
        return self.repo.list_all()

    def save_setting(self, key: str, value: str, description: str = "") -> None:
        self.manager.upsert(key, value, description)
