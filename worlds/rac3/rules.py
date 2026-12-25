"""This module contains the logic implementation for RAC3"""
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

from BaseClasses import CollectionState
from rule_builder.field_resolvers import FromOption
from rule_builder.options import OptionFilter
from rule_builder.rules import (And, CanReachLocation, CanReachRegion, Filtered, Has, HasAll, HasAllCounts, HasAny,
                                HasFromList, HasFromListUnique, Or, Rule, True_)
from worlds.rac3.constants.data.item import infobot_data, NAME_TO_PROG_DICT
from worlds.rac3.constants.data.region import INFOBOTS_FROM_PLANET
from worlds.rac3.constants.event import RAC3EVENT
from worlds.rac3.constants.items import MEGA_WEAPON_UPGRADES, RAC3ITEM
from worlds.rac3.constants.locations.general import RAC3LOCATION, RANGER_MISSION_CHAINS
from worlds.rac3.constants.locations.nanotech import RAC3NANOTECH
from worlds.rac3.constants.locations.sewers import RAC3SEWER
from worlds.rac3.constants.locations.skillpoints import RAC3SKILLPOINT
from worlds.rac3.constants.locations.tags import RAC3TAG
from worlds.rac3.constants.locations.tbolts import RAC3TBOLT
from worlds.rac3.constants.locations.trophies import RAC3TROPHY
from worlds.rac3.constants.locations.vendors import RAC3VENDORLOCATION
from worlds.rac3.constants.locations.weapon_levels import RAC3WEAPONLEVEL
from worlds.rac3.constants.options import RAC3OPTION
from worlds.rac3.constants.player_type import RAC3PLAYERTYPE
from worlds.rac3.constants.region import RAC3REGION
from worlds.rac3.constants.shortcuts import RAC3SHORTCUTS
from worlds.rac3.locations import get_completion_location_names, get_goal_planet_events, location_groups
from worlds.rac3.options.goal_bio_options import GoalBio
from worlds.rac3.options.goal_boss_gears_options import GoalBossGears
from worlds.rac3.options.goal_boss_klunk_options import GoalBossKlunk
from worlds.rac3.options.goal_boss_noid_options import GoalBossNoid
from worlds.rac3.options.goal_boss_qwark_options import GoalBossQwark
from worlds.rac3.options.goal_boss_scorpio_options import GoalBossScorpio
from worlds.rac3.options.goal_boss_talos_options import GoalBossTalos
from worlds.rac3.options.goal_boss_two_options import GoalBossTwo
from worlds.rac3.options.goal_boss_warship_options import GoalBossWarship
from worlds.rac3.options.goal_crystal_options import GoalCrystal
from worlds.rac3.options.goal_museum_options import GoalMuseum
from worlds.rac3.options.goal_nef_options import GoalNef
from worlds.rac3.options.goal_planets_options import GoalPlanets
from worlds.rac3.options.goal_qwark_options import GoalQwark
from worlds.rac3.options.goal_tbolts_options import GoalTbolts
from worlds.rac3.options.ngplus_start_options import NGPlusStart
from worlds.rac3.options.prog_weapons_options import ProgressiveWeapons
from worlds.rac3.options.prog_wrench_options import ProgressiveWrench
from worlds.rac3.options.titanium_bolts_options import TitaniumBolts

if TYPE_CHECKING:
    from worlds.rac3.world import RaC3World

PROGRESSIVE_WEAPONS = (OptionFilter(ProgressiveWeapons, ProgressiveWeapons.option_disable, operator="ne"),)
NON_PROGRESSIVE_WEAPONS = (OptionFilter(ProgressiveWeapons, ProgressiveWeapons.option_disable),)
PROGRESSIVE_WRENCH = (OptionFilter(ProgressiveWrench, ProgressiveWrench.option_true),)
VANILLA_TITANIUM_BOLTS = (OptionFilter(TitaniumBolts, TitaniumBolts.option_false),)
NATION_INFOBOTS = INFOBOTS_FROM_PLANET[RAC3REGION.ANNIHILATION_NATION]
OTHER_PLANET_INFOBOTS = tuple(infobot for infobot in infobot_data if infobot not in NATION_INFOBOTS)
RANGER_TROPHY_MISSIONS = (
    RAC3LOCATION.VELDIN_SAVE_VELDIN,
    *(mission for missions in RANGER_MISSION_CHAINS for mission in missions),
)
NATION_GAUNTLET_MOVEMENT = HasAny(
    RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
)


@dataclass
class ReachableLocations(Rule["RaC3World"], game=RAC3OPTION.GAME_TITLE_FULL):
    """Count reachable checks and events, including the ones created from disabled locations."""

    location_names: tuple[str, ...]
    count: int

    def _instantiate(self, world: "RaC3World") -> Rule.Resolved:
        if self.count <= 0:
            return True_().resolve(world)
        regions = set()
        for name in self.location_names:
            region = world.get_location(name).parent_region
            if region is not None:
                regions.add(region.name)
        return self.Resolved(tuple(self.location_names), tuple(sorted(regions)), self.count, player=world.player)

    class Resolved(Rule.Resolved):
        location_names: tuple[str, ...]
        region_names: tuple[str, ...]
        count: int

        def _evaluate(self, state: CollectionState) -> bool:
            required = self.count
            allowed_unreachable = len(self.location_names) - required
            if allowed_unreachable < 0:
                return False
            for name in self.location_names:
                if state.can_reach_location(name, self.player):
                    required -= 1
                    if required == 0:
                        return True
                else:
                    allowed_unreachable -= 1
                    if allowed_unreachable < 0:
                        return False
            return False

        def location_dependencies(self) -> dict[str, set[int]]:
            return {name: {id(self)} for name in self.location_names}

        def region_dependencies(self) -> dict[str, set[int]]:
            return {name: {id(self)} for name in self.region_names}

        def __str__(self) -> str:
            return f"Reach at least {self.count} of {len(self.location_names)} eligible locations"


def has_infobots(count: int) -> Rule["RaC3World"]:
    """Count unlocked ship destinations, including Annihilation Nation once."""
    nation = HasAny(*NATION_INFOBOTS)
    if count <= 0:
        return True_()
    if count == 1:
        return HasAny(*infobot_data)
    return HasFromListUnique(*OTHER_PLANET_INFOBOTS, count=count) | (
        nation & HasFromListUnique(*OTHER_PLANET_INFOBOTS, count=count - 1)
    )


def mega_weapon_level(base: str, progressive: str, mega: str, level: int) -> Rule["RaC3World"]:
    """
    Return a rule that requires the player to have a certain level of a weapon, either through progressive or mega
    upgrades.
    """
    return (
        Has(progressive, level, options=PROGRESSIVE_WEAPONS)
        | Filtered(Has(mega) & (Has(base) | Has(progressive, 5)), options=NON_PROGRESSIVE_WEAPONS)
    )


