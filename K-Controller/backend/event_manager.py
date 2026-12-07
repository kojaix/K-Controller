"""Central event router that keeps Controller state and notifies the UI."""

from PySide6.QtCore import QObject, Signal
from evdev import ecodes

from backend.controller import Controller


class EventManager(QObject):
    controller_updated = Signal(dict)

    def __init__(self, max_players: int = 4):
        super().__init__()
        self.controllers = {
            f"Joystick {i}": Controller(f"Joystick {i}")
            for i in range(1, max_players + 1)
        }

    def process_event(self, player: str, event_type: int, code: int, value: int):
        controller = self.controllers.get(player)
        if controller is None:
            return

        if event_type not in (ecodes.EV_KEY, ecodes.EV_ABS):
            return

        result = controller.process_event(event_type, code, value)
        if result:
            self.controller_updated.emit(result)
