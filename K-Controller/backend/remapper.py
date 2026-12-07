"""Button remapping layer (session + profile-based)."""

from typing import Dict


class Remapper:
    def __init__(self, profile_manager):
        self.profile_manager = profile_manager
        self.custom_mappings: Dict[str, Dict[str, str]] = {
            f"Joystick {i}": {} for i in range(1, 5)
        }

    def map_button(self, physical_button: str, player: str = "Joystick 1") -> str:
        # 1. Temporary session mapping
        custom = self.custom_mappings.get(player, {})
        if physical_button in custom:
            return custom[physical_button]

        # 2. Active profile – per-player mapping
        profile_id = self.profile_manager.activeProfile
        profile = self.profile_manager.profiles.get(profile_id, {})
        player_maps = profile.get("player_mappings", {}).get(player, {})
        if physical_button in player_maps:
            return player_maps[physical_button]

        # 3. Global button map of the profile
        return profile.get("buttons", {}).get(physical_button, physical_button)

    def set_mapping(self, player: str, physical: str, virtual: str) -> bool:
        if player not in self.custom_mappings:
            return False
        self.custom_mappings[player][physical] = virtual
        return True

    def remove_mapping(self, player: str, physical: str) -> bool:
        if player not in self.custom_mappings:
            return False
        self.custom_mappings[player].pop(physical, None)
        return True

    def reset_mappings(self, player: str) -> bool:
        if player not in self.custom_mappings:
            return False
        self.custom_mappings[player].clear()
        return True

    def reset_all(self):
        for player in self.custom_mappings:
            self.custom_mappings[player].clear()
