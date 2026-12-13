from __future__ import annotations

from .options import get_silk_and_soul_points

from collections.abc import Mapping
from dataclasses import replace
from functools import lru_cache

from BaseClasses import Region
from rule_builder.rules import Rule

from .requirement_rules import build_location_rule, build_requirements_rule
from .requirements import (
    LocationRequirement,
    POLLIP_HEART_COUNT,
    get_abstract_requirements,
)
from .prices import get_shell_shard_donation_tool_pouch_requirements
from .room_graph_logic import ROOM_NODE_PREFIX, native_region_name


def native_rule_options(world) -> dict[str, object]:
    return {
        "split_dash_and_sprint": world.is_split_dash_and_sprint(),
        "silk_heart_logic": bool(world.options.silk_heart_logic.value),
        "allow_bellways_before_bell_beast": (
            world.allows_bellways_before_bell_beast()
        ),
        "proficient_combat": world.get_proficient_combat_mode(),
        "platforming_capability": int(world.options.platforming_capability.value),
        "directional_abilities": world.get_directional_abilities(),
        "damage_boost_tier": int(world.options.damage_boost_logic.value),
        "flea_brew_jump_logic": bool(getattr(getattr(world.options, "flea_brew_jump_logic", None), "value", 0)),
        "sharpdart_logic": bool(getattr(getattr(world.options, "sharpdart_logic", None), "value", 0)),
        "red_tool_stall_tier": int(world.options.red_tool_stall_logic.value),
        "smart_tool_usage_tier": int(world.options.smart_tool_usage_logic.value),
        "smart_skill_usage_tier": int(world.options.smart_skill_usage_logic.value),
        "silk_skill_stall_tier": int(world.options.silk_skill_stall_logic.value),
        "shaman_scuttle_slide_tier": int(world.options.shaman_scuttle_slide_logic.value),
        "voltvessel_water_pogo_tier": int(world.options.voltvessel_water_pogo.value),
        "silk_soar_cancel_tier": int(world.options.silk_soar_cancel_logic.value),
        "crest_pogo_tier": int(world.options.crest_pogo_logic.value),
        "naked_pogo_tier": int(world.options.naked_pogo_logic.value),
        "needle_strike_tier": int(world.options.needle_strike_logic.value),
        "enemy_pogo_tier": int(world.options.enemy_pogo_logic.value),
        "drill_crystal_pogo_tier": int(world.options.drill_crystal_pogo_logic.value),
        "heal_stall_tier": int(world.options.heal_stall_logic.value),
        "hazard_respawn_tier": int(world.options.hazard_respawn_logic.value),
        "scuttlebrace_tier": int(world.options.scuttlebrace_logic.value),
        "bell_shrine_sanity": world.get_category_mode("BellShrine") != "vanilla",
        "steel_soul": world.is_steel_soul(),
        "silk_and_soul_points": get_silk_and_soul_points(world.options),
        "randomized_crest_slots_enabled": (
            world.get_category_mode("CrestSlot") != "vanilla"
        ),
        "starting_location": world.get_starting_location_key(),
        "trails_end_requirement": world.get_trails_end_requirement_key(),
        "scuttlebrace_logic_enabled": (
            world.is_scuttlebrace_logic_enabled()
        ),
        "randomize_ledge_grab": (
            world.is_ledgegrab_ability_rando_enabled()
        ),
        "randomize_swim": world.is_swim_ability_rando_enabled(),
        "native_abstract_regions": True,
    }


