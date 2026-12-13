from __future__ import annotations

import dataclasses
from collections import defaultdict
from copy import copy
from functools import lru_cache
from typing import TYPE_CHECKING, Iterable

from BaseClasses import CollectionState, Item
from NetUtils import JSONMessagePart
from rule_builder.rules import (
    And,
    AtLeast,
    CanReachLocation,
    CanReachRegion,
    False_,
    Has,
    HasAll,
    HasAllCounts,
    HasAny,
    HasAnyCount,
    HasFromList,
    HasFromListUnique,
    HasGroup,
    HasGroupUnique,
    NestedRule,
    Or,
    Rule,
    True_,
)

from .display_names import clean_item_display_name
from .room_graph_logic import native_region_name
from .items import get_vanilla_reward_name
from .locations import canonicalize_location_name
from .requirements import (
    CREST_ITEMS,
    ABSTRACT_REQUIREMENTS,
    CLOAK_REQUIRED_SKILL_ITEMS,
    REQUIREMENTS,
    DEFAULT_FLEA_HUNT_GOAL_COUNT,
    MEMORY_LOCKET_ITEM,
    NON_ARCHITECT_CREST_ITEMS,
    PROGRESSIVE_SWIFT_STEP_ITEM,
    STARTING_LOCATION_VANILLA,
    SWIFT_STEP_ITEM,
    TRAILS_END_REQUIREMENT_SHAKRA_STOCK,
    USABLE_SCUTTLEBRACE_REQUIREMENT,
    ItemCountRequirement,
    LocationRequirement,
    _has_named_requirement,
    get_abstract_requirements,
    get_goal_requirements,
    get_location_requirements,
    get_logic_item_dependencies,
    get_logic_item_references,
    is_logic_unknown_location,
)

if TYPE_CHECKING:
    from worlds.AutoWorld import World


GAME_NAME = "Hollow Knight: Silksong"


@dataclasses.dataclass()
class NativeRegionRule(Rule, game=GAME_NAME):
    name: str
    tracker_only: bool = False

    def _instantiate(self, world):
        if self.tracker_only and not getattr(world.multiworld, 'generation_is_fake', False):
            return False_().resolve(world)
        if self.name in getattr(world, '_silksong_unreachable_abstract_names', ()):
            return False_().resolve(world)
        description = getattr(world, '_tracker_tricks', {}).get(self.name)
        if description is not None:
            return self.Resolved(native_region_name(self.name), description,
                                 player=world.player, caching_enabled=False)
        return CanReachRegion(native_region_name(self.name)).resolve(world)

    class Resolved(Rule.Resolved):
        name: str
        description: str
        force_recalculate = True

        def _evaluate(self, state):
            return state.can_reach_region(self.name, self.player)

        def region_dependencies(self):
            return {self.name: {id(self)}}

        def explain_json(self, state=None):
            color = 'yellow' if state is None or self(state) else 'salmon'
            return [{'type': 'color', 'color': color, 'text': self.description}]


@dataclasses.dataclass()
class RequiredLocationRule(Rule, game=GAME_NAME):
    name: str
    compile_options: tuple

    def __post_init__(self):
        super().__post_init__()
        self.compile_options = tuple((name, frozenset(value) if name == 'abstract_requirement_names'
                                      else tuple(value) if isinstance(value, list) else value)
                                     for name, value in self.compile_options)

    def to_dict(self):
        result = super().to_dict()
        result['args']['compile_options'] = tuple((name, sorted(value) if isinstance(value, frozenset) else value)
                                                 for name, value in self.compile_options)
        return result

    def _instantiate(self, world):
        from .progression_shuffle import world_location_requirements
        return _or_rules(
            _compile_requirement(rule, **dict(self.compile_options))
            for rule in world_location_requirements(world, self.name)
        ).resolve(world)


@dataclasses.dataclass
class GuideRule(Rule, game=GAME_NAME):
    child: Rule
    guides: tuple[tuple[str, str], ...]

    def _instantiate(self, world):
        child = self.child.resolve(world)
        if child.always_false:
            return child
        return self.Resolved(child, self.guides, player=world.player,
                             caching_enabled=getattr(world, 'rule_caching_enabled', False))

    class Resolved(Rule.Resolved):
        child: Rule.Resolved
        guides: tuple[tuple[str, str], ...]

        def __post_init__(self):
            object.__setattr__(self, 'force_recalculate', self.child.force_recalculate)
            super().__post_init__()

        def _evaluate(self, state):
            return self.child(state)

        def item_dependencies(self):
            return {name: rules | {id(self)} for name, rules in self.child.item_dependencies().items()}

        def region_dependencies(self):
            return {name: rules | {id(self)} for name, rules in self.child.region_dependencies().items()}

        def location_dependencies(self):
            return {name: rules | {id(self)} for name, rules in self.child.location_dependencies().items()}

        def entrance_dependencies(self):
            return {name: rules | {id(self)} for name, rules in self.child.entrance_dependencies().items()}

        def explain_json(self, state=None):
            return self.child.explain_json(state) + [
                {'type': 'text', 'text': f'\n    Video: {name} — {link}'}
                for name, link in self.guides]

        def explain_str(self, state=None):
            return self.child.explain_str(state) + ''.join(
                f'\n    Video: {name} — {link}' for name, link in self.guides)

        def __str__(self):
            return self.explain_str()


