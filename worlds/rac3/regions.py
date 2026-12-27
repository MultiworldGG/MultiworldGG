"""This module provides handling for location regions"""
from enum import Enum
from typing import TYPE_CHECKING

from BaseClasses import Location, Region
from worlds.rac3.constants.data.event import RAC3_EVENT_DATA_TABLE, RAC3EVENTDATA
from worlds.rac3.constants.data.item import weapon_data
from worlds.rac3.constants.data.location import RAC3LOCATIONDATA
from worlds.rac3.constants.event import RAC3EVENT
from worlds.rac3.constants.locations.general import RAC3LOCATION
from worlds.rac3.constants.locations.nanotech import NANOTECH_OPTION_TO_MOD, RAC3NANOTECH
from worlds.rac3.constants.locations.sewers import RAC3SEWER
from worlds.rac3.constants.locations.skillpoints import RAC3SKILLPOINT
from worlds.rac3.constants.locations.tags import RAC3TAG
from worlds.rac3.constants.locations.tbolts import RAC3TBOLT
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.locations.vendors import RAC3VENDORLOCATION
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.constants.player_type import RAC3PLAYERTYPE
from worlds.rac3.constants.region import RAC3REGION, REGIONS_WITH_LOCATIONS
from worlds.rac3.constants.shortcuts import RAC3SHORTCUTS
from worlds.rac3.items import GameItem
from worlds.rac3.locations import get_end_locations, get_region_location_data
from worlds.rac3.rac3options import RaC3Options

if TYPE_CHECKING:
    from worlds.rac3.world import RaC3World

EVENT_DATA_BY_REGION: dict[str, list[RAC3EVENTDATA]] = {}
for event in RAC3_EVENT_DATA_TABLE.values():
    EVENT_DATA_BY_REGION.setdefault(event.REGION, []).append(event)

