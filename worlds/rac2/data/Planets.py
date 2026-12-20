from typing import Set

from ..TextManager import COLOR_ORANGE, COLOR_WHITE
from .Locations import *


class PlanetData(NamedTuple):
    name: str
    number: int
    locations: Sequence[LocationData] = []


ARANOS_TUTORIAL = PlanetData("Aranos Tutorial", 0)
OOZLA = PlanetData("Oozla", 1, [
    OOZLA_OUTSIDE_MEGACORP_STORE,
    OOZLA_END_STORE_CUTSCENE,
    OOZLA_MEGACORP_SCIENTIST,
    OOZLA_TRACTOR_PUZZLE_PB,
    OOZLA_SWAMP_RUINS_PB,
    OOZLA_SWAMP_MONSTER_II,
    OOZLA_VENDOR_WEAPON_1,
    OOZLA_VENDOR_WEAPON_2,
])
MAKTAR_NEBULA = PlanetData("Maktar Nebula", 2, [
    MAKTAR_ARENA_CHALLENGE,
    MAKTAR_PHOTO_BOOTH,
    MAKTAR_DEACTIVATE_JAMMING_ARRAY,
    MAKTAR_JAMMING_ARRAY_PB,
    MAKTAR_CRANE_PB,
    MAKTAR_ARENA_HAZARD_CHALLENGE,
    MAKTAR_ARENA_CHAINBLADE_CHALLENGE,
    MAKTAR_ARENA_TIME_CHALLENGE_30,
    MAKTAR_ARENA_BRAWLER,
    MAKTAR_ARENA_TIME_CHALLENGE_60,
    MAKTAR_ARENA_MEGA_CHALLENGE,
    MAKTAR_ARENA_LANCER_CHALLENGE,
    MAKTAR_ARENA_NUKE_CHALLENGE,
    MAKTAR_ARENA_TAG_TEAM_BATTLE,
    MAKTAR_ARENA_ENDURANCE_CHALLENGE,
    MAKTAR_ARENA_ULTIMATE_CHALLENGE,
    # MAKTAR_ARENA_TIME_AVOIDANCE,
    # MAKTAR_ARENA8WRENCH_CHALLENGE,
])
ENDAKO = PlanetData("Endako", 3, [
    ENDAKO_CLANK_APARTMENT_SS,
    ENDAKO_CLANK_APARTMENT_GB,
    ENDAKO_RESCUE_CLANK_HELI,
    ENDAKO_RESCUE_CLANK_THRUSTER,
    ENDAKO_LEDGE_PB,
    ENDAKO_CRANE_PB,
    ENDAKO_CRANE_NT,
    ENDAKO_VENDOR_WEAPON_1,
    ENDAKO_VENDOR_WEAPON_2,
])
BARLOW = PlanetData("Barlow", 4, [
    BARLOW_INVENTOR,
    BARLOW_HOVERBIKE_RACE_TRANSMISSION,
    BARLOW_HOVERBIKE_RACE_PB,
    BARLOW_HOUND_CAVE_PB,
    BARLOW_VENDOR_WEAPON,
    BARLOW_GADGETRON_1,
    BARLOW_GADGETRON_2,
    BARLOW_GADGETRON_3,
    BARLOW_GADGETRON_4,
    BARLOW_GADGETRON_5,
    BARLOW_GADGETRON_6,
    BARLOW_HOVERBIKE_RACE_2,
    BARLOW_HOVERBIKE_RACE_3,
    BARLOW_HOVERBIKE_RACE_4,
    BARLOW_HOVERBIKE_RACE_5,
])
FELTZIN_SYSTEM = PlanetData("Feltzin System", 5, [
    FELTZIN_DEFEAT_THUG_SHIPS,
    FELTZIN_RACE_PB,
    FELTZIN_CARGO_BAY_NT,
    FELTZIN_DESTROY_SPACE_WASPS,
    FELTZIN_FIGHT_ACE_THUGS,
    FELTZIN_RACE,
])
NOTAK = PlanetData("Notak", 6, [
    NOTAK_TOP_PIER_TELESCREEN,
    NOTAK_WORKER_BOTS,
    NOTAK_BEHIND_BUILDING_PB,
    NOTAK_PROMENADE_SIGN_PB,
    NOTAK_TIMED_DYNAMO_PB,
    NOTAK_PROMENADE_END_NT,
    NOTAK_VENDOR_WEAPON,
])
SIBERIUS = PlanetData("Siberius", 7, [
    SIBERIUS_DEFEAT_THIEF,
    SIBERIUS_FLAMEBOT_LEDGE_PB,
    SIBERIUS_FENCED_AREA_PB,
])
TABORA = PlanetData("Tabora", 8, [
    TABORA_MEET_ANGELA,
    TABORA_UNDERGROUND_MINES_END,
    TABORA_UNDERGROUND_MINES_PB,
    TABORA_CANYON_GLIDE_PB,
    TABORA_NORTHEAST_DESERT_PB,
    TABORA_CANYON_GLIDE_PILLAR_NT,
    TABORA_OMNIWRENCH_10000,
    TABORA_VENDOR_WEAPON_1,
    TABORA_VENDOR_WEAPON_2,
])
DOBBO = PlanetData("Dobbo", 9, [
    DOBBO_DEFEAT_THUG_LEADER,
    DOBBO_FACILITY_TERMINAL,
    DOBBO_SPIDERBOT_ROOM_PB,
    DOBBO_FACILITY_GLIDE_PB,
    DOBBO_FACILITY_GLIDE_NT,
    DOBBO_VENDOR_WEAPON,
])
HRUGIS_CLOUD = PlanetData("Hrugis Cloud", 10, [
    HRUGIS_DESTROY_DEFENSES,
    HRUGIS_RACE_PB,
    HRUGIS_SABOTEURS,
    HRUGIS_BERSERK_DRONES,
    HRUGIS_RACE,
])
JOBA = PlanetData("Joba", 11, [
    JOBA_FIRST_HOVERBIKE_RACE,
    JOBA_SHADY_SALESMAN,
    JOBA_ARENA_BATTLE,
    JOBA_ARENA_CAGE_MATCH,
    JOBA_HIDDEN_CLIFF_PB,
    JOBA_LEVITATOR_TOWER_PB,
    JOBA_HOVERBIKE_RACE_SHORTCUT_NT,
    JOBA_TIMED_DYNAMO_NT,
    JOBA_VENDOR_WEAPON_1,
    JOBA_VENDOR_WEAPON_2,
    JOBA_ARENA_ARACHNOID_BATTLE,
    JOBA_ARENA_DAMAGE_AVOIDANCE_CHALLENGE,
    JOBA_ARENA_HAZARD_CAGE_MATCH,
    JOBA_ARENA_TIME_CHALLENGE_90,
    JOBA_ARENA_MEGAPEDE_BATTLE,
    JOBA_ARENA_WRENCH_CHALLENGE,
    JOBA_ARENA_TIMED_LANCER_60,
    JOBA_ARENA_TIMED_MEGAPEDE,
    JOBA_ARENA_IMPOSSIBLE_CHALLENGE,
    # JOBA_ARENA_DAMAGE_AVOIDANCE,
    # JOBA_ARENA_TIMED_CAGE_MATCH_100,
    JOBA_HOVERBIKE_RACE_2,
    JOBA_HOVERBIKE_RACE_3,
    JOBA_HOVERBIKE_RACE_4,
    JOBA_HOVERBIKE_RACE_5,
])
TODANO = PlanetData("Todano", 12, [
    TODANO_SEARCH_ROCKET_SILO,
    TODANO_STUART_ZURGO_TRADE,
    TODANO_FACILITY_INTERIOR,
    TODANO_NEAR_STUART_ZURGO_PB,
    TODANO_END_TOUR_PB,
    TODANO_SPIDERBOT_CONVEYOR_PB,
    TODANO_ROCKET_SILO_NT,
    TODANO_VENDOR_WEAPON,
])
BOLDAN = PlanetData("Boldan", 13, [
    BOLDAN_FIND_FIZZWIDGET,
    BOLDAN_SPIDERBOT_ALLEY_PB,
    BOLDAN_FLOATING_PLATFORM_PB,
    BOLDAN_UPPER_DOME_PB,
    BOLDAN_FOUNTAIN_NT,
])
ARANOS_PRISON = PlanetData("Aranos Prison", 14, [
    ARANOS_CONTROL_ROOM,
    ARANOS_PLUMBER,
    ARANOS_UNDER_SHIP_PB,
    ARANOS_OMNIWRENCH_12000,
    ARANOS_VENDOR_WEAPON_1,
    ARANOS_VENDOR_WEAPON_2,
])
GORN = PlanetData("Gorn", 15, [
    GORN_DEFEAT_THUG_FLEET,
    GORN_RACE_PB,
    GORN_FIGHT_BANDITS,
    GORN_GHOST_SHIP,
    GORN_RACE,
])
SNIVELAK = PlanetData("Snivelak", 16, [
    SNIVELAK_RESCUE_ANGELA,
    SNIVELAK_DYNAMO_PLATFORMS_PB,
    SNIVELAK_SWINGSHOT_TOWER_NT,
])
SMOLG = PlanetData("Smolg", 17, [
    SMOLG_BALLOON_TRANSMISSION,
    SMOLG_DISTRIBUTION_FACILITY_END,
    SMOLG_MUTANT_CRAB,
    SMOLG_FLOATING_PLATFORM_PB,
    SMOLG_WAREHOUSE_PB,
])
DAMOSEL = PlanetData("Damosel", 18, [
    DAMOSEL_HYPNOTIST,
    DAMOSEL_TRAIN_RAILS,
    DAMOSEL_DEFEAT_MOTHERSHIP,
    DAMOSEL_FROZEN_FOUNTAIN_PB,
    DAMOSEL_PYRAMID_PB,
])
GRELBIN = PlanetData("Grelbin", 19, [
    GRELBIN_FIND_ANGELA,
    GRELBIN_MYSTIC_MORE_MOONSTONES,
    GRELBIN_ICE_PLAINS_PB,
    GRELBIN_UNDERWATER_TUNNEL_PB,
    GRELBIN_YETI_CAVE_PB,
])
YEEDIL = PlanetData("Yeedil", 20, [
    YEEDIL_DEFEAT_MUTATED_PROTOPET,
    YEEDIL_BRIDGE_GRINDRAIL_PB,
    YEEDIL_TRACTOR_PILLAR_PB,
])
DOBBO_ORBIT = PlanetData("Dobbo Orbit", 22)
DAMOSEL_ORBIT = PlanetData("Damosel Orbit", 23)
SHIP_SHACK = PlanetData("Ship Shack", 24)
WUPASH_NEBULA = PlanetData("Wupash Nebula", 25)
JAMMING_ARRAY = PlanetData("Jamming Array", 26)
INSOMNIAC_MUSEUM = PlanetData("Insomniac Museum", 30)

