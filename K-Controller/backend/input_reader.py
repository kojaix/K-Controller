"""Background thread that reads events from a single /dev/input device."""

import select
from typing import Optional

from evdev import InputDevice, ecodes
from PySide6.QtCore import QThread, Signal


class InputReader(QThread):
    event_received = Signal(str, int, int, int)  # player, type, code, value
    error_occurred = Signal(str, str)
    device_disconnected = Signal(str)

    def __init__(self, device_path: str, player_name: str, parent=None):
        super().__init__(parent)
        self.device_path = device_path
        self.player_name = player_name
        self._running = True
        self._device: Optional[InputDevice] = None

    def run(self):
        try:
            self._device = InputDevice(self.device_path)
            # Grab the device so other apps don't see the raw events
            # (optional – comment out if you want the physical pad to stay visible)
            # self._device.grab()

            while self._running:
                readable, _, _ = select.select([self._device], [], [], 0.25)
                if not readable:
                    continue

                try:
                    for event in self._device.read():
                        if event.type in (ecodes.EV_KEY, ecodes.EV_ABS):
                            self.event_received.emit(
                                self.player_name,
                                event.type,
                                event.code,
                                event.value,
                            )
                except OSError:
                    # Device was unplugged
                    self.device_disconnected.emit(self.player_name)
                    break

        except OSError as error:
            self.error_occurred.emit(self.player_name, str(error))
        finally:
            if self._device is not None:
                try:
                    self._device.close()
                except Exception:
                    pass
                self._device = None

    def stop(self):
        self._running = False
        self.wait(1500)
