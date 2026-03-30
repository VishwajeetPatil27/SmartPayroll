from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.system_settings import SystemSetting


class SettingsRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_value(self, key: str) -> str | None:
        row = self.session.get(SystemSetting, key)
        return row.value if row else None

    def list_all(self) -> list[SystemSetting]:
        return list(self.session.scalars(select(SystemSetting).order_by(SystemSetting.key)))

    def upsert(self, key: str, value: str, description: str = "") -> None:
        row = self.session.get(SystemSetting, key)
        if row is None:
            self.session.add(SystemSetting(key=key, value=value, description=description))
        else:
            row.value = value
            if description:
                row.description = description
        self.session.commit()