def get_native_abstract_requirements(world):
    from .entrance_randomization import enabled as entrances_enabled, node_overrides
    from .enemy_souls import node_overrides as enemy_nodes

    requirements = dict(get_abstract_requirements(
        world.allows_bellways_before_bell_beast(),
        world.get_category_mode("CrestSlot") != "vanilla",
        world.get_starting_location_key(),
        world.get_trails_end_requirement_key(),
        (
            POLLIP_HEART_COUNT
            if world.get_category_mode("PollipHeart") != "vanilla"
            else 0
        ),
        randomize_ledge_grab=(
            world.is_ledgegrab_ability_rando_enabled()
        ),
        randomize_swim=world.is_swim_ability_rando_enabled(),
        proficient_combat=world.get_proficient_combat_mode(),
        platforming_capability=int(world.options.platforming_capability.value),
        directional_abilities=world.get_directional_abilities(),
        damage_boost_tier=int(world.options.damage_boost_logic.value),
        flea_brew_jump_logic=bool(getattr(getattr(world.options, "flea_brew_jump_logic", None), "value", 0)),
        sharpdart_logic=bool(getattr(getattr(world.options, "sharpdart_logic", None), "value", 0)),
        red_tool_stall_tier=int(world.options.red_tool_stall_logic.value),
        smart_tool_usage_tier=int(world.options.smart_tool_usage_logic.value),
        smart_skill_usage_tier=int(world.options.smart_skill_usage_logic.value),
        silk_skill_stall_tier=int(world.options.silk_skill_stall_logic.value),
        shaman_scuttle_slide_tier=int(world.options.shaman_scuttle_slide_logic.value),
        voltvessel_water_pogo_tier=int(world.options.voltvessel_water_pogo.value),
        silk_soar_cancel_tier=int(world.options.silk_soar_cancel_logic.value),
        crest_pogo_tier=int(world.options.crest_pogo_logic.value),
        naked_pogo_tier=int(world.options.naked_pogo_logic.value),
        needle_strike_tier=int(world.options.needle_strike_logic.value),
        enemy_pogo_tier=int(world.options.enemy_pogo_logic.value),
        drill_crystal_pogo_tier=int(world.options.drill_crystal_pogo_logic.value),
        heal_stall_tier=int(world.options.heal_stall_logic.value),
        hazard_respawn_tier=int(world.options.hazard_respawn_logic.value),
        scuttlebrace_tier=int(world.options.scuttlebrace_logic.value),
        bell_shrine_sanity=world.get_category_mode("BellShrine") != "vanilla",
        steel_soul=world.is_steel_soul(),
        steel_soul_sites=world._steel_soul_sites,
        silk_and_soul_points=get_silk_and_soul_points(world.options),
        donation_tool_pouch_requirements=get_shell_shard_donation_tool_pouch_requirements(world.get_purchase_prices()),
        room_node_overrides=enemy_nodes(world, node_overrides(world)),
        entrance_randomizer=entrances_enabled(world),
    ))
    from .game_modes import RESTING_SITES_VISITED, resting_site_requirements
    requirements[RESTING_SITES_VISITED] = resting_site_requirements(world._steel_soul_sites)
    from .weavenest_doors import prepare
    prepare(world, requirements)
    from .tracker.tricks import apply_trick_rules
    apply_trick_rules(world, requirements)
    return requirements


def choose_requirement_anchor(
    requirement: LocationRequirement,
    abstract_names: frozenset[str],
    owner: str | None = None,
) -> str | None:
    candidates = tuple(
        name
        for name in requirement.all_of
        if name in abstract_names
    )
    if owner and owner.startswith(('Enemy encounter: ', 'Enemy farming: ')):
        return next((name for name in candidates if name.startswith(ROOM_NODE_PREFIX)),
                    candidates[0] if candidates else None)
    return next(
        (name for name in candidates if name != owner),
        candidates[0] if candidates else None,
    )


def choose_location_anchor(
    requirements: tuple[LocationRequirement, ...],
    abstract_names: frozenset[str],
) -> str | None:
    if not requirements:
        return None
    common = set(
        name
        for name in requirements[0].all_of
        if name in abstract_names
    )
    for requirement in requirements[1:]:
        common.intersection_update(
            name
            for name in requirement.all_of
            if name in abstract_names
        )
    if not common:
        return None
    return next(
        (
            name
            for name in sorted(common)
            if name.startswith(ROOM_NODE_PREFIX)
        ),
        sorted(common)[0],
    )


@lru_cache(maxsize=16)
def _intern_abstract_names(names):
    return names


def create_native_logic_region_map(world) -> Mapping[str, Region]:
    from .progression_shuffle import prepare_world
    requirements = prepare_world(world, get_native_abstract_requirements(world))
    abstract_names = _intern_abstract_names(frozenset(requirements))
    world._silksong_native_abstract_names = abstract_names
    world._silksong_native_abstract_requirements = requirements
    from .silk_supply import compile_regions
    compiled_requirements = compile_regions(world, requirements)
    world._silksong_native_compiled_requirements = compiled_requirements
    world._silksong_native_region_names = frozenset(compiled_requirements)
    region_names = abstract_names if compiled_requirements is requirements else compiled_requirements
    regions = {
        name: Region(native_region_name(name), world.player, world.multiworld)
        for name in region_names
    }
    world.multiworld.regions.extend(regions.values())
    return regions


