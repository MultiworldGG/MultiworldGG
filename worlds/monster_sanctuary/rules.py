from __future__ import annotations

import ast
from typing import Callable, Dict, Tuple

from worlds.generic.Rules import add_rule, set_rule  # noqa: F401 (plugins may use them)

from .logic_export import note_add, note_set

from .monster_logic import monster_items_for_obstacle, obstacle_alternatives
from .sheet_logic import sheet_logic
from .shortcuts import SHORTCUT_EVENTS

Rule = Callable[[object], bool]


class RuleFactory:
    """Turns the compact logic strings ("DJ | BW & S") into access rules.

    Item tokens check for items; obstacle tokens check for any obtained monster
    (an event item, see monster_logic.py) whose exploration ability clears the
    obstacle.
    """

    item_table = {
        "DJ": "Double Jump Boots",
        "WU": "Warm Underwear",
        "MPK1": ("Mountain Path Key", 1),
        "BCK1": ("Blue Caves Key", 1), "BCK3": ("Blue Caves Key", 3),
        "MCK1": ("Magma Chamber Key", 1), "MCK2": ("Magma Chamber Key", 2),
        "AWK2": ("Ancient Woods Key", 2), "AWK3": ("Ancient Woods Key", 3),
        "WSK3": ("Mystical Workshop Key", 3),
        "SDK1": ("Stronghold Dungeon Key", 1), "SDK2": ("Stronghold Dungeon Key", 2),
        "UWK1": ("Underworld Key", 1),
        "KOP1": ("Key of Power", 1),
        "BK1": ("Blob Key", 1),
        "ST5": ("Sanctuary Token", 5),
        "BM3": ("Blob Monument Activated", 3),
        "BCS": ("Blue Caves Switches Access", 1),
        "RS": "Runestone Shard",
        # Shortcut events (shortcuts.py).
        **{token: (item, count) for token, (item, count, _where) in SHORTCUT_EVENTS.items()},
    }

    obstacle_table = {
        "BW": "Breakable Walls", "BWA": "Breakable Walls Advanced",
        "IV": "Impassable Vines", "IVA": "Impassable Vines Advanced",
        "DB": "Diamond Blocks", "DBA": "Diamond Blocks Advanced",
        "MW": "Magic Walls",
        "FO": "Fire Orbs", "FOA": "Fire Orbs Advanced",
        "WO": "Water Orbs", "WOA": "Water Orbs Advanced",
        "LO": "Lightning Orbs", "LOA": "Lightning Orbs Advanced",
        "EO": "Earth Orbs", "EOA": "Earth Orbs Advanced",
        "IO": "Ice Orbs", "IOA": "Ice Orbs Advanced",
        "DL": "Distant Ledges", "DLA": "Distant Ledges Advanced",
        "S": "Swimming", "SA": "Swimming Advanced",
        "M": "Mounts", "MA": "Mounts Advanced",
        "Ta": "Tar", "TaA": "Tar Advanced",
        "GS": "Ground Switches", "GSA": "Ground Switches Advanced",
        "HB": "Heavy Blocks",
        "To": "Torches", "ToA": "Torches Advanced",
        "DR": "Dark Rooms", "DRA": "Dark Rooms Advanced",
        "GA": "Grappling Anchors",
        "NC": "Narrow Corridors",
        "BB": "Big Boulders",
        "IP": "Invisible Platforms",
        "MV": "Magical Vines",
        "I": "Intangiblity",
    }

    _cache: Dict[Tuple[str, int, int], Rule] = {}
    # Player -> Ability Lock mode (options.AbilityLock), set in generate_early.
    lock_mode: Dict[int, int] = {}

    @classmethod
    def _token_rule(cls, token: str, player: int) -> Rule:
        if token in cls.item_table:
            entry = cls.item_table[token]
            item_name, count = entry if isinstance(entry, tuple) else (entry, 1)
            return lambda state: state.has(item_name, player, count)
        if token in cls.obstacle_table:
            mode = cls.lock_mode.get(player, 0)
            if not mode:
                monsters = monster_items_for_obstacle(cls.obstacle_table[token])
                return lambda state: state.has_any(monsters, player)
            ways = obstacle_alternatives(cls.obstacle_table[token], mode)
            return lambda state: any(all(state.has(item, player, n) for item, n in way) for way in ways)
        raise KeyError(f"Unknown logic token: {token}")

    @classmethod
    def _compile(cls, node: ast.AST, player: int) -> Rule:
        if isinstance(node, ast.BoolOp):
            parts = [cls._compile(v, player) for v in node.values]
            if isinstance(node.op, ast.And):
                return lambda state: all(part(state) for part in parts)
            return lambda state: any(part(state) for part in parts)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            inner = cls._compile(node.operand, player)
            return lambda state: not inner(state)
        if isinstance(node, ast.Name):
            return cls._token_rule(node.id, player)
        raise TypeError(f"Unsupported logic node: {ast.dump(node)}")

    @classmethod
    def build_rule(cls, logic: "str | None", player: int) -> Rule:
        if not logic:
            return lambda state: True
        key = (logic, player, cls.lock_mode.get(player, 0))
        rule = cls._cache.get(key)
        if rule is None:
            expr = logic.replace("&", " and ").replace("|", " or ").replace("!", " not ")
            rule = cls._compile(ast.parse(expr, mode="eval").body, player)
            cls._cache[key] = rule
        return rule

    @classmethod
    def connect(cls, regions: dict, a: str, b: str, player: int, logic: "str | None" = None):
        entrance = regions[a].connect(regions[b])
        if logic:
            note_set(entrance, cls.build_rule(logic, player), logic)
        return entrance

    @classmethod
    def connect_two_way(
        cls,
        regions: dict,
        a: str,
        b: str,
        player: int,
        forward_logic: "str | None" = None,
        backward_logic: "str | None" = None,
    ):
        cls.connect(regions, a, b, player, forward_logic)
        cls.connect(regions, b, a, player, backward_logic)

    @classmethod
    def set_location_rule(cls, location, player: int, logic: str):
        note_set(location, cls.build_rule(logic, player), logic)