EVERY_SEWER_CRYSTALS: list[str] = [
    RAC3SEWER.TRADE_1,
    RAC3SEWER.TRADE_2,
    RAC3SEWER.TRADE_3,
    RAC3SEWER.TRADE_4,
    RAC3SEWER.TRADE_5,
    RAC3SEWER.TRADE_6,
    RAC3SEWER.TRADE_7,
    RAC3SEWER.TRADE_8,
    RAC3SEWER.TRADE_9,
    RAC3SEWER.TRADE_10,
    RAC3SEWER.TRADE_11,
    RAC3SEWER.TRADE_12,
    RAC3SEWER.TRADE_13,
    RAC3SEWER.TRADE_14,
    RAC3SEWER.TRADE_15,
    RAC3SEWER.TRADE_16,
    RAC3SEWER.TRADE_17,
    RAC3SEWER.TRADE_18,
    RAC3SEWER.TRADE_19,
    RAC3SEWER.TRADE_20,
    RAC3SEWER.TRADE_21,
    RAC3SEWER.TRADE_22,
    RAC3SEWER.TRADE_23,
    RAC3SEWER.TRADE_24,
    RAC3SEWER.TRADE_25,
    RAC3SEWER.TRADE_26,
    RAC3SEWER.TRADE_27,
    RAC3SEWER.TRADE_28,
    RAC3SEWER.TRADE_29,
    RAC3SEWER.TRADE_30,
    RAC3SEWER.TRADE_31,
    RAC3SEWER.TRADE_32,
    RAC3SEWER.TRADE_33,
    RAC3SEWER.TRADE_34,
    RAC3SEWER.TRADE_35,
    RAC3SEWER.TRADE_36,
    RAC3SEWER.TRADE_37,
    RAC3SEWER.TRADE_38,
    RAC3SEWER.TRADE_39,
    RAC3SEWER.TRADE_40,
    RAC3SEWER.TRADE_41,
    RAC3SEWER.TRADE_42,
    RAC3SEWER.TRADE_43,
    RAC3SEWER.TRADE_44,
    RAC3SEWER.TRADE_45,
    RAC3SEWER.TRADE_46,
    RAC3SEWER.TRADE_47,
    RAC3SEWER.TRADE_48,
    RAC3SEWER.TRADE_49,
    RAC3SEWER.TRADE_50,
    RAC3SEWER.TRADE_51,
    RAC3SEWER.TRADE_52,
    RAC3SEWER.TRADE_53,
    RAC3SEWER.TRADE_54,
    RAC3SEWER.TRADE_55,
    RAC3SEWER.TRADE_56,
    RAC3SEWER.TRADE_57,
    RAC3SEWER.TRADE_58,
    RAC3SEWER.TRADE_59,
    RAC3SEWER.TRADE_60,
    RAC3SEWER.TRADE_61,
    RAC3SEWER.TRADE_62,
    RAC3SEWER.TRADE_63,
    RAC3SEWER.TRADE_64,
    RAC3SEWER.TRADE_65,
    RAC3SEWER.TRADE_66,
    RAC3SEWER.TRADE_67,
    RAC3SEWER.TRADE_68,
    RAC3SEWER.TRADE_69,
    RAC3SEWER.TRADE_70,
    RAC3SEWER.TRADE_71,
    RAC3SEWER.TRADE_72,
    RAC3SEWER.TRADE_73,
    RAC3SEWER.TRADE_74,
    RAC3SEWER.TRADE_75,
    RAC3SEWER.TRADE_76,
    RAC3SEWER.TRADE_77,
    RAC3SEWER.TRADE_78,
    RAC3SEWER.TRADE_79,
    RAC3SEWER.TRADE_80,
    RAC3SEWER.TRADE_81,
    RAC3SEWER.TRADE_82,
    RAC3SEWER.TRADE_83,
    RAC3SEWER.TRADE_84,
    RAC3SEWER.TRADE_85,
    RAC3SEWER.TRADE_86,
    RAC3SEWER.TRADE_87,
    RAC3SEWER.TRADE_88,
    RAC3SEWER.TRADE_89,
    RAC3SEWER.TRADE_90,
    RAC3SEWER.TRADE_91,
    RAC3SEWER.TRADE_92,
    RAC3SEWER.TRADE_93,
    RAC3SEWER.TRADE_94,
    RAC3SEWER.TRADE_95,
    RAC3SEWER.TRADE_96,
    RAC3SEWER.TRADE_97,
    RAC3SEWER.TRADE_98,
    RAC3SEWER.TRADE_99,
    RAC3SEWER.TRADE_100,
    RAC3SEWER.TRADE_101,
    RAC3SKILLPOINT.SEWER_MOTHERLOAD,
]

EVERY_5_SEWER_CRYSTALS: list[str] = [
    RAC3SEWER.TRADE_5,
    RAC3SEWER.TRADE_10,
    RAC3SEWER.TRADE_15,
    RAC3SEWER.TRADE_20,
    RAC3SEWER.TRADE_25,
    RAC3SEWER.TRADE_30,
    RAC3SEWER.TRADE_35,
    RAC3SEWER.TRADE_40,
    RAC3SEWER.TRADE_45,
    RAC3SEWER.TRADE_50,
    RAC3SEWER.TRADE_55,
    RAC3SEWER.TRADE_60,
    RAC3SEWER.TRADE_65,
    RAC3SEWER.TRADE_70,
    RAC3SEWER.TRADE_75,
    RAC3SEWER.TRADE_80,
    RAC3SEWER.TRADE_85,
    RAC3SEWER.TRADE_90,
    RAC3SEWER.TRADE_95,
    RAC3SEWER.TRADE_100,
    RAC3SKILLPOINT.SEWER_MOTHERLOAD,
]

