# SPDX-License-Identifier: GPL-3.0-only
"""Read-only estimates for the KH3 settings editor."""

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from random import Random

from BaseClasses import CollectionState, MultiWorld
from Options import Choice, Range, Toggle

from .yaml_options import GAME, is_random, normalize_value, world_type


def inactive_settings(values):
    """Only dim a setting if every possible parent outcome makes it inactive."""
    reasons = {}

    def possible(key, matches=bool):
        value = values.get(key)
        if isinstance(value, dict):
            # Weighted YAML keeps raw keys such as "off" and "0".
            option = world_type().options_dataclass.type_hints[key]
            outcomes = [normalize_value(option, item) for item, weight in value.items() if weight]
        else:
            outcomes = value if isinstance(value, list) else [value]
        return any(is_random(item) or matches(item) for item in outcomes)

    def require(active, reason, *keys):
        if not active:
            reasons.update(dict.fromkeys(keys, reason))

    require(possible("portal_unlocks", lambda mode: mode == "keyblades"),
            "Always on for Party Members and Mixed portals", "friend_unlocks")
    require(possible("include_space"), "Requires Include Space",
            "include_grindy_space_missions", "include_space_superbosses")
    require(possible("kh02_enabled"), "Requires 0.2 Enabled", "kh02_challenges")
    require(possible("death_link"), "Requires DeathLink", "death_link_amnesty", "fast_death_link")
    require(possible("chestsanity"), "Requires Chestsanity", "roxas_chestsanity", "hide_locked_chest_icons")
    require(possible("ultima_weapon_mode", lambda mode: mode == "shards"),
            "Requires Ultima Weapon set to Shards", "ultima_weapon_shard_count")
    require(possible("battle_level_mode", lambda mode: mode != "off"),
            "Requires battle level scaling", "battle_level_offset")
    require(possible("ingredients", lambda mode: mode != "off"),
            "Requires ingredient checks", "exclude_caribbean_ingredients")
    require(possible("moogle_shop_checks"), "Requires Moogle Shop checks", "moogle_shop_price")
    require(possible("synthesis_pool", lambda mode: mode == "randomize"),
            "Requires randomized synthesis rewards", "moogle_synthesis_limit")
    require(possible("hint_selection_type", lambda mode: mode != "none"),
            "Requires Secret Report hints", "important_hint_checks")
    require(possible("music_shuffle", lambda mode: mode == "chaos"),
            "Only used in Chaos mode", "include_custom_music")
    stat_pools = [key for key in values if key.endswith("_stats_pool")
                  and possible(key, lambda mode: mode != "vanilla")]
    require(stat_pools, "Requires randomized stats", "allow_all_stats")
    require(any(key != "base_sora_stats_pool" for key in stat_pools),
            "Requires randomized stats beyond Sora’s base stats", "allow_negative_stats")
    require(possible("music_chest_count") or possible("music_chest_vanilla_conversion"),
            "Requires added or converted music chests",
            *(key for key in values if key.startswith("melody_of_memory_")))
    for key in values:
        if key.endswith("_max_rank"):
            require(possible(key.removesuffix("_max_rank") + "_pool", lambda mode: mode == "randomize"),
                    "Requires a randomized minigame pool", key)
    return reasons


@dataclass(frozen=True)
class PoolEstimate:
    checks: int
    progression: int
    useful: int
    filler: int
    traps: int
    sampled: bool
    planned: int = 0

    @property
    def shuffled(self):
        return self.progression + self.useful + self.filler + self.traps


def _sample(key, option, value):
    # A separate reproducible roll per option keeps unrelated edits from rerolling the preview.
    rng = Random(key)
    if isinstance(value, dict):
        value = rng.choices(list(value), weights=list(value.values()))[0]
    elif isinstance(value, list):
        value = rng.choice(value)
    if not is_random(value):
        return value
    if not issubclass(option, Range):
        return rng.choice(list(option.name_lookup))
    if value.startswith("random-range-"):
        low, high = map(int, value.removeprefix("random-range-").split("-"))
        return rng.randint(low, high)
    low, high = option.range_start, option.range_end
    if value == "random":
        return rng.randint(low, high)
    mode = {"random-low": 0, "random-middle": 0.5, "random-high": 1}[value]
    return min(high, low + int(rng.triangular(0, 1, mode) * (high - low + 1)))