rf = RuleFactory

location_logic: dict[str, str] = {
    # Mountain Path
    '(MP) Tutorial Chest on Upper Ledge': 'DJ | DL',
    '(MP) Tutorial Chest Behind Breakable Wall': 'BW',
    '(MP) Chest Above Monolith': 'DJ | DL',
    '(MP) Warp Room Behind Vines (1)': 'IV',
    '(MP) Warp Room Behind Vines (2)': 'IV',
    '(MP) East of Crystal Room - Breakable Wall Chest': 'BW',
    '(MP) Catzerker Ledge Chest': 'IV',
    '(MP) Music Wall Chest': 'MW',
    '(MP) East of Buran - Ledge Chest': 'DJ & DL',
    '(MP) Fire Orb Chest': 'FO',
    '(MP) Water Orb Chest': 'WO',
    '(MP) Narrow Corridor Room': 'DJ & NC',
    # Eternity's End
    '(EE) Eternity\'s End - Chest 2': 'DJ & IP',
    '(EE) Eternity\'s End - Chest 1': 'DJ & IP',
    # Blue Cave
    '(BC) Platforms - Breakable Wall Chest': 'BW',
    '(BC) Platforms - Ledge Chest': 'BCS | DJ | DL',
    '(BC) North Fork - East Ledge Chest': 'DJ | DL',
    '(BC) North Fork - Ground Switch Chest': 'GS',
    '(BC) Double Jump Boots Chest': 'DJ | DL',
    '(BC) South Big Rock Room': 'GSA',
    '(BC) South Jump Puzzle Room 1': 'DJ | TaA',
    '(BC) South Jump Puzzle Room 2': 'DJ | TaA',
    '(BC) Crystal Room - Middle Ledge Chest': 'IV & (DJ | DL)',
    '(BC) Crystal Room - Upper Ledge Chest 2': 'DJ | TaA',
    '(BC) Crystal Room - Upper Ledge Chest 1': 'DJ | TaA',
    '(BC) West Waters - Breakable Walls Chest': 'BW & (DJ | S)',
    '(BC) West Waters - Ledge Chest': 'DJ | S',
    '(BC) Sun Palace Entrance - Ledge Chest': 'S',
    '(BC) Sun Palace Entrance - Switch Puzzle Chest': 'GS & DJ & HB',
    '(BC) Specter Hallway - Earth Orb Chest': 'EO',
    '(BC) Specter Hallway - Lightning Orb Chest': 'LO',
    # Stronghold Dungeon
    '(SD) Jail - Switches Chest': 'GS',
    '(SD) North Vertical - Lightning Orb Chest': 'LO & (DJ | TaA)',
    '(SD) West Corridor - Heavy Block': 'HB & (DJ | DL)',
    '(SD) West Corridor - Breakable Wall': 'BW',
    '(SD) Gates Puzzle Room - Upper Ledge': 'DJ | TaA',
    '(SD) Gates Puzzle Room - Middle Ledge': 'DJ & DL',
    '(SD) Big Rock Room - Behind Gate': 'GSA',
    '(SD) West Sewer': 'DJ',
    '(SD) West Hidden - Breakable Wall': 'BW',
    '(SD) East Sewer - Central Ledge': 'DJ & DLA',
    '(SD) Slime Statue Room 2': 'DJ | TaA',
    '(SD) Slime Statue Room 1': 'DJ | TaA',
    '(SD) Ice Orb Chest': 'IO',
    '(SD) East Dark Corridor': 'DR & DJ',
    '(SD) East Lever Puzzle': 'DJ | TaA',
    '(SD) Lower Ancient Woods Entrance': 'LO & (DJ | DL) | DJ & DLA',
    '(SD) Ancient Woods Entrance': 'DJ | DL',
    '(SD) After Library Key Door': 'HB & DJ',
    '(SD) Workshop Entrance': 'DJ & DLA',
    # Ancient Woods
    '(AW) West Deep Caves - Spike Jump Chest': 'DJ | DL',
    '(AW) Dark Caves - Torches Chest': 'DJ & DR | To & (TaA | DJ)',
    '(AW) West Deep Caves - Vines Chest': 'IV',
    '(AW) West Deep Caves Spike Room': 'DJ | TaA',
    '(AW) East - Scaffold Chest 1': 'TaA',
    '(AW) West Caves - Breakable Wall': 'BW',
    '(AW) West Jump Puzzle 1': 'DJ | DL',
    '(AW) West Jump Puzzle 2': 'DJ | TaA',
    '(AW) East - Goblin King Shortcut Chest': 'DJ | TaA',
    '(AW) East - Lightning Orb Chest': 'LO',
    '(AW) South Dark Room': 'DR & DJ',
    '(AW) Torches Room 2': 'To',
    '(AW) Torches Room 1': 'To',
    '(AW) South Glowfly Room 1': 'DR',
    '(AW) South Glowfly Room 2': 'DR',
    '(AW) West Deep Caves - Dark Room': 'DR & DJ | To & (DJ | TaA)',
    '(AW) West Deep Caves - Spike Fall Chest 2': 'DJ | TaA',
    '(AW) West Deep Caves - Spike Fall Chest 1': 'DJ | TaA',
    '(AW) Upper East - Grapple Chest': 'GA',
    '(AW) Dark Caves - Vertical Shaft': 'DR & DJ',
    '(AW) West Deep Caves - Spore Shroud Chest': 'MV & DJ',
    # Snowy Peaks
    '(SNP) East - Breakable Wall Chest': 'BW',
    '(SNP) East - Floating Platform Chest': 'DJ & DL',
    '(SNP) East Cave - Upper Lever Chest': 'DJ | TaA',
    '(SNP) East Cave - Lower Lever Chest': 'DJ | TaA',
    '(SNP) East Cave - Middle Chest': 'DJ | TaA',
    '(SNP) East Hills - Breakable Walls Chest': 'BW & (DJ | TaA)',
    '(SNP) West Cave - Ice Orb Chest': 'IO',
    '(SNP) West Cave - Middle Chest': 'BW & (DJ | DL)',
    '(SNP) West Cave - Upper Chest': 'DJ | TaA',
    '(SNP) Dracozul Climb - Upper Chest': 'DJ',
    '(SNP) West Cave - Earth Orb Chest': 'DJ & EO',
    '(SNP) West Mountain - Ice Orb Chest': 'IOA',
    '(SNP) West Mountain Peak - Ledge Chest': 'DJ & DL',
    '(SNP) East Mountain Peak - Cave Chest': 'DJ | DL',
    '(SNP) East Mountain Peak - Floating Ledge Chest': 'DJ & DL',
    '(SNP) East Mountain - Lightning Orb Chest': 'DJ & LO',
    '(SNP) East Mountain - East Lower Chest': 'DJ | DL',
    '(SNP) East Mountain - Upper Crumble Ledge Chest 1': 'DJ & DL',
    '(SNP) East Mountain - Underwater Chest': 'WU',
    '(SNP) East Mountain - Crumble Platform Challenge Chest': 'DJ',
    '(SNP) East Mountain - Water Orb Chest': 'WO & (DJ | TaA)',
    '(SNP) East Mountain - Upper Cave Chest': 'DJ | TaA',
    '(SNP) East Mountain - West Crumble Ledge Chest': 'DJ | TaA',
    '(SNP) East Mountain - Spikes Chest': 'TaA',
    '(SNP) East Mountain Peak - Peak Chest': 'DJ | TaA',
    '(SNP) West Hills': 'TaA | DJ & DL',
    '(SNP) Lake - Underwater Chest': 'WU & (S | DJ & HB)',
    '(SNP) Akhlut Room Chest': 'WU & (DJ | S)',
    '(SNP) West Dark Room': 'DR & DJ',
    # Sun Palace
    '(SUN) West - Upper Interior Chest': 'DJ | DL',
    '(SUN) West - Floating Ledge Chest': 'DJ & DL',
    '(SUN) West - Mount Door Chest': 'M',
    '(SUN) South - Ice Orb Chest': 'IOA',
    '(SUN) Central Sewer - Middle East Chest': 'DJ | S & DLA',
    '(SUN) Central Sewer - Central Chest': 'S | DJ',
    '(SUN) East Sewers - Timed Jump Chest': 'DJ',
    '(SUN) East - Door Chest': 'DJ & DL & GS',
    '(SUN) East - Lever Chest': 'TaA | DJ & DL',
    '(SUN) East - Water Orb Chest': 'WO & DJ',
    '(SUN) West Sewers - Heavy Block Chest': 'HB',
    '(SUN) West Sewers - Maze Chest 1': 'S',
    '(SUN) West Sewers - Maze Chest 2': 'S',
    '(SUN) West Sewers West Hidden Area 1': 'DJ',
    '(SUN) West Sewers West Hidden Area 2': 'DJ',
    '(SUN) West Pool - Water Chest': 'S',
    '(SUN) Slime Statue Room - Center Chest': 'DJ | TaA',
    '(SUN) Slime Statue Room - Switch Chest': 'HB & (DJ | TaA)',
    # Magma Chamber
    '(MC) West - Dark Breakable Wall Chest': 'DR & BW & (DJ | TaA)',
    '(MC) North - Dark Room': 'DR & DJ',
    '(MC) East - Behind Diamond Block': 'DB',
    '(MC) Gryphonix Room 1': 'BB',
    '(MC) South Vertical Shaft - Grapple Chest': 'GA & (DJ | DL)',
    '(MC) Tar Pit': 'TaA',
    '(MC) Asura Room': 'DJ | TaA',
    '(MC) Center - Diamond Block Chest': 'DB',
    '(MC) East - Vertical Shaft Chest': 'DJ | TaA',
    '(MC) Center - Below Lava Pit': 'BW',
    '(MC) Center - Invisible Platform Chest 1': 'IP & DJ',
    '(MC) Center - Invisible Platform Chest 2': 'IP & DJ',
    '(MC) Center - Lava Puddle Chest': 'DJ & DLA',
    '(MC) Crumble Bridge Puzzle - Upper Chest': 'GS & DJ',
    # Forgotten World
    '(FW) Magma Chamber Entrance': 'BW & (DJ | DL)',
    '(FW) North Caves - Diamond Block Stack': 'DB',
    '(FW) West Caves - Levitate Chest': 'BB & (DJ | TaA)',
    '(FW) South Caves Tunnel - Magic Vines Chest': 'MV',
    '(FW) Magic Vine Maze - Lower Chest': 'MV & BW & (DJ | TaA)',
    '(FW) Magic Vine Maze - Middle Chest': 'MV & (DJ | TaA)',
    '(FW) Magic Vine Maze - Upper Chest': 'MV & (DJ | TaA)',
    '(FW) West Jungle - Upper Chest': 'DJ & DL',
    '(FW) North East Tar Pits': 'TaA',
    '(FW) East Tar Pits Vertical - Upper Chest': 'TaA',
    '(FW) North West Tar Pits': 'TaA',
    '(FW) East Caves Large Room - NE Chest': 'BW & (DJ | TaA)',
    '(FW) East Caves Large Room - West Chest': 'MV',
    '(FW) South Caves Dark Room': 'DRA',
    '(FW) South Waters - Currents Chest': 'SA',
    '(FW) South Waters - Cave Chest': 'S',
    '(FW) Dracomer Lair': 'S',
    '(FW) South Waters - Magic Walls Chest': 'MW & (DJ | TaA)',
    '(FW) South Waters - Dual Mobility Chest': 'MW & TaA & DJ',
    '(FW) South West Tar Pits': 'TaA',
    '(FW) Descent Hidden Room 3': 'DR',
    '(FW) Descent Hidden Room 2': 'DR',
    '(FW) Descent Hidden Room 1': 'DR',
    '(FW) Terradrile Lair - West Chest': 'BW',
    '(FW) Terradrile Lair Vertical': 'BW & NC & (DJ | TaA)',
    '(FW) Center Caves - Magic Wall Chest': 'MW',
    '(FW) East Jungle - High Ledge Chest': 'DJ | DL',
    '(FW) East Jungle - Invisible Platform Chest': 'IP & DJ & MV',
    '(FW) East Jungle - Magic Vines Chest': 'MV & BW & DJ & (TaA | IP)',
    '(FW) Vertical Climb - Lower Chest': 'DJ | TaA',
    '(FW) Vertical Climb - Middle Chest': 'DJ | TaA',
    '(FW) Vertical Climb - Upper Chest': 'DJ | TaA',
    '(FW) North East Climb': 'MW',
    '(FW) North Center Climb - SW Chest 2': 'DJ | TaA',
    '(FW) North Center Climb NW Chest': 'DJ | TaA',
    '(FW) North Center Climb - SW Chest 1': 'DJ | TaA',
    '(FW) North West Climb - East Chest': 'DJ | TaA',
    '(FW) Center Jungle - Floating Ledges Chest': 'DJ & TaA',
    # Horizon Beach
    '(HB) West - Underwater Chest': 'DJ | S',
    '(HB) West - Flying Ledges 1': 'DJ & DLA',
    '(HB) West - Flying Ledges 2': 'DJ & DLA',
    '(HB) West - Fast Currents Chest': 'SA',
    '(HB) Treasure Cave - Vertical Room': 'S',
    '(HB) Treasure Cave - Watery Tunnel': 'DJ | S',
    '(HB) Elderjel Room - Special Chest': 'DJ | TaA',
    '(HB) Forgotten World Entrance': 'S',
    '(HB) South - Spike Room 2': 'S',
    '(HB) South - Spike Room 1': 'S',
    '(HB) Labyrinth - Southwest Chest': 'S',
    '(HB) Labyrinth - Southeast Chest': 'SA',
    '(HB) Central - West Shortcut Chest': 'DJ',
    '(HB) Central - East Shortcut Chest': 'DJ',
    '(HB) Central - Fast Currents Chest 1': 'S',
    '(HB) Central - Fast Currents Chest 2': 'SA',
    '(HB) Central - Fast Currents Chest 3': 'SA',
    '(HB) Central - Island Chest': 'S',
    '(HB) East - West Peak 1': 'DJ | DL',
    '(HB) East - East Peak 2': 'DJ & DLA',
    '(HB) East - Middle Ledge Chest 1': 'BW',
    '(HB) East - Beneath Bridge': 'S & DJ',
    '(HB) East - Underwater Chest': 'DJ | S',
    '(HB) Fisherman Chest': 'S | DJ | DL',
    '(HB) East - Fast Currents Tunnel': 'SA',
    '(HB) Central - Ice Orb Chest': 'IO & HB & S',
    '(HB) Central - Timed Door Chest': 'S',
    '(HB) East Hidden': 'NC & DJ',
    '(HB) Vodinoy Room 2': 'NC',
    # Underworld
    '(UW) East - Catacomb Entrance': 'DJ | TaA',
    '(UW) East Catacomb - Peak Chest 1': 'GSA & (DJ | TaA)',
    '(UW) East Catacomb - Peak Chest 2': 'GSA & (DJ | TaA)',
    '(UW) Center Cave': 'BW',
    '(UW) Crystal Room': 'DJ & GA & DLA',
    '(UW) Sun Palace Entrance': 'DJ | DL',
    '(UW) Spinner Cave': 'BW & (DJ | TaA)',
    '(UW) East Catacomb - Basement Chest 2': 'GA & DJ',
    '(UW) East Catacomb - Basement Chest 1': 'DJ & GA & HB',
    '(UW) East - Big Rock Chest': 'GSA',
    '(UW) East - Floating Ledge Chest 1': 'DJ & DLA',
    '(UW) East - Floating Ledge Chest 2': 'DJ & DLA',
    # Mystical Workshop
    '(MW) South - Behind Diamond Block': 'DB',
    '(MW) Pipe Puzzle Room 2': 'GS & HB & DJ',
    '(MW) Pipe Puzzle Room 1': 'GS & HB & DJ',
    '(MW) South Eastern Shaft': 'DJ | DL',
    '(MW) South Cog Room - Middle Chest': 'TaA | DJ & DL',
    '(MW) South Cog Room - Upper Chest': 'DJ | TaA',
    '(MW) Lighting and Ice Orb Chest': 'IO & LO',
    '(MW) South Grapple Room - Grapple Chest': 'GA',
    '(MW) Timed Lever Puzzle 1': 'M & DJ',
    '(MW) Timed Lever Puzzle 2': 'M & DJ',
    '(MW) North Cog Room - West Chest': 'DJ & DLA',
    '(MW) North Cog Room - East Chest': 'DJ | DL | GSA',
    '(MW) North Lever Puzzle': 'DJ | DL',
    '(MW) Eastern Vertical': 'DJ | DL',
    '(MW) Clock Room': 'DJ',
    '(MW) Mimic Room': 'DJ & DLA',
    '(MW) Lower Vat Room 2': 'DJ | TaA',
    '(MW) Lower Vat Room 1': 'DJ | TaA',
    '(MW) Upper Vat Room': 'DJ',
    '(MW) Hidden Clock Room - Levitate Chest 2': 'BB',
    '(MW) Hidden Clock Room - Levitate Chest 1': 'BB',
    # Abandoned Tower
    '(AT) South Water Orb Chest': 'WO',
    '(AT) South Grapple Chest': 'GA',
    '(AT) South Big Rock Chest': 'GSA',
    '(AT) South Fire Orb Chest': 'FO',
    '(AT) South Breakable Walls Chest': 'BW',
    '(AT) South East Climb': 'GS & DJ',
    '(AT) Center Lightning Orb Chest': 'LO',
    '(AT) Center Diamond Chest': 'DB & (DJ | DL)',
    '(AT) Center Switch Chest 2': 'HB & (DJ | DL)',
    '(AT) Center Switch Chest 1': 'HB & (DJ | DL)',
    '(AT) South Square Room - Double Jump Chest': 'DJ & DLA',
    '(AT) South Square Room - Upper Chest': 'DJ | DL',
    '(AT) Center Timed Chest': 'M & DJ',
    '(AT) Center East Side': 'DJ | TaA',
    '(AT) Center Dark Room - Upper Chest': 'DR | To',
    '(AT) Center Dark Room - Lower Chest': 'To',
    '(AT) Center - Underwater Chest': 'SA',
    '(AT) North Ice Orb Chest': 'IO',
    '(AT) North Earth Orb Chest': 'EO',
    '(AT) North East Side': 'DJ',
    '(AT) East Invisible Platform Chest': 'IP & DJ',
    # Blob Burg
    '(BB) North East Vertical': 'DJ | TaA',
    '(BB) Center Vertical': 'DJ | TaA',
    '(BB) Crystal Room': 'DJ | DL',
    '(BB) South Room - Levitate Chest': 'BB',
    '(BB) South Room - Underwater Chest': 'S & DJ',
    '(BB) West Room - Eastern Chest': 'SA',
    '(BB) West Room - Center Chest 2': 'DJ | S',
    '(BB) West Room - Morph Ball Chest': 'NC & (DJ | S)',
    '(BB) Worm Room - Lower Chest': 'DJ | DL | S',
    '(BB) Worm Room - Upper Chest': 'IP & DJ',
    # Chests added from the community sheet
    '(AT) Final - Reward Box Chest': 'BW',
    '(AW) South 1 - Hide Chest': 'BW',
    '(AW) South Hidden 1 - Gold Chest': 'BW & DLA',
    '(AW) West 6 - Iron Chest': 'DL',
    '(BC) North Fork - Cape Chest': 'DJ',
    '(BC) West Waters 5 - Diadem Chest': 'DR | DJ & DL',
    '(BC) West Waters Hidden - Shift Stone Chest': 'SA',
    '(BC) West Waters Hidden - Crystal Shard Chest': 'SA',
    '(FW) Caves 12 - Torch Chest': 'TaA',
    '(FW) Caves 4 - Silk Chest': 'GA',
    '(FW) Tar Pits 4 - Craft Box Chest': 'DBA & BW & Ta',
    '(FW) Waters 1 - Silver Chest': 'MW',
    '(HB) Center 3 - Big Potion Chest': 'BW',
    '(HB) East 2 - Shell Chest': 'S & DL',
    '(SNP) East 4 - Corn Chest': 'DLA',
    '(SNP) East Dark - Carrot Chest': 'WU & DR & DL',
    '(SNP) East Dark - Claws Chest': 'WU & DR & DL',
    '(SNP) East Mountain 5 - Helmet Chest': 'DL & BW',
    '(SNP) Sun Palace Entrance - Verdant Gem Chest': 'BW & EO',
    '(SNP) West Mountain 7 - Crimson Gem Chest': 'DL & BW',
    '(SNP) West Mountain 7 - Gold Chest': 'IP',
    '(SD) Central 1 - Iron Chest': 'HB & BW & DL',
}