LOGIC_PLANETS: Sequence[PlanetData] = [
    OOZLA,
    MAKTAR_NEBULA,
    ENDAKO,
    BARLOW,
    FELTZIN_SYSTEM,
    NOTAK,
    SIBERIUS,
    TABORA,
    DOBBO,
    HRUGIS_CLOUD,
    JOBA,
    TODANO,
    BOLDAN,
    ARANOS_PRISON,
    GORN,
    SNIVELAK,
    SMOLG,
    DAMOSEL,
    GRELBIN,
    YEEDIL,
]

ALL_LOCATIONS: Sequence[LocationData] = [
    location
    for locations in [planet.locations for planet in LOGIC_PLANETS]
    for location in locations
]


def get_location_groups() -> Dict[str, Set[str]]:
    groups: Dict[str, Set[str]] = {}
    for planet in LOGIC_PLANETS:
        groups[planet.name] = {
            loc.name for loc in planet.locations
            if loc.location_id is not None
        }
    groups.update({
        "Spaceship": {
            *groups[FELTZIN_SYSTEM.name],
            *groups[HRUGIS_CLOUD.name],
            *groups[GORN.name]
        },
        "Hoverbike": {
            BARLOW_HOVERBIKE_RACE_TRANSMISSION.name,
            BARLOW_HOVERBIKE_RACE_2.name,
            BARLOW_HOVERBIKE_RACE_3.name,
            BARLOW_HOVERBIKE_RACE_4.name,
            BARLOW_HOVERBIKE_RACE_5.name,
            BARLOW_HOVERBIKE_RACE_PB.name,
            JOBA_FIRST_HOVERBIKE_RACE.name,
            JOBA_HOVERBIKE_RACE_2.name,
            JOBA_HOVERBIKE_RACE_3.name,
            JOBA_HOVERBIKE_RACE_4.name,
            JOBA_HOVERBIKE_RACE_5.name,
            JOBA_HOVERBIKE_RACE_SHORTCUT_NT.name,
        },
        "Giant Clank": {
            DOBBO_DEFEAT_THUG_LEADER.name,
            DAMOSEL_DEFEAT_MOTHERSHIP.name,
        },
        "Arena": {
            MAKTAR_ARENA_CHALLENGE.name,
            MAKTAR_ARENA_HAZARD_CHALLENGE.name,
            MAKTAR_ARENA_CHAINBLADE_CHALLENGE.name,
            MAKTAR_ARENA_TIME_CHALLENGE_30.name,
            MAKTAR_ARENA_BRAWLER.name,
            MAKTAR_ARENA_TIME_CHALLENGE_60.name,
            MAKTAR_ARENA_MEGA_CHALLENGE.name,
            MAKTAR_ARENA_LANCER_CHALLENGE.name,
            MAKTAR_ARENA_NUKE_CHALLENGE.name,
            MAKTAR_ARENA_TAG_TEAM_BATTLE.name,
            MAKTAR_ARENA_ENDURANCE_CHALLENGE.name,
            MAKTAR_ARENA_ULTIMATE_CHALLENGE.name,
            JOBA_ARENA_BATTLE.name,
            JOBA_ARENA_CAGE_MATCH.name,
            JOBA_ARENA_ARACHNOID_BATTLE.name,
            JOBA_ARENA_DAMAGE_AVOIDANCE_CHALLENGE.name,
            JOBA_ARENA_HAZARD_CAGE_MATCH.name,
            JOBA_ARENA_TIME_CHALLENGE_90.name,
            JOBA_ARENA_MEGAPEDE_BATTLE.name,
            JOBA_ARENA_WRENCH_CHALLENGE.name,
            JOBA_ARENA_TIMED_LANCER_60.name,
            JOBA_ARENA_TIMED_MEGAPEDE.name,
            JOBA_ARENA_IMPOSSIBLE_CHALLENGE.name,
        },
        "Tanky Bosses": {
            SNIVELAK_RESCUE_ANGELA.name,
            OOZLA_SWAMP_MONSTER_II.name,
            DOBBO_DEFEAT_THUG_LEADER.name,
            DAMOSEL_DEFEAT_MOTHERSHIP.name,
        },
    })

    return groups


