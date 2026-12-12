# SPDX-License-Identifier: GPL-3.0-only
"""Built-in settings and local storage for the KH3 YAML Creator."""

import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import yaml

import Utils
from .yaml_options import GAME, PlayerOptions


_SIDE_CONTENT_POOLS = {
    "remind_pool": "randomize",
    "data_battle_rewards_pool": "randomize",
    "hundred_acre_wood_pool": "randomize",
    "battlegates_pool": "randomize",
    "flantastic_flans_pool": "randomize",
    "lucky_emblems_pool": "randomize",
}

BUILTIN_PRESETS = {
    "Fast": ("3 Heart Pieces, 0 world clears, and 10× EXP. Start with max Keyblade levels, all styles unlocked, "
             "and magic unlocked. Re Mind and Data Battle rewards are junk.", {
        "heart_piece_count": 3,
        "worlds_required": 0,
        "exp_multiplier": "10_0x",
        "keyblade_levels": "start_at_max",
        "stylesanity": False,
        "start_with_magic": True,
        "remind_pool": "junk",
        "data_battle_rewards_pool": "junk",
    }),
    "Medium": ("7 Heart Pieces, 3 world clears, and 3× EXP. Re Mind rewards are in the main pool. "
               "Data Battle rewards are junk.", {
        "heart_piece_count": 7,
        "worlds_required": 3,
        "exp_multiplier": "3_0x",
        "remind_pool": "randomize",
        "data_battle_rewards_pool": "junk",
    }),
    "Long": ("15 Heart Pieces, 5 world clears, and 3× EXP. Includes Data Battles, 100 Acre Wood, Battlegates, "
             "Flantastic Flans, and Lucky Emblem rewards every 5 photos. Rewards after 60 photos are junk.", {
        **_SIDE_CONTENT_POOLS,
        "heart_piece_count": 15,
        "worlds_required": 5,
        "exp_multiplier": "3_0x",
        "lucky_emblems_per_check": 5,
        "lucky_emblem_limit": 60,
    }),
    "Extreme": ("30 Heart Pieces, 7 world clears, and 3× EXP. Adds Gummi Space, Unreality, Chestsanity, 90 individual "
                "Lucky Emblem checks, ingredient pickups, photo missions, Classic Kingdom, and A-rank minigame rewards.", {
        **_SIDE_CONTENT_POOLS,
        "heart_piece_count": 30,
        "worlds_required": 7,
        "exp_multiplier": "3_0x",
        "include_space": True,
        "unreality_pool": "randomize",
        "chestsanity": True,
        "lucky_emblems_per_check": 1,
        "lucky_emblem_limit": 90,
        "ingredients": "ingredientsanity_plus",
        "photo_missions_pool": "randomize",
        "classic_kingdom_checks": "high_score",
        "festival_dance_pool": "randomize",
        "festival_dance_max_rank": "a",
        "verum_rex_pool": "randomize",
        "verum_rex_max_rank": "a",
        "frozen_slider_pool": "randomize",
        "frozen_slider_max_rank": "a",
        "flash_tracer_course_a_pool": "randomize",
        "flash_tracer_course_a_max_rank": "a",
        "flash_tracer_course_b_pool": "randomize",
        "flash_tracer_course_b_max_rank": "a",
    }),
}


def load_builtin_preset(name):
    description, overrides = BUILTIN_PRESETS[name]
    model = PlayerOptions()
    model.description = f"KH3 {name} preset. {description}"
    model.values.update(overrides)
    model.values = model.validated_values()
    return model


class PresetStore:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory is not None else Path(Utils.user_path("kh3", "yaml-presets"))
        self._player_name_path = self.directory / "player-name.json"

    def _path(self, name):
        name = name.strip()
        if (not name or len(name) > 100 or name.endswith(".")
                or re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
                or name in (".", "..")
                or re.match(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", name, re.IGNORECASE)):
            raise ValueError("Choose a preset name of 1–100 characters without filename symbols or reserved names.")
        return self.directory / f"{name}.yaml"

    def names(self):
        if not self.directory.exists():
            return []
        return sorted((path.stem for path in self.directory.glob("*.yaml") if path.is_file()), key=str.casefold)

    def save(self, name, model):
        path = self._path(name)
        content = yaml.safe_dump({"name": "Player", "game": GAME, "description": model.description,
                                  GAME: model.validated_values()}, sort_keys=False, allow_unicode=True, width=100)
        self._write_text(path, content)
        return path.stem

    def load_player_name(self):
        try:
            name = json.loads(self._player_name_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return ""
        return name if isinstance(name, str) else ""

    def save_player_name(self, name):
        self._write_text(self._player_name_path, json.dumps(name, ensure_ascii=False))

    def _write_text(self, path, content):
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.directory,
                                    prefix=".yaml-creator-", suffix=".tmp", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(content)
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def load(self, name):
        return PlayerOptions.from_text(self._path(name).read_text(encoding="utf-8-sig"))

    def delete(self, name):
        self._path(name).unlink()
