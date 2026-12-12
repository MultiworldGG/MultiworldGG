from enum import IntEnum
from typing import NamedTuple

from BaseClasses import Location, Region
from .addresses import COURSE_IDS
from .items import PokemonSnapItem
from .constants import *
from .poses import *

class PokemonSnapLocationCategory(IntEnum):
    NORMAL_PHOTO    = 0
    WONDERFUL_PHOTO = 1
    MULTIPLE_PHOTO  = 2
    SPECIAL_POSE    = 3
    POKEMON_SIGN    = 4
    SECRET_EXIT     = 5
    PHOTO_COUNT     = 6
    REPORT_SCORE    = 7
    REGULAR_POSE    = 8
    PHOTO_EVENT     = 9

    # for when there aren't enough locations in the pool
    BONUS_LOCATION = 10

    # Rainbow Cloud report goal reached (event, shown in the spoiler)
    GOAL_EVENT = 11


class PokemonSnapLocationData(NamedTuple):
    id: int
    name: str
    category: PokemonSnapLocationCategory


class PokemonSnapSpeciesData(NamedTuple):
    id: int
    name: str
    wonderful: bool = True
    multiple: bool = False


class PokemonSnapLocation(Location):
    game: str = GAME_NAME
    category: PokemonSnapLocationCategory
    default_item_name: str

    def __init__(
            self,
            player: int,
            name: str,
            category: PokemonSnapLocationCategory,
            address: int | None = None,
            parent: Region | None = None):
        super().__init__(player, name, address, parent)
        self.category = category
        self.id = id

    @staticmethod
    def get_name_to_id() -> dict:
        table_offset = 1000

        table_order = [
            START_GAME, LVL_BEACH, LVL_TUNNEL, LVL_VOLCANO, LVL_RIVER, LVL_CAVE, LVL_VALLEY, LVL_CLOUD
        ]

        output = {}
        for i, region_name in enumerate(table_order):
            if len(location_tables[region_name]) > table_offset:
                raise Exception("A location table has {} entries, that is more than {} entries (table #{})".format(
                    len(location_tables[region_name]), table_offset, i))
            output.update({location_data.name: location_data.id for location_data in location_tables[region_name]})
        return output

    def place_locked_item(self, item: PokemonSnapItem):
        self.item = item
        self.locked = True
        item.location = self

# Location naming functions
wonderful    = lambda name:        f'{name}: Good Technique'
multiple     = lambda name:        f'{name}: Multiple'
secret_exit  = lambda level_name:  f'{level_name}: Secret Exit'
photo_event  = lambda name:        f'{name} Photographed'
goal_event   = lambda name:        f'{name} (Goal)'
bonus        = lambda loc_name:    f'{loc_name} 2'
report_count_name = lambda count:  f'{count} Pokemon Photographed'
report_score_name = lambda amount: f'{amount:,} PKMN Report Score'

# Alternate ID functions
wonderful_id    = lambda poke_id:      100 + poke_id
multiple_id     = lambda poke_id:      200 + poke_id
special_pose_id = lambda pose_id:      300 + pose_id
sign_id         = lambda lvl_id:       400 + lvl_id
secret_exit_id  = lambda lvl_id:       500 + lvl_id
report_count_id = lambda count:        600 + count
bonus_id        = lambda loc_id: 1_000_000 + loc_id
report_score_id = lambda amount: 2_000_000 + amount

RNG_LOCATIONS = [
    # Volcano
    multiple(ARCANINE),
    # River
    multiple(CLOYSTER),
    multiple(PSYDUCK),
    # Valley
    multiple(DRATINI),
    multiple(course(MAGIKARP, LVL_VALLEY)),
]

HARD_LOCATIONS = [
    # River
    wonderful(course(PIKACHU, LVL_RIVER)),
    # Cave
    wonderful(course(MAGIKARP, LVL_CAVE)),
    multiple(course(ZUBAT, LVL_CAVE)),
    BALLOON_PIKACHU,
    FLYING_PIKACHU,
    # Valley
    multiple(STARYU),
    multiple(STARMIE),
    wonderful(GOLDEEN),
]