class SpaceshipSystemTextInfo(NamedTuple):
    challenge_descriptions: Sequence[int]
    challenge_locations: Sequence[int]
    perfect_race_location: int
    challenge_1_completed_text: int


# This dictionary is used by the `process_spaceship_text` function in the game client in order to know how to properly
# set dynamic text in the spaceship challenge menus
SPACESHIP_SYSTEMS: Dict[int, SpaceshipSystemTextInfo] = {
    FELTZIN_SYSTEM.number: SpaceshipSystemTextInfo(
        challenge_descriptions=[0x2FDB, 0x2FDD, 0x2FDC, 0x2FDF],
        challenge_locations=[
            FELTZIN_DEFEAT_THUG_SHIPS.location_id,
            FELTZIN_DESTROY_SPACE_WASPS.location_id,
            FELTZIN_FIGHT_ACE_THUGS.location_id,
            FELTZIN_RACE.location_id
        ],
        perfect_race_location=FELTZIN_RACE_PB.location_id,
        challenge_1_completed_text=0x11F5,
    ),
    HRUGIS_CLOUD.number: SpaceshipSystemTextInfo(
        challenge_descriptions=[0x2FE7, 0x2FE8, 0x2FE9, 0x2FEB],
        challenge_locations=[
            HRUGIS_DESTROY_DEFENSES.location_id,
            HRUGIS_SABOTEURS.location_id,
            HRUGIS_BERSERK_DRONES.location_id,
            HRUGIS_RACE.location_id
        ],
        perfect_race_location=HRUGIS_RACE_PB.location_id,
        challenge_1_completed_text=0x11FB,
    ),
    GORN.number: SpaceshipSystemTextInfo(
        challenge_descriptions=[0x2FEF, 0x2FF0, 0x2FF1, 0x2FF2],
        challenge_locations=[
            GORN_DEFEAT_THUG_FLEET.location_id,
            GORN_FIGHT_BANDITS.location_id,
            GORN_GHOST_SHIP.location_id,
            GORN_RACE.location_id
        ],
        perfect_race_location=GORN_RACE_PB.location_id,
        challenge_1_completed_text=0x11FF,
    )
}