EVERY_10_SEWER_CRYSTALS: list[str] = [
    RAC3SEWER.TRADE_10,
    RAC3SEWER.TRADE_20,
    RAC3SEWER.TRADE_30,
    RAC3SEWER.TRADE_40,
    RAC3SEWER.TRADE_50,
    RAC3SEWER.TRADE_60,
    RAC3SEWER.TRADE_70,
    RAC3SEWER.TRADE_80,
    RAC3SEWER.TRADE_90,
    RAC3SEWER.TRADE_100,
    RAC3SKILLPOINT.SEWER_MOTHERLOAD,
]

EVERY_20_SEWER_CRYSTALS: list[str] = [
    RAC3SEWER.TRADE_20,
    RAC3SEWER.TRADE_40,
    RAC3SEWER.TRADE_60,
    RAC3SEWER.TRADE_80,
    RAC3SEWER.TRADE_100,
    RAC3SKILLPOINT.SEWER_MOTHERLOAD,
]

ANNIHILATION_NATION_1: list[str] = [
    RAC3LOCATION.PHOENIX_GRAND_PRIZE,
    RAC3TBOLT.NATION_CLIFF,
    RAC3SKILLPOINT.NATION_CAMERA,
    RAC3SKILLPOINT.NATION_FLEE,
    RAC3LOCATION.NATION_TYHRRA_GUISE,
    RAC3LOCATION.NATION_GRAND_PRIZE_BOUT,
    RAC3LOCATION.NATION_THE_TERRIBLE_TWO,
    RAC3LOCATION.NATION_ROBOT_RAMPAGE,
    RAC3LOCATION.NATION_TWO_MINUTE_WARNING,
    RAC3LOCATION.NATION_90_SECONDS,
    RAC3LOCATION.NATION_ONSLAUGHT,
    RAC3LOCATION.NATION_WHIP_IT_GOOD,
    RAC3LOCATION.NATION_HYDRA_N_SEEK,
    RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT,
    RAC3LOCATION.NATION_HEAT_STREET,
    RAC3LOCATION.NATION_CRISPY_CRITTER,
    RAC3LOCATION.NATION_PYRO_PLAYGROUND,
    RAC3LOCATION.NATION_SUICIDE_RUN,
]

ANNIHILATION_NATION_2: list[str] = [
    RAC3TBOLT.NATION_CLIFF,
    RAC3SKILLPOINT.NATION_CAMERA,
    RAC3SKILLPOINT.NATION_FLEE,
    # These 3 are doable on the second part of the challenges as well
    RAC3SKILLPOINT.NATION_BASH,
    RAC3LOCATION.NATION_MEET_COURTNEY,
    RAC3LOCATION.NATION_INFOBOT_HOLOSTAR,
    RAC3LOCATION.NATION_NINJA_CHALLENGE,
    RAC3LOCATION.NATION_COUNTING_DUCKS,
    RAC3LOCATION.NATION_CYCLING_WEAPONS,
    RAC3LOCATION.NATION_ONE_HIT_WONDER,
    RAC3LOCATION.NATION_TIME_TO_SUCK,
    RAC3LOCATION.NATION_NAPTIME,
    RAC3LOCATION.NATION_MORE_CYCLING_WEAPONS,
    RAC3LOCATION.NATION_DODGE_THE_TWINS,
    RAC3LOCATION.NATION_CHOP_CHOP,
    RAC3LOCATION.NATION_SLEEP_INDUCER,
    RAC3LOCATION.NATION_THE_OTHER_WHITE_MEAT,
    RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT_II,
    # RAC3LOCATION.NATION_QWARKTASTIC_BATTLE,
    RAC3LOCATION.NATION_BBQ_BOULEVARD,
    RAC3LOCATION.NATION_MAZE_OF_BLAZE,
    RAC3TBOLT.NATION_PLATFORM,
    RAC3LOCATION.NATION_CREMATION_STATION,
    RAC3LOCATION.NATION_THE_ANNIHILATOR,
]