# Added chests in rooms split into several regions: which part a chest is in
# is not known, so logic requires every part of the room.
room_wide_locations: dict[str, list[str]] = {
    '(AW) South 1 - Hide Chest': ['AncientWoods_South1', 'AncientWoods_South1_Lower'],
    '(AW) South Hidden 1 - Gold Chest': ['AncientWoods_SouthHidden1_East', 'AncientWoods_SouthHidden1_West'],
    '(BC) North Fork - Cape Chest': ['BlueCave_NorthFork_Lower', 'BlueCave_NorthFork_Upper', 'BlueCave_NorthFork_West'],
    '(FW) Waters 1 - Silver Chest': ['ForgottenWorld_Waters1_Lower', 'ForgottenWorld_Waters1_Middle', 'ForgottenWorld_Waters1_Upper'],
    '(HB) East 2 - Shell Chest': ['HorizonBeach_East2_Lower', 'HorizonBeach_East2_Middle', 'HorizonBeach_East2_Middle_Ledge', 'HorizonBeach_East2_Upper'],
    '(MC) South 4 - Needle Chest': ['MagmaChamber_South4_Lower', 'MagmaChamber_South4_Upper'],
    '(SNP) East 4 - Corn Chest': ['SnowyPeaks_East4_Lower', 'SnowyPeaks_East4_Middle', 'SnowyPeaks_East4_Upper'],
    '(SNP) Sun Palace Entrance - Verdant Gem Chest': ['SnowyPeaks_SunPalaceEntrance', 'SnowyPeaks_SunPalaceEntrance_Access'],
}

