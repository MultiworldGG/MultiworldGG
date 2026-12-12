"""Ability Lock: monsters can't use their explore ability until an item unlocks it.

Ported from the earlier Monster Sanctuary Archipelago implementation (same
modes, item names and progressive/combo amounts; data/ability_locks.json).

Modes (options.AbilityLock):
* type        - one item per monster type (16), e.g. "Spectral Flame"
* ability     - one item per explore ability, e.g. "Ability - Flying"
* species     - one item per species (evolutions that keep the ability share it)
* progression - abilities are grouped by function and unlocked progressively,
                e.g. 1 "Progressive Mobility" = Flying, 3 = Improved Flying
* combo       - fewer progressive chains; advanced abilities need several
"""
from __future__ import annotations

import json
import pkgutil
from typing import Dict, List, Tuple

from BaseClasses import ItemClassification

from .items import ItemDef

OFF, TYPE, ABILITY, SPECIES, PROGRESSION, COMBO = range(6)

_DATA = json.loads(pkgutil.get_data(__name__, "data/ability_locks.json").decode("utf-8"))
MONSTERS: Dict[str, dict] = _DATA["monsters"]
ABILITIES: Dict[str, dict] = _DATA["abilities"]

# How many of each progressive / combo item exist (as in the old implementation).
PROGRESSIVE_COUNTS = {
    "Progressive Mobility": 5, "Progressive Terrain": 3, "Progressive Mount": 3,
    "Progressive Walls": 3, "Progressive Boulders": 3, "Progressive Fire Orbs": 2,
    "Progressive Water Orbs": 2, "Progressive Lightning Orbs": 2, "Progressive Earth Orbs": 3,
    "Progressive Ice Orbs": 2, "Progressive Light": 2, "Progressive Shroud": 2,
}
COMBO_COUNTS = {
    "Combo Flight": 2, "Combo Swimming": 2, "Combo Walls": 3, "Combo Boulders": 2,
    "Combo Mount": 1, "Combo Light": 1, "Combo Orbs": 3, "Combo Shroud": 2, "Combo Magic": 2,
}


def requirements(monster: str, mode: int) -> List[Tuple[str, int]]:
    """Items (and counts) needed before `monster` may use its explore ability."""
    if mode == OFF or monster not in MONSTERS:
        return []
    entry = MONSTERS[monster]
    if mode == TYPE:
        return [(entry["type"], 1)]
    if mode == ABILITY:
        return [(entry["ability"], 1)]
    if mode == SPECIES:
        return [(entry["species"], 1)]
    ability = ABILITIES[entry["explore_ability"]]
    if mode == PROGRESSION:
        name, count = ability["progression"]
        return [(name, count)]
    return [(name, count) for name, count in ability["combo"]]


def pool_items(mode: int) -> Dict[str, int]:
    """Item name -> how many go into the pool for this mode."""
    if mode == PROGRESSION:
        return dict(PROGRESSIVE_COUNTS)
    if mode == COMBO:
        return dict(COMBO_COUNTS)
    if mode in (TYPE, ABILITY, SPECIES):
        key = {TYPE: "type", ABILITY: "ability", SPECIES: "species"}[mode]
        return {entry[key]: 1 for entry in MONSTERS.values()}
    return {}


def _all_item_names() -> List[str]:
    names = []
    for key in ("type", "ability", "species"):
        names += sorted({entry[key] for entry in MONSTERS.values()})
    names += list(PROGRESSIVE_COUNTS) + list(COMBO_COUNTS)
    seen, ordered = set(), []
    for name in names:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


# Every unlock item has an id whatever the option, so the data package is fixed.
# Ids are assigned in this fixed order: never reorder, only append.
FIRST_ID = 69200
ITEM_DEFS: List[ItemDef] = [
    ItemDef(FIRST_ID + i, name, ItemClassification.progression, count=0)
    for i, name in enumerate(_all_item_names())
]
ITEM_NAMES = {item.name for item in ITEM_DEFS}
