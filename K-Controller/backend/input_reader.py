import select

from evdev import InputDevice, ecodes
from PySide6.QtCore import QThread, Signal


class InputReader(QThread):

    event_received = Signal(str, int, int, int)
    error_occurred = Signal(str, str)

    def __init__(self, device_path, player_name, parent=None):
        super().__init__(parent)

        self.device_path = device_path
        self.player_name = player_name
        self._running = True

    def run(self):
        device = None

        try:
            device = InputDevice(self.device_path)

            while self._running:

                readable, _, _ = select.select(
                    [device], [], [], 0.2
                )

                if not readable:
                    continue

                for event in device.read():

                    if event.type in (
                        ecodes.EV_KEY,
                        ecodes.EV_ABS
                    ):

                        self.event_received.emit(
                            self.player_name,
                            event.type,
                            event.code,
                            event.value
                        )

        except OSError as error:
            self.error_occurred.emit(
                self.player_name,
                str(error)
            )

        finally:
            if device:
                device.close()

    def stop(self):
        self._running = False
        self.wait(1000)
