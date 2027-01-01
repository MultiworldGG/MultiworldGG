"""KH3 placement rules applied after Archipelago processes plando and item links."""
from collections import Counter

from BaseClasses import LocationProgressType
from Fill import FillError
from Options import OptionError

from .Regions import DATA_BATTLE_REGIONS
from .Logic import parse_requirement_summary
from .LogicData import DATA_BATTLE_COMMON_COMBAT
from .Data import (
    CLASSIC_KINGDOM_ALL_GAMES_LOCATION_NAME,
    HEART_PIECE_ITEM_NAME,
    THE_CARIBBEAN_PORTAL_LOGIC_REQUIREMENTS,
    TWILIGHT_TOWN_PORTAL_LOGIC_REQUIREMENTS,
)


_DATA_REWARD_REGIONS = DATA_BATTLE_REGIONS | {"Data Battles"}
_LEVEL_AND_DATA_REGIONS = _DATA_REWARD_REGIONS | {"Level Ups"}


def validate_junk_capacity(multiworld, fill_locations, filler_count):
    excluded = [loc for loc in fill_locations if loc.progress_type == LocationProgressType.EXCLUDED]
    shortage = len(excluded) - filler_count
    if shortage <= 0:
        return

    settings = Counter(
        (loc.player, loc.junk_setting or "exclude_locations")
        for loc in excluded if loc.game == "Kingdom Hearts III"
    )
    if not settings:
        return
    contributors = ", ".join(
        f"{multiworld.get_player_name(player)} {setting} ({count})"
        for (player, setting), count in settings.most_common(5)
    )
    raise OptionError(
        f"Too many checks are restricted to junk. This room has {len(excluded)} unfilled junk-only "
        f"checks and {filler_count} filler or trap items available. Free up at least {shortage} checks "
        f"by switching Junk pools to Randomize or adjusting exclusion settings. "
        f"Largest KH3 contributors: {contributors}."
    )


def validate_fixed_junk_rewards(multiworld):
    """Reject incompatible fixed rewards before Archipelago fills junk checks."""
    for world in multiworld.get_game_worlds("Kingdom Hearts III"):
        for location in multiworld.get_filled_locations(world.player):
            if (location.address is not None and location.progress_type == LocationProgressType.EXCLUDED
                    and not location.item.excludable):
                if location.name in world.options.exclude_locations.value and location.locked:
                    raise OptionError(
                        f"{location} has a fixed reward ({location.item}). "
                        "Remove that check from exclude_locations or disable the fixed reward."
                    )
                raise FillError(
                    f"KH3 junk check {location} has a fixed reward that requires a normal check "
                    f"({location.item}). Change the junk, exclusion or fixed reward setting.",
                    multiworld=multiworld,
                )


def _opening_route(world, state, portals, progression_items, reachable, opening, locations):
    """Find a portal that opens a check for another portal, optionally using a level-up."""
    later = [loc for loc in locations if loc not in opening]

    def opens_checks(portal, ability=None):
        after = state.copy()
        after.collect(portal, True)
        if ability is not None:
            after.collect(ability, True)
        return any(loc.can_reach(after) and any(
            other is not portal and loc.can_fill(after, other, check_access=False) for other in portals.values()
        ) for loc in later)

    for portal in portals.values():
        if opens_checks(portal):
            return (portal,)

    # Some portals require a second item before any checks become available.
    # Only try items that can actually go in a separate starting check.
    extra = [loc for loc in reachable if loc not in opening or len(opening) > 1]
    if len(opening) == 1 and not any(
        loc.can_fill(state, item, check_access=False) for loc in extra for item in progression_items
    ):
        # A lone check cannot supply both a portal and its prerequisite.
        # Follow forced steps (e.g. Wall Run unlocking a minigame) until
        # there is a choice, or every possible next item is a dead end.
        location = next(iter(opening))
        for item in {item.name: item for item in progression_items}.values():
            if not location.can_fill(state, item, check_access=False):
                continue
            after = state.copy()
            after.collect(item)
            if state.multiworld.has_beaten_game(after):
                return (item,)
            remaining = [other for other in progression_items if other is not item]
            unlocked = [loc for loc in later if loc.can_reach(after)
                        and any(loc.can_fill(after, other, check_access=False) for other in remaining)]
            if not unlocked:
                continue
            next_portals = {name: key for name, key in portals.items() if key is not item}
            available = {loc for loc in unlocked if any(
                loc.can_fill(after, key, check_access=False) for key in next_portals.values()
            )}
            if not available:
                return (item,)
            tail = _opening_route(world, after, next_portals, remaining, unlocked, available, later)
            if tail is not None:
                return (item, *tail)
        return None
    for region, routes in (
        ("The Caribbean", THE_CARIBBEAN_PORTAL_LOGIC_REQUIREMENTS),
        ("Twilight Town", TWILIGHT_TOWN_PORTAL_LOGIC_REQUIREMENTS),
    ):
        portal = portals.get(world.portal_unlock_items[region])
        if portal is None:
            continue
        helpers = {name for route in routes for clause in route for name in clause}
        for item in progression_items:
            if (item.name in helpers and any(loc.can_fill(state, item, check_access=False) for loc in extra)
                    and opens_checks(portal, item)):
                return portal, item
    return ()


