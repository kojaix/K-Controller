"""Creates a virtual gamepad via uinput that games/emulators can see."""

from typing import Optional

from evdev import UInput, ecodes, AbsInfo


class VirtualGamepad:
    """
    Virtual controller that emulates Xbox / DualShock / Switch / SDL identities.
    Requires write access to /dev/uinput (usually via udev rule or group membership).
    """

    BUTTON_MAP = {
        "A": ecodes.BTN_SOUTH,
        "B": ecodes.BTN_EAST,
        "X": ecodes.BTN_WEST,
        "Y": ecodes.BTN_NORTH,
        "CROSS": ecodes.BTN_SOUTH,
        "CIRCLE": ecodes.BTN_EAST,
        "TRIANGLE": ecodes.BTN_NORTH,
        "SQUARE": ecodes.BTN_WEST,
        "L1": ecodes.BTN_TL,
        "R1": ecodes.BTN_TR,
        "L2": ecodes.BTN_TL2,
        "R2": ecodes.BTN_TR2,
        "SELECT": ecodes.BTN_SELECT,
        "START": ecodes.BTN_START,
        "HOME": ecodes.BTN_MODE,
        "GUIDE": ecodes.BTN_MODE,
        "L3": ecodes.BTN_THUMBL,
        "R3": ecodes.BTN_THUMBR,
    }

    AXIS_MAP = {
        "LEFT_STICK_X": ecodes.ABS_X,
        "LEFT_STICK_Y": ecodes.ABS_Y,
        "RIGHT_STICK_X": ecodes.ABS_RX,
        "RIGHT_STICK_Y": ecodes.ABS_RY,
        "L2_AXIS": ecodes.ABS_Z,
        "R2_AXIS": ecodes.ABS_RZ,
        "DPAD_X": ecodes.ABS_HAT0X,
        "DPAD_Y": ecodes.ABS_HAT0Y,
    }

    IDENTITIES = {
        "xbox": {
            "name": "K-Controller Xbox 360",
            "vendor": 0x045E,
            "product": 0x028E,
            "version": 0x0110,
        },
        "playstation": {
            "name": "K-Controller DualShock 4",
            "vendor": 0x054C,
            "product": 0x05C4,
            "version": 0x0100,
        },
        "switch": {
            "name": "K-Controller Nintendo Switch Pro",
            "vendor": 0x057E,
            "product": 0x2009,
            "version": 0x0001,
        },
        "sdl_universal": {
            "name": "K-Controller SDL Universal",
            "vendor": 0x045E,
            "product": 0x028E,
            "version": 0x0114,
        },
    }

    def __init__(self, profile: str = "xbox"):
        self.profile = profile if profile in self.IDENTITIES else "sdl_universal"
        self.device: Optional[UInput] = None
        self._create_device()

    def _create_device(self):
        stick = AbsInfo(value=0, min=-32768, max=32767, fuzz=16, flat=128, resolution=0)
        trigger = AbsInfo(value=0, min=0, max=255, fuzz=0, flat=0, resolution=0)
        dpad = AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)

        events = {
            ecodes.EV_KEY: sorted(set(self.BUTTON_MAP.values())),
            ecodes.EV_ABS: [
                (ecodes.ABS_X, stick),
                (ecodes.ABS_Y, stick),
                (ecodes.ABS_RX, stick),
                (ecodes.ABS_RY, stick),
                (ecodes.ABS_Z, trigger),
                (ecodes.ABS_RZ, trigger),
                (ecodes.ABS_HAT0X, dpad),
                (ecodes.ABS_HAT0Y, dpad),
            ],
        }

        identity = self.IDENTITIES[self.profile]
        try:
            self.device = UInput(
                events=events,
                name=identity["name"],
                vendor=identity["vendor"],
                product=identity["product"],
                version=identity["version"],
                bustype=0x03,  # USB
            )
            print(f"[VirtualGamepad] Created → {identity['name']} ({self.profile})")
        except Exception as exc:
            print(f"[VirtualGamepad] Failed to create ({self.profile}): {exc}")
            self.device = None

    def press_button(self, button: str, pressed: bool):
        if self.device is None:
            return
        code = self.BUTTON_MAP.get(button)
        if code is None:
            return
        self.device.write(ecodes.EV_KEY, code, 1 if pressed else 0)
        self.device.syn()

    def set_axis(self, axis: str, value):
        if self.device is None:
            return
        code = self.AXIS_MAP.get(axis)
        if code is None:
            return

        try:
            value = int(value)
        except (TypeError, ValueError):
            return

        if axis in ("DPAD_X", "DPAD_Y"):
            value = max(-1, min(1, value))
        elif axis in ("L2_AXIS", "R2_AXIS"):
            value = max(0, min(255, value))
        else:
            # Accept both 0-255 and full -32768..32767 ranges
            if 0 <= value <= 255:
                value = int((value / 255.0) * 65535 - 32768)
            else:
                value = max(-32768, min(32767, value))

        self.device.write(ecodes.EV_ABS, code, value)
        self.device.syn()

    def close(self):
        if self.device is not None:
            try:
                self.device.close()
            except Exception:
                pass
            self.device = None
            print(f"[VirtualGamepad] Closed ({self.profile})")
