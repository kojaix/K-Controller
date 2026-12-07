"""Bridge between backend and QML UI."""

from PySide6.QtCore import QObject, Signal, Slot, Property

from backend.controller import Controller
from backend.remapper import Remapper
from backend.virtual_gamepad import VirtualGamepad


class ControllerBridge(QObject):
    controllerEvent = Signal(str, str, str, object)  # player, type, name, value
    controllersChanged = Signal()
    statusMessage = Signal(str)

    def __init__(self, device_manager, profile_manager, settings, parent=None):
        super().__init__(parent)
        self.device_manager = device_manager
        self.profile_manager = profile_manager
        self.settings = settings
        self.remapper = Remapper(profile_manager)

        self.editing_profile_id = None
        self.editing_mappings = {
            f"Joystick {i}": {} for i in range(1, profile_manager.MAX_CONTROLLERS + 1)
        }

        self._controllers = {}
        self.virtual_gamepads = {}

        devices = self.device_manager.list_controllers()

        for index in range(profile_manager.MAX_CONTROLLERS):
            player = f"Joystick {index + 1}"
            connected = index < len(devices)

            self._controllers[player] = {
                "name": devices[index]["name"] if connected else player,
                "path": devices[index]["path"] if connected else "",
                "connected": connected,
                "buttons": {name: False for name in Controller.ALL_BUTTONS},
                "axes": {
                    name: (
                        0 if name.startswith("DPAD") or name.endswith("_AXIS")
                        else 128
                    )
                    for name in Controller.ALL_AXES
                },
            }

            if connected and settings.autoCreateVirtual:
                self._create_virtual(player)

        self.device_manager.event_manager.controller_updated.connect(
            self.handle_controller_event
        )
        self.profile_manager.activeProfileChanged.connect(self.update_virtual_gamepads)
        self.device_manager.controller_disconnected.connect(self._on_disconnect)

    def _create_virtual(self, player: str):
        profile = self.profile_manager.profiles.get(
            self.profile_manager.activeProfile, {}
        )
        device_profile = profile.get(
            "device_profile", self.profile_manager.activeProfile
        )
        try:
            self.virtual_gamepads[player] = VirtualGamepad(device_profile)
            self.statusMessage.emit(f"Controle virtual criado para {player}")
        except (OSError, PermissionError) as err:
            print(f"[Bridge] Virtual pad unavailable for {player}: {err}")
            self.statusMessage.emit(
                f"Não foi possível criar controle virtual ({player}). "
                "Verifique permissões de /dev/uinput."
            )

    def _on_disconnect(self, player: str):
        if player in self._controllers:
            self._controllers[player]["connected"] = False
            self.controllersChanged.emit()

    @Property("QVariantMap", notify=controllersChanged)
    def controllers(self):
        return self._controllers

    @Slot(dict)
    def handle_controller_event(self, event: dict):
        player = event["player"]
        if player not in self._controllers:
            return

        event_type = event["type"]
        name = event["name"]
        value = event["value"]
        virtual = self.virtual_gamepads.get(player)

        if event_type == "button":
            mapped = self.remapper.map_button(name, player)
            if mapped in self._controllers[player]["buttons"]:
                self._controllers[player]["buttons"][mapped] = value

            if virtual:
                virtual.press_button(mapped, value)
                # Digital triggers also drive analog axes
                if mapped == "L2":
                    virtual.set_axis("L2_AXIS", 255 if value else 0)
                elif mapped == "R2":
                    virtual.set_axis("R2_AXIS", 255 if value else 0)

        elif event_type == "axis":
            self._controllers[player]["axes"][name] = value
            if virtual:
                virtual.set_axis(name, value)

        self.controllersChanged.emit()
        self.controllerEvent.emit(player, event_type, name, value)

    def update_virtual_gamepads(self):
        profile = self.profile_manager.activeProfile
        for player, old in list(self.virtual_gamepads.items()):
            try:
                old.close()
                device_profile = self.profile_manager.profiles.get(profile, {}).get(
                    "device_profile", profile
                )
                self.virtual_gamepads[player] = VirtualGamepad(device_profile)
                print(f"[Bridge] Virtual of {player} updated → {profile}")
            except (OSError, PermissionError) as err:
                print(f"[Bridge] Error updating virtual {player}: {err}")
                self.virtual_gamepads.pop(player, None)

    # ---- Mapping edit API (used by Remapping / Editor pages) ----

    @Slot(str, result=bool)
    def begin_profile_mapping_edit(self, profile_id: str) -> bool:
        if profile_id in self.profile_manager.BUILTIN_PROFILES:
            return False
        profile = self.profile_manager.profiles.get(profile_id)
        if not profile:
            return False
        saved = profile.get("player_mappings", {})
        self.editing_profile_id = profile_id
        self.editing_mappings = {
            f"Joystick {i}": dict(saved.get(f"Joystick {i}", {}))
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }
        return True

    @Slot(str, str, str, result=bool)
    def set_button_mapping(self, player: str, physical: str, virtual: str) -> bool:
        if self.editing_profile_id is not None:
            if player not in self.editing_mappings:
                return False
            self.editing_mappings[player][physical] = virtual
            return True
        return self.remapper.set_mapping(player, physical, virtual)

    @Slot(str, str, result=str)
    def get_button_mapping(self, player: str, physical: str) -> str:
        if self.editing_profile_id is not None:
            mappings = self.editing_mappings.get(player, {})
            if physical in mappings:
                return mappings[physical]
            profile = self.profile_manager.profiles.get(self.editing_profile_id, {})
            saved = profile.get("player_mappings", {}).get(player, {})
            if physical in saved:
                return saved[physical]
            return profile.get("buttons", {}).get(physical, physical)

        custom = self.remapper.custom_mappings.get(player, {})
        if physical in custom:
            return custom[physical]

        profile_id = self.profile_manager.activeProfile
        profile = self.profile_manager.profiles.get(profile_id, {})
        saved = profile.get("player_mappings", {}).get(player, {})
        if physical in saved:
            return saved[physical]
        return profile.get("buttons", {}).get(physical, physical)

    @Slot(str, result=bool)
    def save_profile_mappings(self, profile_id: str) -> bool:
        if profile_id != self.editing_profile_id:
            return False
        success = self.profile_manager.update_profile_mappings(
            profile_id, self.editing_mappings
        )
        if success:
            self.editing_profile_id = None
            self.editing_mappings = {
                f"Joystick {i}": {}
                for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
            }
        return success

    @Slot(result=bool)
    def cancel_profile_mapping_edit(self) -> bool:
        self.editing_profile_id = None
        self.editing_mappings = {
            f"Joystick {i}": {}
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }
        return True

    @Slot(str, str, str, result=bool)
    def save_custom_profile(self, name: str, description: str, base_profile_id: str) -> bool:
        mappings = {
            f"Joystick {i}": dict(self.remapper.custom_mappings[f"Joystick {i}"])
            for i in range(1, self.profile_manager.MAX_CONTROLLERS + 1)
        }
        success = self.profile_manager.create_profile(
            name, description, mappings, base_profile_id
        )
        if not success:
            return False
        # Clear session mappings and activate the new profile
        self.remapper.reset_all()
        # The newest profile is the last one inserted
        new_id = next(reversed(self.profile_manager.profiles))
        self.profile_manager.set_active_profile(new_id)
        return True

    @Slot()
    def refresh_devices(self):
        self.device_manager.refresh()
        devices = self.device_manager.list_controllers()
        for index in range(self.profile_manager.MAX_CONTROLLERS):
            player = f"Joystick {index + 1}"
            connected = index < len(devices)
            self._controllers[player]["connected"] = connected
            if connected:
                self._controllers[player]["name"] = devices[index]["name"]
                self._controllers[player]["path"] = devices[index]["path"]
            else:
                self._controllers[player]["name"] = player
                self._controllers[player]["path"] = ""
        self.controllersChanged.emit()
        self.statusMessage.emit(f"{len(devices)} controle(s) detectado(s)")

    def start(self):
        self.device_manager.start_reading()

    def stop(self):
        self.device_manager.stop_reading()
        for gp in self.virtual_gamepads.values():
            gp.close()
        self.virtual_gamepads.clear()
