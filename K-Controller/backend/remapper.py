class Remapper:

    def __init__(self, profile_manager):
        self.profile_manager = profile_manager

        self.custom_mappings = {
            f"Joystick {i}": {}
            for i in range(1, 5)
        }

    def map_button(self, physical_button, player="Joystick 1"):

        # Remapeamento temporário da sessão
        custom_mapping = self.custom_mappings.get(player, {})

        if physical_button in custom_mapping:
            return custom_mapping[physical_button]

        # Perfil ativo
        profile_id = self.profile_manager.activeProfile
        profile = self.profile_manager.profiles.get(profile_id, {})

        # Mapeamento específico do jogador
        player_mappings = profile.get("player_mappings", {})
        saved_mapping = player_mappings.get(player, {})

        if physical_button in saved_mapping:
            return saved_mapping[physical_button]

        # Mapeamento geral do perfil
        button_mapping = profile.get("buttons", {})

        return button_mapping.get(physical_button, physical_button)

    def set_mapping(self, player, physical_button, virtual_button):

        if player not in self.custom_mappings:
            return False

        self.custom_mappings[player][physical_button] = virtual_button
        return True

    def remove_mapping(self, player, physical_button):

        if player not in self.custom_mappings:
            return False

        self.custom_mappings[player].pop(physical_button, None)
        return True

    def reset_mappings(self, player):

        if player not in self.custom_mappings:
            return False

        self.custom_mappings[player].clear()
        return True
