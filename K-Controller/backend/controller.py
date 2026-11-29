from evdev import ecodes


class Controller:

    BUTTON_NAMES = {
    304: "A",
    305: "B",
    307: "X",
    308: "Y",
    310: "L1",
    311: "R1",
    312: "L2",
    313: "R2",
    314: "SELECT",
    315: "START",
    316: "HOME",
    317: "L3",
}

    AXIS_NAMES = {
    ecodes.ABS_X: "LEFT_STICK_X",
    ecodes.ABS_Y: "LEFT_STICK_Y",
    ecodes.ABS_Z: "RIGHT_STICK_X",
    ecodes.ABS_RZ: "RIGHT_STICK_Y",
    ecodes.ABS_HAT0X: "DPAD_X",
    ecodes.ABS_HAT0Y: "DPAD_Y",
    ecodes.ABS_BRAKE: "L2_AXIS",
    ecodes.ABS_GAS: "R2_AXIS",
}

    def __init__(self, player_name):
        self.player_name = player_name

        self.buttons = {
            name: False
            for name in self.BUTTON_NAMES.values()
        }

        self.axes = {
            name: 128
            for name in self.AXIS_NAMES.values()
        }

    def process_event(self, event_type, code, value):

        if event_type == ecodes.EV_KEY:

            button = self.BUTTON_NAMES.get(code)

            if button:
                self.buttons[button] = (value == 1)

                return {
                    "player": self.player_name,
                    "type": "button",
                    "name": button,
                    "value": (value == 1),
                }

        elif event_type == ecodes.EV_ABS:

            axis = self.AXIS_NAMES.get(code)

            if axis:
                self.axes[axis] = value

                return {
                    "player": self.player_name,
                    "type": "axis",
                    "name": axis,
                    "value": value,
                }

        return None
