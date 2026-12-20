import logging
import time
import typing
import uuid
from typing import TextIO

from BaseClasses import MultiWorld, Tutorial
from entrance_rando import ERPlacementState
from .locations.menu import hp_bar_location
from .locations.tower import talking_candy_location
from worlds.AutoWorld import WebWorld, World
from .component import setup_candy_box_2_component
from .expected_client_version import EXPECTED_CLIENT_VERSION
from .items import CandyBox2Item, CandyBox2ItemName, filler_items, items, item_groups, create_items
from .locations import locations
from .options import CandyBox2Options, candy_box_2_options_groups, CandyBox2ResolvedOptions
from .regions import connect_entrances, create_regions
from .rooms import entrance_friendly_names
from .goal_condition import GoalCondition
from .rules_package import CandyBox2RulesPackage, generate_rules_package, generate_rules_package_goal_rule
from .generation_diagnostics import CandyBox2Warning, CandyBox2UnstableApworldWarning, CandyBox2NoGoalConditionWarning


class CandyBox2WebWorld(WebWorld):
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Candy Box 2 for MultiworldGG.",
            "English",
            "guide_en.md",
            "guide/en",
            ["Victor Tran"],
        )
    ]

    location_descriptions = {location.name: location.description for location in locations}
    option_groups = candy_box_2_options_groups
    bug_report_page = "https://github.com/vicr123/candy-box-2/issues"


