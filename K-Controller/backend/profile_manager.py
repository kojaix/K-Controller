import json
import re
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot, Property


class ProfileManager(QObject):

    profilesChanged = Signal()
    activeProfileChanged = Signal()

    BUILTIN_PROFILES = {"xbox", "playstation", "switch", "sdl_universal"}
    MAX_CONTROLLERS = 4

    def __init__(self, parent=None):
        super().__init__(parent)

        self.profiles_dir = (
            Path(__file__).resolve().parent.parent / "profiles"
        )

        self.profiles = {}
        self._active_profile = "xbox"

        self.load_profiles()

    def load_profiles(self):
        self.profiles.clear()
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

        for file in self.profiles_dir.glob("*.json"):
            if file.stem == "custom_mappings":
                continue

            try:
                with open(file, "r", encoding="utf-8") as profile_file:
                    data = json.load(profile_file)

                if not isinstance(data, dict):
                    continue

                profile_id = data.get("id", file.stem)
                if not isinstance(profile_id, str):
                    continue

                if not isinstance(data.get("buttons", {}), dict):
                    continue

                data["id"] = profile_id
                self.profiles[profile_id] = data

            except (OSError, json.JSONDecodeError) as error:
                print(f"Erro ao carregar {file.name}: {error}")

        self.profilesChanged.emit()

    @Property("QVariantList", notify=profilesChanged)
    def availableProfiles(self):
        return list(self.profiles.values())

    @Property(str, notify=activeProfileChanged)
    def activeProfile(self):
        return self._active_profile

    @Slot(str, result=bool)
    def set_active_profile(self, profile_id):
        if profile_id not in self.profiles:
            return False

        if self._active_profile != profile_id:
            self._active_profile = profile_id
            self.activeProfileChanged.emit()

        print(f"Perfil ativo: {self._active_profile}")
        return True

    def _save_profile_file(self, profile):
        profile_id = profile.get("id")
        if not profile_id:
            return False

        file_path = self.profiles_dir / f"{profile_id}.json"

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump(profile, file, indent=4, ensure_ascii=False)
            return True
        except OSError as error:
            print(f"Erro ao salvar perfil: {error}")
            return False

    def _empty_player_mappings(self):
        return {
            f"Joystick {i}": {}
            for i in range(1, self.MAX_CONTROLLERS + 1)
        }

    @Slot(str, str, "QVariantMap", str, result=bool)
    def create_profile(self, name, description, player_mappings, base_profile_id):
        name = name.strip()
        if not name:
            return False

        profile_id = re.sub(
            r"[^a-z0-9_-]",
            "_",
            name.lower().replace(" ", "_")
        ).strip("_")

        if not profile_id:
            return False

        original_id = profile_id
        counter = 2
        while profile_id in self.profiles or (self.profiles_dir / f"{profile_id}.json").exists():
            profile_id = f"{original_id}_{counter}"
            counter += 1

        base = self.profiles.get(base_profile_id, self.profiles.get("xbox", {}))

        # Garante que player_mappings tenha os 4 slots
        clean_mappings = self._empty_player_mappings()
        if isinstance(player_mappings, dict):
            for player, mapping in player_mappings.items():
                if player in clean_mappings and isinstance(mapping, dict):
                    clean_mappings[player] = dict(mapping)

        profile = {
            "id": profile_id,
            "name": name,
            "description": description,
            "device_profile": base.get("device_profile", base_profile_id),
            "buttons": base.get("buttons", {}).copy(),
            "player_mappings": clean_mappings,
        }

        if not self._save_profile_file(profile):
            return False

        self.profiles[profile_id] = profile
        self.profilesChanged.emit()
        print(f"Perfil criado: {name}")
        return True

    @Slot(str, str, str, result=bool)
    def edit_profile(self, profile_id, name, description):
        if profile_id in self.BUILTIN_PROFILES:
            return False

        profile = self.profiles.get(profile_id)
        if not profile:
            return False

        name = name.strip()
        if not name:
            return False

        profile["name"] = name
        profile["description"] = description

        if not self._save_profile_file(profile):
            return False

        self.profiles[profile_id] = profile
        self.profilesChanged.emit()
        print(f"Perfil atualizado: {name}")
        return True

    @Slot(str, "QVariantMap", result=bool)
    def update_profile_mappings(self, profile_id, player_mappings):
        if profile_id in self.BUILTIN_PROFILES:
            return False

        profile = self.profiles.get(profile_id)
        if not profile or not isinstance(player_mappings, dict):
            return False

        clean_mappings = self._empty_player_mappings()
        for player, mapping in player_mappings.items():
            if player in clean_mappings and isinstance(mapping, dict):
                clean_mappings[player] = dict(mapping)

        updated = dict(profile)
        updated["player_mappings"] = clean_mappings

        if not self._save_profile_file(updated):
            return False

        self.profiles[profile_id] = updated
        self.profilesChanged.emit()
        print(f"Mapeamentos atualizados: {profile_id}")
        return True

    @Slot(str, result=bool)
    def delete_profile(self, profile_id):
        if profile_id in self.BUILTIN_PROFILES:
            return False

        if profile_id not in self.profiles:
            return False

        file_path = self.profiles_dir / f"{profile_id}.json"

        try:
            if file_path.exists():
                file_path.unlink()

            del self.profiles[profile_id]

            if self._active_profile == profile_id:
                self._active_profile = "xbox"
                self.activeProfileChanged.emit()

            self.profilesChanged.emit()
            return True

        except OSError as error:
            print(f"Erro ao excluir perfil: {error}")
            return False

    @Slot(str, str, result=bool)
    def export_profile(self, profile_id, destination):
        profile = self.profiles.get(profile_id)
        if not profile:
            return False

        try:
            with open(destination, "w", encoding="utf-8") as file:
                json.dump(profile, file, indent=4, ensure_ascii=False)
            return True
        except OSError as error:
            print(f"Erro ao exportar perfil: {error}")
            return False

    @Slot(str, result=bool)
    def import_profile(self, source):
        try:
            with open(source, "r", encoding="utf-8") as file:
                profile = json.load(file)

            if not isinstance(profile, dict):
                return False
            if not isinstance(profile.get("name"), str):
                return False
            if not isinstance(profile.get("buttons", {}), dict):
                return False

            profile_id = profile.get("id")
            if not isinstance(profile_id, str) or not profile_id:
                return False

            if profile_id in self.BUILTIN_PROFILES:
                return False

            original_id = profile_id
            counter = 2
            while profile_id in self.profiles or (self.profiles_dir / f"{profile_id}.json").exists():
                profile_id = f"{original_id}_imported_{counter}"
                counter += 1

            profile["id"] = profile_id

            # Garante estrutura de 4 jogadores
            if "player_mappings" not in profile or not isinstance(profile["player_mappings"], dict):
                profile["player_mappings"] = self._empty_player_mappings()
            else:
                clean = self._empty_player_mappings()
                for player, mapping in profile["player_mappings"].items():
                    if player in clean and isinstance(mapping, dict):
                        clean[player] = dict(mapping)
                profile["player_mappings"] = clean

            if not self._save_profile_file(profile):
                return False

            self.profiles[profile_id] = profile
            self.profilesChanged.emit()
            print(f"Perfil importado: {profile['name']}")
            return True

        except (OSError, json.JSONDecodeError) as error:
            print(f"Erro ao importar perfil: {error}")
            return False
