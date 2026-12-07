"""Application settings persisted as JSON."""

import json
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, Signal, Slot, Property


class Settings(QObject):
    settingsChanged = Signal()

    DEFAULTS = {
        "deadzone": 0.12,           # 0.0 – 1.0
        "stick_curve": 1.0,         # 1.0 = linear
        "auto_create_virtual": True,
        "grab_physical": False,     # exclusive grab of physical devices
        "max_players": 4,
        "theme": "dark",
        "start_minimized": False,
        "show_disconnected_slots": True,
        "language": "pt_BR",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._path = Path(__file__).resolve().parent.parent / "settings.json"
        self._data = dict(self.DEFAULTS)
        self.load()

    def load(self):
        if self._path.exists():
            try:
                with open(self._path, "r", encoding="utf-8") as fh:
                    stored = json.load(fh)
                if isinstance(stored, dict):
                    for key, value in stored.items():
                        if key in self.DEFAULTS:
                            self._data[key] = value
            except (OSError, json.JSONDecodeError):
                pass

    def save(self):
        try:
            with open(self._path, "w", encoding="utf-8") as fh:
                json.dump(self._data, fh, indent=2)
        except OSError as err:
            print(f"[Settings] Failed to save: {err}")

    def get(self, key: str, default=None) -> Any:
        return self._data.get(key, default if default is not None else self.DEFAULTS.get(key))

    def set(self, key: str, value: Any):
        if key in self.DEFAULTS and self._data.get(key) != value:
            self._data[key] = value
            self.save()
            self.settingsChanged.emit()

    # QML-friendly properties
    @Property(float, notify=settingsChanged)
    def deadzone(self):
        return float(self._data["deadzone"])

    @Slot(float)
    def setDeadzone(self, value: float):
        self.set("deadzone", max(0.0, min(0.5, float(value))))

    @Property(float, notify=settingsChanged)
    def stickCurve(self):
        return float(self._data["stick_curve"])

    @Slot(float)
    def setStickCurve(self, value: float):
        self.set("stick_curve", max(0.2, min(3.0, float(value))))

    @Property(bool, notify=settingsChanged)
    def autoCreateVirtual(self):
        return bool(self._data["auto_create_virtual"])

    @Slot(bool)
    def setAutoCreateVirtual(self, value: bool):
        self.set("auto_create_virtual", bool(value))

    @Property(bool, notify=settingsChanged)
    def showDisconnectedSlots(self):
        return bool(self._data["show_disconnected_slots"])

    @Slot(bool)
    def setShowDisconnectedSlots(self, value: bool):
        self.set("show_disconnected_slots", bool(value))

    @Property(str, notify=settingsChanged)
    def theme(self):
        return str(self._data["theme"])

    @Slot(str)
    def setTheme(self, value: str):
        if value in ("dark", "light"):
            self.set("theme", value)

    @Slot()
    def resetToDefaults(self):
        self._data = dict(self.DEFAULTS)
        self.save()
        self.settingsChanged.emit()
