from dataclasses import make_dataclass
from typing import Any, Dict, List

from BaseClasses import ItemClassification, Tutorial
from Options import OptionGroup
from worlds.AutoWorld import World, WebWorld

from .items import MonsterSanctuaryItem, item_table, item_name_to_id, item_name_groups
from .locations import MonsterSanctuaryLocation, location_table
from .monster_logic import (EGG_ITEMS, area_regions, build_champion_map, build_monster_map, monster_item_name, monster_locations,
                            monster_rooms, pick_starters, scene_regions)
from .gifts import GIFTS
from .champions import BLOB_MONUMENTS, CHAMPION_EVENT, CHAMPIONS, MONUMENT_EVENT
from .options import DisabledPlugins, Goal, MonsterSanctuaryOptions, RandomizeMonstersType, option_groups
from .regions import create_regions as build_regions
from .shortcuts import SHORTCUT_EVENTS
from .rules import rf, set_rules as apply_rules
from .logic_export import export as export_logic, note_set, note_add
from . import plugins as msplugins
from . import ability_locks


_item_by_name = {item.name: item for item in item_table + ability_locks.ITEM_DEFS}
item_name_to_id = dict(item_name_to_id)
item_name_to_id.update({item.name: item.id for item in ability_locks.ITEM_DEFS})
_location_ids = {location.name: location.id for location in location_table}
_location_ids.update({gift[1]: gift[0] for gift in GIFTS})

# Plugins (.mspl files in the msplugins folder next to the apworld) are read
# now, so the items, locations and options they add are part of the world.
msplugins.load_plugins(dict(item_name_to_id), _location_ids)
msplugins.register_tokens(rf)
# Option classes copy valid_keys into _valid_keys when they are created.
DisabledPlugins.valid_keys = DisabledPlugins._valid_keys = frozenset(p.id for p in msplugins.LOADED)

_plugin_items = {item.name: item for p in msplugins.LOADED for item in p.items}
_plugin_options = [(name, option) for p in msplugins.LOADED for name, option in p.options.items()]
_options_class = (make_dataclass("MonsterSanctuaryPluginOptions", _plugin_options, bases=(MonsterSanctuaryOptions,))
                  if _plugin_options else MonsterSanctuaryOptions)
_option_groups = list(option_groups) + [OptionGroup("Plugins", [DisabledPlugins])] + [
    OptionGroup(f"Plugin: {p.name}", list(p.options.values())) for p in msplugins.LOADED if p.options]
_item_groups = {name: set(items) for name, items in item_name_groups.items()}
_item_groups["Ability Unlocks"] = set(ability_locks.ITEM_NAMES)
for _plugin in msplugins.LOADED:
    for _item in _plugin.items:
        for _group in _item.data.get("groups", []):
            _item_groups.setdefault(_group, set()).add(_item.name)


class MonsterSanctuaryWebWorld(WebWorld):
    theme = "grass"
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Monster Sanctuary for MultiworldGG multiworld games.",
            "English",
            "setup_en.md",
            "setup/en",
            ["OnlyLeafeon", "MuratDevelopment"],
        )
    ]


