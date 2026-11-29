from PySide6.QtCore import QObject, Signal, Slot, Property

from backend.device_manager import DeviceManager
from backend.controller import Controller
from backend.remapper import Remapper
from backend.virtual_gamepad import VirtualGamepad


class ControllerBridge(QObject):

    controllerEvent = Signal(str, str, str, object)
    controllersChanged = Signal()

    def __init__(self, device_manager, profile_manager, parent=None):
        super().__init__(parent)

        self.device_manager = device_manager
        self.profile_manager = profile_manager
        self.remapper = Remapper(profile_manager)
        self.editing_profile_id = None

        self.editing_mappings = {
            f"Joystick {i}": {}
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }

        self._controllers = {}
        self.virtual_gamepads = {}

        devices = self.device_manager.list_controllers()

        for index in range(self.profile_manager.MAX_CONTROLLERS):

            player = f"Joystick {index + 1}"

            self._controllers[player] = {
                "name": player,
                "connected": index < len(devices),

                "buttons": {
                    name: False
                    for name in (
                        list(Controller.BUTTON_NAMES.values())
                        + ["CROSS", "CIRCLE", "TRIANGLE", "SQUARE"]
                    )
                },

                "axes": {
                    name: (
                        0 if name.startswith("DPAD")
                        or name in ("L2_AXIS", "R2_AXIS")
                        else 128
                    )
                    for name in Controller.AXIS_NAMES.values()
                }
            }

            if index < len(devices):

                try:
                    self.virtual_gamepads[player] = VirtualGamepad(
                        self.profile_manager.profiles.get(
                            self.profile_manager.activeProfile, {}
                        ).get(
                            "device_profile",
                            self.profile_manager.activeProfile
                        )
                    )

                    print(
                        f"Controle virtual criado para {player}"
                    )

                except (OSError, PermissionError) as error:

                    print(
                        f"Controle virtual indisponível para "
                        f"{player}: {error}"
                    )

        self.device_manager.event_manager.controller_updated.connect(
            self.handle_controller_event
        )
        self.profile_manager.activeProfileChanged.connect(
            self.update_virtual_gamepads
        )

    @Property("QVariantMap", notify=controllersChanged)
    def controllers(self):
        return self._controllers

    @Slot(dict)
    def handle_controller_event(self, event):

        player = event["player"]

        if player not in self._controllers:
            return

        event_type = event["type"]
        name = event["name"]
        value = event["value"]

        virtual_gamepad = self.virtual_gamepads.get(player)

        if event_type == "button":

            mapped_name = self.remapper.map_button(name, player)

            if mapped_name in self._controllers[player]["buttons"]:
                self._controllers[player]["buttons"][mapped_name] = value

            if virtual_gamepad:

                virtual_gamepad.press_button(mapped_name, value)

                # Simular gatilhos analógicos
                if mapped_name == "L2":
                    virtual_gamepad.set_axis(
                        "L2_AXIS", 255 if value else 0
                    )

                elif mapped_name == "R2":
                    virtual_gamepad.set_axis(
                        "R2_AXIS", 255 if value else 0
                    )

        elif event_type == "axis":

            self._controllers[player]["axes"][name] = value

            if virtual_gamepad:
                virtual_gamepad.set_axis(name, value)

        self.controllersChanged.emit()

        self.controllerEvent.emit(
            player,
            event_type,
            name,
            value
        )

    def update_virtual_gamepads(self):

        profile = self.profile_manager.activeProfile

        for player, old_gamepad in list(self.virtual_gamepads.items()):

            try:
                old_gamepad.close()

                self.virtual_gamepads[player] = VirtualGamepad(
                    self.profile_manager.profiles.get(
                        profile, {}
                    ).get(
                        "device_profile",
                        profile
                    )
                )

                print(
                    f"Controle virtual de {player} atualizado: {profile}"
                )

            except (OSError, PermissionError) as error:

                print(
                    f"Erro ao atualizar controle virtual de {player}: {error}"
                )

                self.virtual_gamepads.pop(player, None)

    @Slot(str, result=bool)
    def begin_profile_mapping_edit(self, profile_id):

        if profile_id in self.profile_manager.BUILTIN_PROFILES:
            return False

        profile = self.profile_manager.profiles.get(profile_id)

        if not profile:
            return False

        saved = profile.get("player_mappings", {})

        self.editing_profile_id = profile_id

        self.editing_mappings = {
            f"Joystick {i}": dict(
                saved.get(f"Joystick {i}", {})
            )
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }

        print(f"Editando perfil: {profile_id}")
        return True

    @Slot(str, str, str, result=bool)
    def set_button_mapping(self, player, physical_button, virtual_button):

        if self.editing_profile_id is not None:

            if player not in self.editing_mappings:
                return False

            self.editing_mappings[player][physical_button] = virtual_button
            return True

        return self.remapper.set_mapping(
            player, physical_button, virtual_button
        )

    @Slot(str, str, result=str)
    def get_button_mapping(self, player, physical_button):

        if self.editing_profile_id is not None:

            profile = self.profile_manager.profiles.get(
                self.editing_profile_id, {}
            )

            mappings = self.editing_mappings.get(player, {})

            if physical_button in mappings:
                return mappings[physical_button]

            saved = profile.get("player_mappings", {}).get(player, {})

            if physical_button in saved:
                return saved[physical_button]

            return profile.get("buttons", {}).get(
                physical_button, physical_button
            )

        custom = self.remapper.custom_mappings.get(player, {})

        if physical_button in custom:
            return custom[physical_button]

        profile_id = self.profile_manager.activeProfile
        profile = self.profile_manager.profiles.get(profile_id, {})

        saved = profile.get("player_mappings", {}).get(player, {})

        if physical_button in saved:
            return saved[physical_button]

        return profile.get("buttons", {}).get(
            physical_button, physical_button
        )

    @Slot(str, result=bool)
    def save_profile_mappings(self, profile_id):

        if profile_id != self.editing_profile_id:
            return False

        success = self.profile_manager.update_profile_mappings(
            profile_id,
            self.editing_mappings
        )

        if success:
            self.editing_profile_id = None
            self.editing_mappings = {
                f"Joystick {i}": {}
                for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
            }

            print(f"Alterações salvas: {profile_id}")

        return success

    @Slot(result=bool)
    def cancel_profile_mapping_edit(self):

        self.editing_profile_id = None

        self.editing_mappings = {
            f"Joystick {i}": {}
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }

        print("Edição cancelada")
        return True 

    @Slot(str, str, str, result=bool)
    def save_custom_profile(self, name, description, base_profile_id):

        mappings = {
            f"Joystick {i}": dict(
                self.remapper.custom_mappings[f"Joystick {i}"]
            )
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }

        success = self.profile_manager.create_profile(
            name,
            description,
            mappings,
            base_profile_id
        )

        if not success:
            return False

        profile_id = next(
            reversed(self.profile_manager.profiles)
        )

        for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1):
            self.remapper.reset_mappings(f"Joystick {i}")

        self.profile_manager.set_active_profile(profile_id)

        return True

    def start(self):
        self.device_manager.start_reading()

    def stop(self):

        self.device_manager.stop_reading()

        for gamepad in self.virtual_gamepads.values():
            gamepad.close()

        self.virtual_gamepads.clear()
