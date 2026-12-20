from enum import StrEnum
from typing import TYPE_CHECKING

from BaseClasses import Location
from .bakehouse import bakehouse_locations
from .cave import cave_locations
from .dark_room import dark_room_locations
from .dig_spot import dig_spot_locations
from .egg_room import egg_room_locations
from .lighthouse import lighthouse_locations
from .lollipop_farm import lollipop_farm_locations, lollipop_farm_filler_locations
from .lonely_house import lonely_house_locations
from .menu import menu_locations
from .mountains import mountains_locations
from .quest_bridge import quest_bridge_locations
from .quest_castle_entrance import quest_castle_entrance_locations
from .quest_cellar import quest_cellar_locations
from .quest_desert import quest_desert_locations
from .quest_developer import quest_developer_locations
from .quest_forest import quest_forest_locations
from .quest_giant_nougat_monster import quest_giant_nougat_monster_locations
from .quest_hell import quest_hell_locations
from .quest_ledge import quest_ledge_locations
from .quest_monkey_wizard import quest_monkey_wizard_locations
from .quest_octopus_king import quest_octopus_king_locations
from .quest_teapot import quest_teapot_locations
from .quest_the_hole import quest_the_hole_locations
from .quest_x import quest_x_locations
from .quest_xinopherydon import quest_xinopherydon_locations
from .sea import sea_locations, sea_filler_locations
from .sorceress_hut import sorceress_hut_locations
from .squirrel_tree import squirrel_tree_locations
from .structs import CandyBox2LocationData
from .tower import tower_locations
from .village_fifth_house import village_fifth_house_locations
from .village_forge import village_forge_locations
from .village_shop import village_shop_locations
from .wishing_well import wishing_well_locations
from ..goal_condition import GoalCondition

if TYPE_CHECKING:
    from .. import CandyBox2World


class CandyBox2Location(Location):
    game: str = "Candy Box 2"


locations = [
    *menu_locations,
    *village_shop_locations,
    *village_forge_locations,
    *village_fifth_house_locations,
    *quest_cellar_locations,
    *squirrel_tree_locations,
    *lonely_house_locations,
    *quest_desert_locations,
    *lollipop_farm_locations,
    *wishing_well_locations,
    *mountains_locations,
    *quest_bridge_locations,
    *sorceress_hut_locations,
    *cave_locations,
    *quest_octopus_king_locations,
    *quest_monkey_wizard_locations,
    *dig_spot_locations,
    *lighthouse_locations,
    *sea_locations,
    *quest_forest_locations,
    *quest_the_hole_locations,
    *quest_xinopherydon_locations,
    *quest_ledge_locations,
    *quest_teapot_locations,
    *quest_castle_entrance_locations,
    *egg_room_locations,
    *dark_room_locations,
    *bakehouse_locations,
    *quest_developer_locations,
    *quest_hell_locations,
    *quest_giant_nougat_monster_locations,
    *tower_locations,
    *quest_x_locations
]

filler_locations = [
    location.name for location in [
        *lollipop_farm_filler_locations,
        *sea_filler_locations
    ]
]

def generate_filter_categories():
    lollipop_farm = lollipop_farm_filler_locations.copy()
    the_sea = sea_filler_locations.copy()

    return [
        # Make the lollipop farm more likely
        lollipop_farm,
        lollipop_farm,
        the_sea
    ]

def extra_location_count(world: "CandyBox2World"):
    extras = 0
    extras += world.resolved_options.font_traps

    if world.resolved_options.grimoires == 2:
        # Individual spells add extra locations for each extra spell that can be obtained
        extras += 4

    if GoalCondition.PLAY_STONES not in world.goal_conditions():
        # We don't have the talking candy location, but we still have the item
        extras -= 1

    return extras
