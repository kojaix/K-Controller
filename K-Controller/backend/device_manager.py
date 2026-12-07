"""Discovers and manages physical game controllers."""

from typing import List, Dict, Any

from evdev import InputDevice, list_devices, ecodes
from PySide6.QtCore import QObject, Signal, Slot

from backend.input_reader import InputReader
from backend.event_manager import EventManager


class DeviceManager(QObject):
    devices_changed = Signal()
    controller_connected = Signal(str, dict)   # player, device info
    controller_disconnected = Signal(str)

    MAX_PLAYERS = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.event_manager = EventManager(self.MAX_PLAYERS)
        self.readers: List[InputReader] = []
        self._devices: List[Dict[str, Any]] = []

    def list_controllers(self) -> List[Dict[str, Any]]:
        """Return a sorted list of unique gamepad-like devices."""
        controllers = []
        seen = set()

        for path in list_devices():
            try:
                device = InputDevice(path)

                # Ignore our own virtual devices
                if device.name.startswith("K-Controller"):
                    device.close()
                    continue

                caps = device.capabilities()
                has_keys = ecodes.EV_KEY in caps
                has_abs = ecodes.EV_ABS in caps
                if not (has_keys and has_abs):
                    device.close()
                    continue

                # Deduplicate by physical identity
                phys_id = (
                    device.name,
                    device.phys or "",
                    device.info.vendor,
                    device.info.product,
                )
                if phys_id in seen:
                    device.close()
                    continue
                seen.add(phys_id)

                controllers.append({
                    "name": device.name,
                    "path": device.path,
                    "phys": device.phys or "",
                    "vendor": device.info.vendor,
                    "product": device.info.product,
                    "version": device.info.version,
                    "uniq": getattr(device, "uniq", "") or "",
                })
                device.close()
            except (PermissionError, OSError):
                continue

        controllers.sort(key=lambda d: str(d.get("phys", "")))
        self._devices = controllers
        return controllers

    @Slot(result="QVariantList")
    def get_devices(self):
        """Exposed to QML."""
        return self.list_controllers()

    @Slot()
    def refresh(self):
        self.list_controllers()
        self.devices_changed.emit()

    def start_reading(self):
        if self.readers:
            return

        devices = self.list_controllers()
        for index, device in enumerate(devices[: self.MAX_PLAYERS]):
            player = f"Joystick {index + 1}"
            reader = InputReader(device["path"], player)

            reader.event_received.connect(self.event_manager.process_event)
            reader.error_occurred.connect(
                lambda p, err: print(f"[DeviceManager] Error on {p}: {err}")
            )
            reader.device_disconnected.connect(self._on_device_disconnected)

            self.readers.append(reader)
            reader.start()
            print(f"[DeviceManager] {player} → {device['name']} ({device['phys']})")
            self.controller_connected.emit(player, device)

        self.devices_changed.emit()

    def stop_reading(self):
        for reader in self.readers:
            reader.stop()
        self.readers.clear()

    def _on_device_disconnected(self, player: str):
        print(f"[DeviceManager] {player} disconnected")
        self.controller_disconnected.emit(player)
        # Optionally restart reading after a short delay – kept simple for now
