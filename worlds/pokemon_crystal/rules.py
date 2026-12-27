from collections import defaultdict
from typing import TYPE_CHECKING

from BaseClasses import CollectionState
from rule_builder.rules import Has, HasAll, HasAny, HasFromListUnique, HasGroupUnique, True_, False_, And, Or, \
    CanReachRegion, CanReachLocation
from worlds.generic.Rules import CollectionRule
from .battle_tower_data import BATTLE_TOWER_NUM_TIERS, BATTLE_TOWER_PARTY_SIZE, BATTLE_TOWER_UBERS_BST, \
    BATTLE_TOWER_UBERS_TIER
from .logic_rules import HasNPokemon, HasDexCount, HasSpeciesDex, HasRequestSlot, HasTradeRequest, GlitchedLogic, \
    CanUseHM, CanUseFieldMove, HasHMBadge, HasGyms, BADGE_ITEMS, CrystalRule
from .data import data, EvolutionType, EvolutionData, FishingRodType, EncounterKey, LogicalAccess, EncounterType, \
    FishTimeOfDay
from .evolution import evolution_location_name
from .fly import get_fly_regions
from .items import item_const_name_to_label
from .options import Goal, JohtoOnly, Route32Condition, UndergroundsRequirePower, Route2Access, \
    BlackthornDarkCaveAccess, NationalParkAccess, Route22AccessRequirement, Route3Access, BreedingMethodsRequired, \
    MtSilverRequirement, FreeFlyLocation, HMBadgeRequirements, VictoryRoadRequirement, EliteFourRequirement, \
    RedRequirement, \
    Route44AccessRequirement, RadioTowerRequirement, PokemonCrystalOptions, Shopsanity, \
    RequireItemfinder, Route42Access, RedGyaradosAccess, PhoneCallMode, Route30Access, \
    SouthKantoCondition, RemoveBadgeRequirement, WildEncounterMethodsRequired, SaffronGatehouseTea, \
    VanillaEventChains, Route12Access
from .pokemon import add_hm_compatibility, get_chamber_event_for_unown
from .pokemon_data import ALL_UNOWN, SWARM_REGISTRATIONS
from .rematch_trainer_data import REMATCH_TRAINERS, SCALING_SUFFIX, rematch_location_name
from .utils import get_mart_slot_location_name

if TYPE_CHECKING:
    from .world import PokemonCrystalWorld

DARK_AREA_REGIONS: dict[str, list[str]] = {
    "Dark Cave": [
        "REGION_DARK_CAVE_VIOLET_ENTRANCE:WEST",
        "REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTHEAST",
        "REGION_DARK_CAVE_VIOLET_ENTRANCE:SOUTHEAST",
        "REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTH",
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHEAST",
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHEAST",
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHWEST",
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHWEST",
    ],
    "Union Cave": [
        "REGION_UNION_CAVE_1F",
        "REGION_UNION_CAVE_1F:SOUTH",
        "REGION_UNION_CAVE_B1F:NORTH",
        "REGION_UNION_CAVE_B1F:STRENGTH",
        "REGION_UNION_CAVE_B1F:CENTER",
        "REGION_UNION_CAVE_B1F:SOUTHWEST",
        "REGION_UNION_CAVE_B1F:SOUTHEAST",
        "REGION_UNION_CAVE_B2F:NORTH",
        "REGION_UNION_CAVE_B2F:SURF",
    ],
    "Slowpoke Well": [
        "REGION_SLOWPOKE_WELL_B1F:ENTRANCE",
        "REGION_SLOWPOKE_WELL_B1F",
        "REGION_SLOWPOKE_WELL_B1F:WEST",
        "REGION_SLOWPOKE_WELL_B1F:CENTER",
        "REGION_SLOWPOKE_WELL_B2F:CENTER",
        "REGION_SLOWPOKE_WELL_B2F:ISLANDS",
    ],
    "Ilex Forest": [
        "REGION_ILEX_FOREST:NORTH",
        "REGION_ILEX_FOREST:SOUTH",
    ],
    "Goldenrod Underground": [
        "REGION_GOLDENROD_UNDERGROUND",
        "REGION_GOLDENROD_UNDERGROUND:BASEMENT_LANDING",
    ],
    "Burned Tower": [
        "REGION_BURNED_TOWER_1F",
        "REGION_BURNED_TOWER_B1F",
    ],
    "Olivine Lighthouse": [
        "REGION_OLIVINE_LIGHTHOUSE_1F",
        "REGION_OLIVINE_LIGHTHOUSE_2F",
        "REGION_OLIVINE_LIGHTHOUSE_2F:POWER",
        "REGION_OLIVINE_LIGHTHOUSE_2F:HOLE",
        "REGION_OLIVINE_LIGHTHOUSE_3F",
        "REGION_OLIVINE_LIGHTHOUSE_3F:NORTH",
        "REGION_OLIVINE_LIGHTHOUSE_3F:HOLE",
        "REGION_OLIVINE_LIGHTHOUSE_4F",
        "REGION_OLIVINE_LIGHTHOUSE_4F:CENTER",
        "REGION_OLIVINE_LIGHTHOUSE_4F:NORTH_HOLE",
        "REGION_OLIVINE_LIGHTHOUSE_4F:HOLE",
        "REGION_OLIVINE_LIGHTHOUSE_5F",
        "REGION_OLIVINE_LIGHTHOUSE_5F:CENTER",
        "REGION_OLIVINE_LIGHTHOUSE_5F:HOLE",
        "REGION_OLIVINE_LIGHTHOUSE_6F",
    ],
    "Whirl Islands": [
        "REGION_WHIRL_ISLAND_NW:NORTH",
        "REGION_WHIRL_ISLAND_NW:SOUTH",
        "REGION_WHIRL_ISLAND_NE:WEST",
        "REGION_WHIRL_ISLAND_NE:CENTER",
        "REGION_WHIRL_ISLAND_NE:SOUTHEAST",
        "REGION_WHIRL_ISLAND_NE:NORTHEAST",
        "REGION_WHIRL_ISLAND_SW:NORTHWEST",
        "REGION_WHIRL_ISLAND_SW:NORTHEAST",
        "REGION_WHIRL_ISLAND_SW:SOUTHWEST",
        "REGION_WHIRL_ISLAND_SW:SOUTHEAST",
        "REGION_WHIRL_ISLAND_SE",
        "REGION_WHIRL_ISLAND_B1F:NORTH",
        "REGION_WHIRL_ISLAND_B1F:NORTHEAST",
        "REGION_WHIRL_ISLAND_B1F:SOUTHWEST",
        "REGION_WHIRL_ISLAND_B1F:SOUTHEAST",
        "REGION_WHIRL_ISLAND_B1F:LEDGE",
        "REGION_WHIRL_ISLAND_B2F:NORTH",
        "REGION_WHIRL_ISLAND_B2F:CENTER",
        "REGION_WHIRL_ISLAND_B2F:LUGIA_CHAMBER_ENTRANCE",
        "REGION_WHIRL_ISLAND_B2F:SOUTH",
        "REGION_WHIRL_ISLAND_CAVE",
        "REGION_WHIRL_ISLAND_LUGIA_CHAMBER",
        "REGION_WHIRL_ISLAND_LUGIA_CHAMBER:WATER",
    ],
    "Mount Mortar": [
        "REGION_MOUNT_MORTAR_1F_INSIDE",
        "REGION_MOUNT_MORTAR_1F_INSIDE:NORTH",
        "REGION_MOUNT_MORTAR_1F_INSIDE:SOUTH",
        "REGION_MOUNT_MORTAR_2F_INSIDE",
        "REGION_MOUNT_MORTAR_2F_INSIDE:SOUTH",
        "REGION_MOUNT_MORTAR_2F_INSIDE:SOUTHWEST",
        "REGION_MOUNT_MORTAR_2F_INSIDE:NORTH",
        "REGION_MOUNT_MORTAR_B1F",
        "REGION_MOUNT_MORTAR_B1F:SOUTH",
        "REGION_MOUNT_MORTAR_B1F:NORTHWEST",
    ],
    "Ice Path": [
        "REGION_ICE_PATH_1F:WEST",
        "REGION_ICE_PATH_1F:EAST",
        "REGION_ICE_PATH_B1F:NORTH",
        "REGION_ICE_PATH_B1F:SOUTH",
        "REGION_ICE_PATH_B2F_BLACKTHORN_SIDE",
        "REGION_ICE_PATH_B2F_MAHOGANY_SIDE",
        "REGION_ICE_PATH_B2F_MAHOGANY_SIDE:MIDDLE",
        "REGION_ICE_PATH_B3F",
    ],
    "Dragons Den": [
        "REGION_DRAGONS_DEN_1F:UPPER",
        "REGION_DRAGONS_DEN_1F:LOWER",
        "REGION_DRAGONS_DEN_B1F:NORTH",
        "REGION_DRAGONS_DEN_B1F:CENTER",
        "REGION_DRAGONS_DEN_B1F:WEST",
        "REGION_DRAGONS_DEN_B1F:SOUTH",
        "REGION_DRAGONS_DEN_B1F:SOUTHEAST",
    ],
    "Tohjo Falls": [
        "REGION_TOHJO_FALLS:WEST",
        "REGION_TOHJO_FALLS:EAST",
    ],
    "Victory Road": [
        "REGION_VICTORY_ROAD:1F:ENTRANCE",
        "REGION_VICTORY_ROAD:1F",
        "REGION_VICTORY_ROAD:2F",
        "REGION_VICTORY_ROAD:2F:NORTHEAST",
        "REGION_VICTORY_ROAD:2F:NORTHWEST",
        "REGION_VICTORY_ROAD:3F",
        "REGION_VICTORY_ROAD:3F:SOUTHEAST",
    ],
    "Silver Cave": [
        "REGION_SILVER_CAVE_ROOM_1",
    ],
    "Digletts Cave": [
        "REGION_DIGLETTS_CAVE",
        "REGION_DIGLETTS_CAVE:SOUTH_ENTRANCE",
        "REGION_DIGLETTS_CAVE:NORTH_ENTRANCE",
    ],
    "Mount Moon": [
        "REGION_MOUNT_MOON",
        "REGION_MOUNT_MOON:LEDGE",
        "REGION_MOUNT_MOON:NORTH_ENTRANCE",
        "REGION_MOUNT_MOON:SOUTH_ENTRANCE",
    ],
    "Rock Tunnel": [
        "REGION_ROCK_TUNNEL_1F:SOUTH",
        "REGION_ROCK_TUNNEL_1F:NORTHEAST",
        "REGION_ROCK_TUNNEL_1F:NORTHWEST",
        "REGION_ROCK_TUNNEL_B1F:WEST",
        "REGION_ROCK_TUNNEL_B1F:EAST",
    ],
    "Flooded Mine": [
        "REGION_FLOODED_MINE",
        "REGION_FLOODED_MINE:NORTH_ENTRANCE",
        "REGION_FLOODED_MINE:SOUTH_ENTRANCE",
    ],
}

KANTO_DARK_AREAS = {"Digletts Cave", "Mount Moon", "Rock Tunnel"}

CYCLING_ROAD_REGIONS: list[str] = [
    "REGION_ROUTE_16:CYCLING_ROAD",
    "REGION_ROUTE_17",
]

# (hm, johto_badge, kanto_badge, remove_key, regional_splits) for hm_badge_requirements.
# regional_splits=False keeps both badges in both regions under the "regional" option (Fly only).
_HM_BADGE_REQUIREMENTS = (
    ("CUT", "hive", "cascade", RemoveBadgeRequirement.CUT, True),
    ("FLY", "storm", "thunder", RemoveBadgeRequirement.FLY, False),
    ("SURF", "fog", "soul", RemoveBadgeRequirement.SURF, True),
    ("STRENGTH", "plain", "rainbow", RemoveBadgeRequirement.STRENGTH, True),
    ("FLASH", "zephyr", "boulder", RemoveBadgeRequirement.FLASH, True),
    ("WHIRLPOOL", "glacier", "volcano", RemoveBadgeRequirement.WHIRLPOOL, True),
    ("WATERFALL", "rising", "earth", RemoveBadgeRequirement.WATERFALL, True),
)


