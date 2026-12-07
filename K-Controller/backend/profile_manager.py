"""Load, save and manage controller profiles (JSON)."""

import json
import re
from pathlib import Path
from typing import Dict, Any

from PySide6.QtCore import QObject, Signal, Slot, Property


class ProfileManager(QObject):
    profilesChanged = Signal()
    activeProfileChanged = Signal()

    BUILTIN_PROFILES = {"xbox", "playstation", "switch", "sdl_universal"}
    MAX_CONTROLLERS = 4

    def __init__(self, parent=None):
        super().__init__(parent)
        self.profiles_dir = Path(__file__).resolve().parent.parent / "profiles"
        self.profiles: Dict[str, Dict[str, Any]] = {}
        self._active_profile = "xbox"
        self.load_profiles()

        # Ensure built-in profiles always exist with complete button maps
        self._ensure_builtin_profiles()

    def _empty_player_mappings(self):
        return {f"Joystick {i}": {} for i in range(1, self.MAX_CONTROLLERS + 1)}

    def _default_buttons(self, layout: str = "xbox") -> dict:
        identity = {
            "A": "A", "B": "B", "X": "X", "Y": "Y",
            "L1": "L1", "R1": "R1", "L2": "L2", "R2": "R2",
            "L3": "L3", "R3": "R3",
            "SELECT": "SELECT", "START": "START", "HOME": "HOME",
        }
        if layout == "playstation":
            identity.update({
                "A": "CROSS", "B": "CIRCLE",
                "X": "TRIANGLE", "Y": "SQUARE",
            })
        elif layout == "switch":
            identity.update({
                "A": "B", "B": "A",
            })
        return identity

    def _ensure_builtin_profiles(self):
        builtins = {
            "xbox": ("Xbox", "Layout padrão Xbox / Xbox 360"),
            "playstation": ("PlayStation", "Layout de símbolos DualShock / DualSense"),
            "switch": ("Nintendo Switch", "Layout padrão Nintendo Switch Pro"),
            "sdl_universal": ("SDL Universal", "Perfil genérico otimizado para SDL e emuladores"),
        }
        for pid, (name, desc) in builtins.items():
            if pid not in self.profiles:
                profile = {
                    "id": pid,
                    "name": name,
                    "description": desc,
                    "device_profile": pid,
                    "buttons": self._default_buttons(pid),
                    "player_mappings": self._empty_player_mappings(),
                }
                self.profiles[pid] = profile
                self._save_profile_file(profile)

    def load_profiles(self):
        self.profiles.clear()
        self.profiles_dir.mkdir(parents=True, exist_ok=True)

        for file in self.profiles_dir.glob("*.json"):
            if file.stem == "custom_mappings":
                continue
            try:
                with open(file, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if not isinstance(data, dict):
                    continue
                profile_id = data.get("id", file.stem)
                if not isinstance(profile_id, str) or not isinstance(data.get("buttons", {}), dict):
                    continue
                data["id"] = profile_id
                # Normalize missing fields
                if "player_mappings" not in data:
                    data["player_mappings"] = self._empty_player_mappings()
                if "device_profile" not in data:
                    data["device_profile"] = profile_id if profile_id in self.BUILTIN_PROFILES else "sdl_universal"
                self.profiles[profile_id] = data
            except (OSError, json.JSONDecodeError) as err:
                print(f"[ProfileManager] Failed to load {file.name}: {err}")

        self.profilesChanged.emit()

    @Property("QVariantList", notify=profilesChanged)
    def availableProfiles(self):
        return list(self.profiles.values())

    @Property(str, notify=activeProfileChanged)
    def activeProfile(self):
        return self._active_profile

    @Slot(str, result=bool)
    def set_active_profile(self, profile_id: str) -> bool:
        if profile_id not in self.profiles:
            return False
        if self._active_profile != profile_id:
            self._active_profile = profile_id
            self.activeProfileChanged.emit()
        print(f"[ProfileManager] Active profile → {self._active_profile}")
        return True

    def _save_profile_file(self, profile: dict) -> bool:
        profile_id = profile.get("id")
        if not profile_id:
            return False
        path = self.profiles_dir / f"{profile_id}.json"
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(profile, fh, indent=4, ensure_ascii=False)
            return True
        except OSError as err:
            print(f"[ProfileManager] Save error: {err}")
            return False

    @Slot(str, str, "QVariantMap", str, result=bool)
    def create_profile(self, name: str, description: str, player_mappings, base_profile_id: str) -> bool:
        name = name.strip()
        if not name:
            return False

        profile_id = re.sub(r"[^a-z0-9_-]", "_", name.lower().replace(" ", "_")).strip("_")
        if not profile_id:
            return False

        original = profile_id
        counter = 2
        while profile_id in self.profiles or (self.profiles_dir / f"{profile_id}.json").exists():
            profile_id = f"{original}_{counter}"
            counter += 1

        base = self.profiles.get(base_profile_id, self.profiles.get("xbox", {}))
        clean = self._empty_player_mappings()
        if isinstance(player_mappings, dict):
            for player, mapping in player_mappings.items():
                if player in clean and isinstance(mapping, dict):
                    clean[player] = dict(mapping)

        profile = {
            "id": profile_id,
            "name": name,
            "description": description or "",
            "device_profile": base.get("device_profile", base_profile_id),
            "buttons": dict(base.get("buttons", self._default_buttons())),
            "player_mappings": clean,
        }

        if not self._save_profile_file(profile):
            return False
        self.profiles[profile_id] = profile
        self.profilesChanged.emit()
        print(f"[ProfileManager] Created profile: {name}")
        return True

    @Slot(str, str, str, result=bool)
    def edit_profile(self, profile_id: str, name: str, description: str) -> bool:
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
        return True

    @Slot(str, "QVariantMap", result=bool)
    def update_profile_mappings(self, profile_id: str, player_mappings) -> bool:
        if profile_id in self.BUILTIN_PROFILES:
            return False
        profile = self.profiles.get(profile_id)
        if not profile or not isinstance(player_mappings, dict):
            return False
        clean = self._empty_player_mappings()
        for player, mapping in player_mappings.items():
            if player in clean and isinstance(mapping, dict):
                clean[player] = dict(mapping)
        updated = dict(profile)
        updated["player_mappings"] = clean
        if not self._save_profile_file(updated):
            return False
        self.profiles[profile_id] = updated
        self.profilesChanged.emit()
        return True

    @Slot(str, result=bool)
    def delete_profile(self, profile_id: str) -> bool:
        if profile_id in self.BUILTIN_PROFILES or profile_id not in self.profiles:
            return False
        path = self.profiles_dir / f"{profile_id}.json"
        try:
            if path.exists():
                path.unlink()
            del self.profiles[profile_id]
            if self._active_profile == profile_id:
                self._active_profile = "xbox"
                self.activeProfileChanged.emit()
            self.profilesChanged.emit()
            return True
        except OSError as err:
            print(f"[ProfileManager] Delete error: {err}")
            return False

    @Slot(str, str, result=bool)
    def export_profile(self, profile_id: str, destination: str) -> bool:
        profile = self.profiles.get(profile_id)
        if not profile:
            return False
        try:
            with open(destination, "w", encoding="utf-8") as fh:
                json.dump(profile, fh, indent=4, ensure_ascii=False)
            return True
        except OSError as err:
            print(f"[ProfileManager] Export error: {err}")
            return False

    @Slot(str, result=bool)
    def import_profile(self, source: str) -> bool:
        try:
            with open(source, "r", encoding="utf-8") as fh:
                profile = json.load(fh)
            if not isinstance(profile, dict) or not isinstance(profile.get("name"), str):
                return False
            if not isinstance(profile.get("buttons", {}), dict):
                return False

            profile_id = profile.get("id") or re.sub(r"[^a-z0-9_-]", "_", profile["name"].lower())
            if profile_id in self.BUILTIN_PROFILES:
                return False

            original = profile_id
            counter = 2
            while profile_id in self.profiles or (self.profiles_dir / f"{profile_id}.json").exists():
                profile_id = f"{original}_imported_{counter}"
                counter += 1

            profile["id"] = profile_id
            if "player_mappings" not in profile or not isinstance(profile["player_mappings"], dict):
                profile["player_mappings"] = self._empty_player_mappings()
            else:
                clean = self._empty_player_mappings()
                for p, m in profile["player_mappings"].items():
                    if p in clean and isinstance(m, dict):
                        clean[p] = dict(m)
                profile["player_mappings"] = clean

            if not self._save_profile_file(profile):
                return False
            self.profiles[profile_id] = profile
            self.profilesChanged.emit()
            return True
        except (OSError, json.JSONDecodeError) as err:
            print(f"[ProfileManager] Import error: {err}")
            return False
