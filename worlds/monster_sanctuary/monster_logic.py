"""Monster randomization and the "which monsters can the player have" logic.

The world decides where every monster appears and sends that mapping to the
client in slot data, so logic and game always agree. Logic models each monster
as an event that is collected once any room where it is met (after
randomization) is reachable; exploration obstacles then check for a monster
whose ability clears them (see rules.py).

data/encounters.json lists, per room (scene), the monsters of its wild
encounters (Normal and GuaranteedEggDrop) and of its champion fights. It was
exported from the game's own WorldData.Maps. Wild encounters are shuffled by
area (monster_map); champion fights only by the Randomize Champions option
(champion_map: the champion itself, never its minions).
"""
from __future__ import annotations

import json
import pkgutil
from random import Random
from typing import Dict, Iterable, List

from . import ability_data

ENCOUNTERS: Dict[str, Dict[str, List[str]]] = json.loads(
    pkgutil.get_data(__name__, "data/encounters.json").decode("utf-8"))
# Every room (scene) in the game, from WorldData.Maps.
ROOMS = set(json.loads(pkgutil.get_data(__name__, "data/rooms.json").decode("utf-8")))

# Area keys are the room-name prefixes used by regions.py and by the game's
# scene names (e.g. "MountainPath_North3" -> "MountainPath"). Keeper Stronghold
# (Eternity's End) is never shuffled.
AREA_KEYS = [
    "MountainPath", "BlueCave", "StrongholdDungeon", "SnowyPeaks", "SunPalace",
    "AncientWoods", "HorizonBeach", "MagmaChamber", "MysticalWorkshop",
    "Underworld", "BlobBurg", "ForgottenWorld", "AbandonedTower",
]

# Used by the "balanced" monster grouping: monsters only move within a tier.
TIERS = {
    "early": ["MountainPath", "BlueCave", "StrongholdDungeon"],
    "mid": ["SnowyPeaks", "SunPalace", "AncientWoods", "HorizonBeach"],
    "late": ["MagmaChamber", "MysticalWorkshop", "Underworld", "BlobBurg",
             "ForgottenWorld", "AbandonedTower"],
}

SPECTRALS = sorted(name for name, info in ability_data.monsterlist.items()
                   if "Spectral Familiars" in info["regions"])
# Never shuffled and never counted as obtainable.
UNCATCHABLE = {"Mad Lord"}

# Eggs that are Archipelago items: receiving one counts as having the monster.
EGG_ITEMS = {"Bard": "Bard Egg", "Shockhopper": "Shockhopper Egg", "Skorch": "Skorch Egg", "Koi": "Koi Egg"}

# RandomizeMonsterGrouping values (see options.py).
GROUP_REGION = 0
GROUP_BALANCED = 1
GROUP_RANDOM = 2
GROUP_REGION_SPECTRAL = 3
GROUP_BALANCED_EARLY_SPECTRAL = 4
GROUP_BALANCED_LATE_SPECTRAL = 5
GROUP_RANDOM_SPECTRAL = 6


def area_of(scene: str) -> str:
    return scene.split("_", 1)[0]


def native_monsters() -> Dict[str, List[str]]:
    """Area key -> monsters of the area's wild encounters in the vanilla game."""
    natives: Dict[str, set] = {key: set() for key in AREA_KEYS}
    for scene, room in ENCOUNTERS.items():
        if area_of(scene) in natives:
            natives[area_of(scene)].update(m for m in room["wild"] if m not in UNCATCHABLE)
    return {key: sorted(names) for key, names in natives.items()}


def _wild(natives: Dict[str, List[str]]) -> List[str]:
    return sorted({name for key in AREA_KEYS for name in natives[key]})


def _bijection(pool: Iterable[str], rng: Random) -> Dict[str, str]:
    sources = sorted(set(pool))
    targets = list(sources)
    rng.shuffle(targets)
    return dict(zip(sources, targets))


def obtainable_monsters(monster_map: Dict[str, Dict[str, str]], champion_map: Dict[str, str] = None) -> set:
    """Monsters the player can get at all: met somewhere, or eggs that are items."""
    return set(monster_rooms(monster_map, champion_map)) | set(EGG_ITEMS)


