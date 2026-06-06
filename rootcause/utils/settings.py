"""Persistent application settings via QSettings."""

from __future__ import annotations

from PyQt6.QtCore import QSettings


class AppSettings:
    ORG = "RootCause"
    APP = "RootCause"

    def __init__(self) -> None:
        self._store = QSettings(self.ORG, self.APP)

    @property
    def auto_scan_on_startup(self) -> bool:
        return self._store.value("auto_scan_on_startup", False, type=bool)

    @auto_scan_on_startup.setter
    def auto_scan_on_startup(self, value: bool) -> None:
        self._store.setValue("auto_scan_on_startup", value)

    @property
    def notifications_enabled(self) -> bool:
        return self._store.value("notifications_enabled", True, type=bool)

    @notifications_enabled.setter
    def notifications_enabled(self, value: bool) -> None:
        self._store.setValue("notifications_enabled", value)