species_data_tables = {
    LVL_BEACH: [
        PokemonSnapSpeciesData(id=7,  name=BUTTERFREE, multiple=True),
        PokemonSnapSpeciesData(id=9,  name=PIDGEY, multiple=True),
        PokemonSnapSpeciesData(id=19, name=MEOWTH),
        PokemonSnapSpeciesData(id=34, name=DODUO),
        PokemonSnapSpeciesData(id=42, name=CHANSEY),
        PokemonSnapSpeciesData(id=43, name=KANGASKHAN),
        PokemonSnapSpeciesData(id=47, name=SCYTHER),
        PokemonSnapSpeciesData(id=53, name=LAPRAS, multiple=True),
        PokemonSnapSpeciesData(id=55, name=EEVEE),
        PokemonSnapSpeciesData(id=57, name=SNORLAX),

        PokemonSnapSpeciesData(id=10, name=course(PIKACHU, LVL_BEACH), multiple=True),
        PokemonSnapSpeciesData(id=51, name=course(MAGIKARP, LVL_BEACH)),
    ],
    LVL_TUNNEL: [
        PokemonSnapSpeciesData(id=8,  name=KAKUNA, multiple=True),
        PokemonSnapSpeciesData(id=17, name=DIGLETT),
        PokemonSnapSpeciesData(id=18, name=DUGTRIO, multiple=True),
        PokemonSnapSpeciesData(id=32, name=MAGNEMITE, multiple=True),
        PokemonSnapSpeciesData(id=33, name=MAGNETON),
        PokemonSnapSpeciesData(id=39, name=HAUNTER),
        PokemonSnapSpeciesData(id=40, name=ELECTRODE, multiple=True),
        PokemonSnapSpeciesData(id=49, name=ELECTABUZZ, multiple=True),
        PokemonSnapSpeciesData(id=59, name=ZAPDOS),

        PokemonSnapSpeciesData(id=15, name=course(ZUBAT, LVL_TUNNEL)),
        PokemonSnapSpeciesData(id=65, name=course(MAGIKARP, LVL_TUNNEL)),
        PokemonSnapSpeciesData(id=70, name=course(PIKACHU, LVL_TUNNEL)),
    ],
    LVL_VOLCANO: [
        PokemonSnapSpeciesData(id=2,  name=CHARMANDER, multiple=True),
        PokemonSnapSpeciesData(id=3,  name=CHARMELEON),
        PokemonSnapSpeciesData(id=4,  name=CHARIZARD),
        PokemonSnapSpeciesData(id=13, name=VULPIX, multiple=True),
        PokemonSnapSpeciesData(id=22, name=GROWLITHE, multiple=True),
        PokemonSnapSpeciesData(id=23, name=ARCANINE, multiple=True),
        PokemonSnapSpeciesData(id=29, name=RAPIDASH, multiple=True),
        PokemonSnapSpeciesData(id=50, name=MAGMAR, multiple=True),
        PokemonSnapSpeciesData(id=60, name=MOLTRES),

        PokemonSnapSpeciesData(id=66, name=course(MAGIKARP, LVL_VOLCANO)),
    ],
    LVL_RIVER: [
        PokemonSnapSpeciesData(id=6,  name=METAPOD, multiple=True),
        PokemonSnapSpeciesData(id=16, name=VILEPLUME),
        PokemonSnapSpeciesData(id=20, name=PSYDUCK, multiple=True),
        PokemonSnapSpeciesData(id=24, name=POLIWAG, multiple=True),
        PokemonSnapSpeciesData(id=30, name=SLOWPOKE),
        PokemonSnapSpeciesData(id=31, name=SLOWBRO),
        PokemonSnapSpeciesData(id=37, name=SHELLDER, multiple=True),
        PokemonSnapSpeciesData(id=38, name=CLOYSTER, multiple=True),
        PokemonSnapSpeciesData(id=56, name=PORYGON, multiple=True),

        PokemonSnapSpeciesData(id=1,  name=course(BULBASAUR, LVL_RIVER), multiple=True),
        PokemonSnapSpeciesData(id=67, name=course(MAGIKARP, LVL_RIVER)),
        PokemonSnapSpeciesData(id=71, name=course(PIKACHU, LVL_RIVER)),
    ],
    LVL_CAVE: [
        PokemonSnapSpeciesData(id=14, name=JIGGLYPUFF, multiple=True),
        PokemonSnapSpeciesData(id=25, name=WEEPINBELL),
        PokemonSnapSpeciesData(id=26, name=VICTREEBEL),
        PokemonSnapSpeciesData(id=35, name=GRIMER),
        PokemonSnapSpeciesData(id=36, name=MUK),
        PokemonSnapSpeciesData(id=48, name=JYNX, multiple=True),
        PokemonSnapSpeciesData(id=54, name=DITTO, multiple=True),
        PokemonSnapSpeciesData(id=58, name=ARTICUNO),
        PokemonSnapSpeciesData(id=41, name=KOFFING),

        PokemonSnapSpeciesData(id=64, name=course(BULBASAUR, LVL_CAVE), multiple=True),
        PokemonSnapSpeciesData(id=68, name=course(MAGIKARP, LVL_CAVE)),
        PokemonSnapSpeciesData(id=72, name=course(PIKACHU, LVL_CAVE)),
        PokemonSnapSpeciesData(id=73, name=course(ZUBAT, LVL_CAVE), multiple=True),
    ],
    LVL_VALLEY: [
        PokemonSnapSpeciesData(id=5,  name=SQUIRTLE, multiple=True),
        PokemonSnapSpeciesData(id=11, name=SANDSHREW, multiple=True),
        PokemonSnapSpeciesData(id=12, name=SANDSLASH),
        PokemonSnapSpeciesData(id=21, name=MANKEY),
        PokemonSnapSpeciesData(id=27, name=GEODUDE, multiple=True),
        PokemonSnapSpeciesData(id=28, name=GRAVELER, multiple=True),
        PokemonSnapSpeciesData(id=44, name=GOLDEEN),
        PokemonSnapSpeciesData(id=45, name=STARYU, multiple=True),
        PokemonSnapSpeciesData(id=46, name=STARMIE, multiple=True),
        PokemonSnapSpeciesData(id=52, name=GYARADOS),
        PokemonSnapSpeciesData(id=61, name=DRATINI, multiple=True),
        PokemonSnapSpeciesData(id=62, name=DRAGONITE),

        PokemonSnapSpeciesData(id=69, name=course(MAGIKARP, LVL_VALLEY), multiple=True),
    ],
    LVL_CLOUD: [
        PokemonSnapSpeciesData(id=63, name=MEW, wonderful=True, multiple=False),
    ],
}