class PokemonCrystalLogic:
    all_pokemon: set[str]
    evolution: dict[str, list[tuple[EvolutionData, LogicalAccess]]]
    breeding: dict[str, list[tuple[str, LogicalAccess, bool]]]
    wild_regions: dict[EncounterKey, LogicalAccess]
    guaranteed_hm_access: bool

    pokemon_hm_use: dict[str, list[str]]
    compatible_hm_pokemon: dict[str, list[str]]

    hm_badge_requirements_johto: dict[str, tuple]
    hm_badge_requirements_kanto: dict[str, tuple]
    gym_events: dict[str, str]

    fishing_rod_rules: dict[FishingRodType, CrystalRule]

    player: int
    options: PokemonCrystalOptions

    def __init__(self, world: "PokemonCrystalWorld"):
        self.all_pokemon = set(world.generated_pokemon.keys())
        self.evolution = defaultdict(list)
        self.breeding = defaultdict(list)
        self.wild_regions = defaultdict(lambda: LogicalAccess.Inaccessible)
        self.compatible_hm_pokemon = defaultdict(list)
        self.guaranteed_hm_access = False

        self.hm_badge_requirements_johto = {}
        self.hm_badge_requirements_kanto = {}
        self.pokemon_hm_use = {}

        self.player = world.player
        self.options = world.options

        self.gym_events = {
            "falkner": "EVENT_BEAT_FALKNER",
            "bugsy": "EVENT_BEAT_BUGSY",
            "whitney": "EVENT_BEAT_WHITNEY",
            "morty": "EVENT_BEAT_MORTY",
            "jasmine": "EVENT_BEAT_JASMINE",
            "chuck": "EVENT_BEAT_CHUCK",
            "pryce": "EVENT_BEAT_PRYCE",
            "clair": "EVENT_BEAT_CLAIR",

            "brock": "EVENT_BEAT_BROCK",
            "misty": "EVENT_BEAT_MISTY",
            "ltsurge": "EVENT_BEAT_LTSURGE",
            "erika": "EVENT_BEAT_ERIKA",
            "janine": "EVENT_BEAT_JANINE",
            "sabrina": "EVENT_BEAT_SABRINA",
            "blaine": "EVENT_BEAT_BLAINE",
            "blue": "EVENT_BEAT_BLUE"
        }

        if world.options.hm_badge_requirements != HMBadgeRequirements.option_no_badges:
            badge_mode = world.options.hm_badge_requirements
            for hm, johto_badge, kanto_badge, remove_key, regional_splits in _HM_BADGE_REQUIREMENTS:
                if remove_key in world.options.remove_badge_requirement:
                    continue
                if badge_mode == HMBadgeRequirements.option_vanilla:
                    johto = kanto = (johto_badge,)
                elif badge_mode == HMBadgeRequirements.option_add_kanto or not regional_splits:
                    johto = kanto = (johto_badge, kanto_badge)
                else:  # option_regional
                    johto, kanto = (johto_badge,), (kanto_badge,)
                self.hm_badge_requirements_johto[hm] = johto
                self.hm_badge_requirements_kanto[hm] = kanto

        if world.options.progressive_rods:
            self.fishing_rod_rules = {
                FishingRodType.Old: Has("Progressive Rod"),
                FishingRodType.Good: Has("Progressive Rod", 2),
                FishingRodType.Super: Has("Progressive Rod", 3),
            }
        else:
            self.fishing_rod_rules = {
                FishingRodType.Old: Has("Old Rod"),
                FishingRodType.Good: Has("Good Rod"),
                FishingRodType.Super: Has("Super Rod"),
            }

    def can_phone_call(self) -> CrystalRule:
        if self.options.phone_call_mode == PhoneCallMode.option_simple:
            return HasAll("Pokegear", "Phone Card")
        return HasAll("Pokegear", "Phone Card", "EVENT_CHANGE_DST")

    def can_fish(self) -> CrystalRule:
        return Or(*self.fishing_rod_rules.values())

    def can_phone_call_power(self) -> CrystalRule:
        return Has("EVENT_RESTORED_POWER_TO_KANTO") & self.can_phone_call()

    def ship_rule(self) -> CrystalRule:
        rule: CrystalRule = Has("S.S. Ticket")
        if self.options.ss_aqua_access:
            rule = rule & Has("EVENT_JASMINE_RETURNED_TO_GYM")
        return rule

    def magnet_train_rule(self) -> CrystalRule:
        rule: CrystalRule = Has("Pass")
        if self.options.magnet_train_access:
            rule = rule & Has("EVENT_RESTORED_POWER_TO_KANTO")
        return rule

    def _badges_or_gyms(self, badges: bool, count: int) -> CrystalRule:
        if badges:
            return HasGroupUnique("Badges", count)
        return HasGyms(count)

    def has_rockets_requirement(self) -> CrystalRule:
        return self._badges_or_gyms(
            self.options.radio_tower_requirement == RadioTowerRequirement.option_badges,
            self.options.radio_tower_count.value)

    def has_route_44_access(self) -> CrystalRule:
        return self._badges_or_gyms(
            self.options.route_44_access_requirement == Route44AccessRequirement.option_badges,
            self.options.route_44_access_count.value)

    def has_victory_road_requirement(self) -> CrystalRule:
        count = self.options.victory_road_count.value
        if self.options.victory_road_requirement == VictoryRoadRequirement.option_gyms:
            return self._badges_or_gyms(False, count)
        elif self.options.victory_road_requirement == VictoryRoadRequirement.option_badges:
            return self._badges_or_gyms(True, count)
        else:
            return HasGroupUnique("Johto Badges", count)

    def has_elite_four_requirement(self) -> CrystalRule:
        count = self.options.elite_four_count.value
        if self.options.elite_four_requirement == EliteFourRequirement.option_gyms:
            return self._badges_or_gyms(False, count)
        elif self.options.elite_four_requirement == EliteFourRequirement.option_badges:
            return self._badges_or_gyms(True, count)
        else:
            return HasGroupUnique("Johto Badges", count)

    def has_red_requirement(self) -> CrystalRule:
        return self._badges_or_gyms(
            self.options.red_requirement != RedRequirement.option_gyms,
            self.options.red_count.value)

    def has_mt_silver_requirement(self) -> CrystalRule:
        return self._badges_or_gyms(
            self.options.mt_silver_requirement != MtSilverRequirement.option_gyms,
            self.options.mt_silver_count.value)

    def has_route_22_access_requirement(self) -> CrystalRule:
        if self.options.route_22_access_requirement == Route22AccessRequirement.option_wake_snorlax:
            return Has("EVENT_FOUGHT_SNORLAX")
        elif self.options.route_22_access_requirement == Route22AccessRequirement.option_badges:
            return self._badges_or_gyms(True, self.options.route_22_access_count.value)
        elif self.options.route_22_access_requirement == Route22AccessRequirement.option_gyms:
            return self._badges_or_gyms(False, self.options.route_22_access_count.value)
        else:
            return Has("EVENT_BEAT_ELITE_FOUR")

    def has_route_32_condition(self) -> CrystalRule:
        if self.options.route_32_condition == Route32Condition.option_egg_from_aide:
            return Has("EVENT_GOT_TOGEPI_EGG_FROM_ELMS_AIDE")
        elif self.options.route_32_condition == Route32Condition.option_any_badge:
            return self._badges_or_gyms(True, 1)
        elif self.options.route_32_condition == Route32Condition.option_any_gym:
            return self._badges_or_gyms(False, 1)
        elif self.options.route_32_condition == Route32Condition.option_zephyr_badge:
            return Has("Zephyr Badge")
        else:
            return True_()

    def set_hm_compatible_pokemon(self, world: "PokemonCrystalWorld"):
        hms = ("CUT", "FLY", "SURF", "STRENGTH", "FLASH", "WHIRLPOOL", "WATERFALL", "HEADBUTT", "ROCK_SMASH")
        for hm in hms:
            for pokemon_id, pokemon_data in world.generated_pokemon.items():
                if hm in pokemon_data.tm_hm:
                    self.compatible_hm_pokemon[hm].append(pokemon_id)

        pokemon_hm_use = defaultdict(list)
        for hm, species_list in self.compatible_hm_pokemon.items():
            for species in species_list:
                pokemon_hm_use[species].append(f"Teach {hm}")
        self.pokemon_hm_use = pokemon_hm_use

    def add_hm_compatible_pokemon(self, hm: str, pokemon_id: str):
        self.compatible_hm_pokemon[hm].append(pokemon_id)
        self.pokemon_hm_use.setdefault(pokemon_id, []).append(f"Teach {hm}")