# Monsters some location needs regardless of abilities (the Cryomancer trades
# Shockhopper eggs for Dodo eggs; see gifts.py).
REQUIRED_MONSTERS = {"Dodo"}


def covers_every_obstacle(monster_map: Dict[str, Dict[str, str]], champion_map: Dict[str, str] = None) -> bool:
    """True if every obstacle type can still be cleared by some obtainable monster,
    and every monster a location needs can still be met."""
    obtainable = obtainable_monsters(monster_map, champion_map)
    if not REQUIRED_MONSTERS <= obtainable:
        return False
    have = {ability for name in obtainable
            for ability in ability_data.monsterlist.get(name, {}).get("ability", [])}
    return all(set(info["abilitys"]) & have for info in ability_data.ability_uses.values())


# RandomizeChampions values (see options.py).
CHAMPIONS_OFF = 0
CHAMPIONS_SHUFFLE = 1
CHAMPIONS_RANDOM = 2


def build_champion_map(mode: int, rng: Random, monster_map: Dict[str, Dict[str, str]],
                       attempts: int = 200) -> Dict[str, str]:
    """Champion room -> the monster fought there instead, only listing changes.

    Monsters only appear once, so a champion kill (recorded per monster by the
    game) stays tied to one room.
    """
    from .champions import CHAMPIONS
    if mode == CHAMPIONS_OFF:
        return {}
    rooms = [room for room, _ in CHAMPIONS]
    vanilla = dict(CHAMPIONS)
    if mode == CHAMPIONS_SHUFFLE:
        pool = [champion for _, champion in CHAMPIONS]
    else:
        pool = sorted(name for name in ability_data.monsterlist
                      if name not in UNCATCHABLE and name not in SPECTRALS and name not in EGG_ITEMS)
    for _ in range(attempts):
        picks = rng.sample(pool, len(rooms))
        champion_map = {room: pick for room, pick in zip(rooms, picks) if pick != vanilla[room]}
        if covers_every_obstacle(monster_map, champion_map):
            return champion_map
    raise RuntimeError("Could not place champions so that every exploration ability stays obtainable.")


def _champions_of(scene: str, room: Dict[str, List[str]], champion_map: Dict[str, str]) -> List[str]:
    """Monsters of the room's champion fights, with the champion swapped."""
    names = list(room["champion"])
    new = (champion_map or {}).get(scene)
    if new:
        from .champions import CHAMPIONS
        old = dict(CHAMPIONS)[scene]
        names = [new if name == old else name for name in names]
    return names


def build_monster_map(grouping: int, rng: Random, attempts: int = 200) -> Dict[str, Dict[str, str]]:
    """Area key -> {vanilla monster: replacement}, only listing changed monsters.

    Groupings that add the spectrals to a pool push some native monsters out;
    reshuffle until every exploration ability is still obtainable somewhere.
    """
    for _ in range(attempts):
        monster_map = _shuffle(grouping, rng)
        if covers_every_obstacle(monster_map):
            return monster_map
    raise RuntimeError("Could not place monsters so that every exploration ability stays obtainable.")


def _shuffle(grouping: int, rng: Random) -> Dict[str, Dict[str, str]]:
    natives = native_monsters()
    per_area: Dict[str, Dict[str, str]] = {}

    if grouping in (GROUP_REGION, GROUP_REGION_SPECTRAL):
        for key in AREA_KEYS:
            pool = list(natives[key])
            if grouping == GROUP_REGION_SPECTRAL:
                pool += SPECTRALS
            per_area[key] = _bijection(pool, rng)
    elif grouping in (GROUP_BALANCED, GROUP_BALANCED_EARLY_SPECTRAL, GROUP_BALANCED_LATE_SPECTRAL):
        for tier, keys in TIERS.items():
            pool = [name for key in keys for name in natives[key]]
            if (grouping == GROUP_BALANCED_EARLY_SPECTRAL and tier == "early") or \
                    (grouping == GROUP_BALANCED_LATE_SPECTRAL and tier == "late"):
                pool += SPECTRALS
            mapping = _bijection(pool, rng)
            for key in keys:
                per_area[key] = mapping
    else:  # completely random, with or without spectrals
        pool = _wild(natives)
        if grouping == GROUP_RANDOM_SPECTRAL:
            pool += SPECTRALS
        mapping = _bijection(pool, rng)
        for key in AREA_KEYS:
            per_area[key] = mapping

    return {
        key: {src: mapping[src] for src in natives[key] if mapping.get(src, src) != src}
        for key, mapping in per_area.items()
        if any(mapping.get(src, src) != src for src in natives[key])
    }


