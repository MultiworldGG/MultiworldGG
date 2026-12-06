from typing import Any

from BaseClasses import CollectionState, Location, Region, Tutorial

from Options import OptionGroup
from worlds.AutoWorld import WebWorld, World

from . import options
from .constants.difficulties import EXPERT, LUNATIC
from .items import PseudoregaliaItem, item_groups, item_table
from .logic import player_start_enum, pseudoregalia_data
from .options import PseudoregaliaOptions
from .rules import check_options, create_rules

pseudoregalia_rules = create_rules(pseudoregalia_data)
spawn_point_regions = {player_start_enum[data.player_start]: data.region for data in pseudoregalia_data.spawn_points}


class PseudoregaliaLocation(Location):
    game = "Pseudoregalia"


zones = (
    "Dilapidated Dungeon",
    "Castle Sansa",
    "Sansa Keep",
    "Listless Library",
    "Twilight Theatre",
    "Empty Bailey",
    "The Underbelly",
    "Tower Remains",
    "D S T RT ED M M O   Y",
)


class PseudoregaliaWebWorld(WebWorld):
    setup_en = Tutorial(
        "Setup Guide",
        "A guide for setting up Pseudoregalia to be played in MultiworldGG.",
        "English",
        "setup_en.md",
        "setup/en",
        ["highrow623"]
    )
    tutorials = [setup_en]
    option_groups = [
        OptionGroup("Logic Options", [
            options.LogicLevel,
            options.ObscureLogic,
            options.SpawnPoint,
            options.UltraCap,
        ]),
        OptionGroup("Item Options", [
            options.ProgressiveBreaker,
            options.ProgressiveSlide,
            options.SplitSunGreaves,
            options.SplitClingGem,
            options.StartWithBreaker,
            options.StartWithMap,
        ]),
        OptionGroup("Location Options", [
            options.RandomizeTimeTrials,
            options.RandomizeGoats,
            options.RandomizeChairs,
            options.RandomizeBooks,
            options.RandomizeNotes,
        ]),
    ]