def set_rules(world: "RaC3World") -> None:
    """Apply access rules to the entrances, locations and events created for this player."""
    locations = world.get_locations()
    completion_names = get_completion_location_names(
        (location.name for location in locations if location.address),
        world.command_center_locked,
    )
    completion_locations = tuple(location.name for location in locations if location.name in completion_names)
    required_completion_count = (world.options.goal_completion.value * len(completion_locations) + 99) // 100
    skillpoint_locations = tuple(
        location.name for location in locations
        if location.name in location_groups[RAC3TAG.SKILLPOINT]
        and not (world.command_center_locked and location.name == RAC3SKILLPOINT.COMMAND_CENTER_GERMS)
    )
    titanium_bolt_locations = tuple(
        location.name for location in locations
        if location.name in location_groups[RAC3TAG.T_BOLT]
        and location.name != RAC3TROPHY.PHOENIX_TITANIUM_COLLECTOR
    )
    goal_titanium_bolt_locations = tuple(
        name for name in titanium_bolt_locations
        if not (world.command_center_locked and name == RAC3TBOLT.COMMAND_CENTER)
    )

    def all_locations_with_tag(tag: str, skip: str = "") -> Rule["RaC3World"]:
        """check if all locations with this tag can be reached

        :param tag: Location Tag of the locations to be checked
        :param skip: Name of the location to ignore checking
        :return: Collection rule
        """
        names = tuple(
            location.name for location in locations
            if location.name in location_groups[tag] and location.name != skip
        )
        return ReachableLocations(names, len(names))

    ngplus_enabled = world.options.ngplus_start.value
    multiplier = world.options.bolt_and_xp_multiplier.value
    multiplier_value = 2 ** multiplier
    intro_skip_enabled = world.options.shortcuts.value.get(RAC3SHORTCUTS.VELDIN_SKIP, False)
    intro_skip_offset = 1 if intro_skip_enabled and multiplier_value >= 4 else 0

    def calc_nanotech_requirement(default_infobot_count: int, ngplus_levels: bool = False) -> int:
        """
        Calculate the number of infobots required to unlock the Nanotech trophy, based on the multiplier and NG+
        settings.
        """
        if ngplus_enabled and not ngplus_levels:
            return 1
        if ngplus_levels:
            requirement = math.ceil(default_infobot_count / (multiplier + 1))
        else:
            requirement = (default_infobot_count + multiplier_value - 1) // multiplier_value
        return max(1, requirement + intro_skip_offset)

    # You can earn good exp if you have any of the following: Koros, Crash Site, Metropolis
    # or if you can reach the end of Command Center or Qwark's Hideout, 
    # or if NG+ is enabled.
    can_earn_good_exp = (
        HasAny(RAC3ITEM.KOROS, RAC3ITEM.CRASH_SITE, RAC3ITEM.METROPOLIS)
        | (
            CanReachRegion(RAC3REGION.COMMAND_CENTER)
            & HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE)
            & HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK)
        )
        | (
            CanReachRegion(RAC3REGION.QWARKS_HIDEOUT)
            & HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT)
            & HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS)
        )
        | OptionFilter(NGPlusStart, NGPlusStart.option_disabled, operator="ne")
    )

    # The common goals are the goals that are required for all goal types. 
    # The museum goal is only required if the command center is locked. 
    # The Nefarious and Biobliterator goals are only required for the victory goal type.
    common_goals = And(
        HasAll(RAC3EVENT.NANOTECH[1], RAC3EVENT.SEWER[1], RAC3EVENT.T_BOLT[1], RAC3EVENT.SKILLS[1],
               RAC3EVENT.PLANETS[1], RAC3EVENT.COMPLETION[1]),
        Has(RAC3EVENT.AN_QWARK[1], options=(OptionFilter(GoalQwark, GoalQwark.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.FLORANA_QWARK[1],
            options=(OptionFilter(GoalBossQwark, GoalBossQwark.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.AN_TWO[1],
            options=(OptionFilter(GoalBossTwo, GoalBossTwo.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.NOID_BOSS[1],
            options=(OptionFilter(GoalBossNoid, GoalBossNoid.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.DAXX_WARSHIP[1],
            options=(OptionFilter(GoalBossWarship, GoalBossWarship.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.AN_SCORPIO[1],
            options=(OptionFilter(GoalBossScorpio, GoalBossScorpio.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.HOLOSTAR_TALOS[1],
            options=(OptionFilter(GoalBossTalos, GoalBossTalos.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.DRACO_GEARS[1],
            options=(OptionFilter(GoalBossGears, GoalBossGears.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.METROPOLIS_KLUNK[1],
            options=(OptionFilter(GoalBossKlunk, GoalBossKlunk.option_true),), filtered_resolution=True),
    )
    museum_goal = Has(
        RAC3EVENT.PHOENIX_MUSEUM[1],
        options=(OptionFilter(GoalMuseum, GoalMuseum.option_true),),
        filtered_resolution=True,
    )
    final_boss_goals = And(
        Has(RAC3EVENT.COMMAND_CENTER_NEFARIOUS[1],
            options=(OptionFilter(GoalNef, GoalNef.option_true),), filtered_resolution=True),
        Has(RAC3EVENT.COMMAND_CENTER_BIOBLITERATOR[1],
            options=(OptionFilter(GoalBio, GoalBio.option_true),), filtered_resolution=True),
    )
    # A Museum goal can include trophies in Command Center, so it only gates Victory if access is locked.
    command_center_goals = common_goals if world.command_center_locked else common_goals & museum_goal
    victory_goals = common_goals & museum_goal & final_boss_goals

    mega_level = 6 if world.options.ngplus_items.value else 5
    progressive_requirement = mega_level if ngplus_enabled else 1
    planets = get_goal_planet_events(world.options.arena.value, world.options.rangers.value)

    def challenge_weapon(base: str) -> Rule["RaC3World"]:
        progressive = NAME_TO_PROG_DICT[base]
        if ngplus_enabled and world.options.ngplus_items.value:
            return mega_weapon_level(base, progressive, MEGA_WEAPON_UPGRADES[base], mega_level)
        return Or(Has(base), Has(progressive, progressive_requirement))

    wrench = Has(RAC3ITEM.PROGRESSIVE_WRENCH, options=PROGRESSIVE_WRENCH, filtered_resolution=True)
    mega_wrench = Has(
        RAC3ITEM.PROGRESSIVE_WRENCH, mega_level, options=PROGRESSIVE_WRENCH, filtered_resolution=True,
    )
    vr_wrench = mega_wrench if ngplus_enabled else wrench

    # Ratchet's 1 HP Challenge removes Shield Charger ammo.
    omega_shield_charger = True_()
    if not world.options.one_hp_challenge.value.get(RAC3PLAYERTYPE.RATCHET, False):
        omega_shield_charger = Or(
            Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 8, options=PROGRESSIVE_WEAPONS),
            HasAll(RAC3ITEM.SHIELD_CHARGER, RAC3ITEM.MEGA_TESLA_BARRIER_UPGRADE, options=NON_PROGRESSIVE_WEAPONS),
        )

    region_rules_dict: dict[str, Rule["RaC3World"]] = {

        # Intro Florana
        f"{RAC3REGION.VELDIN} -> {RAC3REGION.FLORANA}": Has(RAC3ITEM.FLORANA),

        # Intro Phoenix
        f"{RAC3REGION.FLORANA} -> {RAC3REGION.STARSHIP_PHOENIX}": Has(RAC3ITEM.STARSHIP_PHOENIX),

        # Intro Skip Florana
        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.FLORANA}": Has(RAC3ITEM.FLORANA),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.MARCADIA}": Has(RAC3ITEM.MARCADIA),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ANNIHILATION_NATION}": HasAny(*NATION_INFOBOTS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.AQUATOS}": Has(RAC3ITEM.AQUATOS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.TYHRRANOSIS}": Has(RAC3ITEM.TYHRRANOSIS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.DAXX}": Has(RAC3ITEM.DAXX),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.OBANI_GEMINI}": Has(RAC3ITEM.OBANI_GEMINI),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.BLACKWATER_CITY}": Has(RAC3ITEM.BLACKWATER_CITY),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.HOLOSTAR_STUDIOS}": Has(RAC3ITEM.HOLOSTAR_STUDIOS),

        f"{RAC3REGION.BLACKWATER_CITY} -> {RAC3REGION.SKIDD_CUTSCENE}": HasAll(
            RAC3ITEM.HOLOSTAR_STUDIOS, RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT,
        ),

        f"{RAC3REGION.HOLOSTAR_STUDIOS} -> {RAC3REGION.SKIDD_CUTSCENE}": HasAll(
            RAC3ITEM.BLACKWATER_CITY, RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT,
        ),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.OBANI_DRACO}": HasAll(RAC3ITEM.OBANI_DRACO, RAC3ITEM.GRAV_BOOTS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ZELDRIN_STARPORT}": Has(RAC3ITEM.ZELDRIN_STARPORT),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.METROPOLIS}": Has(RAC3ITEM.METROPOLIS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.CRASH_SITE}": Has(RAC3ITEM.CRASH_SITE),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.ARIDIA}": Has(RAC3ITEM.ARIDIA),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.QWARKS_HIDEOUT}": Has(RAC3ITEM.QWARKS_HIDEOUT),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.KOROS}": Has(RAC3ITEM.KOROS),

        f"{RAC3REGION.STARSHIP_PHOENIX} -> {RAC3REGION.COMMAND_CENTER}": Has(RAC3ITEM.COMMAND_CENTER),
    }

    rules_dict: dict[str, Rule["RaC3World"]] = {
        # RAC3LOCATION.VELDIN_FIRST_RANGER
        # RAC3LOCATION.VELDIN_SECOND_RANGER
        # RAC3LOCATION.VELDIN_SAVE_VELDIN

        # RAC3VENDOR.FLORANA_WHIP
        # RAC3VENDOR.FLORANA_N60
        # RAC3TBOLT.FLORANA_BELOW_VENDOR
        RAC3TROPHY.FLORANA_RATCHET: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
        ),
        RAC3TBOLT.FLORANA_PATH_OF_DEATH:
            Or(
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
                HasAll(RAC3ITEM.CHARGE_BOOTS, RAC3ITEM.THRUSTER_PACK),
            ),
        RAC3SKILLPOINT.FLORANA_PATH: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
        ),
        RAC3LOCATION.FLORANA_DEFEAT_QWARK: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
        ),

        # RAC3VENDOR.PHOENIX_SUCK
        # RAC3VENDOR.PHOENIX_INFECTOR
        # RAC3VENDORLOCATION.PHOENIX_MAGNA_ARMOR
        RAC3VENDORLOCATION.PHOENIX_ADAMANTINE: CanReachRegion(RAC3REGION.AQUATOS),
        RAC3VENDORLOCATION.PHOENIX_AEGIS_ARMOR: CanReachRegion(RAC3REGION.ZELDRIN_STARPORT),
        RAC3VENDORLOCATION.PHOENIX_INFERNOX: CanReachRegion(RAC3REGION.KOROS),
        RAC3VENDORLOCATION.PHOENIX_WINGS_1: has_infobots(1),
        RAC3VENDORLOCATION.PHOENIX_WINGS_2: has_infobots(1),
        RAC3VENDORLOCATION.PHOENIX_WINGS_3: has_infobots(2),
        RAC3VENDORLOCATION.PHOENIX_NOSE_1: has_infobots(2),
        RAC3VENDORLOCATION.PHOENIX_NOSE_2: has_infobots(3),
        RAC3VENDORLOCATION.PHOENIX_NOSE_3: has_infobots(3),
        RAC3VENDORLOCATION.PHOENIX_SKIN_1: has_infobots(4),
        RAC3VENDORLOCATION.PHOENIX_SKIN_2: has_infobots(4),
        RAC3VENDORLOCATION.PHOENIX_SKIN_3: has_infobots(5),
        RAC3VENDORLOCATION.PHOENIX_SKIN_4: has_infobots(5),
        RAC3VENDORLOCATION.PHOENIX_SKIN_5: has_infobots(6),
        RAC3VENDORLOCATION.PHOENIX_SKIN_6: has_infobots(6),
        RAC3VENDORLOCATION.PHOENIX_SKIN_7: has_infobots(7),
        RAC3VENDORLOCATION.PHOENIX_SKIN_8: has_infobots(7),
        RAC3VENDORLOCATION.PHOENIX_SKIN_9: has_infobots(8),
        RAC3VENDORLOCATION.PHOENIX_SKIN_10: has_infobots(8),
        RAC3VENDORLOCATION.PHOENIX_SKIN_11: has_infobots(9),
        RAC3VENDORLOCATION.PHOENIX_SKIN_12: has_infobots(9),
        RAC3VENDORLOCATION.PHOENIX_SKIN_13: has_infobots(10),
        RAC3VENDORLOCATION.PHOENIX_SKIN_14: has_infobots(10),
        RAC3VENDORLOCATION.PHOENIX_SKIN_15: has_infobots(11),
        RAC3VENDORLOCATION.PHOENIX_SKIN_16: has_infobots(11),
        RAC3VENDORLOCATION.PHOENIX_SKIN_17: has_infobots(12),
        RAC3VENDORLOCATION.PHOENIX_SKIN_18: has_infobots(12),
        RAC3VENDORLOCATION.PHOENIX_SKIN_19: has_infobots(13),
        RAC3VENDORLOCATION.PHOENIX_SKIN_20: has_infobots(13),
        RAC3VENDORLOCATION.PHOENIX_SKIN_21: has_infobots(14),
        RAC3VENDORLOCATION.PHOENIX_SKIN_22: has_infobots(14),
        RAC3VENDORLOCATION.PHOENIX_SKIN_23: has_infobots(15),
        RAC3VENDORLOCATION.PHOENIX_SKIN_24: has_infobots(15),
        RAC3VENDORLOCATION.PHOENIX_SKIN_25: has_infobots(16),
        RAC3VENDORLOCATION.PHOENIX_SKIN_26: has_infobots(16),
        RAC3VENDORLOCATION.PHOENIX_SKIN_27: has_infobots(17),
        RAC3VENDORLOCATION.PHOENIX_SKIN_28: has_infobots(17),
        RAC3VENDORLOCATION.PHOENIX_SKIN_29: has_infobots(18),
        RAC3VENDORLOCATION.PHOENIX_SKIN_30: has_infobots(18),
        RAC3VENDORLOCATION.PHOENIX_SKIN_31: has_infobots(19),
        RAC3VENDORLOCATION.PHOENIX_SKIN_32: has_infobots(19),
        RAC3SKILLPOINT.PHOENIX_ARMOR: CanReachRegion(RAC3REGION.KOROS),
        # RAC3LOCATION.PHOENIX_MEET_SASHA
        RAC3SKILLPOINT.PHOENIX_MONKEY: And(Has(RAC3ITEM.TYHRRA_GUISE), wrench),
        RAC3LOCATION.PHOENIX_ASSAULT: And(CanReachLocation(RAC3LOCATION.HIDEOUT_FIND_QWARK), Has(RAC3ITEM.REFRACTOR)),
        RAC3LOCATION.PHOENIX_GRAND_PRIZE: Has(RAC3EVENT.AN_PRIZE[1]),
        RAC3LOCATION.PHOENIX_STAR_MAP: Has(RAC3ITEM.STAR_MAP),
        RAC3LOCATION.PHOENIX_MASTER_PLAN: Has(RAC3ITEM.MASTER_PLAN),
        # RAC3LOCATION.PHOENIX_VR_WARM_UP
        # RAC3LOCATION.PHOENIX_VR_D_L_D
        # RAC3LOCATION.PHOENIX_VR_SPEED_ROUND
        # RAC3LOCATION.PHOENIX_VR_HOT_STEPPER
        # RAC3LOCATION.PHOENIX_VR_90_SECOND
        RAC3LOCATION.PHOENIX_VR_SHOCKER:
            challenge_weapon(RAC3ITEM.SHOCK_BLASTER),
        RAC3LOCATION.PHOENIX_VR_WRENCH: vr_wrench,
        RAC3TBOLT.PHOENIX_VR_NERVES: CanReachLocation(RAC3LOCATION.PHOENIX_VR_NERVES),
        # RAC3LOCATION.PHOENIX_VR_NERVES
        RAC3TBOLT.PHOENIX_VR_TRAINING:
            And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), HasAll(RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT)),
        RAC3LOCATION.PHOENIX_HACKER:
            And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), HasAll(RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT)),
        RAC3LOCATION.PHOENIX_HYPERSHOT:
            And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), HasAll(RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT)),
        RAC3LOCATION.PHOENIX_VR_TRAINING:
            And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), HasAll(RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT)),
        RAC3SKILLPOINT.PHOENIX_VR_TRAINING:
            And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), HasAll(RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT)),
        RAC3TBOLT.PHOENIX_VID_COMIC_1: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC),
        RAC3LOCATION.PHOENIX_VID_COMIC_1_CLEAR: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC),
        RAC3LOCATION.PHOENIX_VID_COMIC_1_HEALTH_UPGRADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC),
        RAC3SKILLPOINT.PHOENIX_COMIC_1: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC),
        RAC3TBOLT.PHOENIX_VID_COMIC_2: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 2),
        RAC3LOCATION.PHOENIX_VID_COMIC_2_CLEAR: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 2),
        RAC3LOCATION.PHOENIX_VID_COMIC_2_HEALTH_UPGRADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 2),
        RAC3SKILLPOINT.PHOENIX_COMIC_2: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 2),
        RAC3TBOLT.PHOENIX_VID_COMIC_3: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 3),
        RAC3LOCATION.PHOENIX_VID_COMIC_3_CLEAR: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 3),
        RAC3LOCATION.PHOENIX_VID_COMIC_3_HEALTH_UPGRADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 3),
        RAC3SKILLPOINT.PHOENIX_COMIC_3: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 3),
        RAC3TBOLT.PHOENIX_VID_COMIC_4: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 4),
        RAC3LOCATION.PHOENIX_VID_COMIC_4_CLEAR: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 4),
        RAC3LOCATION.PHOENIX_VID_COMIC_4_HEALTH_UPGRADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 4),
        RAC3SKILLPOINT.PHOENIX_COMIC_4: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 4),
        RAC3TBOLT.PHOENIX_VID_COMIC_5: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 5),
        RAC3LOCATION.PHOENIX_VID_COMIC_5_CLEAR: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 5),
        RAC3LOCATION.PHOENIX_VID_COMIC_5_HEALTH_UPGRADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 5),
        RAC3SKILLPOINT.PHOENIX_COMIC_5: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 5),
        RAC3SKILLPOINT.PHOENIX_ARCADE: Has(RAC3ITEM.PROGRESSIVE_VIDCOMIC, 5),
        RAC3TROPHY.PHOENIX_TITANIUM_COLLECTOR: ReachableLocations(titanium_bolt_locations, 40),
        RAC3TROPHY.PHOENIX_FRIEND_OF_THE_RANGERS:
            ReachableLocations(RANGER_TROPHY_MISSIONS, len(RANGER_TROPHY_MISSIONS)),
        RAC3TROPHY.PHOENIX_ANNIHILATION_NATION_CHAMPION:
            all_locations_with_tag(RAC3TAG.ARENA, RAC3TROPHY.PHOENIX_ANNIHILATION_NATION_CHAMPION),
        RAC3TROPHY.PHOENIX_SKILL_MASTER: all_locations_with_tag(RAC3TAG.SKILLPOINT, RAC3TROPHY.PHOENIX_SKILL_MASTER),
        RAC3TROPHY.PHOENIX_NANO_FINDER: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3TROPHY.PHOENIX_OMEGA_ARSENAL:
            Or(
                Filtered(
                    HasAllCounts({
                        RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER: 8,
                        RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER: 8,
                        RAC3ITEM.PROGRESSIVE_N60_STORM: 8,
                        RAC3ITEM.PROGRESSIVE_PLASMA_WHIP: 8,
                        RAC3ITEM.PROGRESSIVE_INFECTOR: 8,
                        RAC3ITEM.PROGRESSIVE_SUCK_CANNON: 8,
                        RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA: 8,
                        RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM: 8,
                        RAC3ITEM.PROGRESSIVE_FLUX_RIFLE: 8,
                        RAC3ITEM.PROGRESSIVE_ANNIHILATOR: 8,
                        RAC3ITEM.PROGRESSIVE_HOLO_SHIELD: 8,
                        RAC3ITEM.PROGRESSIVE_DISC_BLADE: 8,
                        RAC3ITEM.PROGRESSIVE_RIFT_INDUCER: 8,
                        RAC3ITEM.PROGRESSIVE_QWACK_O_RAY: 8,
                        RAC3ITEM.PROGRESSIVE_MINI_TURRET: 8,
                        RAC3ITEM.PROGRESSIVE_LAVA_GUN: 8,
                        RAC3ITEM.PROGRESSIVE_BOUNCER: 8,
                        RAC3ITEM.PROGRESSIVE_PLASMA_COIL: 8,
                        RAC3ITEM.PROGRESSIVE_RY3N0: 5,
                    }),
                    options=PROGRESSIVE_WEAPONS,
                ),
                Filtered(
                    HasAll(
                        RAC3ITEM.SHOCK_BLASTER, RAC3ITEM.MEGA_SHOCK_CANNON_UPGRADE, RAC3ITEM.NITRO_LAUNCHER,
                        RAC3ITEM.MEGA_NITRO_ERUPTOR_UPGRADE, RAC3ITEM.N60_STORM, RAC3ITEM.MEGA_N90_HURRICANE_UPGRADE,
                        RAC3ITEM.PLASMA_WHIP, RAC3ITEM.MEGA_QUANTUM_WHIP_UPGRADE, RAC3ITEM.INFECTOR,
                        RAC3ITEM.MEGA_INFECTO_BOMB_UPGRADE, RAC3ITEM.SUCK_CANNON, RAC3ITEM.MEGA_VORTEX_CANNON_UPGRADE,
                        RAC3ITEM.SPITTING_HYDRA, RAC3ITEM.MEGA_TEMPEST_UPGRADE, RAC3ITEM.AGENTS_OF_DOOM,
                        RAC3ITEM.MEGA_AGENTS_OF_DREAD_UPGRADE, RAC3ITEM.FLUX_RIFLE,
                        RAC3ITEM.MEGA_SPLITTER_RIFLE_UPGRADE, RAC3ITEM.ANNIHILATOR, RAC3ITEM.MEGA_DECIMATOR_UPGRADE,
                        RAC3ITEM.HOLO_SHIELD, RAC3ITEM.MEGA_ULTRASHIELD_LAUNCHER_UPGRADE, RAC3ITEM.DISC_BLADE,
                        RAC3ITEM.MEGA_MULTI_DISC_GUN_UPGRADE, RAC3ITEM.RIFT_INDUCER, RAC3ITEM.MEGA_RIFT_RIPPER_UPGRADE,
                        RAC3ITEM.QWACK_O_RAY, RAC3ITEM.MEGA_QWACK_O_BLITZER_UPGRADE, RAC3ITEM.MINI_TURRET,
                        RAC3ITEM.MEGA_MEGATURRET_GLOVE_UPGRADE, RAC3ITEM.LAVA_GUN,
                        RAC3ITEM.MEGA_LIQUID_NITROGEN_GUN_UPGRADE, RAC3ITEM.BOUNCER,
                        RAC3ITEM.MEGA_HEAVY_BOUNCER_UPGRADE, RAC3ITEM.PLASMA_COIL,
                        RAC3ITEM.MEGA_PLASMA_STORM_UPGRADE, RAC3ITEM.RY3N0,
                    ),
                    options=NON_PROGRESSIVE_WEAPONS,
                ),
            ) & omega_shield_charger,

        # RAC3VENDOR.MARCADIA_HYDRA
        # RAC3TBOLT.MARCADIA_POOL
        # RAC3LOCATION.MARCADIA_RANGERS_1
        # RAC3LOCATION.MARCADIA_RANGERS_2
        # RAC3LOCATION.MARCADIA_RANGERS_3
        # RAC3LOCATION.MARCADIA_RANGERS_4
        RAC3LOCATION.MARCADIA_RANGERS_5: wrench,
        # RAC3LOCATION.MARCADIA_REFRACTOR
        RAC3SKILLPOINT.MARCADIA_REFLECT: Has(RAC3ITEM.REFRACTOR),
        RAC3TBOLT.MARCADIA_LAST_REFRACTOR: HasAll(RAC3ITEM.REFRACTOR, RAC3ITEM.GRAV_BOOTS),
        RAC3TBOLT.MARCADIA_BEFORE_AL: HasAll(RAC3ITEM.REFRACTOR, RAC3ITEM.GRAV_BOOTS),
        RAC3LOCATION.MARCADIA_MEET_AL: Has(RAC3ITEM.REFRACTOR),

        # RAC3VENDOR.NATION_AGENTS uses shared planet access.
        # RAC3TBOLT.NATION_CLIFF
        # RAC3SKILLPOINT.NATION_CAMERA
        RAC3SKILLPOINT.NATION_FLEE: (
            Has(RAC3ITEM.ANNIHILATION_NATION_1)
            | (Has(RAC3ITEM.ANNIHILATION_NATION_2) & NATION_GAUNTLET_MOVEMENT)
        ),
        RAC3LOCATION.NATION_TYHRRA_GUISE: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_GRAND_PRIZE_BOUT: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_THE_TERRIBLE_TWO: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_ROBOT_RAMPAGE: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_TWO_MINUTE_WARNING: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_90_SECONDS: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_ONSLAUGHT: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_WHIP_IT_GOOD:
            And(
                challenge_weapon(RAC3ITEM.PLASMA_WHIP),
                Has(RAC3ITEM.ANNIHILATION_NATION_1),
            ),
        RAC3LOCATION.NATION_HYDRA_N_SEEK:
            And(
                challenge_weapon(RAC3ITEM.SPITTING_HYDRA),
                Has(RAC3ITEM.ANNIHILATION_NATION_1),
            ),

        RAC3SKILLPOINT.NATION_BASH: And(CanReachLocation(RAC3LOCATION.NATION_MEET_COURTNEY), mega_wrench),
        RAC3LOCATION.NATION_MEET_COURTNEY: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_INFOBOT_HOLOSTAR: CanReachLocation(RAC3LOCATION.NATION_MEET_COURTNEY),
        RAC3LOCATION.NATION_NINJA_CHALLENGE: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_COUNTING_DUCKS: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_CYCLING_WEAPONS: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_ONE_HIT_WONDER: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_TIME_TO_SUCK:
            And(
                Has(RAC3ITEM.ANNIHILATION_NATION_2),
                challenge_weapon(RAC3ITEM.SUCK_CANNON),
            ),
        RAC3LOCATION.NATION_NAPTIME: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_MORE_CYCLING_WEAPONS: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_DODGE_THE_TWINS: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_CHOP_CHOP:
            And(
                Has(RAC3ITEM.ANNIHILATION_NATION_2),
                challenge_weapon(RAC3ITEM.DISC_BLADE),
            ),
        RAC3LOCATION.NATION_SLEEP_INDUCER:
            And(
                Has(RAC3ITEM.ANNIHILATION_NATION_2),
                challenge_weapon(RAC3ITEM.RIFT_INDUCER),
            ),
        RAC3LOCATION.NATION_THE_OTHER_WHITE_MEAT:
            And(
                Has(RAC3ITEM.ANNIHILATION_NATION_2),
                challenge_weapon(RAC3ITEM.QWACK_O_RAY),
            ),
        RAC3LOCATION.NATION_CHAMPIONSHIP_BOUT_II: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_QWARKTASTIC_BATTLE: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3LOCATION.NATION_HEAT_STREET: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_CRISPY_CRITTER: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_PYRO_PLAYGROUND: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_SUICIDE_RUN: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3LOCATION.NATION_BBQ_BOULEVARD: Has(RAC3ITEM.ANNIHILATION_NATION_2) & NATION_GAUNTLET_MOVEMENT,
        RAC3LOCATION.NATION_MAZE_OF_BLAZE: Has(RAC3ITEM.ANNIHILATION_NATION_2) & NATION_GAUNTLET_MOVEMENT,
        RAC3TBOLT.NATION_PLATFORM:
            And(
                CanReachLocation(RAC3LOCATION.NATION_MAZE_OF_BLAZE),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
            ),
        RAC3LOCATION.NATION_CREMATION_STATION: Has(RAC3ITEM.ANNIHILATION_NATION_2) & NATION_GAUNTLET_MOVEMENT,
        RAC3LOCATION.NATION_THE_ANNIHILATOR: Has(RAC3ITEM.ANNIHILATION_NATION_2) & NATION_GAUNTLET_MOVEMENT,
        RAC3SKILLPOINT.NATION_EIGHT:
            And(
                CanReachLocation(RAC3LOCATION.NATION_THE_ANNIHILATOR),
                CanReachLocation(RAC3LOCATION.NATION_SUICIDE_RUN),
            ),

        # RAC3VENDOR.AQUATOS_FLUX_RIFLE
        # RAC3TBOLT.AQUATOS_BRIDGE
        # RAC3TBOLT.AQUATOS_UNDERWATER
        # RAC3SKILLPOINT.AQUATOS_SUNKEN
        RAC3TBOLT.AQUATOS_GATE: Has(RAC3ITEM.HACKER),
        # RAC3VENDOR.AQUATOS_MINI_TURRET
        # RAC3VENDOR.AQUATOS_LAVA_GUN
        RAC3VENDORLOCATION.AQUATOS_SHIELD_CHARGER: CanReachRegion(RAC3REGION.COMMAND_CENTER),
        RAC3VENDORLOCATION.AQUATOS_BOUNCER: CanReachRegion(RAC3REGION.QWARKS_HIDEOUT),
        RAC3VENDORLOCATION.AQUATOS_PLASMA_COIL: CanReachRegion(RAC3REGION.KOROS),
        # RAC3LOCATION.AQUATOS_BASE
        RAC3TBOLT.SEWER_PIPE: Has(RAC3ITEM.GRAV_BOOTS),
        RAC3TBOLT.SEWER_SWING: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS),
        # RAC3SEWER.TRADE_1
        # RAC3SEWER.TRADE_2
        # RAC3SEWER.TRADE_3
        # RAC3SEWER.TRADE_4
        # RAC3SEWER.TRADE_5
        # RAC3SEWER.TRADE_6
        # RAC3SEWER.TRADE_7
        # RAC3SEWER.TRADE_8
        # RAC3SEWER.TRADE_9
        # RAC3SEWER.TRADE_10
        # RAC3SEWER.TRADE_11
        # RAC3SEWER.TRADE_12
        # RAC3SEWER.TRADE_13
        # RAC3SEWER.TRADE_14
        # RAC3SEWER.TRADE_15
        # RAC3SEWER.TRADE_16
        # RAC3SEWER.TRADE_17
        # RAC3SEWER.TRADE_18
        # RAC3SEWER.TRADE_19
        # RAC3SEWER.TRADE_20
        RAC3SEWER.TRADE_21: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_22: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_23: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_24: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_25: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_26: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_27: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_28: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_29: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_30: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_31: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_32: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_33: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_34: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_35: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_36: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_37: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_38: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_39: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_40: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_41: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_42: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_43: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_44: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_45: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_46: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_47: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_48: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_49: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_50: Has(RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_51: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_52: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_53: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_54: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_55: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_56: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_57: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_58: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_59: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_60: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_61: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_62: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_63: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_64: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_65: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_66: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_67: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_68: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_69: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_70: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_71: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_72: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_73: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_74: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_75: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_76: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_77: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_78: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_79: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_80: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_81: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_82: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_83: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_84: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_85: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_86: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_87: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_88: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_89: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_90: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_91: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_92: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_93: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_94: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_95: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_96: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_97: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_98: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_99: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_100: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SEWER.TRADE_101: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),
        RAC3SKILLPOINT.SEWER_MOTHERLOAD: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.MAP_O_MATIC),

        # RAC3VENDOR.TYHRRANOSIS_ANNIHILATOR
        RAC3VENDORLOCATION.TYHRRANOSIS_SHIELD_GLOVE: CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS),
        RAC3SKILLPOINT.TYHRRANOSIS_SHARPSHOOTER: HasAny(RAC3ITEM.FLUX_RIFLE, RAC3ITEM.PROGRESSIVE_FLUX_RIFLE),
        # RAC3TBOLT.TYHRRANOSIS_CANNON
        RAC3TROPHY.TYHRRANOSIS_AL: HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
        RAC3TBOLT.TYHRRANOSIS_CAVE: Has(RAC3ITEM.HYPERSHOT),
        # RAC3LOCATION.TYHRRANOSIS_BOSS
        RAC3LOCATION.TYHRRANOSIS_RANGERS_1: And(CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS), wrench),
        RAC3LOCATION.TYHRRANOSIS_RANGERS_2: CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS),
        RAC3LOCATION.TYHRRANOSIS_RANGERS_3: CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS),
        RAC3LOCATION.TYHRRANOSIS_RANGERS_4: CanReachLocation(RAC3LOCATION.TYHRRANOSIS_BOSS),

        RAC3SKILLPOINT.DAXX_BUGS: HasAny(RAC3ITEM.QWACK_O_RAY, RAC3ITEM.PROGRESSIVE_QWACK_O_RAY),

        # RAC3LOCATION.DAXX_CHARGE_BOOTS
        # RAC3TROPHY.DAXX_PLUMBER
        RAC3LOCATION.DAXX_WARSHIP: Has(RAC3ITEM.HYPERSHOT),
        RAC3TBOLT.DAXX_TAXI:
            And(Has(RAC3ITEM.HYPERSHOT), HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK)),
        RAC3TBOLT.DAXX_DOOR: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.HACKER, RAC3ITEM.CHARGE_BOOTS),
        RAC3LOCATION.DAXX_FACILITY: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.HACKER),

        # RAC3VENDOR.OBANI_GEMINI_DISC
        RAC3TBOLT.OBANI_GEMINI_1: HasAll(RAC3ITEM.REFRACTOR, RAC3ITEM.HYPERSHOT),
        RAC3SKILLPOINT.GEMINI_BELT: Has(RAC3ITEM.REFRACTOR),
        RAC3TBOLT.OBANI_GEMINI_2: Has(RAC3ITEM.REFRACTOR),
        RAC3LOCATION.OBANI_GEMINI_SKIDD: Has(RAC3ITEM.REFRACTOR),

        RAC3SKILLPOINT.BLACKWATER_BASH: mega_wrench,
        # RAC3LOCATION.BLACKWATER_CITY_RANGERS_1
        # RAC3LOCATION.BLACKWATER_CITY_RANGERS_2
        # RAC3LOCATION.BLACKWATER_CITY_RANGERS_3
        RAC3LOCATION.BLACKWATER_CITY_COMPLETE: And(
            CanReachLocation(RAC3LOCATION.BLACKWATER_CITY_RANGERS_1),
            CanReachLocation(RAC3LOCATION.BLACKWATER_CITY_RANGERS_2),
            CanReachLocation(RAC3LOCATION.BLACKWATER_CITY_RANGERS_3),
        ),

        # RAC3VENDOR.HOLOSTAR_RIFT_INDUCER
        RAC3LOCATION.HOLOSTAR_RETURN_TO_SHIP: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.HACKER),
        RAC3TROPHY.HOLOSTAR_CLANK: Has(RAC3ITEM.HACKER),
        RAC3TBOLT.HOLOSTAR_CHAIRS: Has(RAC3ITEM.HACKER),
        RAC3SKILLPOINT.HOLOSTAR_LUCKY: Has(RAC3ITEM.HACKER),
        RAC3TBOLT.HOLOSTAR_GRAV_RAMP: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT),
        RAC3TBOLT.HOLOSTAR_KAMIKAZE_NOIDS: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.HACKER, RAC3ITEM.HYPERSHOT),

        # RAC3LOCATION.SKIDD_CAPTURED

        RAC3LOCATION.DRACO_COURTNEY: Has(RAC3ITEM.GRAV_BOOTS),

        # RAC3TBOLT.ZELDRIN_STARPORT_1
        RAC3TBOLT.ZELDRIN_STARPORT_2:
            And(
                Has(RAC3ITEM.HYPERSHOT),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
            ),
        RAC3LOCATION.ZELDRIN_STARPORT_BOLT_GRABBER:
            And(
                Has(RAC3ITEM.HYPERSHOT),
                HasAny(
                    RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK,
                    RAC3ITEM.CHARGE_BOOTS,
                ),
            ),
        RAC3LOCATION.ZELDRIN_STARPORT_BOX_BREAKER:
            And(
                Has(RAC3ITEM.HYPERSHOT),
                HasAny(
                    RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK,
                    RAC3ITEM.CHARGE_BOOTS,
                ),
            ),
        RAC3LOCATION.ZELDRIN_STARPORT_SHIP: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK,
            RAC3ITEM.CHARGE_BOOTS,
        ),

        RAC3SKILLPOINT.METROPOLIS_GOOD_YEAR: HasAny(
            RAC3ITEM.FLUX_RIFLE, RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, RAC3ITEM.ANNIHILATOR,
            RAC3ITEM.PROGRESSIVE_ANNIHILATOR, RAC3ITEM.RY3N0, RAC3ITEM.PROGRESSIVE_RY3N0, RAC3ITEM.SUCK_CANNON,
            RAC3ITEM.PROGRESSIVE_SUCK_CANNON, RAC3ITEM.DISC_BLADE, RAC3ITEM.PROGRESSIVE_DISC_BLADE,
        ),
        RAC3TBOLT.METROPOLIS_SWING: Has(RAC3ITEM.HYPERSHOT),
        # RAC3TROPHY.METROPOLIS_SKRUNCH
        # RAC3LOCATION.METROPOLIS_METAL_NOIDS
        # RAC3TBOLT.METROPOLIS_BEHIND
        RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK: And(HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.REFRACTOR), wrench),
        RAC3TBOLT.METROPOLIS_RANGERS: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_RANGERS_1: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_RANGERS_2: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_RANGERS_3: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_RANGERS_4: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_RANGERS_5: CanReachLocation(RAC3LOCATION.METROPOLIS_DEFEAT_KLUNK),
        RAC3LOCATION.METROPOLIS_MAP_O_MATIC: CanReachLocation(RAC3LOCATION.METROPOLIS_RANGERS_5),

        # RAC3TBOLT.CRASH_SITE
        # RAC3TROPHY.CRASH_NEFARIOUS
        RAC3SKILLPOINT.CRASH_SITE_SUCK:
            Or(
                Has(RAC3ITEM.SUCK_CANNON),
                Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, progressive_requirement if ngplus_enabled else 3),
            ),
        RAC3SKILLPOINT.CRASH_SITE_AIM_HIGH: HasAny(RAC3ITEM.FLUX_RIFLE, RAC3ITEM.PROGRESSIVE_FLUX_RIFLE),
        RAC3LOCATION.CRASH_SITE_NANO_PAK: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.HYPERSHOT),
        # RAC3LOCATION.CRASH_SITE_ESCAPE_POD
        RAC3LOCATION.CRASH_SITE_INFOBOT_ARIDIA:
            And(
                HasAny(
                    RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK,
                    RAC3ITEM.HYPERSHOT,
                ),
                Has(RAC3ITEM.GRAV_BOOTS),
            ),

        # RAC3VENDOR.ARIDIA_QWACK_O_RAY
        RAC3SKILLPOINT.ARIDIA_ZAP: Has(RAC3ITEM.REFRACTOR),
        # RAC3LOCATION.ARIDIA_RANGERS_1
        # RAC3LOCATION.ARIDIA_RANGERS_2
        RAC3TBOLT.ARIDIA_BRIDGE: And(Has(RAC3ITEM.GRAV_BOOTS), CanReachLocation(RAC3LOCATION.ARIDIA_RANGERS_2)),
        RAC3SKILLPOINT.ARIDIA_HANG_TIME: CanReachLocation(RAC3LOCATION.ARIDIA_RANGERS_2),
        RAC3LOCATION.ARIDIA_RANGERS_3: Or(
            HasAny(
                RAC3ITEM.GRAV_BOOTS, RAC3ITEM.RIFT_INDUCER, RAC3ITEM.FLUX_RIFLE, RAC3ITEM.ANNIHILATOR,
                RAC3ITEM.RY3N0, RAC3ITEM.SUCK_CANNON, RAC3ITEM.DISC_BLADE, RAC3ITEM.PLASMA_COIL,
            ),
            Has(
                RAC3ITEM.PROGRESSIVE_RIFT_INDUCER,
                2 if progressive_requirement == 1 else progressive_requirement,
            ),
            Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, progressive_requirement),
            Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, progressive_requirement),
            Has(RAC3ITEM.PROGRESSIVE_RY3N0, progressive_requirement),
            Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, progressive_requirement),
            Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, progressive_requirement),
            Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, progressive_requirement),
        ),
        RAC3LOCATION.ARIDIA_RANGERS_4: wrench,
        RAC3TBOLT.ARIDIA_BASE: And(Has(RAC3ITEM.GRAV_BOOTS), CanReachLocation(RAC3LOCATION.ARIDIA_RANGERS_4)),
        # RAC3LOCATION.ARIDIA_RANGERS_5
        RAC3LOCATION.ARIDIA_WARP_PAD: CanReachLocation(RAC3LOCATION.ARIDIA_RANGERS_5),

        RAC3TBOLT.HIDEOUT: Has(RAC3ITEM.GRAV_BOOTS),
        RAC3LOCATION.HIDEOUT_PDA: Has(RAC3ITEM.GRAV_BOOTS),
        RAC3SKILLPOINT.HIDEOUT_DAN: HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT),
        RAC3TROPHY.HIDEOUT_QWARK:
            And(
                HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS),
            ),
        RAC3LOCATION.HIDEOUT_FIND_QWARK:
            And(
                HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS),
            ),

        # RAC3TROPHY.KOROS_COURTNEY
        # RAC3TBOLT.KOROS_FENCE
        # RAC3TBOLT.KOROS_GLASS
        RAC3SKILLPOINT.KOROS_BREAK: And(Has(RAC3ITEM.BOX_BREAKER), wrench),
        # RAC3LOCATION.KOROS_BASE

        RAC3LOCATION.COMMAND_CENTER_INFOBOT: Has(RAC3EVENT.CC_ACCESS[1]),
        RAC3TBOLT.COMMAND_CENTER: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE),
        RAC3TROPHY.COMMAND_LAWRENCE:
            And(
                HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
            ),
        RAC3SKILLPOINT.COMMAND_CENTER_GERMS:
            And(
                HasAny(RAC3ITEM.INFECTOR, RAC3ITEM.PROGRESSIVE_INFECTOR),
                HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE),
            ),
        RAC3LOCATION.COMMAND_CENTER_NEFARIOUS:
            And(
                HasAll(
                    RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE, RAC3ITEM.HACKER, RAC3ITEM.REFRACTOR,
                ),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
                wrench,
            ),
        RAC3LOCATION.COMMAND_CENTER_BIOBLITERATOR:
            And(
                HasAll(
                    RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE, RAC3ITEM.HACKER, RAC3ITEM.REFRACTOR,
                ),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
                wrench,
            ),

        RAC3VENDORLOCATION.NGPLUS_RY3N0: has_infobots(10),
        RAC3VENDORLOCATION.NGPLUS_MEGA_SHOCK_CANNON:
            And(Or(Has(RAC3ITEM.SHOCK_BLASTER), Has(RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_NITRO_ERUPTOR:
            And(Or(Has(RAC3ITEM.NITRO_LAUNCHER), Has(RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_N90_HURRICANE:
            And(Or(Has(RAC3ITEM.N60_STORM), Has(RAC3ITEM.PROGRESSIVE_N60_STORM, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_QUANTUM_WHIP:
            And(Or(Has(RAC3ITEM.PLASMA_WHIP), Has(RAC3ITEM.PROGRESSIVE_PLASMA_WHIP, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_INFECTO_BOMB:
            And(Or(Has(RAC3ITEM.INFECTOR), Has(RAC3ITEM.PROGRESSIVE_INFECTOR, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_VORTEX_CANNON:
            And(Or(Has(RAC3ITEM.SUCK_CANNON), Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_TEMPEST:
            And(Or(Has(RAC3ITEM.SPITTING_HYDRA), Has(RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_AGENTS_OF_DREAD:
            And(Or(Has(RAC3ITEM.AGENTS_OF_DOOM), Has(RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_SPLITTER_RIFLE:
            And(Or(Has(RAC3ITEM.FLUX_RIFLE), Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_DECIMATOR:
            And(Or(Has(RAC3ITEM.ANNIHILATOR), Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_ULTRASHIELD_LAUNCHER:
            And(Or(Has(RAC3ITEM.HOLO_SHIELD), Has(RAC3ITEM.PROGRESSIVE_HOLO_SHIELD, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_MULTI_DISC_GUN:
            And(Or(Has(RAC3ITEM.DISC_BLADE), Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_RIFT_RIPPER:
            And(Or(Has(RAC3ITEM.RIFT_INDUCER), Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_QWACK_O_BLITZER:
            And(Or(Has(RAC3ITEM.QWACK_O_RAY), Has(RAC3ITEM.PROGRESSIVE_QWACK_O_RAY, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_MEGATURRET_GLOVE:
            And(Or(Has(RAC3ITEM.MINI_TURRET), Has(RAC3ITEM.PROGRESSIVE_MINI_TURRET, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_LIQUID_NITROGEN_GUN:
            And(Or(Has(RAC3ITEM.LAVA_GUN), Has(RAC3ITEM.PROGRESSIVE_LAVA_GUN, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_TESLA_BARRIER:
            And(Or(Has(RAC3ITEM.SHIELD_CHARGER), Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_HEAVY_BOUNCER:
            And(Or(Has(RAC3ITEM.BOUNCER), Has(RAC3ITEM.PROGRESSIVE_BOUNCER, 5)), can_earn_good_exp),
        RAC3VENDORLOCATION.NGPLUS_MEGA_PLASMA_STORM:
            And(Or(Has(RAC3ITEM.PLASMA_COIL), Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, 5)), can_earn_good_exp),

        RAC3NANOTECH.LEVEL_11: has_infobots(calc_nanotech_requirement(1)),
        RAC3NANOTECH.LEVEL_12: has_infobots(calc_nanotech_requirement(1)),
        RAC3NANOTECH.LEVEL_13: has_infobots(calc_nanotech_requirement(1)),
        RAC3NANOTECH.LEVEL_14: has_infobots(calc_nanotech_requirement(1)),
        RAC3NANOTECH.LEVEL_15: has_infobots(calc_nanotech_requirement(1)),
        RAC3NANOTECH.LEVEL_16: has_infobots(calc_nanotech_requirement(2)),
        RAC3NANOTECH.LEVEL_17: has_infobots(calc_nanotech_requirement(2)),
        RAC3NANOTECH.LEVEL_18: has_infobots(calc_nanotech_requirement(2)),
        RAC3NANOTECH.LEVEL_19: has_infobots(calc_nanotech_requirement(2)),
        RAC3NANOTECH.LEVEL_20: has_infobots(calc_nanotech_requirement(2)),
        RAC3NANOTECH.LEVEL_21: has_infobots(calc_nanotech_requirement(3)),
        RAC3NANOTECH.LEVEL_22: has_infobots(calc_nanotech_requirement(3)),
        RAC3NANOTECH.LEVEL_23: has_infobots(calc_nanotech_requirement(3)),
        RAC3NANOTECH.LEVEL_24: has_infobots(calc_nanotech_requirement(3)),
        RAC3NANOTECH.LEVEL_25: has_infobots(calc_nanotech_requirement(3)),
        RAC3NANOTECH.LEVEL_26: has_infobots(calc_nanotech_requirement(4)),
        RAC3NANOTECH.LEVEL_27: has_infobots(calc_nanotech_requirement(4)),
        RAC3NANOTECH.LEVEL_28: has_infobots(calc_nanotech_requirement(4)),
        RAC3NANOTECH.LEVEL_29: has_infobots(calc_nanotech_requirement(4)),
        RAC3NANOTECH.LEVEL_30: has_infobots(calc_nanotech_requirement(4)),
        RAC3NANOTECH.LEVEL_31: has_infobots(calc_nanotech_requirement(5)),
        RAC3NANOTECH.LEVEL_32: has_infobots(calc_nanotech_requirement(5)),
        RAC3NANOTECH.LEVEL_33: has_infobots(calc_nanotech_requirement(5)),
        RAC3NANOTECH.LEVEL_34: has_infobots(calc_nanotech_requirement(5)),
        RAC3NANOTECH.LEVEL_35: has_infobots(calc_nanotech_requirement(5)),
        RAC3NANOTECH.LEVEL_36: has_infobots(calc_nanotech_requirement(6)),
        RAC3NANOTECH.LEVEL_37: has_infobots(calc_nanotech_requirement(6)),
        RAC3NANOTECH.LEVEL_38: has_infobots(calc_nanotech_requirement(6)),
        RAC3NANOTECH.LEVEL_39: has_infobots(calc_nanotech_requirement(6)),
        RAC3NANOTECH.LEVEL_40: has_infobots(calc_nanotech_requirement(6)),
        RAC3NANOTECH.LEVEL_41: has_infobots(calc_nanotech_requirement(7)),
        RAC3NANOTECH.LEVEL_42: has_infobots(calc_nanotech_requirement(7)),
        RAC3NANOTECH.LEVEL_43: has_infobots(calc_nanotech_requirement(7)),
        RAC3NANOTECH.LEVEL_44: has_infobots(calc_nanotech_requirement(7)),
        RAC3NANOTECH.LEVEL_45: has_infobots(calc_nanotech_requirement(7)),
        RAC3NANOTECH.LEVEL_46: has_infobots(calc_nanotech_requirement(8)),
        RAC3NANOTECH.LEVEL_47: has_infobots(calc_nanotech_requirement(8)),
        RAC3NANOTECH.LEVEL_48: has_infobots(calc_nanotech_requirement(8)),
        RAC3NANOTECH.LEVEL_49: has_infobots(calc_nanotech_requirement(8)),
        RAC3NANOTECH.LEVEL_50: has_infobots(calc_nanotech_requirement(8)),
        RAC3NANOTECH.LEVEL_51: has_infobots(calc_nanotech_requirement(9)),
        RAC3NANOTECH.LEVEL_52: has_infobots(calc_nanotech_requirement(9)),
        RAC3NANOTECH.LEVEL_53: has_infobots(calc_nanotech_requirement(9)),
        RAC3NANOTECH.LEVEL_54: has_infobots(calc_nanotech_requirement(9)),
        RAC3NANOTECH.LEVEL_55: has_infobots(calc_nanotech_requirement(9)),
        RAC3NANOTECH.LEVEL_56: has_infobots(calc_nanotech_requirement(10)),
        RAC3NANOTECH.LEVEL_57: has_infobots(calc_nanotech_requirement(10)),
        RAC3NANOTECH.LEVEL_58: has_infobots(calc_nanotech_requirement(10)),
        RAC3NANOTECH.LEVEL_59: has_infobots(calc_nanotech_requirement(10)),
        RAC3NANOTECH.LEVEL_60: has_infobots(calc_nanotech_requirement(10)),
        RAC3NANOTECH.LEVEL_61: has_infobots(calc_nanotech_requirement(11)),
        RAC3NANOTECH.LEVEL_62: has_infobots(calc_nanotech_requirement(11)),
        RAC3NANOTECH.LEVEL_63: has_infobots(calc_nanotech_requirement(11)),
        RAC3NANOTECH.LEVEL_64: has_infobots(calc_nanotech_requirement(11)),
        RAC3NANOTECH.LEVEL_65: has_infobots(calc_nanotech_requirement(11)),
        RAC3NANOTECH.LEVEL_66: has_infobots(calc_nanotech_requirement(12)),
        RAC3NANOTECH.LEVEL_67: has_infobots(calc_nanotech_requirement(12)),
        RAC3NANOTECH.LEVEL_68: has_infobots(calc_nanotech_requirement(12)),
        RAC3NANOTECH.LEVEL_69: has_infobots(calc_nanotech_requirement(12)),
        RAC3NANOTECH.LEVEL_70: has_infobots(calc_nanotech_requirement(12)),
        RAC3NANOTECH.LEVEL_71: has_infobots(calc_nanotech_requirement(13)),
        RAC3NANOTECH.LEVEL_72: has_infobots(calc_nanotech_requirement(13)),
        RAC3NANOTECH.LEVEL_73: has_infobots(calc_nanotech_requirement(13)),
        RAC3NANOTECH.LEVEL_74: has_infobots(calc_nanotech_requirement(13)),
        RAC3NANOTECH.LEVEL_75: has_infobots(calc_nanotech_requirement(13)),
        RAC3NANOTECH.LEVEL_76: has_infobots(calc_nanotech_requirement(14)),
        RAC3NANOTECH.LEVEL_77: has_infobots(calc_nanotech_requirement(14)),
        RAC3NANOTECH.LEVEL_78: has_infobots(calc_nanotech_requirement(14)),
        RAC3NANOTECH.LEVEL_79: has_infobots(calc_nanotech_requirement(14)),
        RAC3NANOTECH.LEVEL_80: has_infobots(calc_nanotech_requirement(14)),
        RAC3NANOTECH.LEVEL_81: has_infobots(calc_nanotech_requirement(15)),
        RAC3NANOTECH.LEVEL_82: has_infobots(calc_nanotech_requirement(15)),
        RAC3NANOTECH.LEVEL_83: has_infobots(calc_nanotech_requirement(15)),
        RAC3NANOTECH.LEVEL_84: has_infobots(calc_nanotech_requirement(15)),
        RAC3NANOTECH.LEVEL_85: has_infobots(calc_nanotech_requirement(15)),
        RAC3NANOTECH.LEVEL_86: has_infobots(calc_nanotech_requirement(16)),
        RAC3NANOTECH.LEVEL_87: has_infobots(calc_nanotech_requirement(16)),
        RAC3NANOTECH.LEVEL_88: has_infobots(calc_nanotech_requirement(16)),
        RAC3NANOTECH.LEVEL_89: has_infobots(calc_nanotech_requirement(16)),
        RAC3NANOTECH.LEVEL_90: has_infobots(calc_nanotech_requirement(16)),
        RAC3NANOTECH.LEVEL_91: has_infobots(calc_nanotech_requirement(17)),
        RAC3NANOTECH.LEVEL_92: has_infobots(calc_nanotech_requirement(17)),
        RAC3NANOTECH.LEVEL_93: has_infobots(calc_nanotech_requirement(17)),
        RAC3NANOTECH.LEVEL_94: has_infobots(calc_nanotech_requirement(17)),
        RAC3NANOTECH.LEVEL_95: has_infobots(calc_nanotech_requirement(17)),
        RAC3NANOTECH.LEVEL_96: has_infobots(calc_nanotech_requirement(18)),
        RAC3NANOTECH.LEVEL_97: has_infobots(calc_nanotech_requirement(18)),
        RAC3NANOTECH.LEVEL_98: has_infobots(calc_nanotech_requirement(18)),
        RAC3NANOTECH.LEVEL_99: has_infobots(calc_nanotech_requirement(18)),
        RAC3NANOTECH.LEVEL_100: has_infobots(calc_nanotech_requirement(18)),
        RAC3NANOTECH.LEVEL_101: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_102: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_103: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_104: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_105: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_106: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_107: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_108: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_109: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_110: has_infobots(calc_nanotech_requirement(1, True)),
        RAC3NANOTECH.LEVEL_111: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_112: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_113: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_114: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_115: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_116: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_117: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_118: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_119: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_120: has_infobots(calc_nanotech_requirement(2, True)),
        RAC3NANOTECH.LEVEL_121: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_122: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_123: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_124: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_125: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_126: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_127: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_128: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_129: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_130: has_infobots(calc_nanotech_requirement(3, True)),
        RAC3NANOTECH.LEVEL_131: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_132: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_133: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_134: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_135: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_136: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_137: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_138: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_139: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_140: has_infobots(calc_nanotech_requirement(4, True)),
        RAC3NANOTECH.LEVEL_141: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_142: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_143: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_144: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_145: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_146: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_147: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_148: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_149: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_150: has_infobots(calc_nanotech_requirement(5, True)),
        RAC3NANOTECH.LEVEL_151: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_152: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_153: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_154: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_155: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_156: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_157: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_158: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_159: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_160: has_infobots(calc_nanotech_requirement(6, True)),
        RAC3NANOTECH.LEVEL_161: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_162: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_163: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_164: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_165: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_166: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_167: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_168: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_169: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_170: has_infobots(calc_nanotech_requirement(7, True)),
        RAC3NANOTECH.LEVEL_171: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_172: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_173: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_174: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_175: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_176: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_177: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_178: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_179: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_180: has_infobots(calc_nanotech_requirement(8, True)),
        RAC3NANOTECH.LEVEL_181: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_182: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_183: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_184: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_185: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_186: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_187: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_188: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_189: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_190: has_infobots(calc_nanotech_requirement(9, True)),
        RAC3NANOTECH.LEVEL_191: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_192: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_193: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_194: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_195: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_196: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_197: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_198: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_199: has_infobots(calc_nanotech_requirement(10, True)),
        RAC3NANOTECH.LEVEL_200: has_infobots(calc_nanotech_requirement(10, True)),

        RAC3WEAPONLEVEL.SHOCK_BLASTER_V2: Or(Has(RAC3ITEM.SHOCK_BLASTER), Has(RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER, 2)),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V3: Or(Has(RAC3ITEM.SHOCK_BLASTER), Has(RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER, 3)),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V4: Or(Has(RAC3ITEM.SHOCK_BLASTER), Has(RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER, 4)),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V5: Or(Has(RAC3ITEM.SHOCK_BLASTER), Has(RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER, 5)),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V6: mega_weapon_level(
            RAC3ITEM.SHOCK_BLASTER,
            RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER,
            RAC3ITEM.MEGA_SHOCK_CANNON_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.SHOCK_BLASTER,
                    RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER,
                    RAC3ITEM.MEGA_SHOCK_CANNON_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SHOCK_BLASTER_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.SHOCK_BLASTER,
                    RAC3ITEM.PROGRESSIVE_SHOCK_BLASTER,
                    RAC3ITEM.MEGA_SHOCK_CANNON_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V2:
            Or(Has(RAC3ITEM.NITRO_LAUNCHER), Has(RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER, 2)),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V3:
            Or(Has(RAC3ITEM.NITRO_LAUNCHER), Has(RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER, 3)),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V4:
            Or(Has(RAC3ITEM.NITRO_LAUNCHER), Has(RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER, 4)),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V5:
            Or(Has(RAC3ITEM.NITRO_LAUNCHER), Has(RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER, 5)),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V6: mega_weapon_level(
            RAC3ITEM.NITRO_LAUNCHER,
            RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER,
            RAC3ITEM.MEGA_NITRO_ERUPTOR_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.NITRO_LAUNCHER,
                    RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER,
                    RAC3ITEM.MEGA_NITRO_ERUPTOR_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.NITRO_LAUNCHER_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.NITRO_LAUNCHER,
                    RAC3ITEM.PROGRESSIVE_NITRO_LAUNCHER,
                    RAC3ITEM.MEGA_NITRO_ERUPTOR_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V2: Or(Has(RAC3ITEM.PLASMA_WHIP), Has(RAC3ITEM.PROGRESSIVE_PLASMA_WHIP, 2)),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V3: Or(Has(RAC3ITEM.PLASMA_WHIP), Has(RAC3ITEM.PROGRESSIVE_PLASMA_WHIP, 3)),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V4: Or(Has(RAC3ITEM.PLASMA_WHIP), Has(RAC3ITEM.PROGRESSIVE_PLASMA_WHIP, 4)),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V5: Or(Has(RAC3ITEM.PLASMA_WHIP), Has(RAC3ITEM.PROGRESSIVE_PLASMA_WHIP, 5)),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V6: mega_weapon_level(
            RAC3ITEM.PLASMA_WHIP,
            RAC3ITEM.PROGRESSIVE_PLASMA_WHIP,
            RAC3ITEM.MEGA_QUANTUM_WHIP_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.PLASMA_WHIP,
                    RAC3ITEM.PROGRESSIVE_PLASMA_WHIP,
                    RAC3ITEM.MEGA_QUANTUM_WHIP_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.PLASMA_WHIP_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.PLASMA_WHIP,
                    RAC3ITEM.PROGRESSIVE_PLASMA_WHIP,
                    RAC3ITEM.MEGA_QUANTUM_WHIP_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.N60_STORM_V2: Or(Has(RAC3ITEM.N60_STORM), Has(RAC3ITEM.PROGRESSIVE_N60_STORM, 2)),
        RAC3WEAPONLEVEL.N60_STORM_V3: Or(Has(RAC3ITEM.N60_STORM), Has(RAC3ITEM.PROGRESSIVE_N60_STORM, 3)),
        RAC3WEAPONLEVEL.N60_STORM_V4: Or(Has(RAC3ITEM.N60_STORM), Has(RAC3ITEM.PROGRESSIVE_N60_STORM, 4)),
        RAC3WEAPONLEVEL.N60_STORM_V5: Or(Has(RAC3ITEM.N60_STORM), Has(RAC3ITEM.PROGRESSIVE_N60_STORM, 5)),
        RAC3WEAPONLEVEL.N60_STORM_V6: mega_weapon_level(
            RAC3ITEM.N60_STORM,
            RAC3ITEM.PROGRESSIVE_N60_STORM,
            RAC3ITEM.MEGA_N90_HURRICANE_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.N60_STORM_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.N60_STORM,
                    RAC3ITEM.PROGRESSIVE_N60_STORM,
                    RAC3ITEM.MEGA_N90_HURRICANE_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.N60_STORM_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.N60_STORM,
                    RAC3ITEM.PROGRESSIVE_N60_STORM,
                    RAC3ITEM.MEGA_N90_HURRICANE_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.INFECTOR_V2: Or(Has(RAC3ITEM.INFECTOR), Has(RAC3ITEM.PROGRESSIVE_INFECTOR, 2)),
        RAC3WEAPONLEVEL.INFECTOR_V3: Or(Has(RAC3ITEM.INFECTOR), Has(RAC3ITEM.PROGRESSIVE_INFECTOR, 3)),
        RAC3WEAPONLEVEL.INFECTOR_V4: Or(Has(RAC3ITEM.INFECTOR), Has(RAC3ITEM.PROGRESSIVE_INFECTOR, 4)),
        RAC3WEAPONLEVEL.INFECTOR_V5: Or(Has(RAC3ITEM.INFECTOR), Has(RAC3ITEM.PROGRESSIVE_INFECTOR, 5)),
        RAC3WEAPONLEVEL.INFECTOR_V6: mega_weapon_level(
            RAC3ITEM.INFECTOR,
            RAC3ITEM.PROGRESSIVE_INFECTOR,
            RAC3ITEM.MEGA_INFECTO_BOMB_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.INFECTOR_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.INFECTOR,
                    RAC3ITEM.PROGRESSIVE_INFECTOR,
                    RAC3ITEM.MEGA_INFECTO_BOMB_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.INFECTOR_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.INFECTOR,
                    RAC3ITEM.PROGRESSIVE_INFECTOR,
                    RAC3ITEM.MEGA_INFECTO_BOMB_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SUCK_CANNON_V2: Or(Has(RAC3ITEM.SUCK_CANNON), Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, 2)),
        RAC3WEAPONLEVEL.SUCK_CANNON_V3: Or(Has(RAC3ITEM.SUCK_CANNON), Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, 3)),
        RAC3WEAPONLEVEL.SUCK_CANNON_V4: Or(Has(RAC3ITEM.SUCK_CANNON), Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, 4)),
        RAC3WEAPONLEVEL.SUCK_CANNON_V5: Or(Has(RAC3ITEM.SUCK_CANNON), Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, 5)),
        RAC3WEAPONLEVEL.SUCK_CANNON_V6: mega_weapon_level(
            RAC3ITEM.SUCK_CANNON,
            RAC3ITEM.PROGRESSIVE_SUCK_CANNON,
            RAC3ITEM.MEGA_VORTEX_CANNON_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.SUCK_CANNON_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.SUCK_CANNON,
                    RAC3ITEM.PROGRESSIVE_SUCK_CANNON,
                    RAC3ITEM.MEGA_VORTEX_CANNON_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SUCK_CANNON_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.SUCK_CANNON,
                    RAC3ITEM.PROGRESSIVE_SUCK_CANNON,
                    RAC3ITEM.MEGA_VORTEX_CANNON_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V2:
            Or(Has(RAC3ITEM.SPITTING_HYDRA), Has(RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA, 2)),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V3:
            Or(Has(RAC3ITEM.SPITTING_HYDRA), Has(RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA, 3)),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V4:
            Or(Has(RAC3ITEM.SPITTING_HYDRA), Has(RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA, 4)),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V5:
            Or(Has(RAC3ITEM.SPITTING_HYDRA), Has(RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA, 5)),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V6: mega_weapon_level(
            RAC3ITEM.SPITTING_HYDRA,
            RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA,
            RAC3ITEM.MEGA_TEMPEST_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.SPITTING_HYDRA,
                    RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA,
                    RAC3ITEM.MEGA_TEMPEST_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SPITTING_HYDRA_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.SPITTING_HYDRA,
                    RAC3ITEM.PROGRESSIVE_SPITTING_HYDRA,
                    RAC3ITEM.MEGA_TEMPEST_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V2:
            Or(Has(RAC3ITEM.AGENTS_OF_DOOM), Has(RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM, 2)),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V3:
            Or(Has(RAC3ITEM.AGENTS_OF_DOOM), Has(RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM, 3)),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V4:
            Or(Has(RAC3ITEM.AGENTS_OF_DOOM), Has(RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM, 4)),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V5:
            Or(Has(RAC3ITEM.AGENTS_OF_DOOM), Has(RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM, 5)),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V6: mega_weapon_level(
            RAC3ITEM.AGENTS_OF_DOOM,
            RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM,
            RAC3ITEM.MEGA_AGENTS_OF_DREAD_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.AGENTS_OF_DOOM,
                    RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM,
                    RAC3ITEM.MEGA_AGENTS_OF_DREAD_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.AGENTS_OF_DOOM_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.AGENTS_OF_DOOM,
                    RAC3ITEM.PROGRESSIVE_AGENTS_OF_DOOM,
                    RAC3ITEM.MEGA_AGENTS_OF_DREAD_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V2: Or(Has(RAC3ITEM.FLUX_RIFLE), Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, 2)),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V3: Or(Has(RAC3ITEM.FLUX_RIFLE), Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, 3)),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V4: Or(Has(RAC3ITEM.FLUX_RIFLE), Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, 4)),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V5: Or(Has(RAC3ITEM.FLUX_RIFLE), Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, 5)),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V6: mega_weapon_level(
            RAC3ITEM.FLUX_RIFLE,
            RAC3ITEM.PROGRESSIVE_FLUX_RIFLE,
            RAC3ITEM.MEGA_SPLITTER_RIFLE_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.FLUX_RIFLE,
                    RAC3ITEM.PROGRESSIVE_FLUX_RIFLE,
                    RAC3ITEM.MEGA_SPLITTER_RIFLE_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.FLUX_RIFLE_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.FLUX_RIFLE,
                    RAC3ITEM.PROGRESSIVE_FLUX_RIFLE,
                    RAC3ITEM.MEGA_SPLITTER_RIFLE_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.LAVA_GUN_V2: Or(Has(RAC3ITEM.LAVA_GUN), Has(RAC3ITEM.PROGRESSIVE_LAVA_GUN, 2)),
        RAC3WEAPONLEVEL.LAVA_GUN_V3: Or(Has(RAC3ITEM.LAVA_GUN), Has(RAC3ITEM.PROGRESSIVE_LAVA_GUN, 3)),
        RAC3WEAPONLEVEL.LAVA_GUN_V4: Or(Has(RAC3ITEM.LAVA_GUN), Has(RAC3ITEM.PROGRESSIVE_LAVA_GUN, 4)),
        RAC3WEAPONLEVEL.LAVA_GUN_V5: Or(Has(RAC3ITEM.LAVA_GUN), Has(RAC3ITEM.PROGRESSIVE_LAVA_GUN, 5)),
        RAC3WEAPONLEVEL.LAVA_GUN_V6: mega_weapon_level(
            RAC3ITEM.LAVA_GUN,
            RAC3ITEM.PROGRESSIVE_LAVA_GUN,
            RAC3ITEM.MEGA_LIQUID_NITROGEN_GUN_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.LAVA_GUN_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.LAVA_GUN,
                    RAC3ITEM.PROGRESSIVE_LAVA_GUN,
                    RAC3ITEM.MEGA_LIQUID_NITROGEN_GUN_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.LAVA_GUN_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.LAVA_GUN,
                    RAC3ITEM.PROGRESSIVE_LAVA_GUN,
                    RAC3ITEM.MEGA_LIQUID_NITROGEN_GUN_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.MINI_TURRET_V2: Or(Has(RAC3ITEM.MINI_TURRET), Has(RAC3ITEM.PROGRESSIVE_MINI_TURRET, 2)),
        RAC3WEAPONLEVEL.MINI_TURRET_V3: Or(Has(RAC3ITEM.MINI_TURRET), Has(RAC3ITEM.PROGRESSIVE_MINI_TURRET, 3)),
        RAC3WEAPONLEVEL.MINI_TURRET_V4: Or(Has(RAC3ITEM.MINI_TURRET), Has(RAC3ITEM.PROGRESSIVE_MINI_TURRET, 4)),
        RAC3WEAPONLEVEL.MINI_TURRET_V5: Or(Has(RAC3ITEM.MINI_TURRET), Has(RAC3ITEM.PROGRESSIVE_MINI_TURRET, 5)),
        RAC3WEAPONLEVEL.MINI_TURRET_V6: mega_weapon_level(
            RAC3ITEM.MINI_TURRET,
            RAC3ITEM.PROGRESSIVE_MINI_TURRET,
            RAC3ITEM.MEGA_MEGATURRET_GLOVE_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.MINI_TURRET_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.MINI_TURRET,
                    RAC3ITEM.PROGRESSIVE_MINI_TURRET,
                    RAC3ITEM.MEGA_MEGATURRET_GLOVE_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.MINI_TURRET_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.MINI_TURRET,
                    RAC3ITEM.PROGRESSIVE_MINI_TURRET,
                    RAC3ITEM.MEGA_MEGATURRET_GLOVE_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.ANNIHILATOR_V2: Or(Has(RAC3ITEM.ANNIHILATOR), Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, 2)),
        RAC3WEAPONLEVEL.ANNIHILATOR_V3: Or(Has(RAC3ITEM.ANNIHILATOR), Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, 3)),
        RAC3WEAPONLEVEL.ANNIHILATOR_V4: Or(Has(RAC3ITEM.ANNIHILATOR), Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, 4)),
        RAC3WEAPONLEVEL.ANNIHILATOR_V5: Or(Has(RAC3ITEM.ANNIHILATOR), Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, 5)),
        RAC3WEAPONLEVEL.ANNIHILATOR_V6: mega_weapon_level(
            RAC3ITEM.ANNIHILATOR,
            RAC3ITEM.PROGRESSIVE_ANNIHILATOR,
            RAC3ITEM.MEGA_DECIMATOR_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.ANNIHILATOR_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.ANNIHILATOR,
                    RAC3ITEM.PROGRESSIVE_ANNIHILATOR,
                    RAC3ITEM.MEGA_DECIMATOR_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.ANNIHILATOR_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.ANNIHILATOR,
                    RAC3ITEM.PROGRESSIVE_ANNIHILATOR,
                    RAC3ITEM.MEGA_DECIMATOR_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V2: Or(Has(RAC3ITEM.HOLO_SHIELD), Has(RAC3ITEM.PROGRESSIVE_HOLO_SHIELD, 2)),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V3: Or(Has(RAC3ITEM.HOLO_SHIELD), Has(RAC3ITEM.PROGRESSIVE_HOLO_SHIELD, 3)),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V4: Or(Has(RAC3ITEM.HOLO_SHIELD), Has(RAC3ITEM.PROGRESSIVE_HOLO_SHIELD, 4)),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V5: Or(Has(RAC3ITEM.HOLO_SHIELD), Has(RAC3ITEM.PROGRESSIVE_HOLO_SHIELD, 5)),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V6: mega_weapon_level(
            RAC3ITEM.HOLO_SHIELD,
            RAC3ITEM.PROGRESSIVE_HOLO_SHIELD,
            RAC3ITEM.MEGA_ULTRASHIELD_LAUNCHER_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.HOLO_SHIELD,
                    RAC3ITEM.PROGRESSIVE_HOLO_SHIELD,
                    RAC3ITEM.MEGA_ULTRASHIELD_LAUNCHER_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.HOLO_SHIELD_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.HOLO_SHIELD,
                    RAC3ITEM.PROGRESSIVE_HOLO_SHIELD,
                    RAC3ITEM.MEGA_ULTRASHIELD_LAUNCHER_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.DISC_BLADE_V2: Or(Has(RAC3ITEM.DISC_BLADE), Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, 2)),
        RAC3WEAPONLEVEL.DISC_BLADE_V3: Or(Has(RAC3ITEM.DISC_BLADE), Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, 3)),
        RAC3WEAPONLEVEL.DISC_BLADE_V4: Or(Has(RAC3ITEM.DISC_BLADE), Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, 4)),
        RAC3WEAPONLEVEL.DISC_BLADE_V5: Or(Has(RAC3ITEM.DISC_BLADE), Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, 5)),
        RAC3WEAPONLEVEL.DISC_BLADE_V6: mega_weapon_level(
            RAC3ITEM.DISC_BLADE,
            RAC3ITEM.PROGRESSIVE_DISC_BLADE,
            RAC3ITEM.MEGA_MULTI_DISC_GUN_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.DISC_BLADE_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.DISC_BLADE,
                    RAC3ITEM.PROGRESSIVE_DISC_BLADE,
                    RAC3ITEM.MEGA_MULTI_DISC_GUN_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.DISC_BLADE_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.DISC_BLADE,
                    RAC3ITEM.PROGRESSIVE_DISC_BLADE,
                    RAC3ITEM.MEGA_MULTI_DISC_GUN_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V2: Or(Has(RAC3ITEM.RIFT_INDUCER), Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 2)),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V3: Or(Has(RAC3ITEM.RIFT_INDUCER), Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 3)),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V4: Or(Has(RAC3ITEM.RIFT_INDUCER), Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 4)),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V5: Or(Has(RAC3ITEM.RIFT_INDUCER), Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 5)),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V6: mega_weapon_level(
            RAC3ITEM.RIFT_INDUCER,
            RAC3ITEM.PROGRESSIVE_RIFT_INDUCER,
            RAC3ITEM.MEGA_RIFT_RIPPER_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.RIFT_INDUCER,
                    RAC3ITEM.PROGRESSIVE_RIFT_INDUCER,
                    RAC3ITEM.MEGA_RIFT_RIPPER_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.RIFT_INDUCER_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.RIFT_INDUCER,
                    RAC3ITEM.PROGRESSIVE_RIFT_INDUCER,
                    RAC3ITEM.MEGA_RIFT_RIPPER_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V2: Or(Has(RAC3ITEM.QWACK_O_RAY), Has(RAC3ITEM.PROGRESSIVE_QWACK_O_RAY, 2)),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V3: Or(Has(RAC3ITEM.QWACK_O_RAY), Has(RAC3ITEM.PROGRESSIVE_QWACK_O_RAY, 3)),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V4: Or(Has(RAC3ITEM.QWACK_O_RAY), Has(RAC3ITEM.PROGRESSIVE_QWACK_O_RAY, 4)),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V5: Or(Has(RAC3ITEM.QWACK_O_RAY), Has(RAC3ITEM.PROGRESSIVE_QWACK_O_RAY, 5)),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V6: mega_weapon_level(
            RAC3ITEM.QWACK_O_RAY,
            RAC3ITEM.PROGRESSIVE_QWACK_O_RAY,
            RAC3ITEM.MEGA_QWACK_O_BLITZER_UPGRADE,
            6,
        ),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.QWACK_O_RAY,
                    RAC3ITEM.PROGRESSIVE_QWACK_O_RAY,
                    RAC3ITEM.MEGA_QWACK_O_BLITZER_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.QWACK_O_RAY_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.QWACK_O_RAY,
                    RAC3ITEM.PROGRESSIVE_QWACK_O_RAY,
                    RAC3ITEM.MEGA_QWACK_O_BLITZER_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.BOUNCER_V2:
            And(Or(Has(RAC3ITEM.BOUNCER), Has(RAC3ITEM.PROGRESSIVE_BOUNCER, 2)), can_earn_good_exp),
        RAC3WEAPONLEVEL.BOUNCER_V3:
            And(Or(Has(RAC3ITEM.BOUNCER), Has(RAC3ITEM.PROGRESSIVE_BOUNCER, 3)), can_earn_good_exp),
        RAC3WEAPONLEVEL.BOUNCER_V4:
            And(Or(Has(RAC3ITEM.BOUNCER), Has(RAC3ITEM.PROGRESSIVE_BOUNCER, 4)), can_earn_good_exp),
        RAC3WEAPONLEVEL.BOUNCER_V5:
            And(Or(Has(RAC3ITEM.BOUNCER), Has(RAC3ITEM.PROGRESSIVE_BOUNCER, 5)), can_earn_good_exp),
        RAC3WEAPONLEVEL.BOUNCER_V6:
            And(
                mega_weapon_level(
                    RAC3ITEM.BOUNCER,
                    RAC3ITEM.PROGRESSIVE_BOUNCER,
                    RAC3ITEM.MEGA_HEAVY_BOUNCER_UPGRADE,
                    6,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.BOUNCER_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.BOUNCER,
                    RAC3ITEM.PROGRESSIVE_BOUNCER,
                    RAC3ITEM.MEGA_HEAVY_BOUNCER_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.BOUNCER_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.BOUNCER,
                    RAC3ITEM.PROGRESSIVE_BOUNCER,
                    RAC3ITEM.MEGA_HEAVY_BOUNCER_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.PLASMA_COIL_V2:
            And(Or(Has(RAC3ITEM.PLASMA_COIL), Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, 2)), can_earn_good_exp),
        RAC3WEAPONLEVEL.PLASMA_COIL_V3:
            And(Or(Has(RAC3ITEM.PLASMA_COIL), Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, 3)), can_earn_good_exp),
        RAC3WEAPONLEVEL.PLASMA_COIL_V4:
            And(Or(Has(RAC3ITEM.PLASMA_COIL), Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, 4)), can_earn_good_exp),
        RAC3WEAPONLEVEL.PLASMA_COIL_V5:
            And(Or(Has(RAC3ITEM.PLASMA_COIL), Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, 5)), can_earn_good_exp),
        RAC3WEAPONLEVEL.PLASMA_COIL_V6:
            And(
                mega_weapon_level(
                    RAC3ITEM.PLASMA_COIL,
                    RAC3ITEM.PROGRESSIVE_PLASMA_COIL,
                    RAC3ITEM.MEGA_PLASMA_STORM_UPGRADE,
                    6,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.PLASMA_COIL_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.PLASMA_COIL,
                    RAC3ITEM.PROGRESSIVE_PLASMA_COIL,
                    RAC3ITEM.MEGA_PLASMA_STORM_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.PLASMA_COIL_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.PLASMA_COIL,
                    RAC3ITEM.PROGRESSIVE_PLASMA_COIL,
                    RAC3ITEM.MEGA_PLASMA_STORM_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V2:
            And(Or(Has(RAC3ITEM.SHIELD_CHARGER), Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 2)), can_earn_good_exp),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V3:
            And(Or(Has(RAC3ITEM.SHIELD_CHARGER), Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 3)), can_earn_good_exp),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V4:
            And(Or(Has(RAC3ITEM.SHIELD_CHARGER), Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 4)), can_earn_good_exp),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V5:
            And(Or(Has(RAC3ITEM.SHIELD_CHARGER), Has(RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER, 5)), can_earn_good_exp),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V6:
            And(
                mega_weapon_level(
                    RAC3ITEM.SHIELD_CHARGER,
                    RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER,
                    RAC3ITEM.MEGA_TESLA_BARRIER_UPGRADE,
                    6,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V7:
            And(
                mega_weapon_level(
                    RAC3ITEM.SHIELD_CHARGER,
                    RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER,
                    RAC3ITEM.MEGA_TESLA_BARRIER_UPGRADE,
                    7,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.SHIELD_CHARGER_V8:
            And(
                mega_weapon_level(
                    RAC3ITEM.SHIELD_CHARGER,
                    RAC3ITEM.PROGRESSIVE_SHIELD_CHARGER,
                    RAC3ITEM.MEGA_TESLA_BARRIER_UPGRADE,
                    8,
                ),
                can_earn_good_exp,
            ),
        RAC3WEAPONLEVEL.RY3N0_V2: And(Or(Has(RAC3ITEM.RY3N0), Has(RAC3ITEM.PROGRESSIVE_RY3N0, 2)), can_earn_good_exp),
        RAC3WEAPONLEVEL.RY3N0_V3: And(Or(Has(RAC3ITEM.RY3N0), Has(RAC3ITEM.PROGRESSIVE_RY3N0, 3)), can_earn_good_exp),
        RAC3WEAPONLEVEL.RY3N0_V4: And(Or(Has(RAC3ITEM.RY3N0), Has(RAC3ITEM.PROGRESSIVE_RY3N0, 4)), can_earn_good_exp),
        RAC3WEAPONLEVEL.RY3N0_V5: And(Or(Has(RAC3ITEM.RY3N0), Has(RAC3ITEM.PROGRESSIVE_RY3N0, 5)), can_earn_good_exp),
    }

    event_rules_dict: dict[str, Rule["RaC3World"]] = {
        RAC3EVENT.FLORANA_QWARK[0]: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
        ),
        RAC3EVENT.FLORANA_COMPLETE[0]: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS,
        ),

        RAC3EVENT.PHOENIX_MUSEUM[0]: all_locations_with_tag(RAC3TAG.TROPHY),

        RAC3EVENT.NANOTECH[0]: rules_dict.get(f"Nanotech Milestone: {world.options.goal_nano.value}", True_()),

        RAC3EVENT.T_BOLT[0]:
            Has(RAC3ITEM.TITANIUM_BOLT, FromOption(GoalTbolts))
            | ReachableLocations(
                goal_titanium_bolt_locations, world.options.goal_tbolts.value, options=VANILLA_TITANIUM_BOLTS,
            ),

        RAC3EVENT.SKILLS[0]: ReachableLocations(skillpoint_locations, world.options.goal_skillpoints.value),

        RAC3EVENT.PLANETS[0]: HasFromList(*planets, count=FromOption(GoalPlanets)),

        RAC3EVENT.COMPLETION[0]: ReachableLocations(completion_locations, required_completion_count),

        RAC3EVENT.MARCADIA_COMPLETE[0]: Has(RAC3ITEM.REFRACTOR),

        RAC3EVENT.AN_PRIZE[0]: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3EVENT.AN_TWO[0]: Has(RAC3ITEM.ANNIHILATION_NATION_1),
        RAC3EVENT.AN_SCORPIO[0]: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3EVENT.AN_QWARK[0]: Has(RAC3ITEM.ANNIHILATION_NATION_2),
        RAC3EVENT.AN_COMPLETE[0]: HasAll(*NATION_INFOBOTS),

        RAC3EVENT.SEWER[0]:
            rules_dict.get(f"Aquatos: {world.options.goal_crystal.value} Sewer Crystal Traded", True_())
            & Has(
                RAC3ITEM.AQUATOS,
                options=(OptionFilter(GoalCrystal, 0, operator="gt"),),
                filtered_resolution=True,
            ),
        # RAC3EVENT.AQUATOS_COMPLETE[0]

        # RAC3EVENT.NOID_BOSS[0]
        # RAC3EVENT.TYHRRANOSIS_COMPLETE[0]

        RAC3EVENT.DAXX_WARSHIP[0]: Has(RAC3ITEM.HYPERSHOT),
        RAC3EVENT.DAXX_COMPLETE[0]: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.HACKER),

        RAC3EVENT.OBANI_GEMINI_COMPLETE[0]: Has(RAC3ITEM.REFRACTOR),

        # RAC3EVENT.BLACKWATER_CITY_COMPLETE[0]

        # RAC3EVENT.HOLOSTAR_TALOS[0]
        RAC3EVENT.HOLOSTAR_COMPLETE[0]: HasAll(RAC3ITEM.HYPERSHOT, RAC3ITEM.HACKER),

        RAC3EVENT.DRACO_GEARS[0]: Has(RAC3ITEM.GRAV_BOOTS),
        RAC3EVENT.OBANI_DRACO_COMPLETE[0]: Has(RAC3ITEM.GRAV_BOOTS),

        RAC3EVENT.ZELDRIN_STARPORT_COMPLETE[0]: HasAny(
            RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK,
            RAC3ITEM.CHARGE_BOOTS,
        ),

        RAC3EVENT.METROPOLIS_KLUNK[0]: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.REFRACTOR),
        RAC3EVENT.METROPOLIS_COMPLETE[0]: HasAll(RAC3ITEM.GRAV_BOOTS, RAC3ITEM.REFRACTOR),

        # RAC3EVENT.CRASH_SITE_COMPLETE[0]
        RAC3EVENT.ARIDIA_COMPLETE[0]:
            Or(
                HasAny(
                    RAC3ITEM.GRAV_BOOTS, RAC3ITEM.RIFT_INDUCER, RAC3ITEM.FLUX_RIFLE, RAC3ITEM.ANNIHILATOR,
                    RAC3ITEM.RY3N0, RAC3ITEM.SUCK_CANNON, RAC3ITEM.DISC_BLADE, RAC3ITEM.PLASMA_COIL,
                ),
                Has(RAC3ITEM.PROGRESSIVE_RIFT_INDUCER, 2 if progressive_requirement == 1 else progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_FLUX_RIFLE, progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_ANNIHILATOR, progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_RY3N0, progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_SUCK_CANNON, progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_DISC_BLADE, progressive_requirement),
                Has(RAC3ITEM.PROGRESSIVE_PLASMA_COIL, progressive_requirement),
            ),

        RAC3EVENT.HIDEOUT_QWARK[0]:
            And(
                HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS),
            ),
        RAC3EVENT.HIDEOUT_COMPLETE[0]:
            And(
                HasAll(RAC3ITEM.WARP_PAD, RAC3ITEM.HYPERSHOT),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK, RAC3ITEM.CHARGE_BOOTS),
            ),

        # RAC3EVENT.KOROS_COMPLETE[0]

        RAC3EVENT.CC_ACCESS[0]: command_center_goals,

        RAC3EVENT.COMMAND_CENTER_NEFARIOUS[0]:
            And(
                HasAll(
                    RAC3ITEM.HYPERSHOT, RAC3ITEM.GRAV_BOOTS, RAC3ITEM.TYHRRA_GUISE, RAC3ITEM.HACKER, RAC3ITEM.REFRACTOR,
                ),
                HasAny(RAC3ITEM.HELI_PACK, RAC3ITEM.THRUSTER_PACK, RAC3ITEM.CLANK, RAC3ITEM.PROGRESSIVE_PACK),
            ),
        RAC3EVENT.COMMAND_CENTER_BIOBLITERATOR[0]: Has(RAC3EVENT.COMMAND_CENTER_NEFARIOUS[1]),

        RAC3EVENT.VICTORY[0]: victory_goals,
    }
    for entrance in world.get_entrances():
        rule = region_rules_dict.get(entrance.name)
        if rule is not None:
            world.set_rule(entrance, rule)

    # Disabled checks may still be events with the same name and access requirements.
    for location in locations:
        location_rule = rules_dict.get(location.name)
        event_rule = event_rules_dict.get(location.name)
        if location_rule is not None and event_rule is not None:
            world.set_rule(location, location_rule & event_rule)
        elif location_rule is not None:
            world.set_rule(location, location_rule)
        elif event_rule is not None:
            world.set_rule(location, event_rule)

    world.set_completion_rule(Has(RAC3EVENT.VICTORY[1]))