class CandyBox2World(World):
    """Candy Box 2 is a text-based browser RPG that features beautiful ASCII art"""

    game = "Candy Box 2"
    web = CandyBox2WebWorld()
    base_id = 1
    location_name_to_id = {location.name: location.id for location in locations}
    item_name_to_id = {name.value: data.code for name, data in items.items() if data.code is not None}
    item_name_groups = item_groups
    options_dataclass = CandyBox2Options
    options: CandyBox2Options
    topology_present = True

    ut_can_gen_without_yaml = True

    resolved_options: CandyBox2ResolvedOptions

    entrance_randomisation: ERPlacementState = None
    original_entrances: list[tuple[str, str]]
    calculated_entrances: list[tuple[str, str]]

    generation_start: float | int = 0
    warnings: list[CandyBox2Warning] = []

    rules_package: CandyBox2RulesPackage = generate_rules_package()

    def __init__(self, multiworld, player):
        super().__init__(multiworld, player)
        self.original_entrances: list[tuple[str, str]] = []
        self.calculated_entrances: list[tuple[str, str]] = []

    @staticmethod
    def stage_generate_early(multiworld: MultiWorld):
        CandyBox2World.generation_start = time.monotonic()
        logging.info(f"Candy Box 2: Client Version: {EXPECTED_CLIENT_VERSION}")
        if EXPECTED_CLIENT_VERSION.endswith("+"):
            warning = CandyBox2UnstableApworldWarning()
            warning.issue_warning()
            CandyBox2World.warnings += [warning]

    def is_ut_regen(self):
        return hasattr(self.multiworld, "re_gen_passthrough")

    def generate_early(self) -> None:
        self.resolved_options = CandyBox2ResolvedOptions.from_slot_data(self.multiworld.re_gen_passthrough["Candy Box 2"]["genOptions"]) \
            if self.is_ut_regen() \
            else CandyBox2ResolvedOptions.from_options(self.options)

        if GoalCondition.PLAY_STONES in self.goal_conditions() and self.options.goal_play_stones.value == False:
            warning = CandyBox2NoGoalConditionWarning(self)
            warning.issue_warning()
            CandyBox2World.warnings += [warning]

    def create_regions(self) -> None:
        return create_regions(self)

    def create_item(self, name: str) -> CandyBox2Item:
        data = items[name]
        return CandyBox2Item(name, data.classification, data.code, self.player)

    def create_items(self):
        return create_items(self)

    def get_filler_item_name(self) -> str:
        return self.random.choice(filler_items)

    def connect_entrances(self) -> None:
        self.calculated_entrances = connect_entrances(self)

    def goal_conditions(self) -> list[GoalCondition]:
        goal_conditions = []
        if self.resolved_options.goal_play_stones:
            goal_conditions += [GoalCondition.PLAY_STONES]
        if self.resolved_options.goal_die_to_castle_trap_room:
            goal_conditions += [GoalCondition.DIE_TO_CASTLE_TRAP_ROOM]
        if self.resolved_options.goal_swim:
            goal_conditions += [GoalCondition.SWIM_3000_METERS]

        if len(goal_conditions) == 0:
            # Fallback goal condition
            goal_conditions += [GoalCondition.PLAY_STONES]

        return goal_conditions

    def fill_slot_data(self) -> dict[str, typing.Any]:
        return {
            "uuid": str(uuid.uuid4()),
            "entranceInformation": self.calculated_entrances,
            "deathLink": self.options.death_link.value,
            "energyLink": self.options.energy_link.value,
            "gifting": self.options.gifting.value,
            "expectedClientVersion": EXPECTED_CLIENT_VERSION,
            "multiX": self.options.x_potion_brewing.value,
            "enableComputer": self.options.enable_computer.value,
            "scouting": self.options.scouting.value,
            "multipliers": {
                "candies": self.options.candy_production_multiplier.value,
                "candyDrops": self.options.candy_drop_multiplier.value,
                "lollipops": self.options.lollipop_production_multiplier.value,
            },
            "prices": {
                "candyMerchantHat": self.options.candy_merchant_hat_price.value * 1000,
                "sorceressHat": self.options.sorceress_hat_price.value * 1000,
            },
            "health": {"teapot": self.options.teapot_hp.value},
            "defaults": {
                "weapon": self.options.starting_weapon.value,
                "grimoires": self.options.grimoires.value,
            },
            "goalConditions": [condition.name for condition in self.goal_conditions()],
            "genOptions": self.resolved_options.write_slot_data()
        }


    @staticmethod
    def stage_write_spoiler_end(multiworld: MultiWorld, spoiler_handle: TextIO):
        # Only repeat the warnings if some time has passed
        if time.monotonic() - CandyBox2World.generation_start > 10:
            if len(CandyBox2World.warnings) > 0:
                logging.warning("Generation warnings for Candy Box 2:")

                CandyBox2World.warnings.sort()
                for warning in CandyBox2World.warnings:
                    warning.issue_warning()

        CandyBox2World.warnings.clear()

    def set_rules(self) -> None:
        self.set_completion_rule(generate_rules_package_goal_rule(self))
        self.multiworld.early_items[self.player][CandyBox2ItemName.PROGRESSIVE_WORLD_MAP.value] = 1
        self.rules_package.apply_location_rules(self, self.player)

    def write_spoiler(self, spoiler_handle: TextIO) -> None:
        spoiler_handle.write(f"\nCandy Box 2 Entrance randomisation for {self.player_name}:\n")
        slot_data = self.fill_slot_data()
        for entrance in slot_data.get("entranceInformation", []):
            spoiler_handle.write(f"{entrance_friendly_names[entrance[0]]} -> {entrance_friendly_names[entrance[1]]}\n")

    def generate_basic(self) -> None:
        if not self.resolved_options.should_randomize_hp_bar:
            self.get_location(hp_bar_location.name).place_locked_item(
                self.create_item(CandyBox2ItemName.HP_BAR)
            )
        if GoalCondition.PLAY_STONES in self.goal_conditions():
            self.get_location(talking_candy_location.name).place_locked_item(
                self.create_item(CandyBox2ItemName.TALKING_CANDY)
            )

    def extend_hint_information(self, hint_data: dict[int, dict[int, str]]):
        er_hint_data = {}

        for entrance, destination in self.calculated_entrances:
            region = self.get_region(entrance_friendly_names[destination])
            for location in region.locations:
                er_hint_data[location.address] = entrance_friendly_names[entrance]

        hint_data[self.player] = er_hint_data

    def raise_error(self, error: str, error_type: type[Exception] = Exception):
        raise error_type(f"[Candy Box 2 ({EXPECTED_CLIENT_VERSION})] {self.player_name}: {error}")


setup_candy_box_2_component()
