from functools import cache

from BaseClasses import ItemClassification, LocationProgressType
from rule_builder.rules import (
    And,
    CanReachLocation,
    CanReachRegion,
    False_,
    Has,
    HasAll,
    HasAllCounts,
    HasAny,
    Or,
    True_,
)
from worlds.generic.Rules import add_item_rule

from .Battlegates import BATTLEGATE_SOURCE_ID_REGION_LOCKS
from .CharacterUnlocks import DATA_BATTLE_COMPLETION_SOURCE_KEYS
from .ColiseumLogic import (
    COLISEUM_CUP_REQUIRED_WORLDS,
    COLISEUM_POSTGAME_CUP_IDS,
    COLISEUM_WORLD_COMPLETION_SOURCES,
)
from .Data import (
    CHEST_LOGIC_REQUIREMENTS,
    CLASSIC_KINGDOM_ALL_GAMES_SOURCE_ID,
    CLASSIC_KINGDOM_UNLOCK_ITEM_NAMES_BY_GAME_ID,
    CONTROLLER_UNLOCK_ITEM_NAMES_BY_OPTION,
    EVENT_LOGIC_REQUIREMENTS,
    INGREDIENT_LOGIC_REQUIREMENTS,
    LEVELS_PER_XP_WORLD,
    LEVEL_UP_XP_SOURCE_REGION_NAMES,
    LUCKY_EMBLEM_LOGIC_REQUIREMENTS_BY_WORLD,
    PORTAL_KEYBLADE_ITEM_NAMES,
    PROGRESSIVE_KEYBLADE_LEVEL_ITEM_NAME_BY_KEYBLADE,
    SHARED_SKEIN_WORLDS,
    THE_CARIBBEAN_PORTAL_LOGIC_REQUIREMENTS,
    TWILIGHT_TOWN_PORTAL_LOGIC_REQUIREMENTS,
    VICTORY_BONUS_LOGIC_REQUIREMENTS,
    XION_KEYBLADES,
    YOZORA_REWARD_SOURCE_KEY,
    chest_source_key,
    goal_required_item_counts,
    junk_pool_setting,
    randomized_skein_worlds,
    uses_replace_classic_kingdom_reward,
    uses_replace_golden_herc_rewards,
)
from .Ingredients import INGREDIENT_SPOTS_BY_ID
from .Adversaries import ADVERSARIES_BY_ID, ADVERSARY_WORLDS
from .Locations import COMPLETION_LOCATION_NAME
from .Logic import MAGIC_UNLOCK_ITEM
from .Options import UltimaWeaponMode
from .Regions import DATA_BATTLE_PORTALS, HUB_REGION_NAME, KEYBLADE_GRAVEYARD_REMIND_SHARED_REGION_NAME
from .kh02.locations import KH02_MAGIC_REQUIRED_SOURCE_IDS, KH02_WORLD
from .rule_helpers import CountReachableRules, requirement_rule
from .WallRun import WALL_RUN, WALL_RUN_REGION_GROUPS, WORLD_WALL_RUN_ITEMS
from .Workshop import (
    PHOTO_MISSION_ADDITIONAL_SOURCES,
    PHOTO_MISSION_COMPLETION_WORLDS,
    PHOTO_WORLD_COMPLETION_EXTRA_SOURCES,
)

ALWAYS_LEVEL_UP_FORBIDDEN_ITEM_NAMES = PORTAL_KEYBLADE_ITEM_NAMES

GOAL_WORLD_SOURCES = {
    **COLISEUM_WORLD_COMPLETION_SOURCES,
    "Dark World": (("VBonus", "Vbonus_067"),),
}
DATA_WORLD_SOURCES = {
    **GOAL_WORLD_SOURCES,
    "Keyblade Graveyard": (("VBonus", "Vbonus_075"),),
    "Re Mind": (("VBonus", "VBonus_DLC_015"),),
}

NON_JUNK_ITEM_FLAGS = int(ItemClassification.progression | ItemClassification.useful)
# Treescape cannot be revisited from the labyrinth before the player can escape.
ARENDELLE_STARTING_CHEST_SOURCE_KEYS = frozenset({
    ("TreasureFZ", "FZ_LBOX_001"),
    ("TreasureFZ", "FZ_SBOX_001"),
    ("TreasureFZ", "FZ_SBOX_002"),
    ("TreasureFZ", "FZ_LBOX_003"),
    ("MusicChest", "AP_LBOX_008"),
})


def is_junk_item(item) -> bool:
    """Shared fill predicate; avoid rebuilding IntFlag values on every check."""
    return not (int(item.classification) & NON_JUNK_ITEM_FLAGS)


def is_level_up_forbidden_item(item, player: int, forbidden_item_names: frozenset[str]) -> bool:
    return item.player == player and item.name in forbidden_item_names


