from evdev import UInput, ecodes, AbsInfo


class VirtualGamepad:
    """
    Cria um controle virtual via uinput.
    
    Perfis:
    - xbox, playstation, switch → identidades específicas
    - sdl_universal → identidade genérica otimizada para SDL e emuladores
    """

    # Mapeamento de botões (padrão SDL Game Controller)
    BUTTON_MAP = {
        # Face buttons
        "A": ecodes.BTN_SOUTH,
        "B": ecodes.BTN_EAST,
        "X": ecodes.BTN_WEST,
        "Y": ecodes.BTN_NORTH,

        # PlayStation aliases
        "CROSS": ecodes.BTN_SOUTH,
        "CIRCLE": ecodes.BTN_EAST,
        "TRIANGLE": ecodes.BTN_NORTH,
        "SQUARE": ecodes.BTN_WEST,

        # Shoulders
        "L1": ecodes.BTN_TL,
        "R1": ecodes.BTN_TR,
        "L2": ecodes.BTN_TL2,
        "R2": ecodes.BTN_TR2,

        # Special
        "SELECT": ecodes.BTN_SELECT,
        "START": ecodes.BTN_START,
        "HOME": ecodes.BTN_MODE,
        "GUIDE": ecodes.BTN_MODE,          # alias comum

        # Sticks
        "L3": ecodes.BTN_THUMBL,
        "R3": ecodes.BTN_THUMBR,
    }

    AXIS_MAP = {
        "LEFT_STICK_X":  ecodes.ABS_X,
        "LEFT_STICK_Y":  ecodes.ABS_Y,
        "RIGHT_STICK_X": ecodes.ABS_RX,
        "RIGHT_STICK_Y": ecodes.ABS_RY,
        "L2_AXIS":       ecodes.ABS_Z,
        "R2_AXIS":       ecodes.ABS_RZ,
        "DPAD_X":        ecodes.ABS_HAT0X,
        "DPAD_Y":        ecodes.ABS_HAT0Y,
    }

    def __init__(self, profile: str = "xbox"):
        self.profile = profile
        self.device = None

        # Capacidades do controle virtual
        self.events = {
            ecodes.EV_KEY: sorted(set(self.BUTTON_MAP.values())),
            ecodes.EV_ABS: [
                # Analog sticks (padrão -32768 .. 32767)
                (ecodes.ABS_X,  AbsInfo(value=0, min=-32768, max=32767, fuzz=16, flat=128, resolution=0)),
                (ecodes.ABS_Y,  AbsInfo(value=0, min=-32768, max=32767, fuzz=16, flat=128, resolution=0)),
                (ecodes.ABS_RX, AbsInfo(value=0, min=-32768, max=32767, fuzz=16, flat=128, resolution=0)),
                (ecodes.ABS_RY, AbsInfo(value=0, min=-32768, max=32767, fuzz=16, flat=128, resolution=0)),

                # Triggers (0 .. 255) — muitos emuladores e SDL preferem essa faixa
                (ecodes.ABS_Z,  AbsInfo(value=0, min=0, max=255, fuzz=0, flat=0, resolution=0)),
                (ecodes.ABS_RZ, AbsInfo(value=0, min=0, max=255, fuzz=0, flat=0, resolution=0)),

                # D-Pad
                (ecodes.ABS_HAT0X, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
                (ecodes.ABS_HAT0Y, AbsInfo(value=0, min=-1, max=1, fuzz=0, flat=0, resolution=0)),
            ]
        }

        # Identidades dos dispositivos
        identities = {
            "xbox": {
                "name": "K-Controller Xbox 360",
                "vendor": 0x045e,   # Microsoft
                "product": 0x028e,  # Xbox 360 Controller
                "version": 0x0110,
            },
            "playstation": {
                "name": "K-Controller DualShock 4",
                "vendor": 0x054c,   # Sony
                "product": 0x05c4,  # DualShock 4
                "version": 0x0100,
            },
            "switch": {
                "name": "K-Controller Nintendo Switch Pro",
                "vendor": 0x057e,   # Nintendo
                "product": 0x2009,  # Switch Pro Controller
                "version": 0x0001,
            },
            "sdl_universal": {
                # Identidade genérica que a maioria dos emuladores e a SDL
                # reconhecem muito bem como "Generic Gamepad"
                "name": "K-Controller SDL Universal",
                "vendor": 0x045e,   # Usamos Microsoft como base (muito bem suportado)
                "product": 0x028e,
                "version": 0x0114,
            },
        }

        identity = identities.get(profile, identities["sdl_universal"])

        try:
            self.device = UInput(
                events=self.events,
                name=identity["name"],
                vendor=identity["vendor"],
                product=identity["product"],
                version=identity["version"],
                bustype=0x03,  # USB
            )
            print(f"Virtual Gamepad iniciado → {identity['name']} ({profile})")
        except Exception as e:
            print(f"Falha ao criar Virtual Gamepad ({profile}): {e}")
            self.device = None

    def press_button(self, button: str, pressed: bool):
        if not self.device:
            return

        code = self.BUTTON_MAP.get(button)
        if code is None:
            return

        self.device.write(ecodes.EV_KEY, code, 1 if pressed else 0)
        self.device.syn()

    def set_axis(self, axis: str, value):
        if not self.device:
            return

        code = self.AXIS_MAP.get(axis)
        if code is None:
            return

        try:
            value = int(value)
        except (TypeError, ValueError):
            return

        if axis in ("DPAD_X", "DPAD_Y"):
            # D-Pad: -1, 0, 1
            value = max(-1, min(1, value))

        elif axis in ("L2_AXIS", "R2_AXIS"):
            # Triggers: 0 .. 255
            value = max(0, min(255, value))

        else:
            # Analog sticks
            # Aceitamos tanto 0-255 quanto -32768..32767
            if 0 <= value <= 255:
                # Converte de 0-255 → -32768..32767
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
            print(f"Virtual Gamepad encerrado ({self.profile})")





