class ArenaSystemTextInfo(NamedTuple):
    challenge_description_offsets: Sequence[int]
    challenge_descriptions: Sequence[str]
    challenge_locations: Sequence[int]


# This dictionary is used by the `process_arena_text` function in the game client in order to know how to properly
# set dynamic text in the arena challenge menus
ARENA_SYSTEMS: Dict[int, ArenaSystemTextInfo] = {
    MAKTAR_NEBULA.number: ArenaSystemTextInfo(# Battle for the Electrolyzer: 0x1B7E650
        challenge_description_offsets=[
            0x2F48,
            0x2F4E,
            0x2F49,
            0x2F4D,
            0x2F4A,
            0x2F4F,
            0x2F4C,
            0x2F6E,
            0x3240,
            0x2F4B,
            0x2F50,
            0x2F51,
            # Those are NG+ challenges, not tested
            0x3241,
            0x3242
        ],
        challenge_descriptions=[
            "Battle for the Electrolyzer",
            "Hazard Challenge",
            "Chainblade Challenge",
            "Kill 30 enemies in 30 seconds",
            "Battle the B2 Brawler",
            "Kill 60 enemies in 60 seconds",
            "Mega Challenge!",
            f"Use Only {COLOR_ORANGE}Lancer",
            f"Use Only {COLOR_ORANGE}Gravity Bomb",
            "Chainblade and B2 Brawler",
            "Endurance Challenge!",
            "Ultimate Challenge!",
            "Timed Avoidance Challenge Dodge Chainblade for two minutes",
            "Wrench Expert Challenge Don't Get Hit",
        ],
        challenge_locations=[
            MAKTAR_ARENA_CHALLENGE.location_id,
            MAKTAR_ARENA_HAZARD_CHALLENGE.location_id,
            MAKTAR_ARENA_CHAINBLADE_CHALLENGE.location_id,
            MAKTAR_ARENA_TIME_CHALLENGE_30.location_id,
            MAKTAR_ARENA_BRAWLER.location_id,
            MAKTAR_ARENA_TIME_CHALLENGE_60.location_id,
            MAKTAR_ARENA_MEGA_CHALLENGE.location_id,
            MAKTAR_ARENA_LANCER_CHALLENGE.location_id,
            MAKTAR_ARENA_NUKE_CHALLENGE.location_id,
            MAKTAR_ARENA_TAG_TEAM_BATTLE.location_id,
            MAKTAR_ARENA_ENDURANCE_CHALLENGE.location_id,
            MAKTAR_ARENA_ULTIMATE_CHALLENGE.location_id,
            # MAKTAR_ARENA_TIME_AVOIDANCE.location_id,
            # MAKTAR_ARENA8WRENCH_CHALLENGE.location_id,
        ],
    ),

    JOBA.number: ArenaSystemTextInfo(
        challenge_description_offsets=[
            0x2F66,
            0x2F67,
            0x2F68,
            0x2F69,
            0x2F6A,
            0x2F6B,
            0x2F6C,
            0x2F6D,
            0x3243,
            0x2F70,
            0x2F71,
            # Those are NG+ challenges, not tested
            0x3244,
            0x3245
        ],
        challenge_descriptions=[
            "Battle for the Gravity Boots",
            "Battle for the Infiltrator",
            "Arachnoid Battle",
            "Damage Avoidance Challenge",
            "Hazard Cage Match",
            "Kill 90 Enemies in 90 Seconds",
            "Megapede Battle",
            f"Use Only {COLOR_ORANGE}Wrench",
            f"{COLOR_ORANGE}Lancer{COLOR_WHITE} all enemies in 60 seconds",
            "Kill Megapede in 3 Minutes",
            "The Impossible Challenge",
            "Don't get hit by Megapede!",
            "Kill 100 Enemies in 100 Seconds",
        ],
        challenge_locations=[
            JOBA_ARENA_BATTLE.location_id,
            JOBA_ARENA_CAGE_MATCH.location_id,
            JOBA_ARENA_ARACHNOID_BATTLE.location_id,
            JOBA_ARENA_DAMAGE_AVOIDANCE_CHALLENGE.location_id,
            JOBA_ARENA_HAZARD_CAGE_MATCH.location_id,
            JOBA_ARENA_TIME_CHALLENGE_90.location_id,
            JOBA_ARENA_MEGAPEDE_BATTLE.location_id,
            JOBA_ARENA_WRENCH_CHALLENGE.location_id,
            JOBA_ARENA_TIMED_LANCER_60.location_id,
            JOBA_ARENA_TIMED_MEGAPEDE.location_id,
            JOBA_ARENA_IMPOSSIBLE_CHALLENGE.location_id,
            # JOBA_ARENA_DAMAGE_AVOIDANCE.location_id,
            # JOBA_ARENA_TIMED_CAGE_MATCH_100.location_id,
        ],
    )
}