# Chests only reachable after the final boss: they need the goal and are
# excluded from holding progression.
after_goal_locations: list[str] = ['(AT) Final - Reward Box Chest']


# Area requirements from the community chest / requirements spreadsheet.
# Entry requirements (locked doors, "required to enter") go on every entrance
# into the area's rooms, so chests and monster encounters there inherit them.
entry_requirements: dict[str, str] = {
    "SnowyPeaks": "DJ & DL",
    "MagmaChamber": "M",
    "Underworld": "ST5",
    "AbandonedTower": "KOP1",
    "BlobBurg": "BK1 & BM3",          # Blob Key + all three Blob monuments
    "ForgottenWorld": "MW",           # entered through a magic wall (the Bard)
}
# "Required for all checks" notes go on the area's chests only: monsters met on
# the way (e.g. Horizon Beach's swimmers) must stay catchable without them.
check_requirements: dict[str, str] = {
    "AncientWoods": "DJ",
    "MagmaChamber": "DJ",
    "SunPalace": "DJ",
    "HorizonBeach": "DJ & S",
    "MysticalWorkshop": "DJ & DLA",
    "AbandonedTower": "DJ",
    "BlobBurg": "DJ",
    "ForgottenWorld": "DJ",
}


def set_rules(world) -> None:
    from . import plugins
    player = world.player
    multiworld = world.multiworld
    entry_rules, check_rules = plugins.area_requirements(world, entry_requirements, check_requirements)

    for region in multiworld.get_regions(player):
        area = region.name.split("_", 1)[0]
        if entry_rules.get(area):
            rule = rf.build_rule(entry_rules[area], player)
            for entrance in region.entrances:
                note_add(entrance, rule, entry_rules[area])
        if check_rules.get(area):
            rule = rf.build_rule(check_rules[area], player)
            for location in region.locations:
                if location.address is not None:
                    note_add(location, rule, check_rules[area])

    existing = {location.name for location in multiworld.get_locations(player)}
    for location_name, logic in location_logic.items():
        if location_name in existing:  # areas can be left out by options
            rf.set_location_rule(multiworld.get_location(location_name, player), player, logic)

    # NPC gifts.
    from .gifts import GIFTS
    from .champions import CHAMPIONS, CHAMPION_EVENT
    from .monster_logic import monster_item_name
    region_names = {region.name for region in multiworld.get_regions(player)}
    champion_room = dict((champion, room) for room, champion in CHAMPIONS)
    for _lid, name, _region, _room, _action, _item, _qty, spec in GIFTS:
        if name not in existing:
            continue
        location = multiworld.get_location(name, player)
        if spec.get("logic"):
            note_add(location, rf.build_rule(spec["logic"], player), spec["logic"])
        for item, count in spec.get("items", []):
            note_add(location, lambda state, item=item, count=count: state.has(item, player, count),
                     {"has": item, "n": count})
        if spec.get("champions"):
            note_add(location, lambda state, n=spec["champions"]: state.has(CHAMPION_EVENT, player, n),
                     {"has": CHAMPION_EVENT, "n": spec["champions"]})
        rooms = list(spec.get("reach", []))
        if spec.get("champion"):
            rooms.append(champion_room[spec["champion"]])
        for room in rooms:
            targets = [r for r in region_names if r == room or r.startswith(room + "_")]
            assert targets, f"gift {name}: no region for {room}"
            note_add(location, lambda state, targets=targets: any(state.can_reach_region(t, player) for t in targets),
                     {"reach": sorted(targets)})
        for monster in spec.get("monsters", []):
            note_add(location, lambda state, m=monster_item_name(monster): state.has(m, player),
                     {"has": monster_item_name(monster), "n": 1})
        if spec.get("excluded"):
            from BaseClasses import LocationProgressType
            location.progress_type = LocationProgressType.EXCLUDED

    # Community sheet requirements on top (stricter only).
    for location_name, logic in sheet_logic.items():
        if location_name in existing:
            note_add(multiworld.get_location(location_name, player), rf.build_rule(logic, player), logic)

    for location_name, parts in room_wide_locations.items():
        if location_name in existing:
            note_add(multiworld.get_location(location_name, player),
                     lambda state, parts=parts: all(state.can_reach_region(p, player) for p in parts),
                     {"reach_all": list(parts)})

    from BaseClasses import LocationProgressType
    for location_name in after_goal_locations:
        if location_name in existing:
            location = multiworld.get_location(location_name, player)
            note_add(location, lambda state: state.has("Victory", player), {"has": "Victory", "n": 1})
            location.progress_type = LocationProgressType.EXCLUDED