POKEMON_NAME_TO_ID = {
    pokemon.name: pokemon.id
    for species_data in species_data_tables.values() for pokemon in species_data 
}

POKEMON_TO_SLOTS = {
    pokemon.name: [pokemon.id]
    for species_data in species_data_tables.values() for pokemon in species_data 
    if pokemon.name in ALL_INGAME_POKEMON
} | {
    BULBASAUR: [1, 64],
    MAGIKARP:  [51, 65, 66, 67, 68, 69],
    PIKACHU:   [10, 70, 71, 72],
    ZUBAT:     [15, 73]
}

POKEMON_LOCATION_TO_SPECIES = {
    pokemon: pokemon for pokemon in ALL_INGAME_POKEMON if pokemon not in POKEMON_IN_MULTIPLE_LEVELS
} | {
    course(pokemon, level): pokemon
    for pokemon, levels in POKEMON_IN_MULTIPLE_LEVELS.items()
    for level in levels
}

location_tables = {
    START_GAME: [],
}

for region, species_data_list in species_data_tables.items():
    location_data_list = []
    region_id = COURSE_IDS[region]
    for id, name, can_wonderful, can_multiple in species_data_list:
        location_data_list.append(PokemonSnapLocationData(id, name, PokemonSnapLocationCategory.NORMAL_PHOTO))
        if can_wonderful:
            location_data_list.append(PokemonSnapLocationData(wonderful_id(id), wonderful(name), PokemonSnapLocationCategory.WONDERFUL_PHOTO))
        if can_multiple:
            location_data_list.append(PokemonSnapLocationData(multiple_id(id), multiple(name), PokemonSnapLocationCategory.MULTIPLE_PHOTO))
    location_tables[region] = location_data_list


for region, poses in pose_location_data.items():
    for pose in poses:
        location_id = regular_pose_id(pose.id, POKEMON_NAME_TO_ID[pose.pokemon])
        location_tables[region].append(PokemonSnapLocationData(location_id, regular_pose(pose), PokemonSnapLocationCategory.REGULAR_POSE))