def _preserve_opening_portal_checks(world, state, reachable, locations, fill_locations, progression_items):
    portal_names = set(world.portal_unlock_items.values())
    portals = {item.name: item for item in progression_items
               if item.player == world.player and item.name in portal_names
               and not state.has(item.name, world.player)}
    heart_count = sum(item.player == world.player and item.name == HEART_PIECE_ITEM_NAME
                      for item in progression_items)
    if not portals or not reachable:
        return
    opening = set()
    for location in reachable:
        if any(location.can_fill(state, item, check_access=False) for item in portals.values()):
            opening.add(location)
            if len(opening) >= len(portals) + heart_count:
                return
    if opening:
        # AP takes items from the end and tries locations from the front.
        # Place Heart Pieces while the portals are still assumed, preferring
        # later checks so the opening can hold the keys needed to reach them.
        fill_locations.sort(key=opening.__contains__)
        progression_items.sort(key=lambda item: item.player == world.player and item.name == HEART_PIECE_ITEM_NAME)
    else:
        # Reverse fill also assumes enough items for Yozora and all Classic
        # Kingdom games, even when the opening has too few levels for either.
        fill_locations.sort(key=lambda loc: (
            loc.parent_region.name == "Unreality" or loc.name == CLASSIC_KINGDOM_ALL_GAMES_LOCATION_NAME
        ))

    if len(opening) < len(portals):
        # Prefer a portal that opens more placements, including when its
        # first possible check needs movement from a level-up.
        route = _opening_route(world, state, portals, progression_items, reachable, opening, locations)
        if route is None:
            raise OptionError(
                f"{next(iter(opening))} is the only starting check that accepts progression, "
                "and every placement leads to a dead end. Randomize a starting world's pool, "
                "raise level_up_limit, or make another starting check available."
            )
        if route:
            priority = {id(item): i for i, item in enumerate(route)}
            progression_items.sort(key=lambda item: priority.get(id(item), len(route)))


def prepare_solo_progression_fill(multiworld, fill_locations, progression_items):
    if multiworld.players != 1 or not progression_items:
        return

    state = multiworld.state.copy()
    locations = [loc for loc in fill_locations if loc.progress_type != LocationProgressType.EXCLUDED]
    remaining = progression_items
    missing_data_combat_items = None
    while remaining:
        # Include reachable fixed rewards, plando and AP's early placements.
        state.sweep_for_advancements()
        if multiworld.has_beaten_game(state):
            return

        reachable = [loc for loc in locations if loc.can_reach(state)]
        if missing_data_combat_items is not None:
            # The optimistic sweep grants every level-eligible item at once.
            # A single Data reward cannot be the way out of a level-only
            # opening if those levels cannot hold even the common combat kit.
            if all(loc.parent_region.name in _LEVEL_AND_DATA_REGIONS for loc in reachable):
                if sum(loc.parent_region.name == "Level Ups" for loc in reachable) < missing_data_combat_items:
                    reachable = [loc for loc in reachable if loc.parent_region.name not in _DATA_REWARD_REGIONS]
        if remaining is progression_items:
            if reachable and all(loc.parent_region.name == "Level Ups" for loc in reachable):
                world = multiworld.worlds[1]
                starting = (world._starting_controller_unlock_item_names()
                            | world._starting_default_base_ability_item_names())
                missing_data_combat_items = min(
                    sum(not any(name in starting or state.has(name, 1) for name in clause)
                        for clause in route)
                    for route in parse_requirement_summary(DATA_BATTLE_COMMON_COMBAT)
                )
            _preserve_opening_portal_checks(multiworld.worlds[1], state, reachable, locations,
                                            fill_locations, progression_items)
        # Let each reachable check supply every progression item it accepts.
        # A dead end even with this allowance is impossible in an actual fill.
        placeable = []
        blocked = []
        for item in remaining:
            if any(loc.can_fill(state, item, check_access=False) for loc in reachable):
                placeable.append(item)
            else:
                blocked.append(item)
        if not blocked:
            return
        if not placeable:
            break
        if remaining is progression_items:
            # AP places progression from the end of this list. Give items that
            # cannot go in the opening sphere first choice of later checks,
            # while the items that can unlock those checks are still assumed.
            progression_items[:] = placeable + blocked
        for item in placeable:
            state.collect(item, True)
        remaining = blocked

    raise OptionError(
        f"{multiworld.get_player_name(1)} cannot reach further progression from the starting "
        "checks with these settings. Set a starting world's pool to Randomize "
        "(for example, olympus_pool: randomize), remove exclusions from its opening checks, "
        "or add starting inventory that opens another check."
    )


def reserve_all_local_locations(multiworld) -> None:
    """Prevent foreign early imports only when an all-local pool fills every slot."""
    players = {
        player: world.options.local_items.value
        for player, world in multiworld.worlds.items()
        if world.game == 'Kingdom Hearts III'
        and world.item_names <= world.options.local_items.value
    }
    if not players:
        return
    required = Counter(item.player for item in multiworld.itempool
                       if item.location is None and item.player in players
                       and item.name in players[item.player])
    available = {player: multiworld.get_unfilled_locations(player) for player in players}
    for player in players:
        if required[player] > len(available[player]):
            raise FillError(
                f'KH3 all-local fill for {multiworld.get_player_name(player)} needs '
                f'{required[player]} locations for local items, but only '
                f'{len(available[player])} unfilled locations remain. Check item links '
                'and planned placements for conflicting imports.', multiworld=multiworld)
    rule_cache = {}
    for player in players:
        if required[player] != len(available[player]):
            continue
        for location in available[player]:
            old_rule = location.item_rule
            key = player, id(old_rule)
            if key not in rule_cache:
                rule_cache[key] = lambda item, p=player, rule=old_rule: item.player == p and rule(item)
            location.item_rule = rule_cache[key]