@dataclasses.dataclass()
class AbstractRequirementRule(Rule, game=GAME_NAME):
    """Evaluate one named node in Silksong's cyclic route graph.

    The route graph is solved as a least fixed point by requirements.py. Item
    and count gates outside that graph remain ordinary RuleBuilder leaves, so
    explanations show those requirements directly instead of hiding an entire
    location behind one callable.
    """

    requirement_name: str = ""
    split_dash_and_sprint: bool = False
    allow_bellways_before_bell_beast: bool = False
    skips_tier: int = 0
    randomized_crest_slots_enabled: bool = True
    starting_location: str = STARTING_LOCATION_VANILLA
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK
    scuttlebrace_logic_enabled: bool = True
    randomize_ledge_grab: bool = False
    randomize_swim: bool = False
    pollip_heart_count: int = 0
    proficient_combat: int = 0
    platforming_capability: int = 0
    directional_abilities: tuple[str, ...] = ()
    damage_boost_tier: int = 0
    flea_brew_jump_logic: bool = False
    sharpdart_logic: bool = True
    red_tool_stall_tier: int = 0
    smart_tool_usage_tier: int = 0
    smart_skill_usage_tier: int = 0
    silk_skill_stall_tier: int = 0
    shaman_scuttle_slide_tier: int = 0
    voltvessel_water_pogo_tier: int = 0
    silk_soar_cancel_tier: int = 0
    crest_pogo_tier: int = 0
    naked_pogo_tier: int = 0
    needle_strike_tier: int = 0
    enemy_pogo_tier: int = 0
    drill_crystal_pogo_tier: int = 0
    heal_stall_tier: int = 0
    hazard_respawn_tier: int = 0
    scuttlebrace_tier: int = 0
    bell_shrine_sanity: bool = False
    steel_soul: bool = False
    steel_soul_sites: tuple[str, ...] = ()
    silk_and_soul_points: int = 17
    silk_heart_logic: bool = False

    def __post_init__(self) -> None:
        super().__post_init__()
        self.steel_soul_sites = tuple(self.steel_soul_sites)
        self.directional_abilities = tuple(self.directional_abilities)

    def _instantiate(self, world: World) -> Rule.Resolved:
        return self.Resolved(
            self.requirement_name,
            self.split_dash_and_sprint,
            self.allow_bellways_before_bell_beast,
            self.skips_tier,
            self.randomized_crest_slots_enabled,
            self.starting_location,
            self.trails_end_requirement,
            self.scuttlebrace_logic_enabled,
            self.randomize_ledge_grab,
            self.randomize_swim,
            self.pollip_heart_count,
            self.proficient_combat,
            self.platforming_capability,
            self.directional_abilities,
            self.damage_boost_tier,
            self.flea_brew_jump_logic,
            self.sharpdart_logic,
            self.red_tool_stall_tier,
            self.smart_tool_usage_tier,
            self.smart_skill_usage_tier,
            self.silk_skill_stall_tier,
            self.shaman_scuttle_slide_tier,
            self.voltvessel_water_pogo_tier,
            self.silk_soar_cancel_tier,
            self.crest_pogo_tier,
            self.naked_pogo_tier,
            self.needle_strike_tier,
            self.enemy_pogo_tier,
            self.drill_crystal_pogo_tier,
            self.heal_stall_tier,
            self.hazard_respawn_tier,
            self.scuttlebrace_tier,
            self.bell_shrine_sanity,
            self.steel_soul,
            self.steel_soul_sites,
            self.silk_and_soul_points,
            self.silk_heart_logic,
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    class Resolved(Rule.Resolved):
        force_recalculate = True
        requirement_name: str
        split_dash_and_sprint: bool
        allow_bellways_before_bell_beast: bool
        skips_tier: int
        randomized_crest_slots_enabled: bool
        starting_location: str
        trails_end_requirement: str
        scuttlebrace_logic_enabled: bool
        randomize_ledge_grab: bool
        randomize_swim: bool
        pollip_heart_count: int
        proficient_combat: int
        platforming_capability: int
        directional_abilities: tuple[str, ...]
        damage_boost_tier: int
        flea_brew_jump_logic: bool
        sharpdart_logic: bool
        red_tool_stall_tier: int
        smart_tool_usage_tier: int
        smart_skill_usage_tier: int
        silk_skill_stall_tier: int
        shaman_scuttle_slide_tier: int
        voltvessel_water_pogo_tier: int
        silk_soar_cancel_tier: int
        crest_pogo_tier: int
        naked_pogo_tier: int
        needle_strike_tier: int
        enemy_pogo_tier: int
        drill_crystal_pogo_tier: int
        heal_stall_tier: int
        hazard_respawn_tier: int
        scuttlebrace_tier: int
        bell_shrine_sanity: bool
        steel_soul: bool
        steel_soul_sites: tuple[str, ...]
        silk_and_soul_points: int
        silk_heart_logic: bool

        def _evaluate(self, state: CollectionState) -> bool:
            return _has_named_requirement(
                self.requirement_name,
                state,
                self.player,
                split_dash_and_sprint=self.split_dash_and_sprint,
                allow_bellways_before_bell_beast=(
                    self.allow_bellways_before_bell_beast
                ),
                skips_tier=self.skips_tier,
                randomized_crest_slots_enabled=(
                    self.randomized_crest_slots_enabled
                ),
                starting_location=self.starting_location,
                trails_end_requirement=self.trails_end_requirement,
                scuttlebrace_logic_enabled=(
                    self.scuttlebrace_logic_enabled
                ),
                randomize_ledge_grab=self.randomize_ledge_grab,
                randomize_swim=self.randomize_swim,
                pollip_heart_count=self.pollip_heart_count,
                proficient_combat=self.proficient_combat,
                platforming_capability=self.platforming_capability,
                directional_abilities=self.directional_abilities,
                damage_boost_tier=self.damage_boost_tier,
                flea_brew_jump_logic=self.flea_brew_jump_logic,
                sharpdart_logic=self.sharpdart_logic,
                red_tool_stall_tier=self.red_tool_stall_tier,
                smart_tool_usage_tier=self.smart_tool_usage_tier,
                smart_skill_usage_tier=self.smart_skill_usage_tier,
                silk_skill_stall_tier=self.silk_skill_stall_tier,
                shaman_scuttle_slide_tier=self.shaman_scuttle_slide_tier,
                voltvessel_water_pogo_tier=self.voltvessel_water_pogo_tier,
                silk_soar_cancel_tier=self.silk_soar_cancel_tier,
                crest_pogo_tier=self.crest_pogo_tier,
                naked_pogo_tier=self.naked_pogo_tier,
                needle_strike_tier=self.needle_strike_tier,
                enemy_pogo_tier=self.enemy_pogo_tier,
                drill_crystal_pogo_tier=self.drill_crystal_pogo_tier,
                heal_stall_tier=self.heal_stall_tier,
                hazard_respawn_tier=self.hazard_respawn_tier,
                scuttlebrace_tier=self.scuttlebrace_tier,
                bell_shrine_sanity=self.bell_shrine_sanity,
                steel_soul=self.steel_soul,
                steel_soul_sites=self.steel_soul_sites,
                silk_and_soul_points=self.silk_and_soul_points,
                silk_heart_logic=self.silk_heart_logic,
            )

        def item_dependencies(self) -> dict[str, set[int]]:
            return {
                item_name: {id(self)}
                for item_name in get_logic_item_references()
            }

        def explain_json(
            self,
            state: CollectionState | None = None,
        ) -> list[JSONMessagePart]:
            if state is None:
                prefix = "Can satisfy "
                color = "yellow"
            elif self(state):
                prefix = "Satisfied "
                color = "green"
            else:
                prefix = "Cannot satisfy "
                color = "salmon"
            return [
                {"type": "text", "text": prefix},
                {
                    "type": "color",
                    "color": color,
                    "text": native_region_name(self.requirement_name),
                },
            ]

        def explain_str(self, state: CollectionState | None = None) -> str:
            if state is None:
                return str(self)
            prefix = "Satisfied" if self(state) else "Cannot satisfy"
            return f"{prefix} {native_region_name(self.requirement_name)}"

        def __str__(self) -> str:
            return f"Can satisfy {native_region_name(self.requirement_name)}"


NativeSourceInventoryKey = tuple[
    int,
    frozenset[tuple[str, int]],
    bool,
]
NativeSourceMemoKey = tuple[int, NativeSourceInventoryKey, int | None]


def sweep_native_pool(base_state, itempool=(), locations=None):
    state = base_state.copy()
    for item in itempool:
        state.collect(item, True)
    sweep_native_sources(state, locations if locations is not None else state.multiworld.get_filled_locations())
    return state


def sweep_native_sources(state, locations):
    pending = [location for location in locations
               if location not in state.advancements
               and location.item is not None and location.item.advancement]
    while pending:
        reachable = []
        for location in pending:
            rule = location.access_rule
            if isinstance(rule, NativeSourceRule.Resolved):
                accessible = (
                    location.parent_region.can_reach(state)
                    and (rule.anchor_requirement_name is None or state.can_reach_region(
                        native_region_name(rule.anchor_requirement_name), rule.player))
                    and rule.child(state)
                )
            else:
                accessible = location.can_reach(state)
            if accessible:
                reachable.append(location)
        if not reachable:
            order = getattr(state.multiworld, "_native_sweep_order", None)
            if order is None:
                order = state.multiworld._native_sweep_order = {}
            for location in sorted(pending, key=lambda loc: order.get(loc, len(order))):
                if location.can_reach(state):
                    reachable.append(location)
                    order.setdefault(location, len(order))
                    break
            if not reachable:
                break
        for location in reachable:
            state.advancements.add(location)
            state.collect(location.item, True, location)
        pending = [location for location in pending if location not in state.advancements]


def _enable_native_source_memo(multiworld, players: frozenset[int] | None = None) -> None:
    from .rules import uses_crest_slot_locket_logic

    slot_players = frozenset(
        player for player in (players or ())
        if multiworld.worlds[player].options.accessibility == "minimal"
        and uses_crest_slot_locket_logic(multiworld.worlds[player])
    )
    setattr(
        multiworld,
        "_silksong_native_source_memo",
        {
            "inventory_keys": {},
            "results": {},
            "slot_players": slot_players,
            **({"players": players} if players is not None else {}),
        },
    )


def _invalidate_native_source_player(multiworld, player: int) -> None:
    memo = getattr(multiworld, "_silksong_native_source_memo", None)
    if memo is None:
        return
    memo["results"] = {key: value for key, value in memo["results"].items() if key[1][0] != player}
    for name in ("inventory_keys", "inventory_counts", "reachable_bounds", "unreachable_bounds"):
        if name in memo:
            memo[name] = {key: value for key, value in memo[name].items() if key[0] != player}


def _lookup_native_source_memo(
    rule: Rule.Resolved,
    state: CollectionState,
) -> tuple[
    dict[NativeSourceMemoKey, bool],
    NativeSourceMemoKey,
    bool | None,
] | None:
    memo = getattr(
        state.multiworld,
        "_silksong_native_source_memo",
        None,
    )
    if memo is None or ("players" in memo and rule.player not in memo["players"]):
        return None
    if "players" in memo and max(len(memo["results"]), len(memo["inventory_keys"])) >= 16384:
        memo.update(inventory_keys={}, results={}, inventory_counts={})

    snapshots = getattr(state, "_silksong_native_inventory_keys", None)
    if snapshots is None:
        snapshots = state._silksong_native_inventory_keys = {}
    inventory = state.prog_items[rule.player]
    snapshot = snapshots.get(rule.player)
    if snapshot is None or inventory != snapshot[0]:
        snapshot = (dict(inventory), frozenset(inventory.items()))
        snapshots[rule.player] = snapshot

    inventory_key: NativeSourceInventoryKey = (
        rule.player,
        snapshot[1],
        state.allow_partial_entrances,
    )
    canonical_inventory_key = memo["inventory_keys"].setdefault(
        inventory_key,
        inventory_key,
    )
    budget = None
    if rule.player in memo["slot_players"]:
        from .rules import get_crest_slot_memory_locket_count

        budget = get_crest_slot_memory_locket_count(state.multiworld.worlds[rule.player])
    key: NativeSourceMemoKey = (id(rule), canonical_inventory_key, budget)
    results = memo["results"]
    cached = results.get(key)
    if cached is None and "players" in memo:
        bound_key = (rule.player, id(rule), budget, state.allow_partial_entrances)
        lower = memo.get("reachable_bounds", {}).get(bound_key)
        if lower is not None and all(
            state.prog_items[rule.player].get(name, 0) >= count for name, count in lower.items()
        ):
            results[key] = True
            return results, key, True
        bound = memo.get("unreachable_bounds", {}).get(bound_key)
        if bound is not None and all(
            count <= bound.get(name, 0) for name, count in state.prog_items[rule.player].items()
        ):
            results[key] = False
            cached = False
    return results, key, cached


def _remember_native_source_result(state, memo_entry, result):
    results, key, _ = memo_entry
    results[key] = result
    memo = state.multiworld._silksong_native_source_memo
    if "players" in memo and memo["results"] is results:
        inventory = memo.setdefault("inventory_counts", {}).setdefault(key[1], dict(key[1][1]))
        bound_key = (key[1][0], key[0], key[2], key[1][2])
        bounds = "reachable_bounds" if result else "unreachable_bounds"
        memo.setdefault(bounds, {})[bound_key] = inventory


@lru_cache(maxsize=1)
def _native_source_item_references():
    from .items import CREST_BIND_ITEMS
    return get_logic_item_references() | frozenset(('Bind', *CREST_BIND_ITEMS))


def _native_item_requirement(rule):
    if type(rule) in {
        Has.Resolved, HasAll.Resolved, HasAny.Resolved, HasAllCounts.Resolved,
        HasAnyCount.Resolved, HasFromList.Resolved, HasFromListUnique.Resolved,
        HasGroup.Resolved, HasGroupUnique.Resolved, False_.Resolved,
    }:
        return rule
    if type(rule) is And.Resolved:
        children = tuple(child for entry in rule.children
                         if (child := _native_item_requirement(entry)) is not None)
        return And.Resolved(children, player=rule.player) if children else None
    if type(rule) is Or.Resolved:
        children = tuple(_native_item_requirement(entry) for entry in rule.children)
        return None if any(child is None for child in children) else Or.Resolved(children, player=rule.player)
    return None


def register_native_item_rules(world, rule):
    from .silk_supply import SilkSupplyRule

    if not hasattr(world, '_native_item_rules'):
        world._native_item_rules = defaultdict(set)
        world._native_opaque_items = set()
        world._native_registered_rules = set()
        world._native_item_rules['Progressive Silkheart'].update(
            Has('Progressive Silkheart', count).resolve(world) for count in range(1, 4))
    if rule in world._native_registered_rules:
        return
    world._native_registered_rules.add(rule)
    if isinstance(rule, NativeSourceRule.Resolved):
        register_native_item_rules(world, rule.child)
    elif isinstance(rule, NestedRule.Resolved) and type(rule) in (And.Resolved, Or.Resolved):
        for child in rule.children:
            register_native_item_rules(world, child)
    elif isinstance(rule, SilkSupplyRule.Resolved):
        return
    else:
        known = type(rule) in {
            Has.Resolved, HasAll.Resolved, HasAny.Resolved, HasAllCounts.Resolved,
            HasAnyCount.Resolved, HasFromList.Resolved, HasFromListUnique.Resolved,
            HasGroup.Resolved, HasGroupUnique.Resolved,
        }
        for name in rule.item_dependencies():
            if known and rule.player == world.player:
                world._native_item_rules[name].add(rule)
            else:
                world._native_opaque_items.add(name)


def native_reward_changes_logic(rule, state):
    world = state.multiworld.worlds[rule.player]
    if not hasattr(world, '_native_item_rules'):
        return True
    register_native_item_rules(world, rule.child)
    name = world.collect_item(state, rule.assumed_item)
    if name in world._native_opaque_items:
        return True
    predicates = tuple(predicate for predicate in world._native_item_rules.get(name, ())
                       if not predicate._evaluate(state))
    if not predicates or name is None:
        return False
    assumed = copy(state)
    assumed.prog_items = state.prog_items.copy()
    assumed.prog_items[rule.player] = state.prog_items[rule.player].copy()
    assumed.prog_items[rule.player][name] += 1
    return any(predicate._evaluate(assumed) for predicate in predicates)


@dataclasses.dataclass()
class NativeSourceRule(Rule, game=GAME_NAME):
    """Check a vanilla pickup using the inventory already collected."""

    location_name: str = ""
    reward_name: str = ""
    split_dash_and_sprint: bool = False
    allow_bellways_before_bell_beast: bool = False
    skips_tier: int = 0
    randomized_crest_slots_enabled: bool = True
    starting_location: str = STARTING_LOCATION_VANILLA
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK
    scuttlebrace_logic_enabled: bool = True
    pollip_heart_count: int = 0
    anchor_requirement_name: str | None = None
    randomize_ledge_grab: bool = False
    randomize_swim: bool = False
    proficient_combat: int = 0
    platforming_capability: int = 0
    directional_abilities: tuple[str, ...] = ()
    damage_boost_tier: int = 0
    flea_brew_jump_logic: bool = False
    sharpdart_logic: bool = True
    red_tool_stall_tier: int = 0
    smart_tool_usage_tier: int = 0
    smart_skill_usage_tier: int = 0
    silk_skill_stall_tier: int = 0
    shaman_scuttle_slide_tier: int = 0
    voltvessel_water_pogo_tier: int = 0
    silk_soar_cancel_tier: int = 0
    crest_pogo_tier: int = 0
    naked_pogo_tier: int = 0
    needle_strike_tier: int = 0
    enemy_pogo_tier: int = 0
    drill_crystal_pogo_tier: int = 0
    heal_stall_tier: int = 0
    hazard_respawn_tier: int = 0
    scuttlebrace_tier: int = 0
    bell_shrine_sanity: bool = False
    steel_soul: bool = False
    steel_soul_sites: tuple[str, ...] = ()
    silk_and_soul_points: int = 17
    silk_heart_logic: bool = False

    def __post_init__(self) -> None:
        super().__post_init__()
        self.steel_soul_sites = tuple(self.steel_soul_sites)
        self.directional_abilities = tuple(self.directional_abilities)

    def _instantiate(self, world: World) -> Rule.Resolved:
        from .bind import stall_rules
        child_rule = build_requirements_rule(
            stall_rules(world, get_location_requirements(
                self.location_name, pollip_heart_count=self.pollip_heart_count)),
            extra_abstract_requirement_names=world._silksong_native_abstract_names,
            split_dash_and_sprint=self.split_dash_and_sprint,
            allow_bellways_before_bell_beast=(
                self.allow_bellways_before_bell_beast
            ),
            skips_tier=self.skips_tier,
            randomized_crest_slots_enabled=(
                self.randomized_crest_slots_enabled
            ),
            starting_location=self.starting_location,
            trails_end_requirement=self.trails_end_requirement,
            scuttlebrace_logic_enabled=self.scuttlebrace_logic_enabled,
            pollip_heart_count=self.pollip_heart_count,
            native_abstract_regions=True,
            anchor_requirement_name=self.anchor_requirement_name,
            randomize_ledge_grab=self.randomize_ledge_grab,
            randomize_swim=self.randomize_swim,
            proficient_combat=self.proficient_combat,
            platforming_capability=self.platforming_capability,
            directional_abilities=self.directional_abilities,
            damage_boost_tier=self.damage_boost_tier,
            flea_brew_jump_logic=self.flea_brew_jump_logic,
            sharpdart_logic=self.sharpdart_logic,
            red_tool_stall_tier=self.red_tool_stall_tier,
            smart_tool_usage_tier=self.smart_tool_usage_tier,
            smart_skill_usage_tier=self.smart_skill_usage_tier,
            silk_skill_stall_tier=self.silk_skill_stall_tier,
            shaman_scuttle_slide_tier=self.shaman_scuttle_slide_tier,
            voltvessel_water_pogo_tier=self.voltvessel_water_pogo_tier,
            silk_soar_cancel_tier=self.silk_soar_cancel_tier,
            crest_pogo_tier=self.crest_pogo_tier,
            naked_pogo_tier=self.naked_pogo_tier,
            needle_strike_tier=self.needle_strike_tier,
            enemy_pogo_tier=self.enemy_pogo_tier,
            drill_crystal_pogo_tier=self.drill_crystal_pogo_tier,
            heal_stall_tier=self.heal_stall_tier,
            hazard_respawn_tier=self.hazard_respawn_tier,
            scuttlebrace_tier=self.scuttlebrace_tier,
            bell_shrine_sanity=self.bell_shrine_sanity,
            steel_soul=self.steel_soul,
            steel_soul_sites=self.steel_soul_sites,
            silk_and_soul_points=self.silk_and_soul_points,
            silk_heart_logic=self.silk_heart_logic,
        )
        return self.Resolved(
            self.location_name,
            self.reward_name,
            self.anchor_requirement_name,
            child_rule.resolve(world),
            world.create_item(self.reward_name),
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    class Resolved(Rule.Resolved):
        force_recalculate = True
        location_name: str
        reward_name: str
        anchor_requirement_name: str | None
        child: Rule.Resolved
        assumed_item: Item
        _item_rule: Rule.Resolved | None = dataclasses.field(init=False, repr=False)

        def __post_init__(self) -> None:
            object.__setattr__(
                self,
                "force_recalculate",
                self.force_recalculate or self.child.force_recalculate,
            )
            super().__post_init__()
            object.__setattr__(self, "_item_rule", _native_item_requirement(self.child))

        def _evaluate(self, state: CollectionState) -> bool:
            return (
                (self.anchor_requirement_name is None
                 or state.can_reach_region(
                     native_region_name(self.anchor_requirement_name), self.player))
                and self.child(state)
            )

        def item_dependencies(self) -> dict[str, set[int]]:
            dependencies = {name: {id(self)} for name in _native_source_item_references()}
            for name, rules in self.child.item_dependencies().items():
                dependencies.setdefault(name, set()).update(rules)
            return dependencies

        def region_dependencies(self) -> dict[str, set[int]]:
            dependencies = self.child.region_dependencies()
            if self.anchor_requirement_name is not None:
                name = native_region_name(self.anchor_requirement_name)
                dependencies.setdefault(name, set()).add(id(self))
            return dependencies

        def location_dependencies(self) -> dict[str, set[int]]:
            return self.child.location_dependencies()

        def entrance_dependencies(self) -> dict[str, set[int]]:
            return self.child.entrance_dependencies()

        def explain_json(
            self,
            state: CollectionState | None = None,
        ) -> list[JSONMessagePart]:
            if state is None:
                color = "yellow"
                prefix = "Can reach native source "
            elif self(state):
                color = "green"
                prefix = "Reached native source "
            else:
                color = "salmon"
                prefix = "Cannot reach native source "
            return [
                {"type": "text", "text": prefix},
                {
                    "type": "color",
                    "color": color,
                    "text": self.location_name,
                },
            ]

        def explain_str(self, state: CollectionState | None = None) -> str:
            if state is None:
                prefix = "Can reach"
            else:
                prefix = "Reached" if self(state) else "Cannot reach"
            return f"{prefix} native source {self.location_name}"

        def __str__(self) -> str:
            return f"Can reach native source {self.location_name}"


@dataclasses.dataclass()
class CrestSlotMemoryLocketRule(Rule, game=GAME_NAME):
    """Require the world's frozen randomized Crest Slot Locket budget."""

    def _instantiate(self, world: World) -> Rule.Resolved:
        return self.Resolved(
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    class Resolved(Rule.Resolved):
        force_recalculate = True

        def _required_count(self, state: CollectionState) -> int:
            from .rules import get_crest_slot_memory_locket_count

            world = state.multiworld.worlds[self.player]
            return get_crest_slot_memory_locket_count(world)

        def _evaluate(self, state: CollectionState) -> bool:
            return state.count(
                MEMORY_LOCKET_ITEM,
                self.player,
            ) >= self._required_count(state)

        def item_dependencies(self) -> dict[str, set[int]]:
            return {MEMORY_LOCKET_ITEM: {id(self)}}

        def explain_json(
            self,
            state: CollectionState | None = None,
        ) -> list[JSONMessagePart]:
            if state is None:
                return [
                    {"type": "text", "text": "Has the required "},
                    {
                        "type": "item_name",
                        "flags": 0b001,
                        "text": MEMORY_LOCKET_ITEM,
                        "player": self.player,
                    },
                    {"type": "text", "text": " count for Crest Slots"},
                ]
            required = self._required_count(state)
            found = state.count(MEMORY_LOCKET_ITEM, self.player)
            color = "green" if found >= required else "salmon"
            return [
                {"type": "text", "text": "Has "},
                {
                    "type": "color",
                    "color": color,
                    "text": f"{found}/{required}",
                },
                {"type": "text", "text": f" {MEMORY_LOCKET_ITEM}"},
            ]

        def explain_str(self, state: CollectionState | None = None) -> str:
            if state is None:
                return str(self)
            required = self._required_count(state)
            found = state.count(MEMORY_LOCKET_ITEM, self.player)
            return f"Has {found}/{required} {MEMORY_LOCKET_ITEM}"

        def __str__(self) -> str:
            return f"Has the required {MEMORY_LOCKET_ITEM} count for Crest Slots"


def _and_rules(rules: Iterable[Rule]) -> Rule:
    children = tuple(rules)
    if not children:
        return True_()
    if len(children) == 1:
        return children[0]
    return And(*children)


def _or_rules(rules: Iterable[Rule]) -> Rule:
    children = tuple(rules)
    if not children:
        return False_()
    if len(children) == 1:
        return children[0]
    return Or(*children)


def _compile_item_count(count_requirement: ItemCountRequirement) -> Rule:
    item_names = tuple(
        clean_item_display_name(item_name)
        for item_name in count_requirement.item_names
    )
    if len(item_names) == 1:
        return Has(item_names[0], count_requirement.minimum)
    return HasFromList(*item_names, count=count_requirement.minimum)


def _compile_named_requirement(
    requirement_name: str,
    *,
    abstract_requirement_names: frozenset[str],
    split_dash_and_sprint: bool,
    allow_bellways_before_bell_beast: bool,
    skips_tier: int,
    randomized_crest_slots_enabled: bool,
    starting_location: str,
    trails_end_requirement: str,
    scuttlebrace_logic_enabled: bool,
    randomize_ledge_grab: bool,
    randomize_swim: bool,
    pollip_heart_count: int,
    native_abstract_regions: bool = False,
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    silk_heart_logic: bool = False,
) -> Rule:
    if (
        not scuttlebrace_logic_enabled
        and requirement_name == USABLE_SCUTTLEBRACE_REQUIREMENT
    ):
        return NativeRegionRule(requirement_name, tracker_only=True) if native_abstract_regions else False_()
    def abstract_rule(name):
        if native_abstract_regions:
            return NativeRegionRule(name)
        return AbstractRequirementRule(
            requirement_name=name,
            split_dash_and_sprint=split_dash_and_sprint,
            allow_bellways_before_bell_beast=(
                allow_bellways_before_bell_beast
            ),
            skips_tier=skips_tier,
            randomized_crest_slots_enabled=(
                randomized_crest_slots_enabled
            ),
            starting_location=starting_location,
            trails_end_requirement=trails_end_requirement,
            scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
            randomize_ledge_grab=randomize_ledge_grab,
            randomize_swim=randomize_swim,
            pollip_heart_count=pollip_heart_count,
            proficient_combat=proficient_combat,
            platforming_capability=platforming_capability,
            directional_abilities=directional_abilities,
            damage_boost_tier=damage_boost_tier,
            flea_brew_jump_logic=flea_brew_jump_logic,
            sharpdart_logic=sharpdart_logic,
            red_tool_stall_tier=red_tool_stall_tier,
            smart_tool_usage_tier=smart_tool_usage_tier,
            smart_skill_usage_tier=smart_skill_usage_tier,
            silk_skill_stall_tier=silk_skill_stall_tier,
            shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
            voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
            silk_soar_cancel_tier=silk_soar_cancel_tier,
            crest_pogo_tier=crest_pogo_tier,
            naked_pogo_tier=naked_pogo_tier,
            needle_strike_tier=needle_strike_tier,
            enemy_pogo_tier=enemy_pogo_tier,
            drill_crystal_pogo_tier=drill_crystal_pogo_tier,
            heal_stall_tier=heal_stall_tier,
            hazard_respawn_tier=hazard_respawn_tier,
            scuttlebrace_tier=scuttlebrace_tier,
            bell_shrine_sanity=bell_shrine_sanity,
            steel_soul=steel_soul,
            steel_soul_sites=steel_soul_sites,
            silk_and_soul_points=silk_and_soul_points,
            silk_heart_logic=silk_heart_logic,
        )

    if requirement_name in abstract_requirement_names:
        return abstract_rule(requirement_name)

    item_name = clean_item_display_name(requirement_name)
    if split_dash_and_sprint and item_name == SWIFT_STEP_ITEM:
        return Has(PROGRESSIVE_SWIFT_STEP_ITEM, 2)

    dependencies = get_logic_item_dependencies(
        split_dash_and_sprint,
        silk_heart_logic=silk_heart_logic,
    ).get(item_name, ())
    item_rules: list[Rule] = [Has(item_name)]
    if item_name in CLOAK_REQUIRED_SKILL_ITEMS:
        item_rules.append(HasAny(*sorted(CREST_ITEMS)))
    for dependency_name in sorted(set(dependencies)):
        item_rules.append(
            abstract_rule(dependency_name) if dependency_name in abstract_requirement_names else Has(
                clean_item_display_name(dependency_name),
                dependencies.count(dependency_name),
            )
        )
    return _and_rules(item_rules)


def _compile_requirement(
    requirement: LocationRequirement,
    *,
    abstract_requirement_names: frozenset[str],
    split_dash_and_sprint: bool,
    allow_bellways_before_bell_beast: bool,
    skips_tier: int,
    randomized_crest_slots_enabled: bool,
    starting_location: str,
    trails_end_requirement: str,
    scuttlebrace_logic_enabled: bool,
    randomize_ledge_grab: bool,
    randomize_swim: bool,
    pollip_heart_count: int,
    native_abstract_regions: bool = False,
    anchor_requirement_name: str | None = None,
    required_location_stack: tuple[str, ...] = (),
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    silk_heart_logic: bool = False,
) -> Rule:
    from .directional_abilities import split_requirement_counts
    requirement, = split_requirement_counts((requirement,), directional_abilities)
    if requirement.minimum_skip_tier > skips_tier:
        return False_()

    def compile_named(name: str) -> Rule:
        return _compile_named_requirement(
            name,
            abstract_requirement_names=abstract_requirement_names,
            split_dash_and_sprint=split_dash_and_sprint,
            allow_bellways_before_bell_beast=(
                allow_bellways_before_bell_beast
            ),
            skips_tier=skips_tier,
            randomized_crest_slots_enabled=(
                randomized_crest_slots_enabled
            ),
            starting_location=starting_location,
            trails_end_requirement=trails_end_requirement,
            scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
            randomize_ledge_grab=randomize_ledge_grab,
            randomize_swim=randomize_swim,
            pollip_heart_count=pollip_heart_count,
            native_abstract_regions=native_abstract_regions,
            proficient_combat=proficient_combat,
            platforming_capability=platforming_capability,
            directional_abilities=directional_abilities,
            damage_boost_tier=damage_boost_tier,
            flea_brew_jump_logic=flea_brew_jump_logic,
            sharpdart_logic=sharpdart_logic,
            red_tool_stall_tier=red_tool_stall_tier,
            smart_tool_usage_tier=smart_tool_usage_tier,
            smart_skill_usage_tier=smart_skill_usage_tier,
            silk_skill_stall_tier=silk_skill_stall_tier,
            shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
            voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
            silk_soar_cancel_tier=silk_soar_cancel_tier,
            crest_pogo_tier=crest_pogo_tier,
            naked_pogo_tier=naked_pogo_tier,
            needle_strike_tier=needle_strike_tier,
            enemy_pogo_tier=enemy_pogo_tier,
            drill_crystal_pogo_tier=drill_crystal_pogo_tier,
            heal_stall_tier=heal_stall_tier,
            hazard_respawn_tier=hazard_respawn_tier,
            scuttlebrace_tier=scuttlebrace_tier,
            bell_shrine_sanity=bell_shrine_sanity,
            steel_soul=steel_soul,
            steel_soul_sites=steel_soul_sites,
            silk_and_soul_points=silk_and_soul_points,
            silk_heart_logic=silk_heart_logic,
        )

    def compile_required_location(location_name: str) -> Rule:
        canonical_name = canonicalize_location_name(location_name)
        if is_logic_unknown_location(canonical_name):
            return False_()
        if not native_abstract_regions:
            return CanReachLocation(location_name)
        if canonical_name in required_location_stack:
            return False_()
        if not REQUIREMENTS.get(canonical_name):
            return False_()
        next_stack = (*required_location_stack, canonical_name)
        return RequiredLocationRule(canonical_name, tuple(dict(
                abstract_requirement_names=abstract_requirement_names,
                split_dash_and_sprint=split_dash_and_sprint,
                allow_bellways_before_bell_beast=(
                    allow_bellways_before_bell_beast
                ),
                skips_tier=skips_tier,
                randomized_crest_slots_enabled=(
                    randomized_crest_slots_enabled
                ),
                starting_location=starting_location,
                trails_end_requirement=trails_end_requirement,
                scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
                randomize_ledge_grab=randomize_ledge_grab,
                randomize_swim=randomize_swim,
                pollip_heart_count=pollip_heart_count,
                native_abstract_regions=True,
                required_location_stack=next_stack,
                proficient_combat=proficient_combat,
                platforming_capability=platforming_capability,
                directional_abilities=directional_abilities,
                damage_boost_tier=damage_boost_tier,
                flea_brew_jump_logic=flea_brew_jump_logic,
                sharpdart_logic=sharpdart_logic,
                red_tool_stall_tier=red_tool_stall_tier,
                smart_tool_usage_tier=smart_tool_usage_tier,
                smart_skill_usage_tier=smart_skill_usage_tier,
                silk_skill_stall_tier=silk_skill_stall_tier,
                shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
                voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
                silk_soar_cancel_tier=silk_soar_cancel_tier,
                crest_pogo_tier=crest_pogo_tier,
                naked_pogo_tier=naked_pogo_tier,
                needle_strike_tier=needle_strike_tier,
                enemy_pogo_tier=enemy_pogo_tier,
                drill_crystal_pogo_tier=drill_crystal_pogo_tier,
                heal_stall_tier=heal_stall_tier,
                hazard_respawn_tier=hazard_respawn_tier,
                scuttlebrace_tier=scuttlebrace_tier,
                bell_shrine_sanity=bell_shrine_sanity,
                steel_soul=steel_soul,
                steel_soul_sites=steel_soul_sites,
                silk_and_soul_points=silk_and_soul_points,
                silk_heart_logic=silk_heart_logic,
            ).items()))

    if anchor_requirement_name in requirement.all_of:
        requirement = dataclasses.replace(
            requirement,
            all_of=tuple(
                name
                for name in requirement.all_of
                if name != anchor_requirement_name
            ),
        )

    rules: list[Rule] = []
    if requirement.require_any_crest:
        rules.append(HasAny(*sorted(CREST_ITEMS)))
    if requirement.require_silk_spear:
        rules.extend(
            (
                Has("Silkspear"),
                HasAny(*sorted(NON_ARCHITECT_CREST_ITEMS)),
            )
        )
    rules.extend(compile_named(name) for name in requirement.all_of)
    if requirement.any_of or requirement.minimum_any_of != 1:
        rules.append(
            _or_rules(compile_named(name) for name in requirement.any_of)
            if requirement.minimum_any_of == 1 else
            AtLeast(requirement.minimum_any_of, *(compile_named(name) for name in dict.fromkeys(requirement.any_of)))
        )
    rules.extend(
        _compile_item_count(count_requirement)
        for count_requirement in requirement.item_counts
    )
    rules.extend(
        compile_required_location(location_name)
        for location_name in requirement.required_locations
    )
    result = _and_rules(rules)
    return GuideRule(result, requirement.guides) if requirement.guides else result


@lru_cache(maxsize=32)
def _abstract_names(revision, *args, **kwargs):
    return frozenset(get_abstract_requirements(*args, **kwargs))


@lru_cache(maxsize=32)
def _combined_names(base, extra):
    return base | extra


def _factor_requirement_rules(requirements, compile_rule, depth=0):
    if len(requirements) < 2 or depth == 16 or any(rule.guides for rule in requirements):
        return _or_rules(compile_rule(rule) for rule in requirements)
    occurrences = {}
    for index, rule in enumerate(requirements):
        for name in dict.fromkeys(rule.all_of):
            occurrences.setdefault(name, []).append(index)
    group = max(occurrences.values(), key=len, default=())
    if len(group) < 2:
        return _or_rules(compile_rule(rule) for rule in requirements)
    common = set(requirements[group[0]].all_of)
    for index in group[1:]:
        common.intersection_update(requirements[index].all_of)
    shared = LocationRequirement(
        all_of=tuple(name for name in requirements[group[0]].all_of if name in common),
        require_any_crest=False,
    )
    selected = set(group)
    reduced = tuple(dataclasses.replace(requirements[index],
        all_of=tuple(name for name in requirements[index].all_of if name not in common)) for index in group)
    factored = _and_rules((compile_rule(shared), _factor_requirement_rules(reduced, compile_rule, depth + 1)))
    remaining = tuple(rule for index, rule in enumerate(requirements) if index not in selected)
    return _or_rules((factored, _factor_requirement_rules(remaining, compile_rule, depth + 1))) if remaining else factored


@lru_cache(maxsize=8192)
def build_requirements_rule(
    requirements: tuple[LocationRequirement, ...],
    *,
    split_dash_and_sprint: bool = False,
    allow_bellways_before_bell_beast: bool = False,
    skips_tier: int = 0,
    randomized_crest_slots_enabled: bool = True,
    starting_location: str = STARTING_LOCATION_VANILLA,
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK,
    scuttlebrace_logic_enabled: bool = True,
    randomize_ledge_grab: bool = False,
    randomize_swim: bool = False,
    pollip_heart_count: int = 0,
    native_abstract_regions: bool = False,
    anchor_requirement_name: str | None = None,
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    extra_abstract_requirement_names: frozenset[str] = frozenset(),
    silk_heart_logic: bool = False,
) -> Rule:
    """Compile declarative Silksong requirements into a RuleBuilder tree."""

    if extra_abstract_requirement_names and not native_abstract_regions:
        raise ValueError("Seed-specific events require native abstract regions.")

    abstract_requirement_names = _abstract_names(
        ABSTRACT_REQUIREMENTS.revision,
        allow_bellways_before_bell_beast,
        randomized_crest_slots_enabled,
        starting_location,
        trails_end_requirement,
        pollip_heart_count,
        randomize_ledge_grab=randomize_ledge_grab,
        randomize_swim=randomize_swim,
        proficient_combat=proficient_combat,
        platforming_capability=platforming_capability,
        directional_abilities=directional_abilities,
        damage_boost_tier=damage_boost_tier,
        flea_brew_jump_logic=flea_brew_jump_logic,
        sharpdart_logic=sharpdart_logic,
        red_tool_stall_tier=red_tool_stall_tier,
        smart_tool_usage_tier=smart_tool_usage_tier,
        smart_skill_usage_tier=smart_skill_usage_tier,
        silk_skill_stall_tier=silk_skill_stall_tier,
        shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
        voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
        silk_soar_cancel_tier=silk_soar_cancel_tier,
        crest_pogo_tier=crest_pogo_tier,
        naked_pogo_tier=naked_pogo_tier,
        needle_strike_tier=needle_strike_tier,
        enemy_pogo_tier=enemy_pogo_tier,
        drill_crystal_pogo_tier=drill_crystal_pogo_tier,
        heal_stall_tier=heal_stall_tier,
        hazard_respawn_tier=hazard_respawn_tier,
        scuttlebrace_tier=scuttlebrace_tier,
        bell_shrine_sanity=bell_shrine_sanity,
        steel_soul=steel_soul,
        steel_soul_sites=steel_soul_sites,
        silk_and_soul_points=silk_and_soul_points,
    )
    abstract_requirement_names = _combined_names(abstract_requirement_names, extra_abstract_requirement_names)
    requirements = tuple(rule for rule in requirements if rule.minimum_skip_tier <= skips_tier)

    def compile_rule(requirement):
        return _compile_requirement(
            requirement,
            abstract_requirement_names=abstract_requirement_names,
            split_dash_and_sprint=split_dash_and_sprint,
            allow_bellways_before_bell_beast=(
                allow_bellways_before_bell_beast
            ),
            skips_tier=skips_tier,
            randomized_crest_slots_enabled=(
                randomized_crest_slots_enabled
            ),
            starting_location=starting_location,
            trails_end_requirement=trails_end_requirement,
            scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
            randomize_ledge_grab=randomize_ledge_grab,
            randomize_swim=randomize_swim,
            pollip_heart_count=pollip_heart_count,
            native_abstract_regions=native_abstract_regions,
            anchor_requirement_name=anchor_requirement_name,
            proficient_combat=proficient_combat,
            platforming_capability=platforming_capability,
            directional_abilities=directional_abilities,
            damage_boost_tier=damage_boost_tier,
            flea_brew_jump_logic=flea_brew_jump_logic,
            sharpdart_logic=sharpdart_logic,
            red_tool_stall_tier=red_tool_stall_tier,
            smart_tool_usage_tier=smart_tool_usage_tier,
            smart_skill_usage_tier=smart_skill_usage_tier,
            silk_skill_stall_tier=silk_skill_stall_tier,
            shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
            voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
            silk_soar_cancel_tier=silk_soar_cancel_tier,
            crest_pogo_tier=crest_pogo_tier,
            naked_pogo_tier=naked_pogo_tier,
            needle_strike_tier=needle_strike_tier,
            enemy_pogo_tier=enemy_pogo_tier,
            drill_crystal_pogo_tier=drill_crystal_pogo_tier,
            heal_stall_tier=heal_stall_tier,
            hazard_respawn_tier=hazard_respawn_tier,
            scuttlebrace_tier=scuttlebrace_tier,
            bell_shrine_sanity=bell_shrine_sanity,
            steel_soul=steel_soul,
            steel_soul_sites=steel_soul_sites,
            silk_and_soul_points=silk_and_soul_points,
            silk_heart_logic=silk_heart_logic,
        )
    return _factor_requirement_rules(requirements, compile_rule)


def build_location_rule(
    location_name: str,
    *,
    split_dash_and_sprint: bool = False,
    allow_bellways_before_bell_beast: bool = False,
    skips_tier: int = 0,
    randomized_crest_slots_enabled: bool = True,
    starting_location: str = STARTING_LOCATION_VANILLA,
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK,
    scuttlebrace_logic_enabled: bool = True,
    randomize_ledge_grab: bool = False,
    randomize_swim: bool = False,
    pollip_heart_count: int = 0,
    native_abstract_regions: bool = False,
    anchor_requirement_name: str | None = None,
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    silk_heart_logic: bool = False,
) -> Rule:
    if is_logic_unknown_location(location_name):
        return False_()
    return build_requirements_rule(
        get_location_requirements(
            location_name,
            pollip_heart_count=pollip_heart_count,
        ),
        split_dash_and_sprint=split_dash_and_sprint,
        allow_bellways_before_bell_beast=allow_bellways_before_bell_beast,
        skips_tier=skips_tier,
        randomized_crest_slots_enabled=randomized_crest_slots_enabled,
        starting_location=starting_location,
        trails_end_requirement=trails_end_requirement,
        scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
        randomize_ledge_grab=randomize_ledge_grab,
        randomize_swim=randomize_swim,
        pollip_heart_count=pollip_heart_count,
        native_abstract_regions=native_abstract_regions,
        anchor_requirement_name=anchor_requirement_name,
        proficient_combat=proficient_combat,
        platforming_capability=platforming_capability,
        directional_abilities=directional_abilities,
        damage_boost_tier=damage_boost_tier,
        flea_brew_jump_logic=flea_brew_jump_logic,
        sharpdart_logic=sharpdart_logic,
        red_tool_stall_tier=red_tool_stall_tier,
        smart_tool_usage_tier=smart_tool_usage_tier,
        smart_skill_usage_tier=smart_skill_usage_tier,
        silk_skill_stall_tier=silk_skill_stall_tier,
        shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
        voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
        silk_soar_cancel_tier=silk_soar_cancel_tier,
        crest_pogo_tier=crest_pogo_tier,
        naked_pogo_tier=naked_pogo_tier,
        needle_strike_tier=needle_strike_tier,
        enemy_pogo_tier=enemy_pogo_tier,
        drill_crystal_pogo_tier=drill_crystal_pogo_tier,
        heal_stall_tier=heal_stall_tier,
        hazard_respawn_tier=hazard_respawn_tier,
        scuttlebrace_tier=scuttlebrace_tier,
        bell_shrine_sanity=bell_shrine_sanity,
        steel_soul=steel_soul,
        steel_soul_sites=steel_soul_sites,
        silk_and_soul_points=silk_and_soul_points,
        silk_heart_logic=silk_heart_logic,
    )


def build_goal_rule(
    goal_key: str,
    *,
    split_dash_and_sprint: bool = False,
    flea_hunt_count: int = DEFAULT_FLEA_HUNT_GOAL_COUNT,
    pollip_heart_count: int = 0,
    spelling_bee_item_names: tuple[str, ...] | None = None,
    allow_bellways_before_bell_beast: bool = False,
    skips_tier: int = 0,
    randomized_crest_slots_enabled: bool = True,
    starting_location: str = STARTING_LOCATION_VANILLA,
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK,
    scuttlebrace_logic_enabled: bool = True,
    randomize_ledge_grab: bool = False,
    randomize_swim: bool = False,
    native_abstract_regions: bool = False,
    anchor_requirement_name: str | None = None,
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    silk_heart_logic: bool = False,
) -> Rule:
    return build_requirements_rule(
        get_goal_requirements(
            goal_key,
            flea_hunt_count,
            pollip_heart_count,
            spelling_bee_item_names,
        ),
        split_dash_and_sprint=split_dash_and_sprint,
        allow_bellways_before_bell_beast=allow_bellways_before_bell_beast,
        skips_tier=skips_tier,
        randomized_crest_slots_enabled=randomized_crest_slots_enabled,
        starting_location=starting_location,
        trails_end_requirement=trails_end_requirement,
        scuttlebrace_logic_enabled=scuttlebrace_logic_enabled,
        randomize_ledge_grab=randomize_ledge_grab,
        randomize_swim=randomize_swim,
        pollip_heart_count=pollip_heart_count,
        native_abstract_regions=native_abstract_regions,
        anchor_requirement_name=anchor_requirement_name,
        proficient_combat=proficient_combat,
        platforming_capability=platforming_capability,
        directional_abilities=directional_abilities,
        damage_boost_tier=damage_boost_tier,
        flea_brew_jump_logic=flea_brew_jump_logic,
        sharpdart_logic=sharpdart_logic,
        red_tool_stall_tier=red_tool_stall_tier,
        smart_tool_usage_tier=smart_tool_usage_tier,
        smart_skill_usage_tier=smart_skill_usage_tier,
        silk_skill_stall_tier=silk_skill_stall_tier,
        shaman_scuttle_slide_tier=shaman_scuttle_slide_tier,
        voltvessel_water_pogo_tier=voltvessel_water_pogo_tier,
        silk_soar_cancel_tier=silk_soar_cancel_tier,
        crest_pogo_tier=crest_pogo_tier,
        naked_pogo_tier=naked_pogo_tier,
        needle_strike_tier=needle_strike_tier,
        enemy_pogo_tier=enemy_pogo_tier,
        drill_crystal_pogo_tier=drill_crystal_pogo_tier,
        heal_stall_tier=heal_stall_tier,
        hazard_respawn_tier=hazard_respawn_tier,
        scuttlebrace_tier=scuttlebrace_tier,
        bell_shrine_sanity=bell_shrine_sanity,
        steel_soul=steel_soul,
        steel_soul_sites=steel_soul_sites,
        silk_and_soul_points=silk_and_soul_points,
        silk_heart_logic=silk_heart_logic,
    )


def build_native_source_rule(
    location_name: str,
    category: str,
    *,
    split_dash_and_sprint: bool = False,
    allow_bellways_before_bell_beast: bool = False,
    skips_tier: int = 0,
    randomized_crest_slots_enabled: bool = True,
    starting_location: str = STARTING_LOCATION_VANILLA,
    trails_end_requirement: str = TRAILS_END_REQUIREMENT_SHAKRA_STOCK,
    scuttlebrace_logic_enabled: bool = True,
    pollip_heart_count: int = 0,
    anchor_requirement_name: str | None = None,
    randomize_ledge_grab: bool = False,
    randomize_swim: bool = False,
    proficient_combat: int = 0,
    platforming_capability: int = 0,
    directional_abilities: tuple[str, ...] = (),
    damage_boost_tier: int = 0,
    flea_brew_jump_logic: bool = False,
    sharpdart_logic: bool = True,
    red_tool_stall_tier: int = 0,
    smart_tool_usage_tier: int = 0,
    smart_skill_usage_tier: int = 0,
    silk_skill_stall_tier: int = 0,
    shaman_scuttle_slide_tier: int = 0,
    voltvessel_water_pogo_tier: int = 0,
    silk_soar_cancel_tier: int = 0,
    crest_pogo_tier: int = 0,
    naked_pogo_tier: int = 0,
    needle_strike_tier: int = 0,
    enemy_pogo_tier: int = 0,
    drill_crystal_pogo_tier: int = 0,
    heal_stall_tier: int = 0,
    hazard_respawn_tier: int = 0,
    scuttlebrace_tier: int = 0,
    bell_shrine_sanity: bool = False,
    steel_soul: bool = False,
    steel_soul_sites: tuple[str, ...] = (),
    silk_and_soul_points: int = 17,
    silk_heart_logic: bool = False,
) -> Rule:
    if is_logic_unknown_location(location_name):
        return False_()
    return NativeSourceRule(
        location_name,
        get_vanilla_reward_name(location_name, category),
        split_dash_and_sprint,
        allow_bellways_before_bell_beast,
        skips_tier,
        randomized_crest_slots_enabled,
        starting_location,
        trails_end_requirement,
        scuttlebrace_logic_enabled,
        pollip_heart_count,
        anchor_requirement_name,
        randomize_ledge_grab,
        randomize_swim,
        proficient_combat,
        platforming_capability,
        directional_abilities,
        damage_boost_tier,
        flea_brew_jump_logic,
        sharpdart_logic,
        red_tool_stall_tier,
        smart_tool_usage_tier,
        smart_skill_usage_tier,
        silk_skill_stall_tier,
        shaman_scuttle_slide_tier,
        voltvessel_water_pogo_tier,
        silk_soar_cancel_tier,
        crest_pogo_tier,
        naked_pogo_tier,
        needle_strike_tier,
        enemy_pogo_tier,
        drill_crystal_pogo_tier,
        heal_stall_tier,
        hazard_respawn_tier,
        scuttlebrace_tier,
        bell_shrine_sanity,
        steel_soul,
        steel_soul_sites,
        silk_and_soul_points,
        silk_heart_logic=silk_heart_logic,
    )
