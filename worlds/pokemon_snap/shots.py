from .constants import *
from .poses import *
from typing import NamedTuple
from rule_builder.rules import Rule, True_, Has


def has(item_name: str, course_name: str) -> Rule:
    # Same as rules.has, which can't be imported here because rules imports this module
    if item_name == POKEMON_FOOD or item_name == APPLE:
        return Has(POKEMON_FOOD) | Has(course(POKEMON_FOOD, course_name)) | Has(APPLE) | Has(course(APPLE, course_name))
    return Has(item_name) | Has(course(item_name, course_name))


class Shot(NamedTuple):
    size: int
    pose: int | PokemonSnapPoseData = 0
    multiple: int = 0
    wonderful: bool = False
    special: str | None = None
    rule: Rule = True_()

# Actual in-game shots to help with report score logic.
SHOTS: dict[str, list[Shot]] = {

    ###########
    ## Beach ##
    ###########
    BUTTERFREE: [
        Shot(size=730, pose=1000, wonderful=True),
        Shot(size=560, pose=1000, multiple=350, wonderful=True),
    ],
    PIDGEY: [
        Shot(size=490, pose=800, wonderful=True),
        Shot(size=950, pose=1000, multiple=240, wonderful=True),
        Shot(size=490, pose=50, special=GUST_USING_PIDGEY),
        Shot(size=460, pose=PIDGEY_SCREECH, multiple=430, wonderful=True),
        Shot(size=300, pose=PIDGEY_SCREECH, wonderful=True, special=GUST_USING_PIDGEY),
        Shot(size=480, pose=PIDGEY_SCREECH, multiple=310, wonderful=True, special=GUST_USING_PIDGEY),
    ],
    MEOWTH: [
        Shot(size=980, pose=1000, wonderful=True),
        Shot(size=370, pose=MEOWTH_FUNNY, wonderful=True),
        Shot(size=880, pose=MEOWTH_FUNNY, wonderful=True, rule=has(POKEMON_FOOD, LVL_BEACH) | has(PESTER_BALL, LVL_BEACH)),
        Shot(size=350, pose=MEOWTH_FAINTED, wonderful=True),
        Shot(size=570, pose=MEOWTH_FAINTED, wonderful=True, rule=has(PESTER_BALL, LVL_BEACH)),
        Shot(size=940, pose=MEOWTH_PESTER, wonderful=True),
        Shot(size=370, pose=MEOWTH_DANCING, wonderful=True),
    ],
    DODUO: [
        Shot(size=720, pose=1000, wonderful=True),
        Shot(size=910, pose=DODUO_HIT, wonderful=True),
        Shot(size=810, pose=DODUO_FAINTED, wonderful=True),
        Shot(size=700, pose=DODUO_WAKING, wonderful=True),
    ],
    CHANSEY: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=1000, pose=CHANSEY_JOLLY, wonderful=True),
        Shot(size=1000, pose=CHANSEY_FUNNY, wonderful=True, rule=has(POKEMON_FOOD, LVL_BEACH)),
        Shot(size=1000, pose=CHANSEY_FUNNY, wonderful=True, rule=has(PESTER_BALL, LVL_BEACH)),
    ],
    KANGASKHAN: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=1000, pose=KANGASKHAN_ANGRY, wonderful=True),
        Shot(size=1000, pose=KANGASKHAN_DANCE, wonderful=True),
    ],
    SCYTHER: [
        Shot(size=610, pose=800, wonderful=True),
        Shot(size=650, pose=SCYTHER_FIGHTING, wonderful=True),
    ],
    LAPRAS: [
        Shot(size=450, pose=LAPRAS_RELAXED, wonderful=True),
        Shot(size=470, pose=LAPRAS_RELAXED, multiple=500, wonderful=True),
    ],
    EEVEE: [
        Shot(size=480, pose=1000, wonderful=True),
        Shot(size=930, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_BEACH)),
        Shot(size=490, pose=EEVEE_HAPPY, wonderful=True),
    ],
    SNORLAX: [
        Shot(size=720, pose=1000, wonderful=True),
        Shot(size=770, pose=SNORLAX_FOR_SURE, wonderful=True),
        Shot(size=800, pose=SNORLAX_JOLLY, wonderful=True),
        Shot(size=790, pose=SNORLAX_WAKING, wonderful=True),
        Shot(size=730, pose=SNORLAX_SCRATCHING, wonderful=True),
    ],
    course(PIKACHU, LVL_BEACH): [
        Shot(size=480, pose=1000, wonderful=True),
        Shot(size=550, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_BEACH)),
        Shot(size=480, pose=750, multiple=340, wonderful=True, rule=has(PESTER_BALL, LVL_BEACH)),
        Shot(size=490, pose=800, multiple=340, wonderful=True, special=PIKACHU_ON_A_STUMP),
        Shot(size=390, pose=1000, wonderful=True, special=SURFING_PIKACHU),
        Shot(size=560, pose=PIKACHU_BEACH_ZAPS_EVEN_ME, wonderful=True),
        Shot(size=510, pose=PIKACHU_BEACH_ZAPS_EVEN_ME, multiple=350, wonderful=True, special=PIKACHU_ON_A_STUMP),
        Shot(size=420, pose=PIKACHU_BEACH_VERY_LIVELY, wonderful=True),
        Shot(size=500, pose=PIKACHU_BEACH_VERY_LIVELY, multiple=360, wonderful=True, special=PIKACHU_ON_A_STUMP),
        Shot(size=490, pose=PIKACHU_BEACH_VERY_LIVELY, wonderful=True, special=SURFING_PIKACHU),
    ],
    course(MAGIKARP, LVL_BEACH): [
        Shot(size=370, pose=MAGIKARP_BEACH_GOOD_SPLASH, wonderful=True),
    ],

    ############
    ## Tunnel ##
    ############
    KAKUNA: [
        Shot(size=820, pose=1000, wonderful=True),
        Shot(size=520, pose=1000, multiple=500, wonderful=True),
    ],
    DIGLETT: [
        Shot(size=550, pose=1000, wonderful=True),
        Shot(size=580, pose=DIGLETT_UNDERGROUND, wonderful=True),
        Shot(size=650, pose=DIGLETT_POP_UP, wonderful=True),
    ],
    DUGTRIO: [
        Shot(size=960, pose=1000, wonderful=True),
        Shot(size=830, pose=1000, multiple=440, wonderful=True),
        Shot(size=930, pose=DUGTRIO_UNDERGROUND, wonderful=True),
        Shot(size=670, pose=DUGTRIO_UNDERGROUND, multiple=210, wonderful=True),
        Shot(size=850, pose=DUGTRIO_POP_UP, wonderful=True),
        Shot(size=720, pose=DUGTRIO_POP_UP, multiple=130, wonderful=True),
    ],
    MAGNEMITE: [
        Shot(size=350, pose=50),
        Shot(size=400, pose=1000, multiple=390, wonderful=True),
        Shot(size=650, pose=MAGNEMITE_HAPPY, wonderful=True),
        Shot(size=650, pose=MAGNEMITE_HAPPY, multiple=370, wonderful=True),
    ],
    MAGNETON: [
        Shot(size=720, pose=1000, wonderful=True),
    ],
    HAUNTER: [
        Shot(size=1000, pose=1000, wonderful=True),
    ],
    ELECTRODE: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=910, pose=800, multiple=20, wonderful=True),
        Shot(size=1000, pose=ELECTRODE_ROLLING, multiple=110, wonderful=True),
        Shot(size=1000, pose=ELECTRODE_EXPLODED, multiple=70, wonderful=True),
    ],
    ELECTABUZZ: [
        Shot(size=900, pose=800, wonderful=True),
        Shot(size=420, pose=1000, multiple=200, wonderful=True),
        Shot(size=870, pose=1000, multiple=560, wonderful=True, rule=has(POKEMON_FOOD, LVL_TUNNEL)),
        Shot(size=670, pose=ELECTABUZZ_BLAST, wonderful=True),
        Shot(size=810, pose=ELECTABUZZ_BLAST, wonderful=True, rule=has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=720, pose=ELECTABUZZ_BLAST, multiple=220, wonderful=True, rule=has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=710, pose=ELECTABUZZ_BLAST, multiple=300, wonderful=True, rule=has(POKEMON_FOOD, LVL_TUNNEL) & has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=840, pose=ELECTABUZZ_FAINTED, wonderful=True),
        Shot(size=330, pose=ELECTABUZZ_FAINTED, multiple=180, wonderful=True, rule=has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=540, pose=ELECTABUZZ_FAINTED, multiple=240, wonderful=True, rule=has(POKEMON_FOOD, LVL_TUNNEL) & has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=860, pose=ELECTABUZZ_PESTER, wonderful=True),
        Shot(size=340, pose=ELECTABUZZ_PESTER, multiple=200, wonderful=True),
        Shot(size=590, pose=ELECTABUZZ_PESTER, multiple=530, wonderful=True, rule=has(POKEMON_FOOD, LVL_TUNNEL)),
        Shot(size=760, pose=ELECTABUZZ_ANGRY, multiple=190, wonderful=True, rule=has(PESTER_BALL, LVL_TUNNEL)),
        Shot(size=1000, pose=ELECTABUZZ_YUMMY, wonderful=True),
        Shot(size=960, pose=ELECTABUZZ_YUMMY, multiple=540, wonderful=True),
    ],
    ZAPDOS: [
        Shot(size=930, pose=1000, wonderful=True),
        Shot(size=830, pose=ZAPDOS_THUNDER, wonderful=True),
    ],
    course(ZUBAT, LVL_TUNNEL): [
        Shot(size=970, pose=1000, wonderful=True),
    ],
    course(MAGIKARP, LVL_TUNNEL): [
        Shot(size=600, pose=MAGIKARP_TUNNEL_SPLASHED, wonderful=True),
    ],
    course(PIKACHU, LVL_TUNNEL): [
        Shot(size=770, pose=750, wonderful=True),
        Shot(size=540, pose=1000, wonderful=True, special=PIKACHU_ON_A_BALL),
        Shot(size=630, pose=PIKACHU_TUNNEL_ZAPS_EVEN_ME, wonderful=True),
        Shot(size=390, pose=PIKACHU_TUNNEL_VERY_LIVELY, wonderful=True),
        Shot(size=410, pose=PIKACHU_TUNNEL_THATS_PIKA, wonderful=True),
    ],

    #############
    ## Volcano ##
    #############
    CHARMANDER: [
        Shot(size=470, pose=1000, wonderful=True),
        Shot(size=620, pose=1000, multiple=450, wonderful=True),
        Shot(size=620, pose=1000, multiple=720, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=500, pose=CHARMANDER_UNSTABLE, wonderful=True),
        Shot(size=260, pose=CHARMANDER_UNSTABLE, multiple=710, wonderful=True),
        Shot(size=970, pose=CHARMANDER_UNSTABLE, multiple=790, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=290, pose=CHARMANDER_HMM, wonderful=True),
        Shot(size=580, pose=CHARMANDER_HMM, multiple=170, wonderful=True),
        Shot(size=1000, pose=CHARMANDER_HMM, multiple=850, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=260, pose=CHARMANDER_PESTER, wonderful=True),
        Shot(size=830, pose=CHARMANDER_PESTER, multiple=360, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=500, pose=CHARMANDER_HAPPY, wonderful=True),
        Shot(size=500, pose=CHARMANDER_HAPPY, multiple=1120, wonderful=True),
    ],
    CHARMELEON: [
        Shot(size=830, pose=1000, wonderful=True),
        Shot(size=390, pose=CHARMELEON_FALL, wonderful=True),
        Shot(size=660, pose=CHARMELEON_FALL, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=550, pose=CHARMELEON_FAINTED, wonderful=True),
        Shot(size=580, pose=CHARMELEON_FAINTED, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=550, pose=CHARMELEON_AWOKEN, wonderful=True),
        Shot(size=810, pose=CHARMELEON_AWOKEN, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=350, pose=CHARMELEON_ROARING, wonderful=True),
        Shot(size=860, pose=CHARMELEON_ROARING, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
    ],
    CHARIZARD: [
        Shot(size=890, pose=1000, wonderful=True),
        Shot(size=870, pose=CHARIZARD_SHOCKED, wonderful=True),
        Shot(size=930, pose=CHARIZARD_FLAME, wonderful=True),
    ],
    VULPIX: [
        Shot(size=1000, pose=750, wonderful=True),
        Shot(size=1000, pose=800, multiple=260, wonderful=True),
        Shot(size=960, pose=VULPIX_PESTER, multiple=20, wonderful=True),
        Shot(size=820, pose=VULPIX_HAPPY, multiple=900, wonderful=True),
    ],
    GROWLITHE: [
        Shot(size=720, pose=850, wonderful=True),
        Shot(size=990, pose=500, multiple=480, wonderful=True),
        Shot(size=990, pose=750, multiple=670, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=440, pose=GROWLITHE_EMBERS, wonderful=True),
    ],
    ARCANINE: [
        Shot(size=980, pose=800, wonderful=True),
        Shot(size=980, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_VOLCANO)),
        Shot(size=620, pose=750, multiple=180, wonderful=True),
        Shot(size=1000, pose=ARCANINE_EMBERS, wonderful=True),
    ],
    RAPIDASH: [
        Shot(size=1000, pose=1000, multiple=140, wonderful=True),
        Shot(size=930, pose=RAPIDASH_NEIGHING, multiple=490, wonderful=True),
    ],
    MAGMAR: [
        Shot(size=800, pose=1000, wonderful=True),
        Shot(size=670, pose=800, multiple=420, wonderful=True),
        Shot(size=710, pose=MAGMAR_DIZZY, multiple=150, wonderful=True),
        Shot(size=880, pose=MAGMAR_UNSTABLE, wonderful=True),
        Shot(size=670, pose=MAGMAR_UNSTABLE, multiple=600, wonderful=True, special=FIGHTING_MAGMAR),
        Shot(size=610, pose=MAGMAR_PRETTY_FUNNY, multiple=440, wonderful=True),
        Shot(size=700, pose=MAGMAR_SO_FUNNY, multiple=130, wonderful=True),
        Shot(size=820, pose=MAGMAR_HOT, multiple=270, wonderful=True),
        Shot(size=820, pose=MAGMAR_HOT, multiple=270, wonderful=True, special=FIGHTING_MAGMAR),
    ],
    MOLTRES: [
        Shot(size=560, pose=1000, wonderful=True),
        Shot(size=950, pose=MOLTRES_WONDERFUL, wonderful=True),
    ],
    course(MAGIKARP, LVL_VOLCANO): [
        Shot(size=420, pose=MAGIKARP_VOLCANO_GOOD_SPLASH, wonderful=True),
    ],

    ###########
    ## River ##
    ###########
    METAPOD: [
        Shot(size=270, pose=800, wonderful=True),
        Shot(size=380, pose=800, wonderful=True, rule=has(PESTER_BALL, LVL_RIVER)),
        Shot(size=620, pose=750, multiple=200, wonderful=True),
        Shot(size=890, pose=750, multiple=280, wonderful=True, rule=has(PESTER_BALL, LVL_RIVER)),
    ],
    VILEPLUME: [
        Shot(size=910, pose=1000, wonderful=True),
        Shot(size=910, pose=VILEPLUME_FUN_DANCE, wonderful=True),
        Shot(size=910, pose=VILEPLUME_ROCKIN, wonderful=True),
        Shot(size=680, pose=VILEPLUME_WAKING, wonderful=True),
    ],
    PSYDUCK: [
        Shot(size=690, pose=800, wonderful=True),
        Shot(size=950, pose=PSYDUCK_NICE_JUMP, wonderful=True),
        Shot(size=430, pose=PSYDUCK_IT_JUMPED, wonderful=True),
        Shot(size=430, pose=PSYDUCK_WHAT_A_JUMP, wonderful=True),
        Shot(size=950, pose=PSYDUCK_FALLING, wonderful=True),
        Shot(size=640, pose=PSYDUCK_UNIQUE, wonderful=True),
        Shot(size=390, pose=PSYDUCK_SUBMERGING, wonderful=True),
    ],
    POLIWAG: [
        Shot(size=230, pose=1000, wonderful=True),
        Shot(size=800, pose=700, wonderful=True, rule=has(PESTER_BALL, LVL_RIVER)),
        Shot(size=240, pose=800, multiple=130, wonderful=True),
        Shot(size=790, pose=1000, multiple=350, wonderful=True, rule=has(PESTER_BALL, LVL_RIVER)),
        Shot(size=440, pose=POLIWAG_NICE_JUMP, wonderful=True),
        Shot(size=250, pose=POLIWAG_NICE_JUMP, multiple=420, wonderful=True),
        Shot(size=500, pose=POLIWAG_JUMPING, wonderful=True),
        Shot(size=560, pose=POLIWAG_DIZZY, wonderful=True),
        Shot(size=450, pose=POLIWAG_DIZZY, multiple=100, wonderful=True),
        Shot(size=360, pose=POLIWAG_FAINTED, wonderful=True),
        Shot(size=340, pose=POLIWAG_FAINTED, multiple=90, wonderful=True),
        Shot(size=600, pose=POLIWAG_WAKING, wonderful=True),
        Shot(size=470, pose=POLIWAG_WAKING, multiple=240, wonderful=True),
        Shot(size=460, pose=POLIWAG_JUMPING_IN, wonderful=True),
    ],
    SLOWPOKE: [
        Shot(size=890, pose=1000, wonderful=True),
        Shot(size=800, pose=SLOWPOKE_WILL_FISH, wonderful=True),
        Shot(size=640, pose=SLOWPOKE_FISHING, wonderful=True),
        Shot(size=670, pose=SLOWPOKE_OH_A_BITE, wonderful=True),
    ],
    SLOWBRO: [
        Shot(size=710, pose=750, wonderful=True),
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=630, pose=SLOWBRO_EATING, wonderful=True),
    ],
    SHELLDER: [
        Shot(size=380, pose=800, wonderful=True),
        Shot(size=260, pose=1000, multiple=640, wonderful=True),
        Shot(size=490, pose=SHELLDER_CAUGHT, wonderful=True),
        Shot(size=950, pose=SHELLDER_SNAPPING, wonderful=True),
    ],
    CLOYSTER: [
        Shot(size=790, pose=1000, wonderful=True),
        Shot(size=640, pose=1000, multiple=330, wonderful=True),
    ],
    PORYGON: [
        Shot(size=410, pose=750, wonderful=True),
        Shot(size=570, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_RIVER)),
        Shot(size=320, pose=750, multiple=350, wonderful=True),
        Shot(size=930, pose=1000, multiple=60, wonderful=True, rule=has(POKEMON_FOOD, LVL_RIVER)),
        Shot(size=650, pose=PORYGON_HAPPY, wonderful=True),
        Shot(size=980, pose=PORYGON_HAPPY, multiple=590, wonderful=True),
        Shot(size=1000, pose=PORYGON_LOOKS_JOLLY, wonderful=True),
        Shot(size=720, pose=PORYGON_LOOKS_JOLLY, multiple=740, wonderful=True),
        Shot(size=1000, pose=PORYGON_SURE_JOLLY, wonderful=True),
        Shot(size=370, pose=PORYGON_SURE_JOLLY, multiple=240, wonderful=True),
    ],
    course(BULBASAUR, LVL_RIVER): [
        Shot(size=420, pose=1000, wonderful=True),
        Shot(size=750, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_RIVER)),
        Shot(size=800, pose=1000, multiple=120, wonderful=True, rule=has(POKEMON_FOOD, LVL_RIVER)),
        Shot(size=300, pose=750, multiple=60, wonderful=True, rule=has(PESTER_BALL, LVL_RIVER)),
        Shot(size=510, pose=BULBASAUR_RIVER_PESTER, wonderful=True),
        Shot(size=1000, pose=BULBASAUR_RIVER_PESTER, multiple=530, wonderful=True),
        Shot(size=1000, pose=BULBASAUR_RIVER_HAPPY, wonderful=True),
        Shot(size=1000, pose=BULBASAUR_RIVER_HAPPY, multiple=320, wonderful=True),
    ],
    course(MAGIKARP, LVL_RIVER): [
        Shot(size=380, pose=MAGIKARP_RIVER_WHAT_A_SPLASH, wonderful=True),
        Shot(size=540, pose=MAGIKARP_RIVER_SPLASHED, wonderful=True),
        Shot(size=530, pose=MAGIKARP_RIVER_GOOD_SPLASH, wonderful=True),
    ],
    course(PIKACHU, LVL_RIVER): [
        Shot(size=190, pose=1000, wonderful=True),
        Shot(size=260, pose=1000, wonderful=True, special=SPEED_PIKACHU),
        Shot(size=320, pose=PIKACHU_RIVER_ZAPS_EVEN_ME, wonderful=True),
    ],

    ##########
    ## Cave ##
    ##########
    JIGGLYPUFF: [
        Shot(size=850, pose=800, wonderful=True),
        Shot(size=470, pose=1000, multiple=530, wonderful=True),
        Shot(size=580, pose=JIGGLYPUFF_DANCE, multiple=550, wonderful=True),
        Shot(size=870, pose=JIGGLYPUFF_SHAME, wonderful=True),
        Shot(size=310, pose=JIGGLYPUFF_SHAME, multiple=560, wonderful=True),
        Shot(size=320, pose=JIGGLYPUFF_SINGING, multiple=660, wonderful=True, special=JIGGLYPUFF_TRIO),
        Shot(size=320, pose=JIGGLYPUFF_SINGING, wonderful=True, special=JIGGLYPUFF_ON_STAGE),
        Shot(size=320, pose=JIGGLYPUFF_SINGING, multiple=300, wonderful=True, special=JIGGLYPUFF_ON_STAGE),
    ],
    WEEPINBELL: [
        Shot(size=460, pose=1000, wonderful=True),
    ],
    VICTREEBEL: [
        Shot(size=930, pose=1000, wonderful=True),
        Shot(size=810, pose=VICTREEBEL_LEAPING, wonderful=True),
    ],
    GRIMER: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=580, pose=GRIMER_HAPPY, wonderful=True),
    ],
    MUK: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=1000, pose=MUK_HAPPY, wonderful=True),
    ],
    JYNX: [
        Shot(size=710, pose=750, wonderful=True),
        Shot(size=860, pose=800, wonderful=True, rule=has(POKEFLUTE, LVL_CAVE)),
        Shot(size=240, pose=1000, multiple=190, wonderful=True),
        Shot(size=350, pose=1000, multiple=200, wonderful=True, rule=has(POKEFLUTE, LVL_CAVE)),
        Shot(size=800, pose=JYNX_JOLLY_DANCE, wonderful=True),
        Shot(size=840, pose=JYNX_JOLLY_DANCE, multiple=240, wonderful=True),
    ],
    DITTO: [
        Shot(size=400, pose=1000, wonderful=True),
        Shot(size=800, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_CAVE)),
        Shot(size=280, pose=900, multiple=350, wonderful=True),
        Shot(size=590, pose=1000, multiple=1040, wonderful=True, rule=has(POKEMON_FOOD, LVL_CAVE)),
        Shot(size=520, pose=DITTO_HAPPY, wonderful=True),
        Shot(size=1000, pose=DITTO_HAPPY, multiple=260, wonderful=True),
    ],
    ARTICUNO: [
        Shot(size=930, pose=1000, wonderful=True),
        Shot(size=930, pose=ARTICUNO_BEAUTIFUL, wonderful=True),
    ],
    KOFFING: [
        Shot(size=1000, pose=1000, wonderful=True),
        Shot(size=440, pose=KOFFING_WEIRD_DANCE, wonderful=True),
    ],
    course(BULBASAUR, LVL_CAVE): [
        Shot(size=470, pose=1000, wonderful=True),
        Shot(size=1000, pose=1000, wonderful=True, rule=has(POKEMON_FOOD, LVL_CAVE)),
        Shot(size=610, pose=750, multiple=500, wonderful=True),
        Shot(size=520, pose=1000, multiple=700, wonderful=True, rule=has(POKEMON_FOOD, LVL_CAVE)),
    ],
    course(MAGIKARP, LVL_CAVE): [
        Shot(size=370, pose=MAGIKARP_CAVE_WHAT_A_SPLASH, wonderful=True),
    ],
    course(PIKACHU, LVL_CAVE): [
        Shot(size=540, pose=750, wonderful=True),
        Shot(size=650, pose=1000, wonderful=True, special=BALLOON_PIKACHU),
        Shot(size=620, pose=750, wonderful=True, special=FLYING_PIKACHU),
        Shot(size=1000, pose=PIKACHU_CAVE_ZAPS_EVEN_ME, wonderful=True),
        Shot(size=1000, pose=PIKACHU_CAVE_VERY_LIVELY, wonderful=True),
    ],
    course(ZUBAT, LVL_CAVE): [
        Shot(size=360, pose=1000, wonderful=True),
        Shot(size=400, pose=800, multiple=220, wonderful=True),
    ],

    ############
    ## Valley ##
    ############
    SQUIRTLE: [
        Shot(size=200, pose=SQUIRTLE_SHELL),
        Shot(size=200, pose=750, wonderful=True),
        Shot(size=380, pose=1000, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=770, pose=800, multiple=280, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=300, pose=1000, multiple=840, wonderful=True, rule=has(POKEMON_FOOD, LVL_VALLEY) & has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=1000, pose=SQUIRTLE_PESTER, wonderful=True),
        Shot(size=1000, pose=SQUIRTLE_PESTER, multiple=190, wonderful=True),
        Shot(size=310, pose=SQUIRTLE_WITHDRAW, wonderful=True),
        Shot(size=280, pose=SQUIRTLE_WITHDRAW, multiple=280, wonderful=True),
        Shot(size=260, pose=SQUIRTLE_SHELL, rule=has(POKEMON_FOOD, LVL_VALLEY) & has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=270, pose=SQUIRTLE_COMING_OUT, wonderful=True),
        Shot(size=250, pose=SQUIRTLE_COMING_OUT, multiple=120, wonderful=True),
        Shot(size=250, pose=SQUIRTLE_HAPPY, multiple=440, wonderful=True),
    ],
    SANDSHREW: [
        Shot(size=970, pose=800, wonderful=True),
        Shot(size=970, pose=750, multiple=480, wonderful=True),
        Shot(size=360, pose=SANDSHREW_PESTER, wonderful=True),
        Shot(size=470, pose=SANDSHREW_POP_UP, wonderful=True),
        Shot(size=590, pose=SANDSHREW_JOLLY, wonderful=True),
        Shot(size=370, pose=SANDSHREW_JOLLY, multiple=380, wonderful=True),
    ],
    SANDSLASH: [
        Shot(size=830, pose=1000, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=920, pose=SANDSLASH_STUMBLED, wonderful=True),
        Shot(size=550, pose=SANDSLASH_POP_UP, wonderful=True),
        Shot(size=300, pose=SANDSLASH_GO_UNDER, wonderful=True),
        Shot(size=610, pose=SANDSLASH_HAPPY, wonderful=True),
    ],
    MANKEY: [
        Shot(size=990, pose=1000, wonderful=True),
        Shot(size=370, pose=MANKEY_IN_THE_SKY, wonderful=True),
        Shot(size=960, pose=MANKEY_BLASTED, wonderful=True),
        Shot(size=400, pose=MANKEY_PESTER, wonderful=True),
    ],
    GEODUDE: [
        Shot(size=240, pose=500, wonderful=True),
        Shot(size=790, pose=1000, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=240, pose=350, multiple=210, wonderful=True),
        Shot(size=1000, pose=500, multiple=100, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
    ],
    GRAVELER: [
        Shot(size=210, pose=1000, wonderful=True),
        Shot(size=1000, pose=1000, wonderful=True, rule=has(PESTER_BALL, LVL_VALLEY)),
        Shot(size=980, pose=1000, multiple=270, wonderful=True, special=GRAVELERS_GROUP_DANCE),
        Shot(size=940, pose=GRAVELER_FALLING, wonderful=True),
        Shot(size=780, pose=GRAVELER_FELL, wonderful=True),
    ],
    GOLDEEN: [
        Shot(size=390, pose=GOLDEEN_GOOD_SPLASH, wonderful=True),
        Shot(size=320, pose=GOLDEEN_SPLASHING, wonderful=True),
        Shot(size=430, pose=GOLDEEN_WHAT_A, wonderful=True),
    ],
    STARYU: [
        Shot(size=530, pose=1000, wonderful=True),
        Shot(size=570, pose=1000, multiple=400, wonderful=True),
    ],
    STARMIE: [
        Shot(size=460, pose=1000, wonderful=True),
        Shot(size=300, pose=900, multiple=220, wonderful=True),
    ],
    GYARADOS: [
        Shot(size=940, pose=GYARADOS_POWERFUL, wonderful=True),
        Shot(size=890, pose=GYARADOS_SHOW_FACE, wonderful=True),
        Shot(size=840, pose=GYARADOS_SCARY, wonderful=True),
        Shot(size=810, pose=GYARADOS_FURIOUS, wonderful=True),
        Shot(size=840, pose=GYARADOS_ASTONISHED, wonderful=True),
    ],
    DRATINI: [
        Shot(size=350, pose=DRATINI_AMAZING, wonderful=True),
        Shot(size=340, pose=DRATINI_GOOD, wonderful=True),
        Shot(size=450, pose=DRATINI_JUMPING, wonderful=True),
    ],
    DRAGONITE: [
        Shot(size=990, pose=1000, wonderful=True),
        Shot(size=1000, pose=DRAGONITE_OH_IT_IS, wonderful=True),
    ],
    course(MAGIKARP, LVL_VALLEY): [
        Shot(size=430, pose=MAGIKARP_VALLEY_WHAT_A_SPLASH, wonderful=True),
        Shot(size=460, pose=MAGIKARP_VALLEY_IT_SPLASHED, wonderful=True),
        Shot(size=280, pose=MAGIKARP_VALLEY_GOOD_SPLASH, wonderful=True,),
        Shot(size=270, pose=MAGIKARP_VALLEY_ITS_SPLASHING, wonderful=True),
    ],

    ###################
    ## Rainbow Cloud ##
    ###################
    MEW: [
        Shot(size=260, pose=MEW_WELL_DONE, wonderful=True, special=RARE_POKEMON_MEW),
        Shot(size=350, pose=MEW_SPINNING, wonderful=True, special=RARE_POKEMON_MEW),
        Shot(size=650, pose=MEW_PERFECT, wonderful=True, special=RARE_POKEMON_MEW),
    ],
}
