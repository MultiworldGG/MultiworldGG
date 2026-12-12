"""KH3 placement rules applied after Archipelago processes plando and item links."""
from collections import Counter

from BaseClasses import LocationProgressType
from Fill import FillError
from Options import OptionError

from .Data import HEART_PIECE_ITEM_NAME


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
                raise FillError(
                    f"KH3 junk check {location} has a fixed reward that requires a normal check "
                    f"({location.item}). Change the junk, exclusion or fixed reward setting.",
                    multiworld=multiworld,
                )


def _preserve_opening_portal_checks(world, state, reachable, fill_locations, progression_items):
    portal_names = set(world.portal_unlock_items.values())
    portals = {item.name: item for item in progression_items
               if item.player == world.player and item.name in portal_names
               and not state.has(item.name, world.player)}
    heart_count = sum(item.player == world.player and item.name == HEART_PIECE_ITEM_NAME
                      for item in progression_items)
    if not portals or not heart_count:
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


def prepare_solo_progression_fill(multiworld, fill_locations, progression_items):
    if multiworld.players != 1 or not progression_items:
        return

    state = multiworld.state.copy()
    locations = [loc for loc in fill_locations if loc.progress_type != LocationProgressType.EXCLUDED]
    remaining = progression_items
    while remaining:
        # Include reachable fixed rewards, plando and AP's early placements.
        state.sweep_for_advancements()
        if multiworld.has_beaten_game(state):
            return

        reachable = [loc for loc in locations if loc.can_reach(state)]
        if remaining is progression_items:
            _preserve_opening_portal_checks(multiworld.worlds[1], state, reachable,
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
