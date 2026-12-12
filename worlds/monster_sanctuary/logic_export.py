"""Sends the slot's logic to the game so its map tracker can show what is in logic.

AP rules are Python lambdas, which cannot be sent. So every place in this world
that sets a rule goes through note_set / note_add, which set the rule as usual
and also keep a JSON copy ("clause") on the entrance or location:

* ``"DJ | BW & S"``            - a logic string in the RuleFactory token language
* ``{"has": item, "n": 2}``    - at least n of an item
* ``{"reach": [regions]}``     - any of these regions is reachable
* ``{"reach_all": [regions]}`` - all of these regions are reachable
* ``{"unknown": true}``        - a rule set by code that did not leave a copy
                                 (e.g. a plugin's own Python); the game treats
                                 it as met and marks the location "maybe"

All clauses of a spot must hold. export() walks the finished multiworld and
returns the graph for slot data under "logic".
"""
from __future__ import annotations

from typing import Any, Dict, List

from worlds.generic.Rules import add_rule, set_rule

UNKNOWN = {"unknown": True}
VERSION = 2   # 2: obstacle tokens are lists of ways, each a list of [item, count]


def _is_default(spot) -> bool:
    return spot.access_rule is type(spot).access_rule


def known_clauses(spot) -> List[Any]:
    """The spot's clauses, with UNKNOWN added if its rule was changed by code
    that did not record what it did."""
    clauses = list(getattr(spot, "ms_logic", []))
    if getattr(spot, "ms_rule", None) is spot.access_rule:
        return clauses
    if not clauses and _is_default(spot):
        return []
    return clauses + [UNKNOWN]


def note_set(spot, rule, clause) -> None:
    set_rule(spot, rule)
    spot.ms_logic = [clause] if clause else []
    spot.ms_rule = spot.access_rule


def note_add(spot, rule, clause) -> None:
    before = known_clauses(spot)
    add_rule(spot, rule)
    spot.ms_logic = before + ([clause] if clause else [])
    spot.ms_rule = spot.access_rule


def export(world) -> Dict[str, Any]:
    from .rules import rf

    player = world.player
    multiworld = world.multiworld
    entrances: List[list] = []
    locations: Dict[str, list] = {}
    events: List[list] = []
    for region in multiworld.get_regions(player):
        for exit_ in region.exits:
            if exit_.connected_region is None:
                continue
            row = [region.name, exit_.connected_region.name]
            clauses = known_clauses(exit_)
            if clauses:
                row.append(clauses)
            entrances.append(row)
        for location in region.locations:
            clauses = known_clauses(location)
            if location.address is not None:
                locations[str(location.address)] = [region.name, clauses] if clauses else [region.name]
            elif location.item is not None:
                events.append([region.name, location.item.name, clauses])

    obstacles = {}
    from .monster_logic import obstacle_alternatives
    mode = rf.lock_mode.get(player, 0)
    for token, obstacle in rf.obstacle_table.items():
        obstacles[token] = [[[item, n] for item, n in way] for way in obstacle_alternatives(obstacle, mode)]
    items = {}
    for token, entry in rf.item_table.items():
        name, count = entry if isinstance(entry, tuple) else (entry, 1)
        items[token] = [name, count]
    return {
        "version": VERSION,
        "start": "Menu",
        "tokens": {"items": items, "obstacles": obstacles},
        "entrances": entrances,
        "locations": locations,
        "events": events,
    }