def monster_rooms(monster_map: Dict[str, Dict[str, str]], champion_map: Dict[str, str] = None) -> Dict[str, List[str]]:
    """Monster -> rooms (scenes) where it can be met after randomization."""
    rooms: Dict[str, set] = {}
    for scene, room in ENCOUNTERS.items():
        changes = monster_map.get(area_of(scene), {})
        met = {changes.get(name, name) for name in room["wild"]} | set(_champions_of(scene, room, champion_map))
        for name in met - UNCATCHABLE:
            rooms.setdefault(name, set()).add(scene)
    # Sorted: events are created in this order, and generation must not depend
    # on set iteration (string hashes change between runs).
    return {name: sorted(scenes) for name, scenes in sorted(rooms.items())}


def monster_locations(monster_map: Dict[str, Dict[str, str]],
                      champion_map: Dict[str, str] = None) -> Dict[str, Dict[str, List[str]]]:
    """Monster -> {"wild": rooms, "champion": rooms} after randomization, for
    the game's monster journal."""
    result: Dict[str, Dict[str, set]] = {}
    for scene, room in ENCOUNTERS.items():
        changes = monster_map.get(area_of(scene), {})
        for name in {changes.get(n, n) for n in room["wild"]} - UNCATCHABLE:
            result.setdefault(name, {"wild": set(), "champion": set()})["wild"].add(scene)
        for name in set(_champions_of(scene, room, champion_map)) - UNCATCHABLE:
            result.setdefault(name, {"wild": set(), "champion": set()})["champion"].add(scene)
    return {name: {kind: sorted(rooms) for kind, rooms in kinds.items()} for name, kinds in sorted(result.items())}


def pick_starters(rng: Random) -> List[str]:
    """Four monsters to offer instead of the spectral familiars."""
    return rng.sample(_wild(native_monsters()), 4)


def scene_regions(region_names: Iterable[str]) -> Dict[str, List[str]]:
    """Room (scene) -> logic regions that are that room or a part of it."""
    names = sorted(region_names)
    scenes = ROOMS | set(ENCOUNTERS)
    result: Dict[str, List[str]] = {}
    for name in names:
        parts = name.split("_")
        for k in range(len(parts), 0, -1):
            candidate = "_".join(parts[:k])
            if candidate in scenes:
                result.setdefault(candidate, []).append(name)
                break
    return result


def area_regions(region_names: Iterable[str]) -> Dict[str, List[str]]:
    """Area key -> names of the regions that belong to it."""
    names = list(region_names)
    return {key: [n for n in names if area_of(n) == key] for key in AREA_KEYS}


def monster_item_name(monster: str) -> str:
    return f"{monster} (Monster)"


def obstacle_alternatives(obstacle: str, lock_mode: int = 0) -> List[List[tuple]]:
    """Ways to clear `obstacle`: each is a list of (item, count) that must all be
    held - a monster event or egg item, plus its Ability Lock unlock items."""
    from .ability_locks import requirements
    abilities = set(ability_data.abilities_for_obstacle(obstacle))
    alternatives = []
    for name, info in sorted(ability_data.monsterlist.items()):
        if name in UNCATCHABLE or not abilities & set(info["ability"]):
            continue
        unlock = requirements(name, lock_mode)
        alternatives.append([(monster_item_name(name), 1)] + unlock)
        if name in EGG_ITEMS:
            alternatives.append([(EGG_ITEMS[name], 1)] + unlock)
    return alternatives


def monster_items_for_obstacle(obstacle: str) -> List[str]:
    """Item names (monster events and egg items) that clear `obstacle`."""
    abilities = set(ability_data.abilities_for_obstacle(obstacle))
    names = []
    for name, info in ability_data.monsterlist.items():
        if name in UNCATCHABLE or not abilities & set(info["ability"]):
            continue
        names.append(monster_item_name(name))
        if name in EGG_ITEMS:
            names.append(EGG_ITEMS[name])
    return sorted(names)