EXTRA_RANGER: list[str] = [
    RAC3LOCATION.TYHRRANOSIS_RANGERS_1,
    RAC3LOCATION.TYHRRANOSIS_RANGERS_2,
    RAC3LOCATION.TYHRRANOSIS_RANGERS_3,
    RAC3LOCATION.TYHRRANOSIS_RANGERS_4,
    RAC3TBOLT.METROPOLIS_RANGERS,
    RAC3LOCATION.METROPOLIS_RANGERS_1,
    RAC3LOCATION.METROPOLIS_RANGERS_2,
    RAC3LOCATION.METROPOLIS_RANGERS_3,
    RAC3LOCATION.METROPOLIS_RANGERS_4,
    RAC3LOCATION.METROPOLIS_RANGERS_5,
    RAC3LOCATION.METROPOLIS_MAP_O_MATIC,
]

VELDIN_WEAPONS: list[str] = [
    RAC3LOCATION.VELDIN_FIRST_RANGER,
    RAC3LOCATION.VELDIN_SECOND_RANGER,
]

SIMPLE_SKILLPOINTS: list[str] = [
    RAC3SKILLPOINT.ARIDIA_HANG_TIME,
    RAC3SKILLPOINT.PHOENIX_VR_TRAINING,
    RAC3SKILLPOINT.PHOENIX_ARMOR,
    RAC3SKILLPOINT.PHOENIX_MONKEY,
    RAC3SKILLPOINT.MARCADIA_REFLECT,
    RAC3SKILLPOINT.DAXX_BUGS,
    RAC3SKILLPOINT.NATION_CAMERA,
    RAC3SKILLPOINT.AQUATOS_SUNKEN,
    RAC3SKILLPOINT.TYHRRANOSIS_SHARPSHOOTER,
    RAC3SKILLPOINT.GEMINI_BELT,
    RAC3SKILLPOINT.BLACKWATER_BASH,
    RAC3SKILLPOINT.KOROS_BREAK,
    RAC3SKILLPOINT.METROPOLIS_GOOD_YEAR,
    RAC3SKILLPOINT.CRASH_SITE_AIM_HIGH,
    RAC3SKILLPOINT.ARIDIA_ZAP,
    RAC3SKILLPOINT.HIDEOUT_DAN,
    RAC3SKILLPOINT.COMMAND_CENTER_GERMS,
]


class GameLocation(Location):
    """Rac3 game location"""
    game = RAC3OPTION.GAME_TITLE_FULL


class SkipLocation(Enum):
    """Indicates how locations should be handled"""
    CREATE = 0
    SKIP = 1
    EVENT = 2


def get_regions() -> set[str]:
    """:return: a set containing the planet names"""
    return {name for name in REGIONS_WITH_LOCATIONS}


# Generation Begins

# generate_early()

def get_nanotech_locations(options: type[RaC3Options]) -> list[str]:
    """
    Get a list of nanotech locations based on the provided options.

    :param options: RaC3Options of current generation
    :return: List of nanotech location names
    """
    all_nanotech: list[str] = [getattr(RAC3NANOTECH, f"LEVEL_{level}") for level in range(11, 201)]
    return [location for location in all_nanotech if not should_skip_nanotech_location(location, options)]


def should_skip_nanotech_location(location: str, options: type[RaC3Options]) -> bool:
    """
    Determine if a nanotech location should be skipped based on options.

    :param location: Nanotech location name, must end with the value
    :param options: RaC3Options of current generation
    :return: True if the location should not be created
    """
    nanotech_level = int(location.split()[-1])
    if options.nanotech_milestones.value == 0:
        return True
    if nanotech_level > 100 and not options.ngplus_start.value:
        return True
    if nanotech_level > options.nanotech_limitation.value:
        return True

    nanotech_step = NANOTECH_OPTION_TO_MOD.get(options.nanotech_milestones.value, 0)
    if not nanotech_step:
        return True

    return nanotech_level % nanotech_step != 0


# Start inventory, local, non-local, and early items are finalised