class PseudoregaliaWorld(World):
    """
    Pseudoregalia is a wide-open 3D metroidvania with plenty of cool movement abilities to find and a sprawling
    dream-like castle to explore.
    """

    game = "Pseudoregalia"
    author: str = "LittleMeowMeow, qwint, & highrow623"
    required_client_version = (0, 7, 0)

    item_name_to_id = {name: data.code for name, data in item_table.items() if data.code is not None}
    location_name_to_id = {data.name: data.code for data in pseudoregalia_data.locations if data.code is not None}
    item_name_groups = item_groups

    options_dataclass = PseudoregaliaOptions
    options: PseudoregaliaOptions

    web = PseudoregaliaWebWorld()

    filler = ("Healing", "Magic Power")
    filler_index = 0

    tags: dict[str, int]

    def get_pseudo_item_counts(self, state: CollectionState, item: PseudoregaliaItem) -> dict[str, int]:
        """
        Returns pseudo items to be collected/removed when `item` is collected/removed, based on `state`. Logic works
        correctly if called before `item` is collected but after `item` is removed.
        """
        mapping = pseudoregalia_data.item_mapping.get(item.name)
        if mapping is None:
            return {}

        if isinstance(mapping, str):
            return {mapping: 1}
        elif isinstance(mapping, list):
            index = state.count(item.name, self.player)
            if index < len(mapping):
                return {mapping[index]: 1}
        elif not mapping.first_only or state.count(item.name, self.player) == 0:
            count = mapping.count if mapping.count is not None else 1
            return dict.fromkeys(mapping.names, count)
        return {}

    def create_key_hints(self) -> Any:
        key_hints = [[] for _ in range(5)]
        key_locations = self.multiworld.find_items_in_locations(set(item_groups["major keys"]), self.player, True)
        for location in key_locations:
            if not location.item or not location.item.code or not location.address:
                # guard against optional fields being None
                continue
            # this implementation assumes major key item codes are all in a row starting at 21 and will break if that
            # ever changes
            index = location.item.code - 21
            if index not in range(5):
                # guard against index being out of bounds
                continue
            key_hints[index].append({
                "player": location.player,
                "location": location.address,
            })
        return key_hints

    # world overrides

    def get_filler_item_name(self) -> str:
        filler_item_name = self.filler[self.filler_index]
        self.filler_index = (self.filler_index + 1) % len(self.filler)
        return filler_item_name

    def create_item(self, name: str) -> PseudoregaliaItem:
        data = item_table[name]
        return PseudoregaliaItem(name, data.classification, data.code, self.player)

    def collect(self, state: CollectionState, item: PseudoregaliaItem) -> bool:
        for pseudo_item, count in self.get_pseudo_item_counts(state, item).items():
            state.add_item(pseudo_item, self.player, count)
        return super().collect(state, item)

    def remove(self, state: CollectionState, item: PseudoregaliaItem) -> bool:
        ret = super().remove(state, item)
        for pseudo_item, count in self.get_pseudo_item_counts(state, item).items():
            state.remove_item(pseudo_item, self.player, count)
        return ret

    # generation overrides

    def generate_early(self):
        if self.options.logic_level in (EXPERT, LUNATIC):
            # obscure is forced on for expert/lunatic difficulties
            self.options.obscure_logic.value = 1
        spawn_point = self.options.spawn_point
        if spawn_point == "dungeon_mirror":
            # start_with_breaker is forced on for dungeon start to help with sphere 1 size
            self.options.start_with_breaker.value = 1
        elif spawn_point == "library":
            if not self.options.start_with_breaker and not self.options.randomize_books:
                # start_with_breaker is forced on if otherwise player wouldn't have enough checks
                self.options.start_with_breaker.value = 1

        self.tags = {
            "logic_level": self.options.logic_level.value,
            "old_obscure": int(self.options.obscure_logic),
        }

    def create_regions(self):
        self.origin_region_name = spawn_point_regions[self.options.spawn_point.value]

        for region_data in pseudoregalia_data.regions:
            self.multiworld.regions.append(Region(region_data.name, self.player, self.multiworld))

        locations = sorted(pseudoregalia_data.locations,
                           key=lambda loc_data: zones.index(loc_data.name.split(" - ")[0]))
        for loc_data in locations:
            if not check_options(self.options, loc_data.can_create):
                continue
            region = self.get_region(loc_data.region)
            new_loc = PseudoregaliaLocation(self.player, loc_data.name, loc_data.code, region)
            region.locations.append(new_loc)
            rule = pseudoregalia_rules.location_rules.get(loc_data.name)
            if rule is not None:
                self.set_rule(new_loc, rule)
            if loc_data.event_item:
                new_loc.place_locked_item(self.create_item(loc_data.event_item))

        for region_data in pseudoregalia_data.regions:
            if region_data.exits is None:
                continue
            region = self.get_region(region_data.name)
            for exit_data in region_data.exits:
                exit_region = self.get_region(exit_data.region)
                rule = pseudoregalia_rules.get_entrance_rule(region.name, exit_region.name, exit_data.entrance_name)
                self.create_entrance(region, exit_region, rule, exit_data.entrance_name)

    def create_items(self):
        itempool = []
        for item_name, item_data in item_table.items():
            if not item_data.can_create(self.options) or not item_data.code:
                continue
            precollect = item_data.precollect(self.options)
            for _ in range(precollect):
                self.multiworld.push_precollected(self.create_item(item_name))
            itempool += [self.create_item(item_name) for _ in range(precollect, item_data.frequency)]
        total_locations = len(self.multiworld.get_unfilled_locations(self.player))
        itempool += [self.create_filler() for _ in range(total_locations - len(itempool))]
        self.multiworld.itempool += itempool

    def set_rules(self):
        self.set_completion_rule(pseudoregalia_rules.completion_rule)

    def fill_slot_data(self) -> dict[str, Any]:
        slot_data = {
            "apworld_version": self.world_version,
            "tags": {tag: level for tag, level in self.tags.items() if level},
            "spawn_point": self.options.spawn_point.value,
            "ultra_cap": self.options.ultra_cap.value,
            "progressive_breaker": bool(self.options.progressive_breaker),
            "progressive_slide": bool(self.options.progressive_slide),
            "split_sun_greaves": bool(self.options.split_sun_greaves),
            "split_cling_gem": bool(self.options.split_cling_gem),
            "randomize_time_trials": bool(self.options.randomize_time_trials),
            "randomize_goats": bool(self.options.randomize_goats),
            "randomize_chairs": bool(self.options.randomize_chairs),
            "randomize_books": bool(self.options.randomize_books),
            "randomize_notes": bool(self.options.randomize_notes),
        }
        if self.options.major_key_hints:
            slot_data["key_hints"] = self.create_key_hints()
        return slot_data