def _native_source_dependencies(world, name):
    from .native_graph import compact_requirements
    graph = getattr(world, '_silksong_source_graph', None)
    if graph is None:
        graph = compact_requirements(world, world._silksong_native_abstract_requirements)
        world._silksong_source_graph = graph
        world._silksong_source_dependencies = {}
        world._silksong_source_conditions = {}
        world._silksong_source_rule_options = native_rule_options(world)
    cache = world._silksong_source_dependencies
    if name not in cache:
        if name not in graph:
            return None
        names = world._silksong_native_abstract_names
        grouped = {}
        for requirement in graph[name]:
            anchor = choose_requirement_anchor(requirement, names, name)
            grouped.setdefault(anchor, []).append(requirement)
        items, regions = set(), set()
        external = False
        for anchor, rules in grouped.items():
            conditions = tuple(replace(rule, all_of=tuple(n for n in rule.all_of if n != anchor))
                               if anchor in rule.all_of else rule for rule in rules)
            rule = world._silksong_source_conditions.get(conditions)
            if rule is None:
                rule = build_requirements_rule(
                    conditions, extra_abstract_requirement_names=names,
                    **world._silksong_source_rule_options,
                ).resolve(world)
                world._silksong_source_conditions[conditions] = rule
            if rule.always_false:
                continue
            items.update(rule.item_dependencies())
            regions.update(rule.region_dependencies())
            regions.add(native_region_name(anchor) if anchor is not None else 'Menu')
            external |= bool(rule.location_dependencies() or rule.entrance_dependencies())
        cache[name] = frozenset(items), frozenset(regions), external
    items, regions, external = cache[name]
    supply = getattr(world, '_silk_supply', None)
    if supply is not None:
        exit_items, exit_regions = supply.exit_dependencies(name)
        items, regions = items | exit_items, regions | exit_regions
    return items, regions, external


def native_source_requires_assumption(
    world,
    location_name: str,
    reward_name: str,
    pollip_heart_count: int,
    anchor_requirement_name: str | None,
    rule_dependencies: dict[str, tuple[frozenset[str], frozenset[str], bool]] | None = None,
) -> bool:
    if reward_name == "Memory Locket" or reward_name.startswith(("Bellway: ", "Ventrica: ")):
        return False
    child = build_location_rule(
        location_name,
        pollip_heart_count=pollip_heart_count,
        anchor_requirement_name=anchor_requirement_name,
        **native_rule_options(world),
    ).resolve(world)
    if (
        child.player != world.player
        or reward_name in child.item_dependencies()
        or child.location_dependencies()
        or child.entrance_dependencies()
    ):
        return True
    pending = set(child.region_dependencies())
    if anchor_requirement_name is not None:
        pending.add(native_region_name(anchor_requirement_name))
    source_names = {}
    if getattr(world, '_silk_supply', None) is not None:
        source_names = getattr(world, '_silksong_source_names', None)
        if source_names is None:
            source_names = {native_region_name(name): name for name in world._silksong_native_abstract_names}
            world._silksong_source_names = source_names
    dependencies_by_region = rule_dependencies if rule_dependencies is not None else {}
    visited: set[str] = set()
    while pending:
        region_name = pending.pop()
        if region_name in visited:
            continue
        dependencies = dependencies_by_region.get(region_name)
        if dependencies is None:
            if region_name in source_names:
                dependencies = _native_source_dependencies(world, source_names[region_name])
                if dependencies is None:
                    return True
            else:
                try:
                    region = world.multiworld.get_region(region_name, world.player)
                except KeyError:
                    return True
                if region.player != world.player:
                    return True
                items, regions = set(), set()
                external = False
                for entrance in region.entrances:
                    access_rule = entrance.access_rule
                    if access_rule is not type(entrance).access_rule:
                        if not isinstance(access_rule, Rule.Resolved) or access_rule.player != world.player:
                            return True
                        items.update(access_rule.item_dependencies())
                        regions.update(access_rule.region_dependencies())
                        external |= bool(access_rule.location_dependencies() or access_rule.entrance_dependencies())
                    parent_region = entrance.parent_region
                    if parent_region is None or parent_region.player != world.player:
                        return True
                    regions.add(parent_region.name)
                dependencies = frozenset(items), frozenset(regions), external
            dependencies_by_region[region_name] = dependencies
        items, regions, external = dependencies
        if reward_name in items or external:
            return True
        visited.add(region_name)
        pending.update(regions)
    return False


def _native_entrance_groups(world, requirements, anchor_names):
    from .scene_exits import fixed_exits

    scene_connections = {(exit.destination, exit.source) for exit in fixed_exits(world)}
    for owner, alternatives in requirements.items():
        grouped = {}
        for requirement in alternatives:
            anchor = choose_requirement_anchor(requirement, anchor_names, owner)
            if (owner, anchor) not in scene_connections:
                grouped.setdefault(anchor, []).append(requirement)
        for anchor, rules in grouped.items():
            source = native_region_name(anchor) if anchor is not None else 'Menu'
            yield owner, anchor, f'{source} -> {native_region_name(owner)}', rules