def set_rules(world: "PokemonCrystalWorld") -> None:
    entrance_rules: defaultdict[str, CrystalRule] = defaultdict(True_)
    location_rules: defaultdict[str, CrystalRule] = defaultdict(True_)
    # For locations that only exist with some options
    optional_location_rules: defaultdict[str, CrystalRule] = defaultdict(True_)

    def set_static_rule(name: str, rule: CrystalRule) -> None:
        if world.options.level_scaling:
            location_rules[name] = rule
        if world.options.static_pokemon_required or world.is_universal_tracker:
            location_rules[f"Static_{name}_1"] = rule

    def hidden():
        return world.options.randomize_hidden_items.value

    def johto_only():
        return world.options.johto_only.value

    world.refresh_source_sets()

    if world.options.momsanity:
        mom_available_gyms = 16 if world.options.johto_only == JohtoOnly.option_off else 8
        for i in range(10):
            gyms = min(i, mom_available_gyms)
            location_rules[f"MOM_SAVINGS_{i + 1}"] = (
                (Has("EVENT_GAVE_MYSTERY_EGG_TO_ELM") | Has("EVENT_TALKED_TO_MOM_AFTER_MYSTERY_EGG_QUEST"))
                & HasGyms(gyms)
            )

    can_surf_and_whirlpool = CanUseHM(CanUseHM.SURF) & CanUseHM(CanUseHM.WHIRLPOOL)
    can_surf_and_waterfall = CanUseHM(CanUseHM.SURF) & CanUseHM(CanUseHM.WATERFALL)

    lock_kanto_gyms = world.options.lock_kanto_gyms or world.options.kinda_early_surf
    kanto_gym_lock = HasAny("EVENT_SILVER_CAVE_ACCESS", "EVENT_FOUGHT_SNORLAX", "EVENT_FOUGHT_LUGIA",
                            "EVENT_FOUGHT_HO_OH", "EVENT_FOUGHT_SUICUNE", "EVENT_VICTORY_ROAD_ACCESS")
    if world.options.lock_kanto_gyms and world.options.kinda_early_surf:
        kanto_gyms_access = kanto_gym_lock & CanUseHM(CanUseHM.SURF, kanto=True)
    elif world.options.kinda_early_surf:
        kanto_gyms_access = CanUseHM(CanUseHM.SURF, kanto=True)
    else:
        kanto_gyms_access = kanto_gym_lock

    # Goal
    goal_events = []
    if Goal.ELITE_FOUR in world.options.goal:
        goal_events.append("EVENT_BEAT_ELITE_FOUR")
    if Goal.RED in world.options.goal:
        goal_events.append("EVENT_BEAT_RED")
    if Goal.DIPLOMA in world.options.goal:
        goal_events.append("EVENT_OBTAINED_DIPLOMA")
    if Goal.RIVAL in world.options.goal:
        goal_events.extend([
            "EVENT_BEAT_CHERRYGROVE_RIVAL",
            "EVENT_BEAT_AZALEA_RIVAL",
            "EVENT_RIVAL_BURNED_TOWER",
            "EVENT_BEAT_GOLDENROD_UNDERGROUND_RIVAL",
            "EVENT_BEAT_VICTORY_ROAD_RIVAL",
        ])
        if world.options.johto_only == JohtoOnly.option_off:
            goal_events.extend([
                "EVENT_BEAT_RIVAL_IN_MT_MOON",
                "EVENT_BEAT_RIVAL_IN_INDIGO_PLATEAU"
            ])
    if Goal.DEFEAT_TEAM_ROCKET in world.options.goal:
        goal_events.extend([
            "EVENT_CLEARED_SLOWPOKE_WELL",
            "EVENT_CLEARED_ROCKET_HIDEOUT",
            "EVENT_BEAT_ROCKET_EXECUTIVEM_3",
            "EVENT_CLEARED_RADIO_TOWER",
        ])
        if world.options.johto_only == JohtoOnly.option_off:
            goal_events.append("EVENT_DEFEATED_ROUTE_24_ROCKET")
    if Goal.UNOWN_HUNT in world.options.goal:
        goal_events.append("EVENT_GOT_ALL_UNOWN")
    if Goal.BATTLE_TOWER in world.options.goal:
        goal_events.append("EVENT_BEAT_ALL_BATTLE_TOWER_TIERS")
    world.set_completion_rule(HasAll(*goal_events))

    # Free Fly
    entrance_rules["Fly"] = CanUseHM(CanUseHM.FLY)
    if world.options.free_fly_location.value in (FreeFlyLocation.option_free_fly_and_map_card,
                                                 FreeFlyLocation.option_map_card):
        from .regions import _get_fly_dest_region
        map_card_dest = _get_fly_dest_region(world, world.map_card_fly_location)
        entrance_rules[f"Free Fly {map_card_dest}"] &= HasAll("Map Card", "Pokegear")

    def fly_unlock_rule(fr, flypoint):
        items = [f"Fly {data.fly_regions[flypoint - 1].name}", f"Fly Unlock {flypoint}"]
        if not world.options.randomize_fly_unlocks:
            items.append(f"EVENT_VISITED_{fr.base_identifier}")
        return HasAny(*items)

    # Fly Unlocks
    if world.options.randomize_fly_destinations:
        for i, fly_region in enumerate(get_fly_regions(world), start=1):
            entrance_rules[f"Fly Destination {i}"] = fly_unlock_rule(fly_region, i)
    else:
        for fly_region in get_fly_regions(world):
            entrance_rules[f"REGION_FLY -> {fly_region.exit_region}"] = fly_unlock_rule(fly_region, fly_region.id)

    # New Bark Town
    entrance_rules["REGION_NEW_BARK_TOWN -> REGION_ROUTE_27:WEST"] = CanUseHM(CanUseHM.SURF)
    location_rules["EVENT_GAVE_MYSTERY_EGG_TO_ELM"] = Has("Mystery Egg")
    location_rules["Elm's Lab - Everstone from Elm"] = Has("EVENT_GOT_TOGEPI_EGG_FROM_ELMS_AIDE")
    location_rules["Elm's Lab - Gift from Aide after returning Mystery Egg"] = Has("Mystery Egg")
    location_rules["Elm's Lab - Master Ball from Elm"] = Has("Rising Badge")
    location_rules["Elm's Lab - S.S. Ticket from Elm"] = Has("EVENT_BEAT_ELITE_FOUR")

    # Route 29
    location_rules["Route 29 - Pink Bow from Tuscany"] = Has("Zephyr Badge")

    # Route 30
    if world.options.route_30_access == Route30Access.option_mr_pokemon:
        route_30_rule = Has("EVENT_GOT_MYSTERY_EGG_FROM_MR_POKEMON") | CanUseHM(CanUseHM.CUT)
    else:
        route_30_rule = Has("EVENT_GAVE_MYSTERY_EGG_TO_ELM") | CanUseHM(CanUseHM.CUT)

    if world.options.route_30_battle:
        entrance_rules["REGION_ROUTE_30:NORTHWEST -> REGION_ROUTE_30"] = route_30_rule

    entrance_rules["REGION_ROUTE_30 -> REGION_ROUTE_30:NORTHWEST"] = route_30_rule
    if world.options.route_30_access == Route30Access.option_mr_pokemon:
        route_30_unblock = "EVENT_GOT_MYSTERY_EGG_FROM_MR_POKEMON"
    else:
        route_30_unblock = "EVENT_GAVE_MYSTERY_EGG_TO_ELM"

    entrance_rules["REGION_ROUTE_30 -> REGION_ROUTE_30:POST_MYSTERY_EGG"] = Has(route_30_unblock)

    location_rules["Route 30 - Exp Share from Mr Pokemon"] = Has("Red Scale")

    if world.options.rematchsanity or world.options.randomize_phone_call_items:
        for trainer in REMATCH_TRAINERS.values():
            for gate in trainer.tier_gates:
                optional_location_rules[f"{trainer.trainer_const}_{SCALING_SUFFIX[gate]}"] = HasAll(gate)

    if world.options.rematchsanity:
        for trainer in REMATCH_TRAINERS.values():
            for i in range(trainer.num_rematches):
                tier_rule = HasAll(*trainer.tier_gates[:i + 1])
                if trainer.pokemon_request_slot is not None:
                    slot = trainer.pokemon_request_slot
                    rule = tier_rule & world.logic.can_phone_call() & HasRequestSlot(slot) & Has("Pokedex")
                else:
                    rule = tier_rule & world.logic.can_phone_call()
                optional_location_rules[rematch_location_name(trainer, i)] = rule

    if world.options.randomize_phone_call_items:
        if world.options.rematchsanity:
            joey_gates = tuple(REMATCH_TRAINERS["JOEY"].tier_gates)
            location_rules["Route 30 - HP Up from Joey"] = world.logic.can_phone_call() & HasAll(*joey_gates)
        else:
            location_rules["Route 30 - HP Up from Joey"] = world.logic.can_phone_call() & Has("EVENT_BEAT_ELITE_FOUR")

    # Cherrygrove
    location_rules["Cherrygrove City - Mystic Water from Island Man"] = CanUseHM(CanUseHM.SURF)

    optional_location_rules["Cherrygrove City - Rival"] = Has("EVENT_GOT_MYSTERY_EGG_FROM_MR_POKEMON")
    location_rules["EVENT_BEAT_CHERRYGROVE_RIVAL"] = Has("EVENT_GOT_MYSTERY_EGG_FROM_MR_POKEMON")

    # Route 31
    location_rules["EVENT_GAVE_KENYA"] = Has("EVENT_GOT_KENYA")
    location_rules["Route 31 - TM50 for delivering Kenya"] = Has("EVENT_GOT_KENYA")

    if world.options.randomize_phone_call_items:
        location_rules["Route 31 - Berry from Wade"] = world.logic.can_phone_call()

    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTHEAST -> REGION_DARK_CAVE_VIOLET_ENTRANCE:WEST"] = (
        CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
    )
    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:WEST -> REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTHEAST"] = (
        CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
    )
    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTHEAST -> REGION_DARK_CAVE_VIOLET_ENTRANCE:SOUTHEAST"] = (
        CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
    )
    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:SOUTHEAST -> REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTHEAST"] = (
        CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
    )

    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTH -> REGION_DARK_CAVE_VIOLET_ENTRANCE:WEST"] = (
        CanUseHM(CanUseHM.SURF)
    )

    if world.options.blackthorn_dark_cave_access.value == BlackthornDarkCaveAccess.option_waterfall:
        rule = can_surf_and_waterfall
    else:
        rule = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DARK_CAVE_VIOLET_ENTRANCE:WEST -> REGION_DARK_CAVE_VIOLET_ENTRANCE:NORTH"] = rule

    entrance_rules[
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHEAST -> REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHEAST"
    ] = CanUseHM(CanUseHM.SURF)
    entrance_rules[
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHEAST -> REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHEAST"
    ] = CanUseHM(CanUseHM.SURF)
    entrance_rules[
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHEAST -> REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHWEST"
    ] = CanUseHM(CanUseHM.SURF)
    entrance_rules[
        "REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:NORTHWEST -> REGION_DARK_CAVE_BLACKTHORN_ENTRANCE:SOUTHEAST"
    ] = CanUseHM(CanUseHM.SURF)

    # Violet City
    if hidden():
        location_rules["Violet City - Hidden Item behind Cut Tree"] = CanUseHM(CanUseHM.CUT)
    location_rules["Violet City - Northwest Item across Water"] = CanUseHM(CanUseHM.SURF)
    location_rules["Violet City - Northeast Item across Water"] = CanUseHM(CanUseHM.SURF)

    location_rules["EVENT_GOT_TOGEPI_EGG_FROM_ELMS_AIDE"] = Has(world.logic.gym_events["falkner"])
    set_static_rule("EggTogepi", Has(world.logic.gym_events["falkner"]))

    entrance_rules["REGION_RUINS_OF_ALPH_OUTSIDE -> REGION_RUINS_OF_ALPH_OUTSIDE:SOUTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_RUINS_OF_ALPH_OUTSIDE:SOUTH -> REGION_RUINS_OF_ALPH_OUTSIDE"] = CanUseHM(CanUseHM.SURF)

    entrance_rules["REGION_RUINS_OF_ALPH_KABUTO_CHAMBER -> REGION_RUINS_OF_ALPH_KABUTO_ITEM_ROOM"] = (
        Has("EVENT_MART_ESCAPE_ROPE")
    )

    entrance_rules["REGION_RUINS_OF_ALPH_OMANYTE_CHAMBER -> REGION_RUINS_OF_ALPH_OMANYTE_ITEM_ROOM"] = (
        Has("Water Stone")
    )

    entrance_rules["REGION_RUINS_OF_ALPH_AERODACTYL_CHAMBER -> REGION_RUINS_OF_ALPH_AERODACTYL_ITEM_ROOM"] = (
        CanUseHM(CanUseHM.FLASH, allow_ool=False)
    )

    entrance_rules["REGION_RUINS_OF_ALPH_HO_OH_CHAMBER -> REGION_RUINS_OF_ALPH_HO_OH_ITEM_ROOM"] = Has("Rainbow Wing")

    if Goal.UNOWN_HUNT in world.options.goal:
        location_rules["EVENT_GOT_ALL_UNOWN"] = HasAll(*ALL_UNOWN)
        location_rules["ENGINE_UNLOCKED_UNOWNS_A_TO_K"] = Has("Kabuto Tile", 16)
        location_rules["ENGINE_UNLOCKED_UNOWNS_L_TO_R"] = Has("Omanyte Tile", 16)
        location_rules["ENGINE_UNLOCKED_UNOWNS_S_TO_W"] = Has("Aerodactyl Tile", 16)
        location_rules["ENGINE_UNLOCKED_UNOWNS_X_TO_Z"] = Has("Ho-Oh Tile", 16)

        entrance_rules["REGION_RUINS_OF_ALPH_KABUTO_CHAMBER -> REGION_RUINS_OF_ALPH_INNER_CHAMBER"] = (
            Has("Kabuto Tile", 16)
        )
        entrance_rules["REGION_RUINS_OF_ALPH_AERODACTYL_CHAMBER -> REGION_RUINS_OF_ALPH_INNER_CHAMBER"] = (
            Has("Aerodactyl Tile", 16)
        )
        entrance_rules["REGION_RUINS_OF_ALPH_OMANYTE_CHAMBER -> REGION_RUINS_OF_ALPH_INNER_CHAMBER"] = (
            Has("Omanyte Tile", 16)
        )
        entrance_rules["REGION_RUINS_OF_ALPH_HO_OH_CHAMBER -> REGION_RUINS_OF_ALPH_INNER_CHAMBER"] = (
            Has("Ho-Oh Tile", 16)
        )

    # Route 32
    route_32_access_rule = world.logic.has_route_32_condition()
    entrance_rules["REGION_ROUTE_32:NORTH -> REGION_ROUTE_32:SOUTH"] = route_32_access_rule
    entrance_rules["REGION_ROUTE_32:SOUTH -> REGION_ROUTE_32:NORTH"] = route_32_access_rule

    location_rules["Route 32 - Miracle Seed from Man in North"] = Has("Zephyr Badge")
    location_rules["Route 32 - TM05 from Roar Guy"] = CanUseHM(CanUseHM.CUT)

    # Union Cave
    # 1F internal
    entrance_rules["REGION_UNION_CAVE_1F -> REGION_UNION_CAVE_1F:SOUTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_UNION_CAVE_1F:SOUTH -> REGION_UNION_CAVE_1F"] = CanUseHM(CanUseHM.SURF)
    # B1F internal
    entrance_rules["REGION_UNION_CAVE_B1F:NORTH -> REGION_UNION_CAVE_B1F:STRENGTH"] = CanUseHM(CanUseHM.STRENGTH)
    entrance_rules["REGION_UNION_CAVE_B1F:STRENGTH -> REGION_UNION_CAVE_B1F:NORTH"] = CanUseHM(CanUseHM.STRENGTH)
    entrance_rules["REGION_UNION_CAVE_B1F:NORTH -> REGION_UNION_CAVE_B1F:CENTER"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_UNION_CAVE_B1F:CENTER -> REGION_UNION_CAVE_B1F:NORTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_UNION_CAVE_B1F:SOUTHWEST -> REGION_UNION_CAVE_B1F:SOUTHEAST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_UNION_CAVE_B1F:SOUTHEAST -> REGION_UNION_CAVE_B1F:SOUTHWEST"] = CanUseHM(CanUseHM.SURF)
    # B2F internal
    entrance_rules["REGION_UNION_CAVE_B2F:NORTH -> REGION_UNION_CAVE_B2F:SURF"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_UNION_CAVE_B2F:SURF -> REGION_UNION_CAVE_B2F:NORTH"] = CanUseHM(CanUseHM.SURF)

    if world.options.route_23_restored:
        entrance_rules["REGION_ROUTE_23_RESTORED:SOUTH -> REGION_ROUTE_23_RESTORED:SURF"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ROUTE_23_RESTORED:NORTH -> REGION_ROUTE_23_RESTORED:SURF"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ROUTE_23_RESTORED:SURF -> REGION_ROUTE_23_RESTORED:SOUTH"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ROUTE_23_RESTORED:SURF -> REGION_ROUTE_23_RESTORED:NORTH"] = CanUseHM(CanUseHM.SURF)

    if world.options.flooded_mine:
        entrance_rules["REGION_CHERRYGROVE_CITY -> REGION_CHERRYGROVE_CITY:FLOODED_MINE_ENTRANCE"] = (
            CanUseHM(CanUseHM.SURF)
        )
        entrance_rules["REGION_CHERRYGROVE_CITY:FLOODED_MINE_ENTRANCE -> REGION_CHERRYGROVE_CITY"] = (
            CanUseHM(CanUseHM.SURF)
        )


    # Route 33
    # Azalea Town
    entrance_rules["REGION_AZALEA_TOWN -> REGION_AZALEA_TOWN:WELL"] = Has("EVENT_MET_KURT")
    entrance_rules["REGION_AZALEA_TOWN:WELL -> REGION_AZALEA_TOWN"] = Has("EVENT_MET_KURT")

    entrance_rules["REGION_SLOWPOKE_WELL_B1F:ENTRANCE -> REGION_SLOWPOKE_WELL_B1F"] = Has("EVENT_MET_KURT")
    entrance_rules["REGION_SLOWPOKE_WELL_B1F -> REGION_SLOWPOKE_WELL_B1F:ENTRANCE"] = Has("EVENT_MET_KURT")

    slowpoke_well_west_rule = CanUseHM(CanUseHM.STRENGTH) & Has("EVENT_CLEARED_SLOWPOKE_WELL")
    entrance_rules["REGION_SLOWPOKE_WELL_B1F -> REGION_SLOWPOKE_WELL_B1F:WEST"] = slowpoke_well_west_rule
    entrance_rules["REGION_SLOWPOKE_WELL_B1F:WEST -> REGION_SLOWPOKE_WELL_B1F"] = slowpoke_well_west_rule

    entrance_rules["REGION_SLOWPOKE_WELL_B1F:WEST -> REGION_SLOWPOKE_WELL_B1F:CENTER"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_SLOWPOKE_WELL_B1F:CENTER -> REGION_SLOWPOKE_WELL_B1F:WEST"] = CanUseHM(CanUseHM.SURF)

    entrance_rules["REGION_SLOWPOKE_WELL_B2F:CENTER -> REGION_SLOWPOKE_WELL_B2F:ISLANDS"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_SLOWPOKE_WELL_B2F:ISLANDS -> REGION_SLOWPOKE_WELL_B2F:CENTER"] = CanUseHM(CanUseHM.SURF)

    entrance_rules["REGION_AZALEA_TOWN -> REGION_AZALEA_GYM"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

    optional_location_rules["Azalea Town - Rival"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")
    location_rules["EVENT_BEAT_AZALEA_RIVAL"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

    location_rules["Azalea Town - Lure Ball from Kurt"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

    if Shopsanity.APRICORNS in world.options.shopsanity.value:
        entrance_rules["REGION_KURTS_HOUSE -> REGION_MART_KURTS_BALLS"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

        for color in ("Red", "Grn", "Blu", "Ylw", "Blk", "Wht", "Pnk"):
            location_rules[f"Azalea Town - Kurt's Ball Shop - {color} Apricorn"] = Has(f"{color} Apricorn")

    location_rules["Charcoal Kiln - Charcoal"] = Has("EVENT_HERDED_FARFETCHD")

    if world.options.level_scaling:
        location_rules["RIVAL_BAYLEEF_AZALEA"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")
        location_rules["RIVAL_CROCONAW_AZALEA"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")
        location_rules["RIVAL_QUILAVA_AZALEA"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

    # Ilex Forest

    if not world.options.remove_ilex_cut_tree:
        entrance_rules["REGION_ILEX_FOREST:NORTH -> REGION_ILEX_FOREST:SOUTH"] = CanUseHM(CanUseHM.CUT)
        entrance_rules["REGION_ILEX_FOREST:SOUTH -> REGION_ILEX_FOREST:NORTH"] = CanUseHM(CanUseHM.CUT)

    celebi_rule = Has("GS Ball") & Has("EVENT_CLEARED_SLOWPOKE_WELL") & Has("EVENT_BEAT_AZALEA_RIVAL")
    if world.options.require_flash and "Ilex Forest" in world.options.dark_areas:
        # Kurt refuses the GS Ball without Flash, even when Flash is only logically required
        celebi_rule = celebi_rule & CanUseHM(CanUseHM.FLASH, allow_ool=False)
    set_static_rule("Celebi", celebi_rule)

    location_rules["EVENT_HERDED_FARFETCHD"] = Has("EVENT_CLEARED_SLOWPOKE_WELL")

    location_rules["Ilex Forest - HM01 from Farfetch'd Guy"] = Has("EVENT_HERDED_FARFETCHD")

    # Route 34
    entrance_rules["REGION_ROUTE_34 -> REGION_ROUTE_34:WATER"] = CanUseHM(CanUseHM.SURF)

    if world.options.randomize_phone_call_items:
        location_rules["Route 34 - Leaf Stone from Gina"] = world.logic.can_phone_call()

    # Goldenrod City
    location_rules["Goldenrod City - Squirtbottle from Flower Shop"] = Has("Plain Badge")
    location_rules["Goldenrod City - Post-E4 GS Ball from Trade Corner Receptionist"] = Has("EVENT_BEAT_ELITE_FOUR")
    set_static_rule("Eevee", Has("EVENT_MET_BILL"))

    if Shopsanity.JOHTO_MARTS in world.options.shopsanity.value:
        entrance_rules["REGION_GOLDENROD_DEPT_STORE_ROOF -> REGION_MART_ROOFTOP_SALE"] = Has("EVENT_BEAT_ELITE_FOUR")

    if not johto_only():
        entrance_rules["REGION_GOLDENROD_MAGNET_TRAIN_STATION -> REGION_SAFFRON_MAGNET_TRAIN_STATION"] = (
            world.logic.magnet_train_rule()
        )

    location_rules["Goldenrod City - Exchange Eon Mail in Pokecenter"] = Has("EVENT_GOT_EON_MAIL_FROM_EUSINE")

    # Underground
    entrance_rules["REGION_GOLDENROD_UNDERGROUND -> REGION_GOLDENROD_UNDERGROUND:BASEMENT_LANDING"] = (
        Has("Basement Key")
    )

    entrance_rules["REGION_GOLDENROD_DEPT_STORE_B1F -> REGION_GOLDENROD_DEPT_STORE_B1F:WAREHOUSE"] = Has("Card Key")

    entrance_rules["REGION_GOLDENROD_DEPT_STORE_B1F:WAREHOUSE -> REGION_GOLDENROD_DEPT_STORE_B1F"] = Has("Card Key")

    has_rockets_requirement = world.logic.has_rockets_requirement()

    entrance_rules["REGION_GOLDENROD_UNDERGROUND_WAREHOUSE -> REGION_GOLDENROD_UNDERGROUND_WAREHOUSE:TAKEOVER"] = (
        has_rockets_requirement
    )

    entrance_rules[
        "REGION_GOLDENROD_UNDERGROUND_SWITCH_ROOM_ENTRANCES -> REGION_GOLDENROD_UNDERGROUND_SWITCH_ROOM_ENTRANCES:TAKEOVER"
    ] = has_rockets_requirement

    if Shopsanity.GAME_CORNERS in world.options.shopsanity.value:
        entrance_rules["REGION_GOLDENROD_GAME_CORNER -> REGION_MART_GOLDENROD_GAME_CORNER"] = Has("Coin Case")

    set_static_rule("GoldenrodGameCorner1", Has("Coin Case"))
    set_static_rule("GoldenrodGameCorner2", Has("Coin Case"))
    set_static_rule("GoldenrodGameCorner3", Has("Coin Case"))

    # Radio Tower
    entrance_rules["REGION_RADIO_TOWER_1F -> REGION_RADIO_TOWER_1F:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_2F -> REGION_RADIO_TOWER_2F:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_2F -> REGION_RADIO_TOWER_3F"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_3F -> REGION_RADIO_TOWER_3F:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_3F -> REGION_RADIO_TOWER_3F:EAST"] = Has("Card Key")
    entrance_rules["REGION_RADIO_TOWER_3F:EAST -> REGION_RADIO_TOWER_3F"] = (
        Has("EVENT_USED_THE_CARD_KEY_IN_THE_RADIO_TOWER")
    )
    entrance_rules["REGION_RADIO_TOWER_3F:EAST -> REGION_RADIO_TOWER_3F:EAST:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_4F:WEST -> REGION_RADIO_TOWER_4F:WEST:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_4F:EAST -> REGION_RADIO_TOWER_4F:EAST:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_5F:WEST -> REGION_RADIO_TOWER_5F:WEST:TAKEOVER"] = has_rockets_requirement
    entrance_rules["REGION_RADIO_TOWER_5F:EAST -> REGION_RADIO_TOWER_5F:EAST:TAKEOVER"] = has_rockets_requirement

    location_rules["Radio Tower 3F - TM11 from Woman"] = Has("EVENT_CLEARED_RADIO_TOWER")
    location_rules["Radio Tower 4F - Pink Bow from Mary"] = Has("EVENT_CLEARED_RADIO_TOWER")

    location_rules["EVENT_USED_THE_CARD_KEY_IN_THE_RADIO_TOWER"] = Has("Card Key")

    if Shopsanity.BLUE_CARD in world.options.shopsanity.value:
        entrance_rules["REGION_RADIO_TOWER_2F -> REGION_MART_BLUE_CARD"] = Has("Blue Card")

        blue_card_points = (2, 2, 3, 3, 5, 5, 5, 5, 5)

        for i, points in enumerate(blue_card_points):
            slot_name = get_mart_slot_location_name("MART_BLUE_CARD", i)
            location_rules[f"Radio Tower 2F - Blue Card Shop - {slot_name}"] = Has("Blue Card Point", points)

    # Route 35
    location_rules["Route 35 - HP Up after delivering Kenya"] = Has("EVENT_GAVE_KENYA")
    entrance_rules["REGION_ROUTE_35 -> REGION_ROUTE_35:FRUITTREE"] = CanUseHM(CanUseHM.SURF)

    # National Park
    if world.options.national_park_access.value == NationalParkAccess.option_bicycle:
        entrance_rules["REGION_ROUTE_35_NATIONAL_PARK_GATE -> REGION_ROUTE_35_NATIONAL_PARK_GATE:BIKE"] = Has("Bicycle")
        entrance_rules["REGION_ROUTE_36_NATIONAL_PARK_GATE -> REGION_NATIONAL_PARK"] = Has("Bicycle")
        entrance_rules["REGION_ROUTE_36_NATIONAL_PARK_GATE -> REGION_NATIONAL_PARK:CONTEST"] = Has("Bicycle")

    if world.options.randomize_phone_call_items and world.options.randomize_pokemon_requests.shuffles_items:
        location_rules["National Park - Nugget from Beverly"] = (
            world.logic.can_phone_call() & HasRequestSlot(5) & Has("Pokedex")
        )

    if WildEncounterMethodsRequired.BUG_CATCHING_CONTEST not in world.options.wild_encounter_methods_required and world.is_universal_tracker:
        for i in range(len(world.generated_contest)):
            location_rules[f"Bug Catching Contest Slot {i + 1}"] = GlitchedLogic()

    # Sudowoodo
    has_squirtbottle = Has("Squirtbottle")
    entrance_rules["REGION_ROUTE_36:EAST -> REGION_ROUTE_37"] = has_squirtbottle
    entrance_rules["REGION_ROUTE_36:EAST -> REGION_ROUTE_36:WEST"] = has_squirtbottle
    entrance_rules["REGION_ROUTE_36:WEST -> REGION_ROUTE_36:EAST"] = has_squirtbottle
    entrance_rules["REGION_ROUTE_36:WEST -> REGION_ROUTE_37"] = has_squirtbottle
    entrance_rules["REGION_ROUTE_37 -> REGION_ROUTE_36:EAST"] = has_squirtbottle
    entrance_rules["REGION_ROUTE_37 -> REGION_ROUTE_36:WEST"] = has_squirtbottle

    set_static_rule("Sudowoodo", has_squirtbottle)

    # Route 36
    entrance_rules["REGION_ROUTE_35 -> REGION_ROUTE_36:WEST"] = CanUseHM(CanUseHM.CUT)
    entrance_rules["REGION_ROUTE_36:WEST -> REGION_ROUTE_35"] = CanUseHM(CanUseHM.CUT)

    location_rules["EVENT_SAW_SUICUNE_ON_ROUTE_36"] = Has("EVENT_RELEASED_THE_BEASTS")

    if world.options.randomize_phone_call_items:
        location_rules["Route 36 - Fire Stone from Alan"] = world.logic.can_phone_call()

    location_rules["Route 36 - TM08 from Rock Smash Guy"] = has_squirtbottle

    # Ecruteak City
    entrance_rules["REGION_ECRUTEAK_GYM -> REGION_ECRUTEAK_GYM:INTERIOR"] = Has("EVENT_BURNED_TOWER_MORTY")
    entrance_rules["REGION_ECRUTEAK_GYM -> REGION_ECRUTEAK_CITY"] = Has("EVENT_BURNED_TOWER_MORTY")

    location_rules["Burned Tower 1F - Item"] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
    location_rules["Burned Tower B1F - Item"] = CanUseHM(CanUseHM.STRENGTH)

    entrance_rules["REGION_ECRUTEAK_TIN_TOWER_ENTRANCE -> REGION_ECRUTEAK_TIN_TOWER_ENTRANCE:BEHIND_SAGE"] = (
        Has("Clear Bell")
    )

    location_rules["Tin Tower 1F - Rainbow Wing"] = Has("EVENT_BEAT_ELITE_FOUR")

    location_rules["EVENT_GOT_EON_MAIL_FROM_EUSINE"] = (
        HasAll("EVENT_SAW_SUICUNE_ON_ROUTE_36", "EVENT_SAW_SUICUNE_ON_ROUTE_42", "EVENT_SAW_SUICUNE_AT_CIANWOOD_CITY")
    )

    entrance_rules["REGION_TIN_TOWER_1F -> REGION_TIN_TOWER_2F"] = Has("Rainbow Wing")

    # Clear Bell gate on Tin Tower 1F itself (sage blocks entry in ER)
    tin_tower_1f = world.get_region("REGION_TIN_TOWER_1F")
    for exit_ in tin_tower_1f.exits:
        entrance_rules[exit_.name] &= Has("Clear Bell")
    for location in tin_tower_1f.locations:
        location_rules[location.name] &= Has("Clear Bell")

    location_rules["EVENT_FOUGHT_HO_OH"] = Has("Rainbow Wing")
    set_static_rule("Ho_Oh", Has("Rainbow Wing"))

    # Route 38
    if world.options.randomize_phone_call_items:
        location_rules["Route 38 - Thunderstone from Dana"] = world.logic.can_phone_call()

    # Route 39
    if world.options.randomize_phone_call_items and world.options.randomize_pokemon_requests.shuffles_items:
        location_rules["Route 39 - Nugget from Derek"] = (
            world.logic.can_phone_call() & HasRequestSlot(6) & Has("Pokedex")
        )

    # Route 39 Moomoo Farm - items require healing Miltank in the barn first
    healed_moomoo_rule = Has("EVENT_HEALED_MOOMOO")
    location_rules["Moomoo Farm - Moomoo Milk after feeding Moomoo"] = healed_moomoo_rule
    location_rules["Moomoo Farm - TM13 after feeding Moomoo"] = healed_moomoo_rule

    # Olivine City
    location_rules["EVENT_JASMINE_RETURNED_TO_GYM"] = Has("Secretpotion")

    if VanillaEventChains.JASMINE in world.options.vanilla_event_chains.value:
        location_rules["SECRETPOTION_FROM_PHARMACY"] &= Has("EVENT_JASMINE_EXPLAINED_AMPHYS_SICKNESS")

    if not world.options.johto_only and world.options.randomize_phone_call_items:
        entrance_rules["REGION_OLIVINE_LIGHTHOUSE_2F -> REGION_OLIVINE_LIGHTHOUSE_2F:POWER"] = (
            world.logic.can_phone_call_power()
        )
        if world.options.rematchsanity:
            location_rules["Olivine Lighthouse 2F - Protein from Huey"] = (
                world.logic.can_phone_call()
                & HasAll("EVENT_CLEARED_RADIO_TOWER", "EVENT_BEAT_ELITE_FOUR", "EVENT_RESTORED_POWER_TO_KANTO")
            )

    if not johto_only():
        entrance_rules["REGION_OLIVINE_PORT -> REGION_OLIVINE_PORT:TICKET"] = world.logic.ship_rule()
        entrance_rules["REGION_FAST_SHIP_1F -> REGION_OLIVINE_PORT:TICKET"] = Has("EVENT_FAST_SHIP_LAZY_SAILOR")

        for trainer in ("PSYCHIC_RODNEY", "SUPER_NERD_SHAWN", "BEAUTY_CASSIE", "COOLTRAINERM_SEAN",
                        "COOLTRAINERF_CAROL", "GENTLEMAN_EDWARD", "SAILOR_GARRETT", "FISHER_JONAH", "BLACKBELT_WAI",
                        "POKEFANM_JEREMY", "POKEFANF_GEORGIA", "BUG_CATCHER_KEN", "GUITARIST_CLYDE",
                        "POKEMANIAC_ETHAN", "BURGLAR_COREY", "SAILOR_KENNETH", "TEACHER_SHIRLEY", "SCHOOLBOY_NATE",
                        "SCHOOLBOY_RICKY"):
            optional_location_rules[f"ITEM_FROM_{trainer}"] = Has("EVENT_FAST_SHIP_LAZY_SAILOR")
            if world.options.level_scaling:
                optional_location_rules[trainer] = Has("EVENT_FAST_SHIP_LAZY_SAILOR")

        if hidden():
            location_rules["Olivine Port - Hidden Item in Buoy"] = CanUseHM(CanUseHM.SURF)

    entrance_rules["REGION_OLIVINE_GYM -> REGION_OLIVINE_GYM:JASMINE"] = Has("EVENT_JASMINE_RETURNED_TO_GYM")

    # Route 40
    entrance_rules["REGION_ROUTE_40 -> REGION_ROUTE_40:WATER"] = CanUseHM(CanUseHM.SURF)

    if hidden():
        location_rules["Route 40 - Hidden Item in Rock"] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)

    # Route 41
    entrance_rules["REGION_ROUTE_41 -> REGION_ROUTE_41:NW_ISLAND"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41:NW_ISLAND -> REGION_ROUTE_41"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41 -> REGION_ROUTE_41:NE_ISLAND"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41:NE_ISLAND -> REGION_ROUTE_41"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41 -> REGION_ROUTE_41:SW_ISLAND"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41:SW_ISLAND -> REGION_ROUTE_41"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41 -> REGION_ROUTE_41:SE_ISLAND"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41:SE_ISLAND -> REGION_ROUTE_41"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_41:SW_ISLAND -> REGION_ROUTE_41:SW_ISLAND:ITEM"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_ROUTE_41:SW_ISLAND:ITEM -> REGION_ROUTE_41:SW_ISLAND"] = CanUseHM(CanUseHM.SURF)

    # Whirl Islands internal
    # B1F one-way + strength
    entrance_rules["REGION_WHIRL_ISLAND_B1F:SOUTHEAST -> REGION_WHIRL_ISLAND_B1F:SOUTHWEST"] = (
        CanUseHM(CanUseHM.STRENGTH)
    )
    # SW surf connections
    entrance_rules["REGION_WHIRL_ISLAND_SW:NORTHWEST -> REGION_WHIRL_ISLAND_SW:NORTHEAST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_WHIRL_ISLAND_SW:NORTHEAST -> REGION_WHIRL_ISLAND_SW:NORTHWEST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_WHIRL_ISLAND_SW:SOUTHWEST -> REGION_WHIRL_ISLAND_SW:SOUTHEAST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_WHIRL_ISLAND_SW:SOUTHEAST -> REGION_WHIRL_ISLAND_SW:SOUTHWEST"] = CanUseHM(CanUseHM.SURF)
    # B2F connections
    entrance_rules["REGION_WHIRL_ISLAND_B2F:NORTH -> REGION_WHIRL_ISLAND_B2F:SOUTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_WHIRL_ISLAND_B2F:SOUTH -> REGION_WHIRL_ISLAND_B2F:NORTH"] = can_surf_and_waterfall
    entrance_rules["REGION_WHIRL_ISLAND_B2F:SOUTH -> REGION_WHIRL_ISLAND_B2F:LUGIA_CHAMBER_ENTRANCE"] = (
        CanUseHM(CanUseHM.SURF)
    )
    entrance_rules["REGION_WHIRL_ISLAND_B2F:LUGIA_CHAMBER_ENTRANCE -> REGION_WHIRL_ISLAND_B2F:SOUTH"] = (
        CanUseHM(CanUseHM.SURF)
    )
    # Lugia sits across open water; surf the chamber to reach it
    entrance_rules["REGION_WHIRL_ISLAND_LUGIA_CHAMBER -> REGION_WHIRL_ISLAND_LUGIA_CHAMBER:WATER"] = (
        CanUseHM(CanUseHM.SURF)
    )

    location_rules["EVENT_FOUGHT_LUGIA"] = Has("Silver Wing")
    set_static_rule("Lugia", Has("Silver Wing"))

    # Cianwood
    entrance_rules["REGION_CIANWOOD_CITY -> REGION_ROUTE_41"] = CanUseHM(CanUseHM.SURF)
    if hidden():
        location_rules["Cianwood City - Hidden Item in West Rock"] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
        location_rules["Cianwood City - Hidden Item in North Rock"] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)

    location_rules["Cianwood City - HM02 from Chuck's Wife"] = Has(world.logic.gym_events["chuck"])

    entrance_rules["REGION_CIANWOOD_GYM -> REGION_CIANWOOD_GYM:STRENGTH"] = CanUseHM(CanUseHM.STRENGTH)

    optional_location_rules["Cianwood City - Mysticalman Eusine"] = Has("EVENT_RELEASED_THE_BEASTS")

    if world.options.level_scaling:
        location_rules["MYSTICALMAN_EUSINE"] = Has("EVENT_RELEASED_THE_BEASTS")

    location_rules["EVENT_SAW_SUICUNE_AT_CIANWOOD_CITY"] = Has("EVENT_RELEASED_THE_BEASTS")

    # Route 42
    if world.options.route_42_access.value == Route42Access.option_vanilla:
        entrance_rules["REGION_ROUTE_42:WEST -> REGION_ROUTE_42:CENTER"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ROUTE_42:CENTER -> REGION_ROUTE_42:WEST"] = CanUseHM(CanUseHM.SURF)

        entrance_rules["REGION_ROUTE_42:EAST -> REGION_ROUTE_42:CENTER"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ROUTE_42:CENTER -> REGION_ROUTE_42:EAST"] = CanUseHM(CanUseHM.SURF)
    elif world.options.route_42_access.requires_whirlpool:
        entrance_rules["REGION_ROUTE_42:WEST -> REGION_ROUTE_42:CENTER"] = can_surf_and_whirlpool
        entrance_rules["REGION_ROUTE_42:CENTER -> REGION_ROUTE_42:WEST"] = can_surf_and_whirlpool

        entrance_rules["REGION_ROUTE_42:EAST -> REGION_ROUTE_42:CENTER"] = can_surf_and_whirlpool
        entrance_rules["REGION_ROUTE_42:CENTER -> REGION_ROUTE_42:EAST"] = can_surf_and_whirlpool
    # else: blocked -> connection doesn't even exist

    entrance_rules["REGION_ROUTE_42:CENTER -> REGION_ROUTE_42:CENTERFRUIT"] = CanUseHM(CanUseHM.CUT)

    # set_rule auto-registers the indirect connection for CanReachRegion rules.
    entrance_rules["REGION_ROUTE_42:WEST -> REGION_ROUTE_42:HEADBUTT"] = CanReachRegion("REGION_ROUTE_42:CENTERFRUIT")

    entrance_rules["REGION_ROUTE_42:CENTERFRUIT -> REGION_ROUTE_42:HEADBUTT"] = CanReachRegion("REGION_ROUTE_42:WEST")

    location_rules["EVENT_SAW_SUICUNE_ON_ROUTE_42"] = Has("EVENT_RELEASED_THE_BEASTS")

    if hidden():
        location_rules["Route 42 - Hidden Item in Pond Rock"] = CanUseHM(CanUseHM.SURF)

    if world.options.randomize_phone_call_items:
        location_rules["Route 42 - Water Stone from Tully"] = world.logic.can_phone_call()

    # Mt Mortar
    # 1F Outside
    entrance_rules["REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTH -> REGION_MOUNT_MORTAR_1F_OUTSIDE:NORTH"] = (
        can_surf_and_waterfall
    )
    entrance_rules["REGION_MOUNT_MORTAR_1F_OUTSIDE:NORTH -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTH"] = (
        CanUseHM(CanUseHM.SURF)
    )

    # 1F Outside WATERFALL_ISLAND (conditional on route_42_access)
    if world.options.route_42_access.opens_mortar_connection:
        entrance_rules["REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTH -> REGION_MOUNT_MORTAR_1F_OUTSIDE:WATERFALL_ISLAND"] = (
            CanUseHM(CanUseHM.SURF)
        )
        entrance_rules["REGION_MOUNT_MORTAR_1F_OUTSIDE:WATERFALL_ISLAND -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTH"] = (
            CanUseHM(CanUseHM.SURF)
        )

    # 1F Outside rock smash (conditional)
    if world.options.mount_mortar_access:
        entrance_rules[
            "REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHWEST:ENTRANCE -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHWEST"
        ] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
        entrance_rules[
            "REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHWEST -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHWEST:ENTRANCE"
        ] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
        entrance_rules[
            "REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHEAST:ENTRANCE -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHEAST"
        ] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
        entrance_rules[
            "REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHEAST -> REGION_MOUNT_MORTAR_1F_OUTSIDE:SOUTHEAST:ENTRANCE"
        ] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)

    # 1F Inside
    entrance_rules["REGION_MOUNT_MORTAR_1F_INSIDE:SOUTH -> REGION_MOUNT_MORTAR_1F_INSIDE"] = CanUseHM(CanUseHM.STRENGTH)

    # 2F Inside (all surf)
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE:SOUTH -> REGION_MOUNT_MORTAR_2F_INSIDE:SOUTHWEST"] = (
        CanUseHM(CanUseHM.SURF)
    )
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE:SOUTHWEST -> REGION_MOUNT_MORTAR_2F_INSIDE:SOUTH"] = (
        CanUseHM(CanUseHM.SURF)
    )
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE:SOUTH -> REGION_MOUNT_MORTAR_2F_INSIDE"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE -> REGION_MOUNT_MORTAR_2F_INSIDE:SOUTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE -> REGION_MOUNT_MORTAR_2F_INSIDE:NORTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_MOUNT_MORTAR_2F_INSIDE:NORTH -> REGION_MOUNT_MORTAR_2F_INSIDE"] = CanUseHM(CanUseHM.SURF)

    # B1F
    entrance_rules["REGION_MOUNT_MORTAR_B1F:SOUTH -> REGION_MOUNT_MORTAR_B1F"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_MOUNT_MORTAR_B1F -> REGION_MOUNT_MORTAR_B1F:SOUTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_MOUNT_MORTAR_B1F:NORTHWEST -> REGION_MOUNT_MORTAR_B1F"] = (
        CanUseHM(CanUseHM.STRENGTH) & CanUseHM(CanUseHM.SURF)
    )

    # Mahogany Town
    if Shopsanity.JOHTO_MARTS in world.options.shopsanity.value:
        entrance_rules["REGION_MAHOGANY_MART_1F -> REGION_MART_MAHOGANY_2"] = Has("EVENT_CLEARED_RADIO_TOWER")

    entrance_rules["REGION_MAHOGANY_TOWN -> REGION_MAHOGANY_GYM"] = Has("EVENT_CLEARED_ROCKET_HIDEOUT")

    entrance_rules["REGION_MAHOGANY_MART_1F -> REGION_TEAM_ROCKET_BASE_B1F"] = Has("EVENT_DECIDED_TO_HELP_LANCE")

    entrance_rules["REGION_TEAM_ROCKET_BASE_B3F:WEST -> REGION_TEAM_ROCKET_BASE_B3F:CENTER"] = (
        Has("EVENT_BEAT_ROCKET_GRUNTF_5") & Has("EVENT_BEAT_ROCKET_GRUNTM_28")
    )

    entrance_rules["REGION_TEAM_ROCKET_BASE_B2F:SOUTH -> REGION_TEAM_ROCKET_BASE_B2F:CENTER"] = (
        Has("EVENT_LEARNED_HAIL_GIOVANNI")
    )

    has_route_44_access = world.logic.has_route_44_access()

    entrance_rules["REGION_MAHOGANY_TOWN -> REGION_MAHOGANY_TOWN:EAST"] = has_route_44_access
    entrance_rules["REGION_MAHOGANY_TOWN:EAST -> REGION_MAHOGANY_TOWN"] = has_route_44_access

    if not world.options.johto_only and world.options.randomize_phone_call_items:
        entrance_rules["REGION_ROUTE_44 -> REGION_ROUTE_44:POWER"] = world.logic.can_phone_call_power()

    # Route 43
    entrance_rules["REGION_ROUTE_43 -> REGION_ROUTE_43:FRUITTREE"] = CanUseHM(CanUseHM.CUT) & CanUseHM(CanUseHM.SURF)

    location_rules["Route 43 - TM36 from Guard in Gate"] = Has("EVENT_CLEARED_ROCKET_HIDEOUT")

    if world.options.randomize_phone_call_items and world.options.randomize_pokemon_requests.shuffles_items:
        location_rules["Route 43 - Pink Bow from Tiffany"] = (
            world.logic.can_phone_call() & HasRequestSlot(7) & Has("Pokedex")
        )

    # Lake of Rage
    if world.options.red_gyarados_access == RedGyaradosAccess.option_whirlpool:
        entrance_rules["REGION_LAKE_OF_RAGE -> REGION_LAKE_OF_RAGE:GYARADOS"] = can_surf_and_whirlpool
    elif world.options.red_gyarados_access == RedGyaradosAccess.option_vanilla:
        entrance_rules["REGION_LAKE_OF_RAGE -> REGION_LAKE_OF_RAGE:GYARADOS"] = CanUseHM(CanUseHM.SURF)

    location_rules["EVENT_DECIDED_TO_HELP_LANCE"] = CanReachLocation("Lake of Rage - Red Scale from Gyarados")

    entrance_rules["REGION_LAKE_OF_RAGE -> REGION_LAKE_OF_RAGE:CUT"] = CanUseHM(CanUseHM.CUT)

    entrance_rules["REGION_LAKE_OF_RAGE:HIDDEN_POWER_HOUSE -> REGION_LAKE_OF_RAGE:CUT"] = CanUseHM(CanUseHM.CUT)
    entrance_rules["REGION_LAKE_OF_RAGE:CUT -> REGION_LAKE_OF_RAGE:HIDDEN_POWER_HOUSE"] = CanUseHM(CanUseHM.CUT)

    if world.options.randomize_pokemon_requests.shuffles_items:
        location_rules["Lake of Rage - Magikarp Prize"] = (
            Has("MAGIKARP") & Has("EVENT_CLEARED_ROCKET_HIDEOUT") & Has("Pokedex")
        )

    # Route 44
    entrance_rules["REGION_ROUTE_44 -> REGION_ROUTE_44:WATER"] = CanUseHM(CanUseHM.SURF)

    if world.options.randomize_phone_call_items:
        location_rules["Route 44 - Poke Ball from Wilton"] = world.logic.can_phone_call()
        if not world.options.johto_only:
            if world.options.rematchsanity:
                location_rules["Route 44 - Carbos from Vance"] = (
                    world.logic.can_phone_call() & HasAll("EVENT_BEAT_ELITE_FOUR", "EVENT_RESTORED_POWER_TO_KANTO")
                )
            else:
                location_rules["Route 44 - Carbos from Vance"] = world.logic.can_phone_call_power()

    # Ice Path

    entrance_rules["REGION_ICE_PATH_B1F:NORTH -> REGION_ICE_PATH_B1F:NORTH:STRENGTH"] = CanUseHM(CanUseHM.STRENGTH)
    entrance_rules["REGION_ICE_PATH_B1F:NORTH:STRENGTH -> REGION_ICE_PATH_B1F:NORTH"] = CanUseHM(CanUseHM.STRENGTH)
    location_rules["EVENT_BOULDER_IN_ICE_PATH_1A"] = CanUseHM(CanUseHM.STRENGTH)
    location_rules["EVENT_BOULDER_IN_ICE_PATH_2A"] = CanUseHM(CanUseHM.STRENGTH)
    location_rules["EVENT_BOULDER_IN_ICE_PATH_3A"] = CanUseHM(CanUseHM.STRENGTH)
    location_rules["EVENT_BOULDER_IN_ICE_PATH_4A"] = CanUseHM(CanUseHM.STRENGTH)
    ice_path_boulders = ["EVENT_BOULDER_IN_ICE_PATH_1A", "EVENT_BOULDER_IN_ICE_PATH_2A",
                         "EVENT_BOULDER_IN_ICE_PATH_3A", "EVENT_BOULDER_IN_ICE_PATH_4A"]
    entrance_rules["REGION_ICE_PATH_B2F_MAHOGANY_SIDE -> REGION_ICE_PATH_B2F_MAHOGANY_SIDE:MIDDLE"] = (
        HasAll(*ice_path_boulders)
    )

    # Blackthorn
    entrance_rules["REGION_BLACKTHORN_CITY -> REGION_BLACKTHORN_GYM_1F"] = Has("EVENT_CLEARED_RADIO_TOWER")
    location_rules["EVENT_BOULDER_IN_BLACKTHORN_GYM_1"] = CanUseHM(CanUseHM.STRENGTH)
    location_rules["EVENT_BOULDER_IN_BLACKTHORN_GYM_3"] = CanUseHM(CanUseHM.STRENGTH)
    entrance_rules["REGION_BLACKTHORN_GYM_1F:MIDDLE -> REGION_BLACKTHORN_GYM_1F:LOLA"] = (
        Has("EVENT_BOULDER_IN_BLACKTHORN_GYM_3")
    )
    entrance_rules["REGION_BLACKTHORN_GYM_1F:LOLA -> REGION_BLACKTHORN_GYM_1F:CLAIR"] = (
        Has("EVENT_BOULDER_IN_BLACKTHORN_GYM_1")
    )
    entrance_rules["REGION_BLACKTHORN_GYM_2F -> REGION_BLACKTHORN_GYM_1F:HOLE_3"] = CanUseHM(CanUseHM.STRENGTH)

    entrance_rules["REGION_BLACKTHORN_CITY:DRAGONS_DEN_ENTRANCE -> REGION_DRAGONS_DEN_1F:UPPER"] = (
        Has(world.logic.gym_events["clair"])
    )
    entrance_rules["REGION_BLACKTHORN_CITY -> REGION_BLACKTHORN_CITY:DRAGONS_DEN_ENTRANCE"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_BLACKTHORN_CITY:DRAGONS_DEN_ENTRANCE -> REGION_BLACKTHORN_CITY"] = CanUseHM(CanUseHM.SURF)

    # Dragons Den B1F
    entrance_rules["REGION_DRAGONS_DEN_B1F:NORTH -> REGION_DRAGONS_DEN_B1F:CENTER"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DRAGONS_DEN_B1F:CENTER -> REGION_DRAGONS_DEN_B1F:NORTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DRAGONS_DEN_B1F:NORTH -> REGION_DRAGONS_DEN_B1F:WEST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DRAGONS_DEN_B1F:WEST -> REGION_DRAGONS_DEN_B1F:NORTH"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DRAGONS_DEN_B1F:WEST -> REGION_DRAGONS_DEN_B1F:SOUTH"] = can_surf_and_whirlpool
    entrance_rules["REGION_DRAGONS_DEN_B1F:SOUTH -> REGION_DRAGONS_DEN_B1F:WEST"] = can_surf_and_whirlpool
    entrance_rules["REGION_DRAGONS_DEN_B1F:SOUTH -> REGION_DRAGONS_DEN_B1F:SOUTHEAST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_DRAGONS_DEN_B1F:SOUTHEAST -> REGION_DRAGONS_DEN_B1F:SOUTH"] = CanUseHM(CanUseHM.SURF)

    # Dragon Shrine - elder kicks you out if you haven't beaten Clair
    beaten_clair = Has(world.logic.gym_events["clair"])
    entrance_rules["REGION_DRAGON_SHRINE:ENTRANCE -> REGION_DRAGONS_DEN_B1F:SOUTH"] = beaten_clair
    entrance_rules["REGION_DRAGON_SHRINE:ENTRANCE -> REGION_DRAGON_SHRINE"] = beaten_clair

    # Route 45
    if hidden():
        location_rules["Route 45 - Hidden Item in Southeast Pond"] = CanUseHM(CanUseHM.SURF)

    if world.options.randomize_phone_call_items:
        location_rules["Route 45 - PP Up from Kenji"] = world.logic.can_phone_call()

        if not world.options.johto_only:
            entrance_rules["REGION_ROUTE_45 -> REGION_ROUTE_45:POWER"] = world.logic.can_phone_call_power()
            if world.options.rematchsanity:
                location_rules["Route 45 - Iron from Parry"] = (
                    world.logic.can_phone_call() & HasAll("EVENT_BEAT_ELITE_FOUR", "EVENT_RESTORED_POWER_TO_KANTO")
                )
            else:
                location_rules["Route 45 - Iron from Parry"] = world.logic.can_phone_call_power()

    # Route 46
    if world.options.randomize_phone_call_items and not world.options.johto_only:
        if world.options.rematchsanity:
            location_rules["Route 46 - Calcium from Erin"] = (
                world.logic.can_phone_call() & HasAll("EVENT_BEAT_ELITE_FOUR", "EVENT_RESTORED_POWER_TO_KANTO")
            )
        else:
            location_rules["Route 46 - Calcium from Erin"] = world.logic.can_phone_call_power()

    # Route 27
    entrance_rules["REGION_ROUTE_27:WEST -> REGION_NEW_BARK_TOWN"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_ROUTE_27:WEST -> REGION_ROUTE_27:WESTWATER"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_ROUTE_27:CENTER -> REGION_ROUTE_27:EAST"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_ROUTE_27:EAST -> REGION_ROUTE_27:CENTER"] = CanUseHM(CanUseHM.SURF)
    entrance_rules["REGION_ROUTE_27:EAST -> REGION_ROUTE_27:EASTWHIRLPOOL"] = can_surf_and_whirlpool
    entrance_rules["REGION_ROUTE_27:WEST -> REGION_ROUTE_27:WESTSURFTREES"] = CanUseHM(CanUseHM.SURF)
    location_rules["Route 27 - West Item across Water"] = CanUseHM(CanUseHM.SURF)

    if world.options.randomize_phone_call_items:
        location_rules["Route 27 - Star Piece from Jose"] = world.logic.can_phone_call()

    location_rules["Tohjo Falls - Item"] = CanUseHM(CanUseHM.SURF)

    entrance_rules["REGION_TOHJO_FALLS:WEST -> REGION_TOHJO_FALLS:EAST"] = can_surf_and_waterfall
    entrance_rules["REGION_TOHJO_FALLS:EAST -> REGION_TOHJO_FALLS:WEST"] = can_surf_and_waterfall

    # Victory Road Gate
    has_victory_road_requirement = world.logic.has_victory_road_requirement()
    entrance_rules["REGION_VICTORY_ROAD_GATE -> REGION_VICTORY_ROAD_GATE:NORTH"] = has_victory_road_requirement
    entrance_rules["REGION_VICTORY_ROAD_GATE:NORTH -> REGION_VICTORY_ROAD_GATE"] = has_victory_road_requirement

    # Indigo Plateau Pokemon Center Elite Four roadblock
    if world.options.elite_four_count.value > 0:
        has_elite_four_requirement = world.logic.has_elite_four_requirement()
        entrance_rules["REGION_INDIGO_PLATEAU_POKECENTER_1F -> REGION_INDIGO_PLATEAU_POKECENTER_1F:E4_GATE"] = (
            has_elite_four_requirement
        )
        entrance_rules["REGION_INDIGO_PLATEAU_POKECENTER_1F:E4_GATE -> REGION_INDIGO_PLATEAU_POKECENTER_1F"] = (
            has_elite_four_requirement
        )

    if world.options.lance_requires_elite_four:
        beat_elite_four = HasAll("EVENT_BEAT_ELITE_4_WILL", "EVENT_BEAT_ELITE_4_KOGA",
                                 "EVENT_BEAT_ELITE_4_BRUNO", "EVENT_BEAT_ELITE_4_KAREN")

        lances_room = world.get_region("REGION_LANCES_ROOM")
        for location in lances_room.locations:
            location_rules[location.name] &= beat_elite_four
        for lances_exit in lances_room.exits:
            entrance_rules[lances_exit.name] &= beat_elite_four

    # Victory Road
    if world.options.victory_road_strength:
        entrance_rules["REGION_VICTORY_ROAD:1F:ENTRANCE -> REGION_VICTORY_ROAD:1F"] = CanUseHM(CanUseHM.STRENGTH)

    if johto_only() != JohtoOnly.option_on:
        has_mt_silver_requirement = world.logic.has_mt_silver_requirement()
        entrance_rules["REGION_VICTORY_ROAD_GATE -> REGION_VICTORY_ROAD_GATE:WEST"] = has_mt_silver_requirement
        entrance_rules["REGION_VICTORY_ROAD_GATE:WEST -> REGION_VICTORY_ROAD_GATE"] = has_mt_silver_requirement
        location_rules["EVENT_OPENED_MT_SILVER"] = has_mt_silver_requirement

        location_rules["EVENT_BEAT_RED"] = world.logic.has_red_requirement()
        # location_rules["RED_1"] = has_red_requirement

        # Beating Red warps you outside Silver Cave Pokemon Center
        entrance_rules["REGION_SILVER_CAVE_ROOM_3 -> REGION_SILVER_CAVE_OUTSIDE"] = Has("EVENT_BEAT_RED")

        # Route 28
        entrance_rules["REGION_SILVER_CAVE_OUTSIDE -> REGION_ROUTE_28:CUT"] = CanUseHM(CanUseHM.CUT)
        entrance_rules["REGION_ROUTE_28:CUT -> REGION_SILVER_CAVE_OUTSIDE"] = CanUseHM(CanUseHM.CUT)

        # Silver Cave
        entrance_rules["REGION_SILVER_CAVE_OUTSIDE -> REGION_SILVER_CAVE_OUTSIDE:SURF"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_SILVER_CAVE_OUTSIDE:SURF -> REGION_SILVER_CAVE_OUTSIDE"] = CanUseHM(CanUseHM.SURF)

        entrance_rules["REGION_SILVER_CAVE_ROOM_2 -> REGION_SILVER_CAVE_ROOM_2:WEST"] = can_surf_and_waterfall
        entrance_rules["REGION_SILVER_CAVE_ROOM_2 -> REGION_SILVER_CAVE_ROOM_2:EAST"] = can_surf_and_waterfall
        entrance_rules["REGION_SILVER_CAVE_ROOM_2:WEST -> REGION_SILVER_CAVE_ROOM_2"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_SILVER_CAVE_ROOM_2:EAST -> REGION_SILVER_CAVE_ROOM_2"] = CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_SILVER_CAVE_ROOM_2:WEST -> REGION_SILVER_CAVE_ROOM_2:WEST_ITEM"] = (
            CanUseHM(CanUseHM.SURF)
        )
        entrance_rules["REGION_SILVER_CAVE_ROOM_2:WEST_ITEM -> REGION_SILVER_CAVE_ROOM_2:WEST"] = (
            CanUseHM(CanUseHM.SURF)
        )

    if not johto_only():

        route_22_access = world.logic.has_route_22_access_requirement()
        entrance_rules["REGION_VICTORY_ROAD_GATE -> REGION_VICTORY_ROAD_GATE:EAST"] = route_22_access
        entrance_rules["REGION_VICTORY_ROAD_GATE:EAST -> REGION_VICTORY_ROAD_GATE"] = route_22_access

        entrance_rules["REGION_INDIGO_PLATEAU_POKECENTER_1F:E4_GATE -> REGION_INDIGO_PLATEAU_POKECENTER_1F:RIVAL"] = (
            Has("EVENT_BEAT_RIVAL_IN_MT_MOON") & world.logic.has_elite_four_requirement()
        )

        # Viridian
        location_rules["Viridian City - TM42 from Sleepy Guy"] = (
            CanUseHM(CanUseHM.SURF, kanto=True) | CanUseHM(CanUseHM.CUT, kanto=True)
        )

        if lock_kanto_gyms:
            entrance_rules["REGION_VIRIDIAN_CITY -> REGION_VIRIDIAN_GYM"] = kanto_gyms_access
            entrance_rules["REGION_TRAINER_HOUSE_B1F -> REGION_TRAINER_HOUSE_B1F:CAL"] = kanto_gyms_access

        entrance_rules["REGION_VIRIDIAN_GYM -> REGION_VIRIDIAN_GYM:BLUE"] = Has("EVENT_VIRIDIAN_GYM_BLUE")

        # Route 2
        if world.options.route_2_access.value != Route2Access.option_open:
            entrance_rules["REGION_ROUTE_2:WEST -> REGION_ROUTE_2:NORTHEAST"] = CanUseHM(CanUseHM.CUT, kanto=True)
        if world.options.route_2_access.value == Route2Access.option_vanilla:
            entrance_rules["REGION_ROUTE_2:NORTHEAST -> REGION_ROUTE_2:WEST"] = CanUseHM(CanUseHM.CUT, kanto=True)

        entrance_rules["REGION_ROUTE_2:WEST -> REGION_ROUTE_2:SOUTHEAST"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_2:SOUTHEAST -> REGION_ROUTE_2:WEST"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_2:NORTHEAST -> REGION_ROUTE_2:CENTEREAST"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_2:CENTEREAST -> REGION_ROUTE_2:NORTHEAST"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Pewter City
        if lock_kanto_gyms:
            entrance_rules["REGION_PEWTER_CITY -> REGION_PEWTER_GYM"] = kanto_gyms_access

        # Route 3
        if world.options.route_3_access.value == Route3Access.option_boulder_badge:
            entrance_rules["REGION_PEWTER_CITY -> REGION_ROUTE_3"] = Has("Boulder Badge")
            entrance_rules["REGION_ROUTE_3 -> REGION_PEWTER_CITY"] = Has("Boulder Badge")

        if hidden():
            location_rules["Mount Moon Square - Hidden Item under Rock"] = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)

        entrance_rules["REGION_ROUTE_4:WEST -> REGION_ROUTE_4:EAST"] = Has("EVENT_CLEARED_ROUTE_4")

        if lock_kanto_gyms:
            entrance_rules["REGION_ROUTE_3 -> REGION_MOUNT_MOON"] &= kanto_gyms_access
            entrance_rules["REGION_ROUTE_4:WEST -> REGION_MOUNT_MOON"] &= kanto_gyms_access
            entrance_rules["REGION_MOUNT_MOON_SQUARE -> REGION_MOUNT_MOON:NORTH_ENTRANCE"] &= kanto_gyms_access
            entrance_rules["REGION_MOUNT_MOON_SQUARE -> REGION_MOUNT_MOON:SOUTH_ENTRANCE"] &= kanto_gyms_access

        # Cerulean
        entrance_rules["REGION_ROUTE_24 -> REGION_CERULEAN_CITY:SURF"] = CanUseHM(CanUseHM.SURF, kanto=True)
        if VanillaEventChains.MISTY in world.options.vanilla_event_chains.value:
            optional_location_rules["Route 24 - Grunt"] = Has("EVENT_MET_ROCKET_GRUNT_AT_CERULEAN_GYM")

        entrance_rules["REGION_CERULEAN_CITY -> REGION_ROUTE_9"] = CanUseHM(CanUseHM.CUT, kanto=True)

        if lock_kanto_gyms:
            entrance_rules["REGION_CERULEAN_CITY -> REGION_CERULEAN_GYM"] = kanto_gyms_access

        if VanillaEventChains.MISTY in world.options.vanilla_event_chains.value:
            entrance_rules["REGION_CERULEAN_GYM -> REGION_CERULEAN_GYM:ROCKET"] = (
                Has("EVENT_MET_MANAGER_AT_POWER_PLANT")
            )
            entrance_rules["REGION_CERULEAN_GYM -> REGION_CERULEAN_GYM:MISTY"] = Has("EVENT_ROUTE_25_MISTY_DATE")
            entrance_rules["REGION_ROUTE_24 -> REGION_ROUTE_24:ROCKET"] = Has("EVENT_MET_ROCKET_GRUNT_AT_CERULEAN_GYM")

        entrance_rules["REGION_ROUTE_9 -> REGION_CERULEAN_CITY"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_9 -> REGION_ROUTE_10_NORTH:SURF"] = CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_ROUTE_10_NORTH:SURF -> REGION_ROUTE_9"] = CanUseHM(CanUseHM.SURF, kanto=True)

        # Route 25
        location_rules["Route 25 - Item behind Cut Tree"] = CanUseHM(CanUseHM.CUT, kanto=True)

        if VanillaEventChains.MISTY in world.options.vanilla_event_chains.value:
            entrance_rules["REGION_ROUTE_25 -> REGION_ROUTE_25:MISTY_DATE"] = (
                Has("EVENT_MET_ROCKET_GRUNT_AT_CERULEAN_GYM")
            )

        # Power Plant
        location_rules["EVENT_RESTORED_POWER_TO_KANTO"] = Has("Machine Part")
        location_rules["Power Plant - TM07 from Manager"] = Has("EVENT_RESTORED_POWER_TO_KANTO")

        # Lavender
        location_rules["Lavender Radio Tower - EXPN Card"] = Has("EVENT_RESTORED_POWER_TO_KANTO")

        # Route 12
        if world.options.route_12_access:
            r12_rule = Has("Squirtbottle")
            if world.options.route_12_access.value == Route12Access.option_weird_tree:
                r12_rule |= CanUseHM(CanUseHM.SURF, kanto=True)
            entrance_rules["REGION_ROUTE_12:NORTH -> REGION_ROUTE_12:SOUTH"] = r12_rule
            entrance_rules["REGION_ROUTE_12:SOUTH -> REGION_ROUTE_12:NORTH"] = r12_rule

        location_rules["Route 12 - Item behind North Cut Tree"] = CanUseHM(CanUseHM.CUT, kanto=True)

        location_rules["Route 12 - Item behind South Cut Tree across Water"] = (
            CanUseHM(CanUseHM.CUT, kanto=True) & CanUseHM(CanUseHM.SURF, kanto=True)
        )

        if hidden():
            location_rules["Route 12 - Hidden Item on Island"] = CanUseHM(CanUseHM.SURF, kanto=True)

        # Route 13
        entrance_rules["REGION_ROUTE_13 -> REGION_ROUTE_13:CUT"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Route 14
        entrance_rules["REGION_ROUTE_14 -> REGION_ROUTE_14:CUT"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Vermilion
        entrance_rules["REGION_VERMILION_CITY -> REGION_VERMILION_CITY:GYM_ENTRANCE"] = (
            CanUseHM(CanUseHM.CUT, kanto=True) | CanUseHM(CanUseHM.SURF, kanto=True)
        )
        entrance_rules["REGION_VERMILION_CITY:GYM_ENTRANCE -> REGION_VERMILION_CITY"] = (
            CanUseHM(CanUseHM.CUT, kanto=True) | CanUseHM(CanUseHM.SURF, kanto=True)
        )
        if lock_kanto_gyms:
            entrance_rules["REGION_VERMILION_CITY:GYM_ENTRANCE -> REGION_VERMILION_GYM"] = kanto_gyms_access

        kanto_badges = list(BADGE_ITEMS.values())[8:]
        location_rules["Vermilion City - HP Up from Man nowhere near PokeCenter"] = HasAll(*kanto_badges)

        location_rules["Vermilion City - Lost Item from Guy in Fan Club"] = Has("EVENT_RESTORED_POWER_TO_KANTO")

        if VanillaEventChains.COPYCAT in world.options.vanilla_event_chains.value:
            location_rules["Vermilion City - Lost Item from Guy in Fan Club"] &= (
                Has("EVENT_MET_COPYCAT_FOUND_OUT_ABOUT_LOST_ITEM")
            )

        has_expn = HasAll("Pokegear", "Radio Card", "EXPN Card")
        location_rules["EVENT_FOUGHT_SNORLAX"] = has_expn
        set_static_rule("Snorlax", has_expn)

        entrance_rules["REGION_VERMILION_CITY -> REGION_ROUTE_11"] = has_expn
        entrance_rules["REGION_VERMILION_CITY -> REGION_VERMILION_CITY:DIGLETTS_CAVE_ENTRANCE"] = has_expn

        entrance_rules["REGION_VERMILION_CITY:DIGLETTS_CAVE_ENTRANCE -> REGION_VERMILION_CITY"] = has_expn
        entrance_rules["REGION_ROUTE_11 -> REGION_VERMILION_CITY"] = has_expn
        entrance_rules["REGION_VERMILION_PORT -> REGION_VERMILION_PORT:TICKET"] = world.logic.ship_rule()

        if hidden():
            location_rules["Vermilion Port - Hidden Item in Buoy"] = CanUseHM(CanUseHM.SURF, kanto=True)

        entrance_rules["REGION_FAST_SHIP_1F -> REGION_VERMILION_PORT:TICKET"] = Has("EVENT_FAST_SHIP_LAZY_SAILOR")

        # Saffron
        location_rules["Copycat's House - Pass from Copycat"] = Has("Lost Item")
        location_rules["EVENT_MET_COPYCAT_FOUND_OUT_ABOUT_LOST_ITEM"] = Has("EVENT_RESTORED_POWER_TO_KANTO")

        entrance_rules["REGION_SAFFRON_MAGNET_TRAIN_STATION -> REGION_GOLDENROD_MAGNET_TRAIN_STATION"] = (
            world.logic.magnet_train_rule()
        )

        if lock_kanto_gyms:
            entrance_rules["REGION_SAFFRON_CITY -> REGION_SAFFRON_GYM:ENTRANCE"] = kanto_gyms_access

        if SaffronGatehouseTea.NORTH in world.options.saffron_gatehouse_tea.value:
            entrance_rules["REGION_ROUTE_5_SAFFRON_GATE:NORTH -> REGION_ROUTE_5_SAFFRON_GATE:SOUTH"] = Has("Tea")
            entrance_rules["REGION_ROUTE_5_SAFFRON_GATE:SOUTH -> REGION_ROUTE_5_SAFFRON_GATE:NORTH"] = Has("Tea")

        if SaffronGatehouseTea.EAST in world.options.saffron_gatehouse_tea.value:
            entrance_rules["REGION_ROUTE_8_SAFFRON_GATE:WEST -> REGION_ROUTE_8_SAFFRON_GATE:EAST"] = Has("Tea")
            entrance_rules["REGION_ROUTE_8_SAFFRON_GATE:EAST -> REGION_ROUTE_8_SAFFRON_GATE:WEST"] = Has("Tea")

        if SaffronGatehouseTea.SOUTH in world.options.saffron_gatehouse_tea.value:
            entrance_rules["REGION_ROUTE_6_SAFFRON_GATE:NORTH -> REGION_ROUTE_6_SAFFRON_GATE:SOUTH"] = Has("Tea")
            entrance_rules["REGION_ROUTE_6_SAFFRON_GATE:SOUTH -> REGION_ROUTE_6_SAFFRON_GATE:NORTH"] = Has("Tea")

        if SaffronGatehouseTea.WEST in world.options.saffron_gatehouse_tea.value:
            entrance_rules["REGION_ROUTE_7_SAFFRON_GATE:WEST -> REGION_ROUTE_7_SAFFRON_GATE:EAST"] = Has("Tea")
            entrance_rules["REGION_ROUTE_7_SAFFRON_GATE:EAST -> REGION_ROUTE_7_SAFFRON_GATE:WEST"] = Has("Tea")

        # Underground Paths
        if world.options.undergrounds_require_power.value in (UndergroundsRequirePower.option_north_south,
                                                              UndergroundsRequirePower.option_both):
            entrance_rules["REGION_ROUTE_5 -> REGION_ROUTE_5_UNDERGROUND_PATH_ENTRANCE"] = (
                Has("EVENT_RESTORED_POWER_TO_KANTO")
            )

            entrance_rules["REGION_ROUTE_6 -> REGION_ROUTE_6_UNDERGROUND_PATH_ENTRANCE"] = (
                Has("EVENT_RESTORED_POWER_TO_KANTO")
            )

        if (world.options.east_west_underground
                and world.options.undergrounds_require_power.value in (
                        UndergroundsRequirePower.option_east_west,
                        UndergroundsRequirePower.option_both)):
            entrance_rules["REGION_ROUTE_7 -> REGION_ROUTE_7_UNDERGROUND_PATH_ENTRANCE"] = (
                Has("EVENT_RESTORED_POWER_TO_KANTO")
            )

            entrance_rules["REGION_ROUTE_8 -> REGION_ROUTE_8_UNDERGROUND_PATH_ENTRANCE"] = (
                Has("EVENT_RESTORED_POWER_TO_KANTO")
            )

        # Route 8
        entrance_rules["REGION_ROUTE_8 -> REGION_ROUTE_8:CUT"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_8:CUT -> REGION_ROUTE_8"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Celadon
        entrance_rules["REGION_CELADON_CITY -> REGION_CELADON_CITY:GYM_ENTRANCE"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_CELADON_CITY:GYM_ENTRANCE -> REGION_CELADON_CITY"] = CanUseHM(CanUseHM.CUT, kanto=True)

        if lock_kanto_gyms:
            entrance_rules["REGION_CELADON_CITY:GYM_ENTRANCE -> REGION_CELADON_GYM"] = kanto_gyms_access

        if Shopsanity.GAME_CORNERS in world.options.shopsanity.value:
            entrance_rules["REGION_CELADON_GAME_CORNER_PRIZE_ROOM -> REGION_MART_CELADON_GAME_CORNER_PRIZE_ROOM"] = (
                Has("Coin Case")
            )

        set_static_rule("CeladonGameCornerPrizeRoom1", Has("Coin Case"))
        set_static_rule("CeladonGameCornerPrizeRoom2", Has("Coin Case"))
        set_static_rule("CeladonGameCornerPrizeRoom3", Has("Coin Case"))

        location_rules["EVENT_OBTAINED_DIPLOMA"] = HasNPokemon(world.pokemon_pool.diploma_count)

        # Route 16
        entrance_rules["REGION_ROUTE_16 -> REGION_ROUTE_16:NORTH"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_ROUTE_16:NORTH -> REGION_ROUTE_16"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Cycling Road - bike required to traverse gatehouses
        entrance_rules["REGION_ROUTE_16_GATE:EAST -> REGION_ROUTE_16_GATE:WEST"] = Has("Bicycle")
        entrance_rules["REGION_ROUTE_16_GATE:WEST -> REGION_ROUTE_16_GATE:EAST"] = Has("Bicycle")
        entrance_rules["REGION_ROUTE_17_ROUTE_18_GATE:EAST -> REGION_ROUTE_17_ROUTE_18_GATE:WEST"] = Has("Bicycle")
        entrance_rules["REGION_ROUTE_17_ROUTE_18_GATE:WEST -> REGION_ROUTE_17_ROUTE_18_GATE:EAST"] = Has("Bicycle")

        # Route 15
        location_rules["Route 15 - Item"] = CanUseHM(CanUseHM.CUT, kanto=True)

        # Fuchsia City
        entrance_rules["REGION_FUCHSIA_CITY -> REGION_FUCHSIA_CITY:CUT"] = CanUseHM(CanUseHM.CUT, kanto=True)
        entrance_rules["REGION_FUCHSIA_CITY:CUT -> REGION_FUCHSIA_CITY"] = CanUseHM(CanUseHM.CUT, kanto=True)

        if lock_kanto_gyms:
            entrance_rules["REGION_FUCHSIA_CITY -> REGION_FUCHSIA_GYM"] = kanto_gyms_access

        if world.options.south_kanto_condition == SouthKantoCondition.option_enter_south_kanto:
            south_kanto_condition = Has("EVENT_CINNABAR_ROCKS_CLEARED")
        else:
            south_kanto_condition = Has("EVENT_RESTORED_POWER_TO_KANTO")

        if world.options.south_kanto_access.blocks_route_19:
            entrance_rules["REGION_ROUTE_19:GATE_ENTRANCE -> REGION_ROUTE_19:SHORE"] = south_kanto_condition
            if world.options.south_kanto_condition != SouthKantoCondition.option_enter_south_kanto:
                entrance_rules["REGION_ROUTE_19:SHORE -> REGION_ROUTE_19:GATE_ENTRANCE"] = south_kanto_condition
        if world.options.south_kanto_access.blocks_route_21:
            entrance_rules["REGION_ROUTE_21:NORTH -> REGION_ROUTE_21:SOUTH"] = south_kanto_condition
            if world.options.south_kanto_condition != SouthKantoCondition.option_enter_south_kanto:
                entrance_rules["REGION_ROUTE_21:SOUTH -> REGION_ROUTE_21:NORTH"] = south_kanto_condition

        entrance_rules["REGION_ROUTE_19:SHORE -> REGION_ROUTE_19"] &= CanUseHM(CanUseHM.SURF, kanto=True)

        # Cinnabar
        entrance_rules["REGION_CINNABAR_ISLAND -> REGION_ROUTE_20"] = CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_CINNABAR_ISLAND -> REGION_ROUTE_21:SOUTH"] = CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_PALLET_TOWN -> REGION_ROUTE_21:NORTH"] = CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_ROUTE_20:SEAFOAM -> REGION_ROUTE_20"] = CanUseHM(CanUseHM.SURF, kanto=True)

        if lock_kanto_gyms:
            entrance_rules["REGION_ROUTE_20:SEAFOAM -> REGION_SEAFOAM_GYM"] = kanto_gyms_access

        if world.options.randomize_pokemon_requests.shuffles_items:
            bills_grandpa_locations = (
                "Bill's House - Everstone from Bill's Grandpa",
                "Bill's House - Leaf Stone from Bill's Grandpa",
                "Bill's House - Water Stone from Bill's Grandpa",
                "Bill's House - Fire Stone from Bill's Grandpa",
                "Bill's House - Thunderstone from Bill's Grandpa"
            )

            for i, location in enumerate(bills_grandpa_locations):
                location_rules[location] = And(*[HasRequestSlot(j) for j in range(i + 1)], Has("Pokedex"))

    if Goal.UNOWN_HUNT in world.options.goal:
        for location, unown in world.generated_unown_signs.items():
            chamber_event = get_chamber_event_for_unown(unown)
            location_rules[location] = Has(chamber_event)
            location_rules[f"{location}_Encounter"] = Has(chamber_event)

    trade_gate: CrystalRule = True_() if world.options.trades_required else GlitchedLogic()
    for trade_id in world.generated_trades:
        optional_location_rules[trade_id] = HasTradeRequest(trade_id) & Has("Pokedex") & trade_gate

    if world.options.randomize_lucky_number_show:
        prize_labels = ["Radio Tower 1F - Lucky Number Show 1st Prize",
                        "Radio Tower 1F - Lucky Number Show 2nd Prize",
                        "Radio Tower 1F - Lucky Number Show 3rd Prize"]
        for i, trade_id in enumerate(world.generated_lucky_number_trades):
            # Trade-access event lives in the trade's region (region reach is free); gate it on the species.
            optional_location_rules[f"Lucky Number Trade {i + 1}"] = HasTradeRequest(trade_id) & Has("Pokedex")
            # Prize requires winning the corresponding trade-access event.
            optional_location_rules[prize_labels[i]] = Has(f"Lucky Number Trade {i + 1}")

    if world.options.require_itemfinder:
        rule = Has("Itemfinder")
        if world.options.require_itemfinder == RequireItemfinder.option_logically_required:
            rule = rule | GlitchedLogic()

        for location in world.multiworld.get_locations(world.player):
            if "Hidden" in location.tags:
                location_rules[location.name] &= rule

    if world.options.grasssanity:
        for region in world.get_regions():
            if region.name in data.grass_tiles:
                rule = CanUseHM(CanUseHM.CUT, region=region.name)
                entrance_rules[f"{region.name} -> {region.name}:GRASS"] &= rule

    if world.options.dexsanity or world.options.dexcountsanity:
        entrance_rules["Menu -> Pokedex"] = Has("Pokedex")

    for pokemon_id in world.generated_dexsanity:
        pokemon_data = world.generated_pokemon[pokemon_id]
        location_rules[f"Pokedex - {pokemon_data.friendly_name}"] = HasSpeciesDex(pokemon_id)

    leniency = world.options.dexcountsanity_leniency.value

    def _dex_rule(target: int) -> CrystalRule:
        return HasDexCount(min(world.pokemon_pool.dexcountsanity_total, target + leniency))

    for dexcountsanity_count in world.generated_dexcountsanity[:-1]:
        location_rules[f"Pokedex - Catch {dexcountsanity_count} Pokemon"] = _dex_rule(dexcountsanity_count)

    if world.generated_dexcountsanity:
        location_rules["Pokedex - Final Catch"] = _dex_rule(world.generated_dexcountsanity[-1])

    bt_active = world.options.battle_tower_sanity or Goal.BATTLE_TOWER in world.options.goal
    if bt_active:
        milestones = [
            "EVENT_BEAT_FALKNER", "EVENT_BEAT_BUGSY", "EVENT_BEAT_WHITNEY", "EVENT_BEAT_MORTY",
            "EVENT_BEAT_JASMINE", "EVENT_BEAT_CHUCK", "EVENT_BEAT_PRYCE", "EVENT_BEAT_CLAIR",
            "EVENT_BEAT_ELITE_FOUR",
        ]
        if world.options.johto_only == JohtoOnly.option_off:
            milestones.extend([
                "EVENT_BEAT_BROCK", "EVENT_BEAT_MISTY", "EVENT_BEAT_LTSURGE", "EVENT_BEAT_ERIKA",
                "EVENT_BEAT_JANINE", "EVENT_BEAT_SABRINA", "EVENT_BEAT_BLAINE", "EVENT_BEAT_BLUE",
            ])
        if world.options.johto_only != JohtoOnly.option_on:
            milestones.append("EVENT_BEAT_RED")
        pool_size = len(milestones)
        progressive = world.options.battle_tower_progressive_tier_unlocks

        sub_uber_species = [name for name, pkmn in world.generated_pokemon.items() if pkmn.bst < BATTLE_TOWER_UBERS_BST]

        entrance_rules["REGION_BATTLE_TOWER_1F -> Battle Tower"] = (
            HasFromListUnique(*sub_uber_species, count=BATTLE_TOWER_PARTY_SIZE)
            | (Has("Battle Tower Ubers Pass")
               & HasFromListUnique(*world.generated_pokemon, count=BATTLE_TOWER_PARTY_SIZE))
        )

        # Per-tier rules live on the parent → tier-N sub-region entrance, so the
        # sanity location and the logical event in that sub-region share access.
        for tier_idx in range(BATTLE_TOWER_NUM_TIERS):
            required = min(tier_idx + 1, pool_size)
            rule = HasFromListUnique(*milestones, count=required)
            if tier_idx + 1 >= BATTLE_TOWER_UBERS_TIER:
                rule = rule & (Has("Battle Tower Ubers Pass") | GlitchedLogic())
            entrance_rules[f"Battle Tower -> Battle Tower Tier {tier_idx + 1}"] = rule
        if progressive:
            for tier_idx in range(BATTLE_TOWER_NUM_TIERS):
                entrance_rules[f"Battle Tower -> Battle Tower Tier {tier_idx + 1}"] &= (
                    Has("Progressive Battle Tower Tier Unlock", tier_idx + 1)
                )

        if Goal.BATTLE_TOWER in world.options.goal:
            tier_events = [f"EVENT_BATTLE_TOWER_TIER_{n}_BEATEN" for n in range(1, BATTLE_TOWER_NUM_TIERS + 1)]
            location_rules["EVENT_BEAT_ALL_BATTLE_TOWER_TIERS"] = HasAll(*tier_events)

    precollected_tod = world.precollected_tod

    def has_tod(tod_item: str) -> CrystalRule:
        if tod_item == precollected_tod:
            return Has(tod_item)
        return Has(tod_item) & Has("Pokegear")

    def time_of_day_rule(encounter_key: EncounterKey) -> CrystalRule | None:
        if not world.options.unlockable_time_of_day or encounter_key.time_of_day is None:
            return None
        if encounter_key.encounter_type is EncounterType.Grass:
            return has_tod(encounter_key.time_of_day.name)
        if encounter_key.encounter_type is EncounterType.Fish:
            # the game uses the day fishing group during morn as well
            if encounter_key.time_of_day is FishTimeOfDay.Day:
                return Or(has_tod("Morn"), has_tod("Day"))
            return has_tod(encounter_key.time_of_day.name)
        return None

    def swarm_rule(encounter_key: EncounterKey) -> CrystalRule:
        cfg = SWARM_REGISTRATIONS[encounter_key.region_id]
        rule = world.logic.can_phone_call() & Has(cfg["registration_event"])
        if cfg["fishing_region"] is not None:
            rule = rule & world.logic.can_fish()
        return rule

    for location in world.multiworld.get_locations(world.player):
        if "wilds scaling" not in location.tags:
            continue
        encounter_key = location.encounter_key

        if encounter_key.encounter_type is EncounterType.Water:
            location_rules[location.name] &= CanUseHM(CanUseHM.SURF, region=location.parent_region.name)
        elif encounter_key.encounter_type is EncounterType.Fish:
            location_rules[location.name] &= world.logic.fishing_rod_rules[encounter_key.fishing_rod]
        elif encounter_key.encounter_type is EncounterType.Tree:
            location_rules[location.name] &= CanUseFieldMove(CanUseFieldMove.HEADBUTT)
        elif encounter_key.encounter_type is EncounterType.RockSmash:
            location_rules[location.name] &= CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)

        if encounter_key.is_swarm:
            location_rules[location.name] &= swarm_rule(encounter_key)

        tod_rule = time_of_day_rule(encounter_key)
        # a Day fish key's shared slots are reachable at any time; scale from the earliest slot
        if tod_rule is not None and not (encounter_key.encounter_type is EncounterType.Fish
                                         and encounter_key.time_of_day is FishTimeOfDay.Day):
            location_rules[location.name] &= tod_rule

    for encounter_key, encounter_access in world.logic.wild_regions.items():

        if encounter_access is LogicalAccess.Inaccessible: continue
        if encounter_access is LogicalAccess.OutOfLogic and not world.is_universal_tracker: continue

        rule = None

        if encounter_key.encounter_type is EncounterType.Water:
            region = world.get_region(encounter_key.region_name())
            parent_region = region.entrances[0].parent_region
            rule = CanUseHM(CanUseHM.SURF, region=parent_region.name)
        elif encounter_key.encounter_type is EncounterType.Fish:
            rule = world.logic.fishing_rod_rules[encounter_key.fishing_rod]
        elif encounter_key.encounter_type is EncounterType.Tree:
            rule = CanUseFieldMove(CanUseFieldMove.HEADBUTT)
        elif encounter_key.encounter_type is EncounterType.RockSmash:
            rule = CanUseFieldMove(CanUseFieldMove.ROCK_SMASH)
        elif encounter_key.encounter_type is EncounterType.Static:
            if not world.is_universal_tracker: continue

            if encounter_access is LogicalAccess.OutOfLogic:
                location_rules[f"{encounter_key.region_name()}_1"] &= GlitchedLogic()
            continue

        region_name = encounter_key.region_name()
        tod_rule = time_of_day_rule(encounter_key)
        key_swarm_rule = swarm_rule(encounter_key) if encounter_key.is_swarm else None

        # shared fish slots are served at all times of day; only the time-varying slots are Day-gated
        day_time_slot_indexes = None
        if (encounter_key.encounter_type is EncounterType.Fish
                and encounter_key.time_of_day is FishTimeOfDay.Day):
            day_time_slot_indexes = {
                slot_index for slot_index, _ in
                data.fish_time_slots[(encounter_key.region_id, encounter_key.fishing_rod)]}

        # Unown gating is added by fill_wild_encounter_locations, once starter swaps have settled species.
        for i in range(len(world.generated_wild[encounter_key])):
            location_name = f"{region_name}_{i + 1}"

            if rule is not None:
                location_rules[location_name] = rule

            if key_swarm_rule is not None:
                location_rules[location_name] &= key_swarm_rule

            if tod_rule is not None and (day_time_slot_indexes is None or i in day_time_slot_indexes):
                location_rules[location_name] &= tod_rule

            if encounter_access is LogicalAccess.OutOfLogic:
                location_rules[location_name] &= GlitchedLogic()

    def evolution_rule(evolved_from: str,
                       evolutions: list[tuple[EvolutionData, LogicalAccess, str | None]]) -> CrystalRule:
        options: list[CrystalRule] = []
        for evo, access, item_label in evolutions:
            ool = access is LogicalAccess.OutOfLogic
            gate: CrystalRule = GlitchedLogic() if ool else True_()
            if evo.evo_type in (EvolutionType.Level, EvolutionType.Stats):
                gyms = ((evo.level - 1) // world.options.evolution_gym_levels) + 1
                inner = True_() if ool else HasGyms(gyms)
            elif evo.evo_type is EvolutionType.Item:
                inner = Has(item_label)
            elif evo.evo_type is EvolutionType.Trade:
                inner = Has("Link Cable") & Has(item_label)
            elif evo.evo_type is EvolutionType.Happiness:
                inner = True_() if ool else HasAny("EVENT_DAISY_GROOMING", "EVENT_HAIRCUT_BROTHERS")
            else:
                continue
            options.append(gate & inner)
        return Has(evolved_from) & (Or(*options) if options else False_())

    locations_to_evolutions = defaultdict[str, list[tuple[EvolutionData, LogicalAccess, str | None]]](list)
    locations_to_pokemon = dict[str, str]()

    for evolvee, evolutions in world.logic.evolution.items():
        for evolution, logical_access in evolutions:
            if not world.is_universal_tracker and logical_access is LogicalAccess.OutOfLogic: continue
            location_name = evolution_location_name(world, evolvee, evolution.pokemon)
            locations_to_pokemon[location_name] = evolvee
            item_label = (item_const_name_to_label(evolution.condition)
                          if evolution.evo_type in (EvolutionType.Item, EvolutionType.Trade) else None)
            locations_to_evolutions[location_name].append((evolution, logical_access, item_label))

    for location_name, evo_data in locations_to_evolutions.items():
        evolves_from = locations_to_pokemon[location_name]
        location_rules[location_name] = evolution_rule(evolves_from, evo_data)

    def breeding_rule(breeders_access: list[tuple[str, LogicalAccess, bool]]) -> CrystalRule:
        options: list[CrystalRule] = []
        for breeder, access, requires_ditto in breeders_access:
            if access is LogicalAccess.InLogic:
                gate: CrystalRule = True_()
            elif access is LogicalAccess.OutOfLogic:
                gate = GlitchedLogic()
            else:
                continue
            ditto: CrystalRule = Has("DITTO") if requires_ditto else True_()
            options.append(Has(breeder) & ditto & gate)
        return Or(*options) if options else False_()

    if world.options.breeding_methods_required or world.is_universal_tracker:
        entrance_rules["Menu -> Breeding"] = HasAll("EVENT_UNLOCKED_DAY_CARE", "EVENT_UNLOCKED_DAY_CARE_YARD")

        if world.options.breeding_methods_required == BreedingMethodsRequired.option_with_ditto:
            entrance_rules["Menu -> Breeding"] &= Has("DITTO") | GlitchedLogic()

    for base_form_id, breeders in world.logic.breeding.items():
        logical_access = [access for _, access, _ in breeders]
        if not world.is_universal_tracker and (LogicalAccess.InLogic not in logical_access): continue
        location_rules[f"Hatch {world.generated_pokemon[base_form_id].friendly_name}"] = breeding_rule(breeders)

    for dark_area, region_names in DARK_AREA_REGIONS.items():
        if dark_area not in world.options.dark_areas:
            continue
        flash_fn = CanUseHM(CanUseHM.FLASH, kanto=True) if dark_area in KANTO_DARK_AREAS else CanUseHM(CanUseHM.FLASH)
        for region_name in region_names:
            try:
                region = world.get_region(region_name)
            except KeyError:
                continue
            for exit_ in region.exits:
                entrance_rules[exit_.name] &= flash_fn
            for location in region.locations:
                location_rules[location.name] &= flash_fn

    for region_name in CYCLING_ROAD_REGIONS:
        try:
            region = world.get_region(region_name)
        except KeyError:
            continue
        for exit_ in region.exits:
            entrance_rules[exit_.name] &= Has("Bicycle")
        for location in region.locations:
            location_rules[location.name] &= Has("Bicycle")

    if world.options.kinda_early_surf:
        entrance_rules["REGION_GOLDENROD_MAGNET_TRAIN_STATION -> REGION_SAFFRON_MAGNET_TRAIN_STATION"] &= (
            CanUseHM(CanUseHM.SURF)
        )
        entrance_rules["REGION_MAHOGANY_TOWN -> REGION_MAHOGANY_TOWN:EAST"] &= CanUseHM(CanUseHM.SURF)
        location_rules["EVENT_JASMINE_RETURNED_TO_GYM"] &= CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_RADIO_TOWER_2F -> REGION_RADIO_TOWER_2F:TAKEOVER"] &= CanUseHM(CanUseHM.SURF)

        optional_location_rules["Radio Tower 1F - Grunt"] &= CanUseHM(CanUseHM.SURF)
        if world.options.level_scaling:
            optional_location_rules["GRUNTM_3"] &= CanUseHM(CanUseHM.SURF)
        entrance_rules["REGION_ECRUTEAK_TIN_TOWER_ENTRANCE -> REGION_ECRUTEAK_TIN_TOWER_ENTRANCE:BEHIND_SAGE"] &= (
            CanUseHM(CanUseHM.SURF)
        )
        location_rules["EVENT_FOUGHT_SNORLAX"] &= CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_VERMILION_CITY -> REGION_ROUTE_11"] &= CanUseHM(CanUseHM.SURF, kanto=True)
        entrance_rules["REGION_VERMILION_CITY -> REGION_VERMILION_CITY:DIGLETTS_CAVE_ENTRANCE"] &= (
            CanUseHM(CanUseHM.SURF, kanto=True)
        )
        if world.options.level_scaling:
            location_rules["Snorlax"] &= CanUseHM(CanUseHM.SURF, kanto=True)
        if world.options.static_pokemon_required or world.is_universal_tracker:
            location_rules["Static_Snorlax_1"] &= CanUseHM(CanUseHM.SURF, kanto=True)

    existing_locations = {location.name for location in world.get_locations()}
    for name, rule in optional_location_rules.items():
        if name in data.locations:
            name = data.locations[name].label
        if name in existing_locations:
            location_rules[name] &= rule

    for name, rule in entrance_rules.items():
        world.set_rule(world.get_entrance(name), rule)

    # Rules keyed by a data location key and by its label apply to the same location
    labelled_location_rules: defaultdict[str, CrystalRule] = defaultdict(True_)
    for name, rule in location_rules.items():
        if name in data.locations:
            name = data.locations[name].label
        labelled_location_rules[name] &= rule
    for name, rule in labelled_location_rules.items():
        world.set_rule(world.get_location(name), rule)


def verify_hm_accessibility(world: "PokemonCrystalWorld") -> None:
    if world.options.field_moves_always_usable: return

    logic = world.logic

    hm_rules: dict[str, CollectionRule] = {
        "CUT": (CanUseHM(CanUseHM.CUT) | CanUseHM(CanUseHM.CUT, kanto=True)).resolve(world),
        "FLY": CanUseHM(CanUseHM.FLY).resolve(world),
        "SURF": (CanUseHM(CanUseHM.SURF) | CanUseHM(CanUseHM.SURF, kanto=True)).resolve(world),
        "STRENGTH": (CanUseHM(CanUseHM.STRENGTH) | CanUseHM(CanUseHM.STRENGTH, kanto=True)).resolve(world),
        "FLASH": (CanUseHM(CanUseHM.FLASH, allow_ool=False)
                  | CanUseHM(CanUseHM.FLASH, True, allow_ool=False)).resolve(world),
        "WHIRLPOOL": (CanUseHM(CanUseHM.WHIRLPOOL) | CanUseHM(CanUseHM.WHIRLPOOL, kanto=True)).resolve(world),
        "WATERFALL": (CanUseHM(CanUseHM.WATERFALL) | CanUseHM(CanUseHM.WATERFALL, kanto=True)).resolve(world),
        "HEADBUTT": CanUseFieldMove(CanUseFieldMove.HEADBUTT).resolve(world),
        "ROCK_SMASH": CanUseFieldMove(CanUseFieldMove.ROCK_SMASH).resolve(world),
    }

    def can_use_hm(state: CollectionState, hm: str) -> bool:
        rule = hm_rules.get(hm)
        return rule(state) if rule is not None else False

    def do_verify(hms: list[str]):
        hms_to_verify = hms.copy()
        unverified_hms = []
        last_hm = None

        while hms_to_verify:
            state = world.get_world_collection_state()
            hm_to_verify = hms_to_verify[0]
            if not can_use_hm(state, hm_to_verify):

                if last_hm == hm_to_verify:
                    unverified_hms.append(hms_to_verify.pop(0))
                    continue

                last_hm = hm_to_verify
                logical_pokemon = sorted(world.pokemon_pool.all_available)
                world.random.shuffle(logical_pokemon)
                valid_pokemon = [mon for mon in logical_pokemon if state.has(mon, world.player)
                                 and mon not in logic.compatible_hm_pokemon[hm_to_verify]]
                if valid_pokemon:
                    pokemon = world.random.choice(valid_pokemon)
                    add_hm_compatibility(world, pokemon, hm_to_verify)
            else:
                hms_to_verify.pop(0)

        if unverified_hms and unverified_hms == hms:
            state = world.get_world_collection_state()
            if any((HasHMBadge(hm) | HasHMBadge(hm, True)).resolve(world)(state) for hm in unverified_hms):
                unverified_hms_list = ",".join(unverified_hms)
                raise Exception(f"Failed to ensure access to {unverified_hms_list} for player {world.player}")
        elif unverified_hms:
            unverified_hms.reverse()
            do_verify(unverified_hms)

    hms = ["CUT", "FLY", "SURF", "STRENGTH", "FLASH", "WHIRLPOOL", "WATERFALL", "HEADBUTT", "ROCK_SMASH"]
    world.random.shuffle(hms)
    do_verify(hms)