def set_rules(world) -> None:
    player = world.player
    portal_items = world.portal_unlock_items
    rows_by_source_key = {
        (row["source_table"], row["source_id"]): row
        for row in world.active_locations + world.logic_reference_locations
    }
    active_source_keys = {(row["source_table"], row["source_id"]) for row in world.active_locations}
    starting_controller_unlocks = frozenset(
        item_name
        for option_name, item_name in CONTROLLER_UNLOCK_ITEM_NAMES_BY_OPTION.items()
        if bool(getattr(world.options, option_name).value)
    )
    if world.options.wall_run_mode == "starting":
        starting_controller_unlocks |= {WALL_RUN}
    starting_logic_item_names = starting_controller_unlocks | world._starting_default_base_ability_item_names()

    final_door_required_item_counts = goal_required_item_counts(int(world.options.heart_piece_count.value))
    for starting_item_name in starting_controller_unlocks:
        final_door_required_item_counts.pop(starting_item_name, None)
    level_up_forbidden_item_names = ALWAYS_LEVEL_UP_FORBIDDEN_ITEM_NAMES | frozenset(
        final_door_required_item_counts
    )
    level_up_forbidden_item_names |= world.portal_party_items
    existing_region_names = {region.name for region in world.multiworld.get_regions(player)}

    def can_reach_source(source_key, *, chest_area=False):
        row = rows_by_source_key[source_key]
        if chest_area and row.get("type") == "treasure":
            # Ingredient anchors describe the route to a chest's area. Opening
            # that chest is a separate action, so do not inherit its seed key.
            return CanReachRegion(row["world"]) & location_rule(source_key, include_chest_lock=False)
        if source_key in active_source_keys:
            # Query the finished location rule at evaluation time.
            return CanReachLocation(row["name"])
        # Disabled rewards still gate later story checks. Inline their logic;
        # they must not become AP locations, events, or exported checks.
        return CanReachRegion(row["world"]) & location_rule(source_key)

    @cache
    def can_complete_world(region_name):
        return CanReachRegion(region_name) & And(*(
            can_reach_source(key) for key in DATA_WORLD_SOURCES[region_name]
        ))

    @cache
    def world_requirement(routes, region_name):
        if world.options.wall_run_mode != "split":
            return requirement_rule(routes, starting_logic_item_names)
        if region_name in {"100 Acre Wood", "Dark World", KH02_WORLD, "Data Battles"}:
            return requirement_rule(routes, starting_logic_item_names | {WALL_RUN})
        group = WALL_RUN_REGION_GROUPS.get(region_name, region_name)
        return requirement_rule(routes, starting_logic_item_names, WORLD_WALL_RUN_ITEMS.get(group))

    lucky_emblem_rules = tuple(
        CanReachRegion(region_name) & world_requirement(routes or ((),), region_name)
        for region_name, spot_requirements in sorted(LUCKY_EMBLEM_LOGIC_REQUIREMENTS_BY_WORLD.items())
        if region_name in existing_region_names
        for routes in spot_requirements
    )

    xp_source_rules = tuple(
        CanReachRegion(name) for name in sorted(LEVEL_UP_XP_SOURCE_REGION_NAMES & existing_region_names)
    )
    level_up_band_rules = ()
    if world.options.level_lock.value:
        level_up_band_rules = tuple(
            CountReachableRules(*xp_source_rules, count=count, label="reachable EXP farming worlds")
            for count in range(1, len(xp_source_rules) + 1)
        )

    @cache
    def location_rule(source_key, *, include_chest_lock=True):
        row = rows_by_source_key[source_key]
        rule = True_()
        if source_key[0] == "LevelUp" and level_up_band_rules:
            band_index = (int(source_key[1]) - 2) // LEVELS_PER_XP_WORLD
            rule &= level_up_band_rules[min(band_index, len(level_up_band_rules) - 1)]
        if (source_key[0] == "KH02" and source_key[1] in KH02_MAGIC_REQUIRED_SOURCE_IDS
                and MAGIC_UNLOCK_ITEM not in starting_logic_item_names):
            rule &= Has(MAGIC_UNLOCK_ITEM)
        if row.get("type") == "character_unlock" and "trigger_bridge_key" in row:
            rule &= can_reach_source(tuple(row["trigger_bridge_key"].split(":", 1)))
        if row.get("type") == "character_unlock" and row["source_id"] == "Riku":
            rule &= And(*(can_reach_source(key) for key in DATA_BATTLE_COMPLETION_SOURCE_KEYS))
        if row["source_table"] == "Adversary":
            # Optional non-progression rewards use coarse source-world access.
            # Do not infer story/encounter availability from authored coordinates.
            rule &= Or(*(CanReachRegion(name) for name in ADVERSARY_WORLDS[row["source_id"]]))
            if ADVERSARIES_BY_ID[row["source_id"]]["name"] == "Sorcerer":
                rule &= can_reach_source(("Event", "EVENT_KEYBLADE_002"))
        if row["source_table"] == "IngredientSpot":
            rule &= CanReachRegion(INGREDIENT_SPOTS_BY_ID[row["source_id"]]["world"])
        if row.get("type") == "photo_mission":
            mission = row["source_id"]
            for region in PHOTO_MISSION_COMPLETION_WORLDS[mission]:
                if region in PHOTO_WORLD_COMPLETION_EXTRA_SOURCES:
                    rule &= CanReachRegion(region) & And(*(
                        can_reach_source(key) for key in PHOTO_WORLD_COMPLETION_EXTRA_SOURCES[region]))
                else:
                    rule &= can_complete_world(region)
            rule &= And(*(can_reach_source(key) for key in PHOTO_MISSION_ADDITIONAL_SOURCES.get(mission, ())))
        elif row.get("type") == "synthesis":
            rule &= And(*(can_complete_world(name) for name in COLISEUM_WORLD_COMPLETION_SOURCES))
            if row["synthesis_order"] > 15:
                rule &= CanReachLocation(COMPLETION_LOCATION_NAME)
        if row.get("type") == "keyblade_upgrade":
            keyblade = row["keyblade_name"]
            mode = int(world.options.keyblade_levels.value)
            level_item = (PROGRESSIVE_KEYBLADE_LEVEL_ITEM_NAME_BY_KEYBLADE[keyblade]
                          if mode == 2 else "Progressive Keyblade Level")
            rule &= Has(keyblade)
            if mode != 0:
                rule &= Has(level_item, row["keyblade_level"])
        if row.get("type") == "music_chest_bonus":
            rule &= CanReachLocation(row["music_chest_parent_location_name"])
        if include_chest_lock and row.get("keyblade_chest_keyblade") and not row.get("keyblade_chest_native"):
            blade = row["keyblade_chest_keyblade"]
            if (world.options.chestsanity.value and world.options.roxas_chestsanity.value
                    and blade in {"Oblivion", "Oathkeeper"}):
                rule &= HasAny(blade, "Playable Character: Roxas")
            else:
                rule &= Has(blade)
        if row["source_table"] == "Event":
            battlegate_region = BATTLEGATE_SOURCE_ID_REGION_LOCKS.get(row["source_id"])
            if battlegate_region is not None:
                rule &= CanReachRegion(battlegate_region)

        if row["source_table"] == "OlympusColiseumCup":
            cup_id = row["source_id"]
            rule &= And(True_(), *(can_complete_world(name)
                                   for name in COLISEUM_CUP_REQUIRED_WORLDS[cup_id]))
            if cup_id in COLISEUM_POSTGAME_CUP_IDS:
                rule &= CanReachLocation(COMPLETION_LOCATION_NAME)

        if row.get("classic_kingdom_check_kind") or row.get("source_id") == CLASSIC_KINGDOM_ALL_GAMES_SOURCE_ID:
            required_unlock_item = CLASSIC_KINGDOM_UNLOCK_ITEM_NAMES_BY_GAME_ID.get(str(row.get("source_id") or ""))
            if row.get("source_id") == CLASSIC_KINGDOM_ALL_GAMES_SOURCE_ID:
                rule &= HasAll(*CLASSIC_KINGDOM_UNLOCK_ITEM_NAMES_BY_GAME_ID.values())
            elif required_unlock_item is not None:
                rule &= Has(required_unlock_item)

        if row["source_table"] == "LuckyMark":
            try:
                required_emblem_count = int(str(row["source_id"]))
            except ValueError:
                required_emblem_count = 0
            rule &= (CountReachableRules(*lucky_emblem_rules, count=required_emblem_count,
                                label="reachable Lucky Emblems") if required_emblem_count > 0 else False_())

        routes = (CHEST_LOGIC_REQUIREMENTS.get(source_key)
                  or VICTORY_BONUS_LOGIC_REQUIREMENTS.get(source_key)
                  or EVENT_LOGIC_REQUIREMENTS.get(source_key)
                  or INGREDIENT_LOGIC_REQUIREMENTS.get(source_key))
        if routes is not None:
            physical_world = (INGREDIENT_SPOTS_BY_ID[row["source_id"]]["world"]
                              if row["source_table"] == "IngredientSpot" else row["world"])
            rule &= world_requirement(routes, physical_world)

        dependency = world.location_logic_dependencies.get(source_key)
        if dependency is not None:
            missing = tuple(key for key in dependency.source_keys if key not in rows_by_source_key)
            if missing:
                raise ValueError(
                    f"KH3 location dependency for {source_key!r} references inactive locations: {missing!r}"
                )
            prerequisites = tuple(
                can_reach_source(key, chest_area=row["source_table"] == "IngredientSpot")
                for key in dependency.source_keys
            )
            rule &= And(*prerequisites) if dependency.require_all else Or(*prerequisites)
        return rule

    if world.options.include_space.value:
        world.space_world_completion_rules = tuple(
            can_complete_world(name) for name in COLISEUM_WORLD_COMPLETION_SOURCES
        )

    hub = world.multiworld.get_region(HUB_REGION_NAME, player)
    for entrance in hub.exits:
        if not entrance.name.startswith("To "):
            continue
        region_name = entrance.name[3:]
        rule = True_()
        if region_name == "Final Door":
            rule = HasAllCounts(final_door_required_item_counts) if final_door_required_item_counts else True_()
            required_worlds = int(world.options.worlds_required.value)
            if required_worlds:
                rule &= CountReachableRules(*(
                    can_complete_world(region) for region in GOAL_WORLD_SOURCES
                    if region in existing_region_names
                ), count=required_worlds, label="Completed worlds")
        elif region_name == KH02_WORLD:
            # Aqua supplies the chapter's combat and movement abilities.
            rule = Has(portal_items["Dark World"])
        elif region_name == KEYBLADE_GRAVEYARD_REMIND_SHARED_REGION_NAME:
            # Both routes count for the optional checks when both pools are junk.
            routes = randomized_skein_worlds(world.options) or SHARED_SKEIN_WORLDS
            rule = Or(*(CanReachRegion(name) for name in routes if name in existing_region_names))
        elif region_name in portal_items:
            rule = Has(portal_items[region_name])
        elif region_name == "Level Ups":
            rule = Or(*xp_source_rules)
        if region_name == "Twilight Town":
            rule &= world_requirement(TWILIGHT_TOWN_PORTAL_LOGIC_REQUIREMENTS, region_name)
        if region_name == "Keyblade Graveyard":
            rule &= Has("Unlock: Attraction Flow")
        if region_name == "The Caribbean":
            rule &= world_requirement(THE_CARIBBEAN_PORTAL_LOGIC_REQUIREMENTS, region_name)
        if region_name == "Olympus Coliseum":
            rule &= can_complete_world("Olympus")
        # Rule Builder registers indirect region dependencies for these entrances.
        world.set_rule(entrance, rule)

    for row in world.active_locations:
        source_key = (row["source_table"], row["source_id"])
        location = world.multiworld.get_location(row["name"], player)
        if source_key in DATA_BATTLE_PORTALS:
            # The portal opens at the story milestone. Combat requirements belong
            # to the reward, so the tracker can distinguish entry from victory.
            battle, required_world = DATA_BATTLE_PORTALS[source_key]
            if required_world is not None:
                portal_rule = can_complete_world(required_world)
            elif source_key[1] == "EVENT_DATAB_008":
                portal_rule = CountReachableRules(
                    *(can_complete_world(name) for name in DATA_WORLD_SOURCES),
                    count=3, label="Completed worlds for Data Saïx",
                )
            else:
                portal_rule = HasAll(*XION_KEYBLADES)
            world.set_rule(world.multiworld.get_entrance(f"To {battle}", player), portal_rule)
        world.set_rule(location, location_rule(source_key))

        # Item placement restrictions are separate from access rules.
        if chest_source_key(row) in ARENDELLE_STARTING_CHEST_SOURCE_KEYS:
            add_item_rule(location, lambda item: not item.advancement)
        junk_setting = junk_pool_setting(row, world.options)
        if not junk_setting:
            if uses_replace_golden_herc_rewards(row, world.options):
                junk_setting = "junk_golden_herc_rewards"
            elif uses_replace_classic_kingdom_reward(row, world.options):
                junk_setting = "junk_classic_kingdom_reward"
            elif row.get("type") == "keyblade_upgrade" and int(world.options.keyblade_levels.value) == 0:
                junk_setting = "keyblade_levels"
        if "fixed_character_reward" in row or (
            source_key == YOZORA_REWARD_SOURCE_KEY and world.options.ultima_weapon_mode == UltimaWeaponMode.option_yozora
        ):
            junk_setting = None
        if junk_setting:
            location.junk_setting = junk_setting
            location.filler_only = True
            location.progress_type = LocationProgressType.EXCLUDED
            add_item_rule(location, is_junk_item)
        if row["source_table"] == "LevelUp":
            add_item_rule(
                location,
                lambda item, player=player, forbidden_item_names=level_up_forbidden_item_names:
                    not is_level_up_forbidden_item(item, player, forbidden_item_names),
            )