def connect_native_logic_regions(
    world,
    menu: Region,
    regions: Mapping[str, Region],
) -> None:
    requirements = world._silksong_native_compiled_requirements
    abstract_names = world._silksong_native_abstract_names
    anchor_names = world._silksong_native_region_names
    options = native_rule_options(world)
    resolved_rules = {}

    for owner, anchor, name, grouped_requirements in _native_entrance_groups(world, requirements, anchor_names):
        # The entrance already supplies its anchor, silk layers often share the rest.
        conditions = tuple(
            replace(requirement, all_of=tuple(n for n in requirement.all_of if n != anchor))
            if anchor in requirement.all_of else requirement
            for requirement in grouped_requirements
        )
        rule = resolved_rules.get(conditions)
        if rule is None:
            rule = build_requirements_rule(
                conditions, extra_abstract_requirement_names=abstract_names, **options,
            ).resolve(world)
            resolved_rules[conditions] = rule
            if not rule.always_false:
                world.register_rule_dependencies(rule)
        if rule.always_false:
            continue
        entrance = world.create_entrance(
            regions[anchor] if anchor is not None else menu,
            regions[owner],
            rule,
            name,
        )
        if entrance is not None:
            entrance.display_name = f'{region_label(anchor or "Menu")} -> {region_label(owner)}'

    supply = getattr(world, '_silk_supply', None)
    if supply is not None:
        from .silk_supply import SilkSupplyRule
        indirects = {}
        for name in sorted(supply.boundaries):
            rule = SilkSupplyRule(name).resolve(world)
            world.register_rule_dependencies(rule)
            for source in supply.query_sources(name):
                parent = regions[source] if source is not None else menu
                entrance = parent.connect(regions[name], f'Silksong Silk: {name} from {source or "Menu"}', rule=rule)
                if world.explicit_indirect_conditions:
                    dependencies = supply.dependencies(rule.node)[1]
                    indirects.setdefault(dependencies, set()).add(entrance)
        for dependencies, entrances in indirects.items():
            for name in dependencies:
                world.multiworld.indirect_connections.setdefault(world.get_region(name), set()).update(entrances)


@lru_cache(maxsize=1)
def _room_node_labels():
    from .room_graph import load_room_graph
    return {ROOM_NODE_PREFIX + node.id: f'{room.name} ({node.name})'
            for room in load_room_graph().authoritative_rooms for node in room.nodes}


def region_label(name):
    return _room_node_labels().get(name, native_region_name(name))


def validate_native_sources(world, state):
    from Options import OptionError
    from .locations import PAIRED_LOCATION_CATEGORIES, location_data_table

    if world.options.accessibility == 'minimal':
        return
    full = world.options.accessibility == 'full'
    blocked = []
    for location in world.get_locations():
        data = location_data_table.get(location.name)
        if (data is None or data.category not in PAIRED_LOCATION_CATEGORIES
                or not location.locked or location.item is None
                or location.item.player != world.player
                or world.get_location_randomization_mode(location.name, data.category) != 'vanilla'
                or not (full or location.advancement)):
            continue
        if not location.can_reach(state):
            blocked.append(location.name)
    if not blocked:
        return
    blocked.sort(key=lambda name: (location_data_table[name].category != 'Skill', name))
    names = ', '.join(blocked[:6])
    if len(blocked) > 6:
        names += f' and {len(blocked) - 6} more'
    if any(location_data_table[name].category == 'Skill' for name in blocked):
        advice = 'Enable Skill Randomization or choose compatible traversal settings.'
    elif 'Egg of Flealia' in blocked and world.get_category_mode('Flea') == 'vanilla':
        from .display_names import FLEA_ITEM_NAMES
        count = sum(state.count(name, world.player) for name in FLEA_ITEM_NAMES)
        advice = (f"Only {count} of 30 vanilla fleas are reachable. "
                  'Enable Flea Randomization or choose compatible traversal settings.')
    else:
        advice = 'Randomize the affected categories or choose compatible traversal settings.'
    from .generation_diagnostics import native_failure_detail, blocked_approach
    detail = native_failure_detail(world, state) or blocked_approach(world, blocked[0], state)
    raise OptionError(
        f'Player {world.player}: required vanilla checks remain unreachable even with all randomized items: '
        f'{names}. {advice}' + detail
    )