def create_regions(world: "RaC3World"):
    """
    Creates each region and connects them together

    :param world: RaC3World of current generation
    """
    end_locations = get_end_locations(world)

    # ----- Introduction Sequence -----#
    menu = create_region(world, RAC3REGION.MENU, end_locations)
    veldin = create_region_and_connect(world, RAC3REGION.VELDIN,
                                       f"{RAC3REGION.MENU} -> {RAC3REGION.VELDIN}", menu, end_locations)
    if world.options.shortcuts.value.get(RAC3SHORTCUTS.VELDIN_SKIP, False):
        phoenix = create_region_and_connect(world, RAC3REGION.STARSHIP_PHOENIX,
                                            f"{RAC3REGION.MENU} -> {RAC3REGION.STARSHIP_PHOENIX}", menu, end_locations)
        create_region_and_connect(world, RAC3REGION.FLORANA,
                                  f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.FLORANA}", phoenix, end_locations)
    else:
        florana = create_region_and_connect(world, RAC3REGION.FLORANA,
                                            f"{RAC3REGION.VELDIN} -> {RAC3REGION.FLORANA}", veldin, end_locations)
        phoenix = create_region_and_connect(world, RAC3REGION.STARSHIP_PHOENIX,
                                            f"{RAC3REGION.FLORANA} -> {RAC3REGION.STARSHIP_PHOENIX}", florana,
                                            end_locations)

    # ----- Regions within the game -----#
    create_region_and_connect(world, RAC3REGION.MARCADIA,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.MARCADIA}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.ANNIHILATION_NATION,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ANNIHILATION_NATION}", phoenix,
                              end_locations)
    create_region_and_connect(world, RAC3REGION.AQUATOS,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.AQUATOS}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.TYHRRANOSIS,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.TYHRRANOSIS}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.DAXX,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.DAXX}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.OBANI_GEMINI,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.OBANI_GEMINI}", phoenix, end_locations)
    blackwater = create_region_and_connect(
        world, RAC3REGION.BLACKWATER_CITY,
        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.BLACKWATER_CITY}", phoenix, end_locations)
    holostar = create_region_and_connect(
        world, RAC3REGION.HOLOSTAR_STUDIOS,
        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.HOLOSTAR_STUDIOS}", phoenix, end_locations)
    skidd_cutscene = create_region(world, RAC3REGION.SKIDD_CUTSCENE, end_locations)
    blackwater.connect(skidd_cutscene, f"{RAC3REGION.BLACKWATER_CITY} -> {RAC3REGION.SKIDD_CUTSCENE}")
    holostar.connect(skidd_cutscene, f"{RAC3REGION.HOLOSTAR_STUDIOS} -> {RAC3REGION.SKIDD_CUTSCENE}")
    create_region_and_connect(world, RAC3REGION.OBANI_DRACO,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.OBANI_DRACO}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.ZELDRIN_STARPORT,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ZELDRIN_STARPORT}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.METROPOLIS,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.METROPOLIS}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.CRASH_SITE,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.CRASH_SITE}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.ARIDIA,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ARIDIA}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.QWARKS_HIDEOUT,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.QWARKS_HIDEOUT}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.KOROS,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.KOROS}", phoenix, end_locations)
    create_region_and_connect(world, RAC3REGION.COMMAND_CENTER,
                              f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.COMMAND_CENTER}", phoenix, end_locations)

    # Victory Location

    # ----- Connecting everything to Starship Phoenix -----#

    # ----- Dummy regions for weapon upgrade organization -----#

    create_region_and_connect(world, RAC3REGION.NANOTECH,
                              f"{RAC3REGION.MENU} -> {RAC3REGION.NANOTECH}", menu, end_locations)

    create_region_and_connect(world, RAC3REGION.UPGRADES,
                              f"{RAC3REGION.MENU} -> {RAC3REGION.UPGRADES}", menu, end_locations)

    # New Game Plus

    create_region_and_connect(world, RAC3REGION.NGPLUS, f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.NGPLUS}",
                              phoenix, end_locations)

    missing_regions = []
    regions_missing = []
    region_dict = world.multiworld.regions.region_cache[world.player]
    for name in REGIONS_WITH_LOCATIONS:
        if name not in region_dict.keys():
            missing_regions.append(name)
    for name, region in region_dict.items():
        if name not in REGIONS_WITH_LOCATIONS and len(region.locations):
            regions_missing.append(name)
    if missing_regions and regions_missing:
        assert False, (f"Regions: {missing_regions} were declared but not created\nRegions: {regions_missing} were "
                       f"created but not declared.")
    assert missing_regions == [], f"Regions: {missing_regions} were declared but not created."
    assert regions_missing == [], f"Regions: {regions_missing} were created but not declared."