class RaceSystemTextInfo(NamedTuple):
    challenge_description_offsets: Sequence[int]
    challenge_locations: Sequence[int]


# This dictionary is used by the `process_race_text` function in the game client in order to know how to properly
# set dynamic text in the race challenge menus
RACE_SYSTEMS: Dict[int, RaceSystemTextInfo] = {
    BARLOW.number: RaceSystemTextInfo(
        challenge_description_offsets=[
            0x2F74,
            0x2F75,
            0x2F76,
            0x2F77,
            0x2F78,
        ],
        challenge_locations=[
            BARLOW_HOVERBIKE_RACE_TRANSMISSION.location_id,
            BARLOW_HOVERBIKE_RACE_2.location_id,
            BARLOW_HOVERBIKE_RACE_3.location_id,
            BARLOW_HOVERBIKE_RACE_4.location_id,
            BARLOW_HOVERBIKE_RACE_5.location_id,
        ],
    ),
    JOBA.number: RaceSystemTextInfo(
        challenge_description_offsets=[
            0x2F74,
            0x2F75,
            0x2F98,
            0x2F77,
            0x2F78,
        ],
        challenge_locations=[
            JOBA_FIRST_HOVERBIKE_RACE.location_id,
            JOBA_HOVERBIKE_RACE_2.location_id,
            JOBA_HOVERBIKE_RACE_3.location_id,
            JOBA_HOVERBIKE_RACE_4.location_id,
            JOBA_HOVERBIKE_RACE_5.location_id,
        ],
    ),
}


def get_all_active_locations(options_as_dict: Dict[str, Any]):
    return [loc for loc in ALL_LOCATIONS
            if (loc.enable_if is None or loc.enable_if(options_as_dict))
            and loc.location_id is not None]
