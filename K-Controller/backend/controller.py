"""Canonical controller state and event processing."""

from evdev import ecodes


class Controller:
    """Represents the state of one physical controller slot."""

    # Linux key codes -> canonical button names
    BUTTON_NAMES = {
        304: "A",       # BTN_SOUTH / BTN_A
        305: "B",       # BTN_EAST  / BTN_B
        307: "X",       # BTN_WEST  / BTN_X
        308: "Y",       # BTN_NORTH / BTN_Y
        310: "L1",      # BTN_TL
        311: "R1",      # BTN_TR
        312: "L2",      # BTN_TL2
        313: "R2",      # BTN_TR2
        314: "SELECT",  # BTN_SELECT
        315: "START",   # BTN_START
        316: "HOME",    # BTN_MODE
        317: "L3",      # BTN_THUMBL
        318: "R3",      # BTN_THUMBR
    }

    # Xbox convention: ABS_Z / ABS_RZ = triggers. Right stick uses ABS_RX / ABS_RY.
    AXIS_NAMES = {
        ecodes.ABS_X: "LEFT_STICK_X",
        ecodes.ABS_Y: "LEFT_STICK_Y",
        ecodes.ABS_RX: "RIGHT_STICK_X",
        ecodes.ABS_RY: "RIGHT_STICK_Y",
        ecodes.ABS_Z: "L2_AXIS",
        ecodes.ABS_RZ: "R2_AXIS",
        ecodes.ABS_HAT0X: "DPAD_X",
        ecodes.ABS_HAT0Y: "DPAD_Y",
        ecodes.ABS_BRAKE: "L2_AXIS",
        ecodes.ABS_GAS: "R2_AXIS",
    }

    # Canonical list used by the UI and virtual gamepad
    ALL_BUTTONS = [
        "A", "B", "X", "Y",
        "L1", "R1", "L2", "R2",
        "L3", "R3",
        "SELECT", "START", "HOME",
    ]

    ALL_AXES = [
        "LEFT_STICK_X", "LEFT_STICK_Y",
        "RIGHT_STICK_X", "RIGHT_STICK_Y",
        "L2_AXIS", "R2_AXIS",
        "DPAD_X", "DPAD_Y",
    ]

    def __init__(self, player_name: str):
        self.player_name = player_name
        self.buttons = {name: False for name in self.ALL_BUTTONS}
        # Sticks default to center (128 on 0-255 scale used by some devices)
        self.axes = {
            name: 0 if name.startswith("DPAD") or name.endswith("_AXIS") else 128
            for name in self.ALL_AXES
        }

    def process_event(self, event_type: int, code: int, value: int):
        """Process a raw evdev event and return a canonical event dict or None."""
        if event_type == ecodes.EV_KEY:
            button = self.BUTTON_NAMES.get(code)
            if button is None:
                return None
            pressed = value == 1
            self.buttons[button] = pressed
            return {
                "player": self.player_name,
                "type": "button",
                "name": button,
                "value": pressed,
            }

        if event_type == ecodes.EV_ABS:
            axis = self.AXIS_NAMES.get(code)
            if axis is None:
                return None
            self.axes[axis] = value
            return {
                "player": self.player_name,
                "type": "axis",
                "name": axis,
                "value": value,
            }

        return None