special_poses = {
    1:  SURFING_PIKACHU,
    2:  PIKACHU_ON_A_BALL,
    3:  BALLOON_PIKACHU,
    4:  SPEED_PIKACHU,
    5:  PIKACHU_ON_A_STUMP,
    6:  FLYING_PIKACHU,
    7:  GUST_USING_PIDGEY,
    8:  JIGGLYPUFF_ON_STAGE,
    9:  GRAVELERS_GROUP_DANCE,
    10: RARE_POKEMON_MEW,
    11: FIGHTING_MAGMAR,
    12: JIGGLYPUFF_TRIO,
}

special_pose_locations = {
    LVL_BEACH:   [1, 5, 7],
    LVL_TUNNEL:  [2],
    LVL_VOLCANO: [11],
    LVL_RIVER:   [4],
    LVL_CAVE:    [3, 6, 8, 12],
    LVL_VALLEY:  [9],
    LVL_CLOUD:   [10],
}

special_pose_by_pokemon = {
    course(PIKACHU, LVL_BEACH):  [SURFING_PIKACHU, PIKACHU_ON_A_STUMP],
    course(PIKACHU, LVL_TUNNEL): [PIKACHU_ON_A_BALL],
    course(PIKACHU, LVL_CAVE):   [BALLOON_PIKACHU, FLYING_PIKACHU],
    course(PIKACHU, LVL_RIVER):  [SPEED_PIKACHU],

    PIDGEY:     [GUST_USING_PIDGEY],
    MAGMAR:     [FIGHTING_MAGMAR],
    JIGGLYPUFF: [JIGGLYPUFF_ON_STAGE, JIGGLYPUFF_TRIO],
    GRAVELER:   [GRAVELERS_GROUP_DANCE],
    MEW:        [RARE_POKEMON_MEW],
}

special_pose_scores = {
    SURFING_PIKACHU: 1000,
    PIKACHU_ON_A_BALL: 600,
    BALLOON_PIKACHU: 1600,
    SPEED_PIKACHU: 800,
    PIKACHU_ON_A_STUMP: 1300,
    FLYING_PIKACHU: 2000,
    GUST_USING_PIDGEY: 500,
    JIGGLYPUFF_ON_STAGE: 500,
    GRAVELERS_GROUP_DANCE: 500,
    RARE_POKEMON_MEW: 2500,
    FIGHTING_MAGMAR: 800,
    JIGGLYPUFF_TRIO: 1200,
}

# Add the poses
for region, pose_ids in special_pose_locations.items():
    location_data_list = location_tables[region]
    for pose_id in pose_ids:
        pose_name = special_poses[pose_id]
        location_data_list.append(PokemonSnapLocationData(special_pose_id(pose_id), pose_name, PokemonSnapLocationCategory.SPECIAL_POSE))


# Add the signs
for level, sign in zip([LVL_BEACH, LVL_TUNNEL, LVL_VOLCANO, LVL_RIVER, LVL_CAVE, LVL_VALLEY], ALL_SIGNS):
    location_tables[level].append(PokemonSnapLocationData(sign_id(COURSE_IDS[level]), sign, PokemonSnapLocationCategory.POKEMON_SIGN))


# Add the secret exits
for level in [LVL_TUNNEL, LVL_RIVER, LVL_VALLEY]:
    id = secret_exit_id(COURSE_IDS[level])
    name = secret_exit(level)
    location_tables[level].append(PokemonSnapLocationData(id, name, PokemonSnapLocationCategory.SECRET_EXIT))


# Add the report score locations
for amount in list(range(1_000, 250_000 + 1, 1_000)) + [72_500]:
    location_tables[START_GAME].append(PokemonSnapLocationData(report_score_id(amount), report_score_name(amount), PokemonSnapLocationCategory.REPORT_SCORE))

# Add the report count locations
for count in range(1, 63 + 1):
    location_tables[START_GAME].append(PokemonSnapLocationData(report_count_id(count), report_count_name(count), PokemonSnapLocationCategory.PHOTO_COUNT))

# Must be done last: add the bonus locations
for region, location_data_list in location_tables.items():
    location_data_list.extend([
        PokemonSnapLocationData(bonus_id(id), bonus(name), PokemonSnapLocationCategory.BONUS_LOCATION)
        for id, name, _ in location_data_list
    ])
    