from evdev import InputDevice, list_devices, ecodes

from backend.input_reader import InputReader
from backend.event_manager import EventManager


class DeviceManager:

    def __init__(self):
        self.event_manager = EventManager()
        self.readers = []

    def list_controllers(self):
        controllers = []
        detected = set()

        for path in list_devices():
            try:
                device = InputDevice(path)

                if device.name.startswith("K-Controller "):
                    device.close()
                    continue

                capabilities = device.capabilities()

                has_buttons = ecodes.EV_KEY in capabilities
                has_axes = ecodes.EV_ABS in capabilities

                if not (has_buttons and has_axes):
                    device.close()
                    continue

                physical_id = (
                    device.name,
                    device.phys,
                    device.info.vendor,
                    device.info.product
                )

                if physical_id in detected:
                    device.close()
                    continue

                detected.add(physical_id)

                controllers.append({
                    "name": device.name,
                    "path": device.path,
                    "phys": device.phys,
                    "vendor": device.info.vendor,
                    "product": device.info.product
                })

                device.close()

            except (PermissionError, OSError):
                continue

        return sorted(
            controllers,
            key=lambda item: str(item["phys"])
        )

    def start_reading(self):

        if self.readers:
            return

        devices = self.list_controllers()

        for index, device in enumerate(devices[:4]):

            player_name = f"Joystick {index + 1}"

            reader = InputReader(
                device["path"],
                player_name
            )

            reader.event_received.connect(
                self.event_manager.process_event
            )

            reader.error_occurred.connect(
                lambda player, error:
                print(f"Erro em {player}: {error}")
            )

            self.readers.append(reader)
            reader.start()

            print(
                f"{player_name} iniciado: "
                f"{device['name']} ({device['phys']})"
            )

    def stop_reading(self):

        for reader in self.readers:
            reader.stop()

        self.readers.clear()