def create_region(world: "RaC3World", name: str, end_locations: set[str]) -> Region:
    """
    Create a new Region object already populated with its locations

    :param world: RaC3World of current generation
    :param name: Name of the region to be created
    :param end_locations: Post-goal location names for this player
    :return: Region object of newly created region
    """
    reg = Region(name, world.player, world.multiworld)
    options = world.options
    restrict_weapon_placement = name in end_locations
    for key, data in get_region_location_data(name):
        match should_skip_location(data, options):
            case SkipLocation.CREATE:
                location = GameLocation(world.player, key, data.AP_CODE, reg)
                if restrict_weapon_placement:
                    location.item_rule = lambda item: item.name not in weapon_data.keys()
                reg.locations.append(location)
            case SkipLocation.SKIP:
                continue
            case SkipLocation.EVENT:
                split: int = key.find(":") + 1
                reg.add_event(key, key[split:], lambda _: True, GameLocation, GameItem, False)
    for data in EVENT_DATA_BY_REGION.get(name, ()):
        if data.NAME == RAC3EVENT.PHOENIX_MUSEUM[0] and not options.ngplus_items.value:
            continue
        reg.add_event(data.EVENT[0], data.EVENT[1], lambda _: True, GameLocation, GameItem, False)

    world.multiworld.regions.append(reg)
    return reg


def create_region_and_connect(world: "RaC3World", name: str, entrance_name: str, connected_region: Region,
                              end_locations: set[str]) -> Region:
    """
    Create a new Region, connected to a given region, already populated with its item locations

    :param world: RaC3World of current generation
    :param name: Name of the region to be created
    :param entrance_name: Name of the connection linking the two regions
    :param connected_region: Region object to connect the new region to
    :param end_locations: Post-goal location names for this player
    :return: Region object of newly created region
    """
    reg = create_region(world, name, end_locations)
    connected_region.connect(reg, entrance_name)
    return reg