class MonsterSanctuaryWorld(World):
    """
    Monster Sanctuary is a Metroidvania-style monster-taming game. Explore
    Monster Sanctuary, capture and train monsters, and take on the game's
    champions and the Mad Lord.
    """

    game = "Monster Sanctuary"
    web = MonsterSanctuaryWebWorld()
    options_dataclass = _options_class
    options: MonsterSanctuaryOptions
    monster_map: Dict[str, Dict[str, str]]
    champion_map: Dict[str, str]
    location_count: int
    starters: List[str]
    option_groups = _option_groups
    active_plugins: List[msplugins.Plugin]

    location_name_to_id = dict(_location_ids)
    location_name_to_id.update({loc.name: loc.id for p in msplugins.LOADED for loc in p.locations})
    item_name_to_id = dict(item_name_to_id)
    item_name_to_id.update({item.name: item.id for item in _plugin_items.values()})
    item_name_groups = _item_groups

    def generate_early(self) -> None:
        msplugins.choose_active(self)
        msplugins.run_hook(self, "before_generate_early")
        # Obstacle rules (built while regions are created) depend on this.
        rf.lock_mode[self.player] = self.options.ability_lock.value
        # Where every monster appears. Sent to the client in slot data, so the
        # game uses exactly the placement that logic was built on.
        self.monster_map = {}
        if self.options.monrantyp.value != RandomizeMonstersType.option_off:
            self.monster_map = build_monster_map(self.options.monrangrp.value, self.random)
        # Which monster each champion fight uses instead (Randomize Champions).
        self.champion_map = build_champion_map(self.options.champran.value, self.random, self.monster_map)
        self.starters = pick_starters(self.random) if self.options.startran.value else []
        msplugins.run_hook(self, "generate_early")

    def create_item(self, name: str) -> MonsterSanctuaryItem:
        item_def = _item_by_name.get(name) or _plugin_items[name]
        return MonsterSanctuaryItem(item_def.name, item_def.classification, item_def.id, self.player)

    def excluded_areas(self) -> set:
        """Areas whose chests are not locations, from the Include ... options."""
        areas = set()
        if not self.options.underche.value:
            areas.add("Underworld")
        if not self.options.forgeche.value:
            areas.add("ForgottenWorld")
        return areas

    def create_items(self) -> None:
        msplugins.run_hook(self, "before_create_items")
        # "Mad lord and" champions: the Key of Power is given by the client once
        # enough champions are beaten (an event in logic), not found in a chest.
        skipped = {"Key of Power"} if self.options.goal.value == Goal.option_mad_lord_and else set()
        item_pool = []
        for item_def in item_table:
            if item_def.classification == ItemClassification.filler or item_def.name in skipped:
                continue
            for _ in range(msplugins.item_count(self, item_def.name, item_def.count)):
                item_pool.append(self.create_item(item_def.name))
        # Ability Lock unlock items (none when the option is off).
        for name, count in ability_locks.pool_items(self.options.ability_lock.value).items():
            for _ in range(msplugins.item_count(self, name, count)):
                item_pool.append(self.create_item(name))
        for plugin in msplugins.active(self):
            for item_def in plugin.items:
                for _ in range(msplugins.item_count(self, item_def.name, item_def.count)):
                    item_pool.append(self.create_item(item_def.name))
            for name in plugin.start_items:
                self.multiworld.push_precollected(self.create_item(name))

        removed = {name for p in msplugins.active(self) for name in p.removed_items}
        filler_names = [
            item_def.name for item_def in item_table
            if item_def.classification == ItemClassification.filler and item_def.name not in removed
        ]
        remaining = self.location_count - len(item_pool)
        if remaining < 0:
            raise msplugins.PluginError(
                f"plugins put {len(item_pool)} items in the pool for {self.location_count} locations")
        for _ in range(remaining):
            item_pool.append(self.create_item(self.random.choice(filler_names)))

        msplugins.run_hook(self, "create_items", item_pool)
        self.multiworld.itempool += item_pool

    def get_filler_item_name(self) -> str:
        removed = {name for p in msplugins.active(self) for name in p.removed_items}
        return self.random.choice([i.name for i in item_table
                                   if i.classification == ItemClassification.filler and i.name not in removed])

    def create_regions(self) -> None:
        msplugins.run_hook(self, "before_create_regions")
        regions = build_regions(self)
        excluded = self.excluded_areas()
        removed = msplugins.removed_locations(self)
        self.location_count = 0
        for location_def in location_table:
            if location_def.region.split("_", 1)[0] in excluded or location_def.name in removed:
                continue
            region = regions[location_def.region]
            region.add_locations({location_def.name: location_def.id}, MonsterSanctuaryLocation)
            self.location_count += 1
        msplugins.apply_regions(self, regions)

        # One event per monster, collected once any room where it is met (after
        # randomization) is reachable. Exploration obstacles check for these
        # (see rules.py). Starting familiars are not counted: the player picks
        # one of four, so logic cannot know which. Events are parented to Menu
        # so that reaching *any* of those rooms counts.
        anchor = regions["Menu"]
        regions_of_room = scene_regions(name for name in regions if name != "Menu")
        for monster, rooms in monster_rooms(self.monster_map, self.champion_map).items():
            targets = [region for room in rooms for region in regions_of_room.get(room, [])]
            if not targets:
                continue
            event = MonsterSanctuaryLocation(self.player, f"Meet {monster}", None, anchor)
            note_set(event, lambda state, targets=targets: any(state.can_reach_region(t, self.player) for t in targets),
                     {"reach": sorted(targets)})
            event.place_locked_item(MonsterSanctuaryItem(
                monster_item_name(monster), ItemClassification.progression, None, self.player))
            anchor.locations.append(event)

        # NPC gifts (see gifts.py); left-out areas skip them like their chests.
        for lid, name, region, _room, _action, _item, _qty, _spec in GIFTS:
            if region.split("_", 1)[0] in excluded or name in removed:
                continue
            regions[region].add_locations({name: lid}, MonsterSanctuaryLocation)
            self.location_count += 1

        # Champion fights: one event each, in the fight's room.
        for room, champion in CHAMPIONS:
            targets = regions_of_room.get(room, [])
            assert targets, f"no region for champion room {room}"
            event = MonsterSanctuaryLocation(self.player, f"Defeat {champion}", None, anchor)
            note_set(event, lambda state, targets=targets: any(state.can_reach_region(t, self.player) for t in targets),
                     {"reach": sorted(targets)})
            event.place_locked_item(MonsterSanctuaryItem(CHAMPION_EVENT, ItemClassification.progression, None, self.player))
            anchor.locations.append(event)

        # Blob monuments (need the Blob Key): all three open Blob Burg.
        for room, colour in BLOB_MONUMENTS:
            targets = regions_of_room[room]
            event = MonsterSanctuaryLocation(self.player, f"Activate {colour} Blob Monument", None, anchor)
            note_set(event, lambda state, targets=targets: any(state.can_reach_region(t, self.player) for t in targets),
                     {"reach": sorted(targets)})
            note_add(event, lambda state: state.has("Blob Key", self.player), {"has": "Blob Key", "n": 1})
            event.place_locked_item(MonsterSanctuaryItem(MONUMENT_EVENT, ItemClassification.progression, None, self.player))
            anchor.locations.append(event)

        # The switch room behind the Blue Caves key door raises the platforms
        # in BlueCave_Platforms.
        event = MonsterSanctuaryLocation(self.player, "Blue Caves Switches", None, regions["BlueCave_Switches"])
        event.place_locked_item(MonsterSanctuaryItem("Blue Caves Switches Access", ItemClassification.progression, None, self.player))
        regions["BlueCave_Switches"].locations.append(event)

        # Shortcuts opened from one side, lowered lava (see shortcuts.py).
        placed = set()
        for token, (item, _count, where) in SHORTCUT_EVENTS.items():
            for region_name, logic in where:
                if (item, region_name) in placed:
                    continue  # one door can count for several tokens (Blob Burg)
                placed.add((item, region_name))
                region = regions[region_name]
                event = MonsterSanctuaryLocation(self.player, f"{item} ({region_name})", None, region)
                if logic:
                    rf.set_location_rule(event, self.player, logic)
                event.place_locked_item(MonsterSanctuaryItem(item, ItemClassification.progression, None, self.player))
                region.locations.append(event)

        if self.options.goal.value == Goal.option_mad_lord_and:
            # The client hands over the Key of Power at the champion threshold.
            needed = self.champions_required()
            event = MonsterSanctuaryLocation(self.player, f"Defeat {needed} Champions", None, anchor)
            note_set(event, lambda state: state.has(CHAMPION_EVENT, self.player, needed),
                     {"has": CHAMPION_EVENT, "n": needed})
            event.place_locked_item(MonsterSanctuaryItem("Key of Power", ItemClassification.progression, None, self.player))
            anchor.locations.append(event)

        # Goal: beat the Mad Lord at the top of the Abandoned Tower. Reaching the
        # tower already requires the Key of Power (see regions.py).
        final = regions["AbandonedTower_Final"]
        mad_lord = MonsterSanctuaryLocation(self.player, "Defeat the Mad Lord", None, final)
        mad_lord.place_locked_item(
            MonsterSanctuaryItem("Victory", ItemClassification.progression, None, self.player)
        )
        final.locations.append(mad_lord)
        msplugins.run_hook(self, "create_regions", regions)

    def set_rules(self) -> None:
        msplugins.run_hook(self, "before_set_rules")
        apply_rules(self)
        msplugins.apply_rules(self)
        if self.options.goal.value == Goal.option_all_champions:
            total = len(CHAMPIONS)
            self.multiworld.completion_condition[self.player] = lambda state: state.has(CHAMPION_EVENT, self.player, total)
        else:
            self.multiworld.completion_condition[self.player] = lambda state: state.has("Victory", self.player)
        msplugins.run_hook(self, "set_rules")

    def connect_entrances(self) -> None:
        msplugins.run_hook(self, "before_connect_entrances")
        msplugins.run_hook(self, "connect_entrances")

    def generate_basic(self) -> None:
        msplugins.run_hook(self, "before_generate_basic")
        msplugins.run_hook(self, "generate_basic")

    def pre_fill(self) -> None:
        msplugins.run_hook(self, "before_pre_fill")
        msplugins.run_hook(self, "pre_fill")

    def post_fill(self) -> None:
        msplugins.run_hook(self, "before_post_fill")
        msplugins.run_hook(self, "post_fill")

    def generate_output(self, output_directory: str) -> None:
        msplugins.run_hook(self, "before_generate_output", output_directory)
        msplugins.run_hook(self, "generate_output", output_directory)

    def write_spoiler(self, spoiler_handle) -> None:
        if not self.champion_map:
            return
        spoiler_handle.write(f"\n\nChampions ({self.multiworld.get_player_name(self.player)}):\n")
        vanilla = dict(CHAMPIONS)
        for room, new in sorted(self.champion_map.items()):
            spoiler_handle.write(f"  {room}: {new} (instead of {vanilla[room]})\n")

    def champions_required(self) -> int:
        return min(self.options.champreq.value, len(CHAMPIONS))

    def fill_slot_data(self) -> Dict[str, Any]:
        slot_data = {
            "goal": self.options.goal.value,
            "champreq": self.champions_required(),
            # The champion of each counted fight, as the game names it.
            "champions": [champion for _, champion in CHAMPIONS],
            "startran": self.options.startran.value,
            "monrantyp": self.options.monrantyp.value,
            "monrangrp": self.options.monrangrp.value,
            "underche": self.options.underche.value,
            "forgeche": self.options.forgeche.value,
            "remlore": self.options.remlore.value,
            "scouhint": self.options.scouhint.value,
            "skillran": self.options.skillran.value,
            "eggdrop": self.options.eggdrop.value,
            # Ability Lock: mode, and what each monster needs before it can
            # use its explore ability (only monsters the mode locks).
            "ability_lock": self.options.ability_lock.value,
            "ability_requirements": {
                monster: [[item, n] for item, n in ability_locks.requirements(monster, self.options.ability_lock.value)]
                for monster in ability_locks.MONSTERS
            } if self.options.ability_lock.value else {},
            "death_link": self.options.death_link.value,
            # Area key (room-name prefix) -> {vanilla monster name: replacement}.
            "monster_map": self.monster_map,
            # Monster names to offer in place of the four spectral familiars.
            "starters": self.starters,
            # Where each monster is met (rooms), for the monster journal; and
            # the eggs that are Archipelago items.
            "monster_locations": monster_locations(self.monster_map, self.champion_map),
            # Champion room -> {"from": vanilla champion, "to": champion fought there}.
            "champion_map": {room: {"from": dict(CHAMPIONS)[room], "to": new}
                             for room, new in sorted(self.champion_map.items())},
            "egg_items": dict(EGG_ITEMS),
        }
        # Region graph and rules, for the game's map tracker (see logic_export.py).
        slot_data["logic"] = export_logic(self)
        msplugins.run_hook(self, "before_fill_slot_data", slot_data)
        # Which plugins (and versions) this slot uses, their option values and
        # static data: the game mod checks it has the same plugins.
        msplugins.slot_data(self, slot_data)
        msplugins.run_hook(self, "fill_slot_data", slot_data)
        return slot_data