def preview_world(values):
    """Run KH3's own pool construction, stopping before placement or file output."""
    multiworld = MultiWorld(1)
    multiworld.set_seed(1)
    multiworld.game = {1: GAME}
    multiworld.player_name = {1: "Player"}
    world = world_type()(multiworld, 1)
    multiworld.worlds[1] = world
    options = {}
    sampled = False
    for key, option in world.options_dataclass.type_hints.items():
        # PlandoItems.from_any rolls probabilities using the global RNG. Handle
        # the editor's exact placements separately after creating the base pool.
        value = deepcopy(option.default if key == "plando_items" else values.get(key, option.default))
        if issubclass(option, (Toggle, Choice, Range)) and (is_random(value) or isinstance(value, (list, dict))):
            sampled = True
            value = _sample(key, option, value)
        options[key] = option.from_any(value)
    world.options = world.options_dataclass(**options)
    multiworld.state = CollectionState(multiworld)
    world.generate_early()
    removed = world.options.start_inventory_from_pool.value.copy()
    for inventory in (world.options.start_inventory.value, removed):
        if sum(inventory.values()) > len(world.location_name_to_id):
            raise ValueError("Starting inventory is too large to preview.")
        for name, count in inventory.items():
            for _ in range(count):
                multiworld.push_precollected(world.create_item(name))
    world.create_regions()
    world.create_items()

    # Main replaces items taken from the pool with filler before placement.
    for index, item in enumerate(multiworld.itempool):
        if removed.get(item.name, 0):
            removed[item.name] -= 1
            multiworld.itempool[index] = world.create_filler()
    # Music chest and bonus placement can change the total when a roll
    # lands in a junked world or chest pool.
    if world.options.music_chest_count.value or world.options.music_chest_vanilla_conversion.value:
        sampled |= any(multiworld.get_location(row["name"], 1).filler_only
                       for row in world.active_locations if row["type"] in {"treasure", "melody_of_memory"})
    return world, sampled


def _apply_placements(world, placements):
    """Check local item rules and sweep planned rewards together to detect cycles."""
    multiworld = world.multiworld
    locations = {loc.name: loc for loc in multiworld.get_locations(1) if loc.address is not None}
    available = {item.name for item in multiworld.itempool}
    targets = []
    extra = 0
    for entry in placements:
        name, target = entry["item"], entry["location"]
        loc = locations.get(target)
        if loc is None or target in world.location_name_groups:
            raise ValueError(f"Unavailable check in this preview: {target}.")
        if loc.item is not None:
            raise ValueError(f"{target} already awards {loc.item.name}.")
        if name not in available or name in world.item_name_groups:
            raise ValueError(f"{name} is not in this preview's item pool.")
        if name in world.options.non_local_items.value:
            raise ValueError(f"Remove {name} from Non-local Items before placing it here.")
        item = world.create_item(name)
        if not loc.can_fill(multiworld.state, item, check_access=False) or (
                target in world.options.exclude_locations.value and not item.excludable):
            raise ValueError(f"{target} cannot accept {name}. Check junk and exclusion settings.")
        if entry["from_pool"]:
            if item not in multiworld.itempool:
                raise ValueError(f"No copies of {name} left. Choose an extra copy or another item.")
            multiworld.itempool.remove(item)
        else:
            extra += 1
        loc.place_locked_item(item)
        targets.append(loc)
    state = multiworld.get_all_state()
    for loc in targets:
        if not loc.can_reach(state):
            raise ValueError(f"{loc.name} is unreachable with these placements. Check for a progression lock.")
    return extra


def estimate_pool(values):
    world, sampled = preview_world(values)
    placements = values.get("plando_items", [])
    extra = _apply_placements(world, placements) if placements else 0
    counts = Counter()
    for item in world.multiworld.itempool:
        if item.advancement:
            counts["progression"] += 1
        elif item.trap:
            counts["traps"] += 1
        elif item.useful:
            counts["useful"] += 1
        else:
            counts["filler"] += 1
    # AP can leave surplus items unplaced. Estimate extra copies against filler.
    if extra > counts["filler"]:
        raise ValueError("Too many extra copies for the estimated filler pool.")
    check_count = sum(loc.address is not None for loc in world.multiworld.get_locations(1))
    return PoolEstimate(check_count, counts["progression"], counts["useful"],
                        counts["filler"] - extra, counts["traps"], sampled, len(placements))