def should_skip_location(data: RAC3LOCATIONDATA, options: type[RaC3Options]) -> Enum:
    """
    Return False if the location should be skipped based on options.

    :param data: RAC3LOCATIONDATA of the location to be checked
    :param options: RaC3Options of current generation
    :return: 0 for creating a location, 1 for no location creation, 2 for a tracking event location
    """

    def should_skip_skill_master() -> bool:
        """
        Determine if the skill master trophy location should be skipped based on options.

        :return: True if the location should not be created
        """
        if options.skill_points.value < 2:
            return True
        if options.skill_points.value == 3 and len(options.skill_points_pick_and_mix.value) != 30:
            return True
        if options.sewer_limitation.value < 100:
            return True
        if options.vidcomics.value == 0:
            return True
        if options.vr_challenges.value == 0:
            return True
        if options.armor_vendor.value == 0:
            return True
        if options.arena.value < 3:
            return True
        if options.rangers.value == 0 or options.rangers.value == 2:
            return True
        return False

    if RAC3TAG.MEGA_WEAPON_VENDOR in data.TAGS:
        if not options.ngplus_vendors.value:
            return SkipLocation.SKIP
        if (data.NAME == RAC3VENDORLOCATION.NGPLUS_MEGA_TESLA_BARRIER
                and options.one_hp_challenge.value.get(RAC3PLAYERTYPE.RATCHET, False)):
            return SkipLocation.SKIP

    for tag in sorted(data.TAGS):
        match tag:
            case RAC3TAG.NOT_IMPLEMENTED:  # Skip all locations not yet implemented
                return SkipLocation.SKIP
            case RAC3TAG.WEAPON_LEVEL:
                if options.ngplus_items.value == 0 and (
                    "RY3N0" in data.NAME or "V6" in data.NAME or "V7" in data.NAME or "V8" in data.NAME):
                    return SkipLocation.SKIP  # Skip all weapon level locations that are V6 or higher if NG+ items
                    # are disabled
                if all(key not in data.NAME for key in options.weapon_level_locations.value):
                    return SkipLocation.EVENT  # Skip weapon level location if all levels chosen by the player do not
                    # match
                if options.one_hp_challenge.value.get(RAC3PLAYERTYPE.RATCHET, False) and "Shield Charger" in data.NAME:
                    return SkipLocation.EVENT  # Skip Shield Charger level locations in One HP Challenge
            case RAC3TAG.VIDCOMIC:
                if options.vidcomics.value == 0:
                    if RAC3TAG.SKILLPOINT in data.TAGS or RAC3TAG.T_BOLT in data.TAGS:
                        return SkipLocation.EVENT  # Vanilla pickups still count toward goals and trophies.
                    return SkipLocation.SKIP
            case RAC3TAG.VIDCOMIC_HEALTH_UPGRADE:
                if options.vidcomic_health_upgrades.value == 0:
                    return SkipLocation.SKIP  # Skips vidcomic health upgrade locations if vidcomic_health_upgrade
                    # option is disabled
            case RAC3TAG.TROPHY:
                if not options.trophies.value:  # Skip trophy locations if trophies are disabled
                    return SkipLocation.EVENT
            case RAC3TAG.LONG_TROPHY:
                if data.NAME == RAC3TROPHY.PHOENIX_OMEGA_ARSENAL and not options.ngplus_items.value:
                    return SkipLocation.SKIP
                if options.trophies.value < 2:  # Skip long term trophies if not set to every trophy
                    return SkipLocation.EVENT
                if should_skip_skill_master() and data.NAME == RAC3TROPHY.PHOENIX_SKILL_MASTER:
                    return SkipLocation.EVENT
                if options.ngplus_start.value < 1:
                    if data.NAME == RAC3TROPHY.PHOENIX_NANO_FINDER or data.NAME == RAC3TROPHY.PHOENIX_OMEGA_ARSENAL:
                        return SkipLocation.EVENT  # Skip Phoenix Nano Master and Omega Arsenal trophies if NG+
                        # start is not enabled
                if options.ngplus_start.value > 0:
                    if data.NAME == RAC3TROPHY.PHOENIX_NANO_FINDER and options.nanotech_limitation.value < 200:
                        return SkipLocation.EVENT  # Skip Phoenix Nano Master trophy if nanotech limitation is not
                        # set to include
                        # level 200
            case RAC3TAG.SKILLPOINT:
                if options.skill_points.value == 0:
                    return SkipLocation.EVENT  # Skips skill points when disabled
                if options.skill_points.value == 1 and data.NAME not in SIMPLE_SKILLPOINTS:
                    return SkipLocation.EVENT  # Skips harder skill points
                if (options.skill_points.value == 3
                    and all(key not in data.NAME for key in options.skill_points_pick_and_mix.value)):
                    return SkipLocation.EVENT  # Skip skill point location if it's not in the player's selected pool
            case RAC3TAG.T_BOLT:
                if options.titanium_bolts.value == 0:
                    return SkipLocation.EVENT  # Skip titanium bolt locations if titanium bolt option is disabled
            case RAC3TAG.NANOTECH:
                if should_skip_nanotech_location(data.NAME, options):
                    return SkipLocation.EVENT  # Skip nanotech milestones outside the selected interval or NG+ range
            case RAC3TAG.RANGERS:
                if options.rangers.value == 0:
                    return SkipLocation.EVENT  # Skips ranger missions locations if rangers option is none
                if options.rangers.value == 1 and data.NAME in EXTRA_RANGER:
                    return SkipLocation.EVENT  # Skips optional ranger missions locations if set to story_missions
                if options.rangers.value == 2 and data.NAME not in EXTRA_RANGER:
                    return SkipLocation.EVENT  # Skips story ranger missions locations if set to optional_missions
            case RAC3TAG.ARENA:
                if options.arena.value == 0:
                    return SkipLocation.EVENT  # Skips arena challenges locations if arena option is none
                if options.arena.value == 1 and data.NAME not in ANNIHILATION_NATION_1:
                    return SkipLocation.EVENT  # Skips AN2 challenge locations if arena option is set to first_only
                if options.arena.value == 2 and data.NAME not in ANNIHILATION_NATION_2:
                    return SkipLocation.EVENT  # Skips AN1 challenge locations if arena option is set to second_only
                if options.goal_qwark == 0 and data.NAME == RAC3LOCATION.NATION_QWARKTASTIC_BATTLE:
                    return SkipLocation.EVENT  # Skip Qwarktastic Battle if Qwarktastic is not a goal condition
            case RAC3TAG.VR:
                if options.vr_challenges.value == 0:
                    return SkipLocation.EVENT  # Skips vr challenges locations if vr_challenges option is disabled
            case RAC3TAG.SEWER:
                if (data.NAME in EVERY_SEWER_CRYSTALS[options.sewer_limitation.value::]
                    and not (data.NAME == RAC3SKILLPOINT.SEWER_MOTHERLOAD and options.sewer_limitation.value >= 100)):
                    return SkipLocation.EVENT  # Place sewer crystal amount specified in sewer_limitations
                if options.sewer_crystals.value == 0:
                    return SkipLocation.EVENT  # Skip sewer crystal locations if sewer crystals option is disabled
                if options.sewer_crystals.value == 1 and data.NAME not in EVERY_20_SEWER_CRYSTALS:
                    return SkipLocation.EVENT  # Skip sewer crystal locations that are not in every 20
                if options.sewer_crystals.value == 2 and data.NAME not in EVERY_10_SEWER_CRYSTALS:
                    return SkipLocation.EVENT  # Skip sewer crystal locations that are not in every 10
                if options.sewer_crystals.value == 3 and data.NAME not in EVERY_5_SEWER_CRYSTALS:
                    return SkipLocation.EVENT  # Skip sewer crystal locations that are not in every 5
            case RAC3TAG.WEAPONS:
                if options.weapon_vendors.value == 0 and data.NAME not in VELDIN_WEAPONS:
                    return SkipLocation.EVENT  # Skips every weapon vendor checks except the Veldin ones
            case RAC3TAG.NGPLUS:
                if options.ngplus_vendors.value == 0:
                    return SkipLocation.EVENT  # Skips any NG+ items
            case RAC3TAG.SHIP:
                if options.ship_vendor.value == 0:
                    return SkipLocation.EVENT  # Skip all ship upgrade locations if ship upgrades are disabled
            case RAC3TAG.ARMOR:
                if options.armor_vendor.value == 0:
                    return SkipLocation.EVENT  # Skip all armor upgrade locations if armor upgrades are disabled
            case RAC3TAG.GOAL:
                # Todo: handle goal events in command center
                if options.lock_command_center.value == 0 and (options.goal_bio.value or options.goal_nef.value):
                    return SkipLocation.EVENT  # Skip if command center infobot isn't locked, and the location won't
                    # be the goal
            # Add more conditions here if needed in the future
    return SkipLocation.CREATE


# place_starting_items()
# create_items()
# set_rules()
# Generation continues...
