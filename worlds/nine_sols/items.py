import json
import typing
from typing import NamedTuple

from BaseClasses import Item, ItemClassification
from .item_data import items_data, jade_items
from .options import FirstRootNode, LogicDifficulty, ShopUnlocks
from .should_generate import should_generate

if typing.TYPE_CHECKING:
    from . import NineSolsWorld


class NineSolsItem(Item):
    game = "Nine Sols"


class NineSolsItemData(NamedTuple):
    name: str = None
    code: int | None = None
    type: str | typing.Any = None
    category: str | None = None
    count: int | typing.Any = 1


item_data_table: dict[str, NineSolsItemData] = {}
for items_data_entry in items_data:
    item_data_table[items_data_entry["name"]] = NineSolsItemData(
        name=items_data_entry["name"],
        code=(items_data_entry["code"] if "code" in items_data_entry else None),
        type=items_data_entry["type"],
        category=(items_data_entry["category"] if "category" in items_data_entry else None),
        count=(items_data_entry["count"] if "count" in items_data_entry else 1),
    )

all_non_event_items_table = {name: data.code for name, data in item_data_table.items() if data.code is not None}

item_names: set[str] = set(entry["name"] for entry in items_data)

prog_items = set(entry["name"] for entry in items_data
                 if "progression" in str(entry["type"]) and entry["code"] is not None)

arrow_items = set(entry["name"] for entry in items_data
                 if entry["name"].startswith("Arrow: "))

item_name_groups = {
    # Auto-generated groups
    # We don't need an "Everything" group because AP makes that for us

    "progression": prog_items,
    "useful": set(entry["name"] for entry in items_data if entry["type"] == "useful"),
    "filler": set(entry["name"] for entry in items_data if entry["type"] == "filler"),
    "trap": set(entry["name"] for entry in items_data if entry["type"] == "trap"),

    "Sol Seals": set(entry["name"] for entry in items_data if entry["name"].startswith("Seal of ")),
    "Jades": jade_items,
    "Map Chips": set(entry["name"] for entry in items_data if entry["name"].endswith(" Chip")),
    "Artifacts": set(entry["name"] for entry in items_data if entry["name"].startswith("(Artifact) ")),
    "Recyclables": set(entry["name"] for entry in items_data if entry["name"].startswith("(Recyclable) ")),
    "Poisons": set(entry["name"] for entry in items_data if entry["name"].startswith("(Poison) ")),
    "Database Entries": set(entry["name"] for entry in items_data if entry["name"].startswith("(Database) ")),
    "Root Nodes": set(entry["name"] for entry in items_data if entry["name"].endswith(" Root Node")),

    "Arrows": arrow_items,
    "Azure Bow": arrow_items,
}


def get_item_classification(name: str, world: "NineSolsWorld") -> ItemClassification:
    item_type = item_data_table[name].type

    while isinstance(item_type, dict):
        option_name = item_type["option"]
        option_str_value = getattr(world.options, option_name).current_key

        # Unfortunately UT doesn't do a second generation for glitch logic; it only adds a "glitch item".
        # Thus, any items that would be prog on the next higher difficulty need to actually be prog in UT.
        if world.using_ut and option_name == "logic_difficulty":
            if option_str_value == "vanilla":
                option_str_value = "medium"
            elif option_str_value == "medium":
                option_str_value = "ledge_storage"

        if option_str_value in item_type:
            item_type = item_type[option_str_value]
        elif "default" in item_type:
            item_type = item_type["default"]
        else:
            raise ValueError(f"Item type {item_type} could not be evaluated for {option_name}->{option_str_value}")

    if isinstance(item_type, str):
        # most of our skip_balancing/deprioritized use cases are just "low value" progression where both flags make sense
        if item_type == "weak_progression":
            return ItemClassification.progression_deprioritized_skip_balancing
        return ItemClassification[item_type]
    else:
        raise ValueError(f"Unknown item type: {item_type}")


def create_item(world: "NineSolsWorld", name: str) -> NineSolsItem:
    if name == "UT Glitch Logic":
        return NineSolsItem(name, ItemClassification.progression, None, world.player)
    return NineSolsItem(name, get_item_classification(name, world), item_data_table[name].code, world.player)


# I doubt I counted these correctly, but they should be close enough to "feel right".
repeatable_filler_weights = {
    "Jin x800": 4,
    "Jin x320": 26,
    "Jin x50": 72,
    "(Recyclable) Basic Component": 15,
    "(Recyclable) Standard Component": 30,
    "(Recyclable) Advanced Component": 13,
}


def create_items(world: "NineSolsWorld") -> None:
    random = world.random
    multiworld = world.multiworld
    options = world.options
    player = world.player

    items_to_create = {k: v for k, v in item_data_table.items() if should_generate(v.category, world)}

    prog_and_useful_items: list[NineSolsItem] = []
    unique_filler: list[NineSolsItem] = []
    for name, item in items_to_create.items():
        classification = get_item_classification(name, world)
        if item.code is None:
            # here we rely on our event items and event locations having identical names
            multiworld.get_location(name, player).place_locked_item(create_item(world, name))
        elif name.startswith("Seal of ") and not options.shuffle_sol_seals:
            continue  # we'll place these as a group later
        elif name.endswith(" Root Node"):
            continue  # handled by the node_items code
        elif name == "Grapple":
            if options.shuffle_grapple:
                g = create_item(world, name)
                if options.first_root_node == FirstRootNode.option_yinglong_canal and options.shuffle_ledge_grab.value:
                    # since there's no "local_sphere_2_items", we have to place it ourselves:
                    multiworld.get_location("Yinglong Canal: Near Root Node", player).place_locked_item(g)
                else:
                    prog_and_useful_items.append(g)
            else:
                multiworld.push_precollected(create_item(world, name))
        elif name == "Wall Climb":
            if options.shuffle_wall_climb:
                prog_and_useful_items.append(create_item(world, name))
            else:
                multiworld.push_precollected(create_item(world, name))
        elif name == "Ledge Grab":
            if options.shuffle_ledge_grab:
                prog_and_useful_items.append(create_item(world, name))
            else:
                multiworld.push_precollected(create_item(world, name))
        elif name == "Progressive Shop Unlock":
            instances = 3 if options.shop_unlocks == ShopUnlocks.option_unlock_items else 0
            for _ in range(0, instances):
                prog_and_useful_items.append(create_item(world, name))
        elif classification == ItemClassification.filler:
            if name not in repeatable_filler_weights:
                unique_filler.append(create_item(world, name))
        elif classification == ItemClassification.trap:
            pass # TODO
        else:
            count = item.count
            if isinstance(count, dict):
                if "option" in count:
                    option_name = count["option"]
                    option_str_value = getattr(options, option_name).current_key
                    count = count[option_str_value]
                else:
                    raise ValueError("Unable to evaluate item count: " + json.dumps(count))
            for _ in range(0, count):
                prog_and_useful_items.append(create_item(world, name))

    if not options.shuffle_sol_seals:
        for (location, item) in [
            ["Kuafu's Vital Sanctum", "Seal of Kuafu"],
            ["Goumang's Vital Sanctum", "Seal of Goumang"],
            ["Yanlao's Vital Sanctum", "Seal of Yanlao"],
            ["Jiequan's Vital Sanctum", "Seal of Jiequan"],
            ["Cortex Center: Defeat Lady Ethereal", "Seal of Lady Ethereal"],
            ["Ji's Vital Sanctum", "Seal of Ji"],
            ["ED (Living Area): Fuxi's Vital Sanctum", "Seal of Fuxi"],
            ["Nuwa's Vital Sanctum", "Seal of Nuwa"],
        ]:
            multiworld.get_location(location, player).place_locked_item(create_item(world, item))

    if world.node_items:
        for item_name in world.node_items:
            prog_and_useful_items.append(create_item(world, item_name))

    # add enough "repeatable"/non-unique filler items (and/or traps) to make item count equal location count
    unique_item_count = len(prog_and_useful_items) + len(unique_filler)
    unfilled_location_count = len(multiworld.get_unfilled_locations(player))
    assert unfilled_location_count > unique_item_count
    repeatable_filler_needed = unfilled_location_count - unique_item_count
    repeatable_filler_names = list(repeatable_filler_weights.keys())

    filler_weights_sum = sum(repeatable_filler_weights.values())
    normalized_filler_weights = list((w / filler_weights_sum) for w in repeatable_filler_weights.values())
    repeatable_filler_name_pool = random.choices(
        population=repeatable_filler_names,
        weights=normalized_filler_weights,
        k=repeatable_filler_needed
    )
    repeatable_filler_pool = list(create_item(world, name) for name in repeatable_filler_name_pool)

    # here we use the term "junk" to mean "filler or trap items"
    junk_pool = unique_filler + repeatable_filler_pool

    weights_option = options.trap_type_weights.value
    if options.trap_rate.value > 0 and sum(weights_option.values()) > 0:
        trap_item_count = round(options.trap_rate.value / 100 * len(junk_pool))
        trap_item_names = list(item_name_groups["trap"])
        trap_item_weights = []
        for name in trap_item_names:
            if name not in weights_option:
                weights_option[name] = 0
            trap_item_weights.append(weights_option[name])

        trap_name_pool = random.choices(population=trap_item_names, weights=trap_item_weights, k=trap_item_count)

        # Database entries are most of the completely useless filler items, so we want them to be replaced with traps first
        junk_pool.sort(key = lambda filler_item: not filler_item.name.startswith("(Database) "))

        for idx, name in enumerate(trap_name_pool):
            junk_pool[idx] = create_item(world, name) # overwrite the first N filler items with traps

    pool = prog_and_useful_items + junk_pool
    multiworld.itempool += pool

    # handle restrictive starts by setting early items
    if options.first_root_node.value == FirstRootNode.option_apeman_facility_monitoring:
        if options.shuffle_wall_climb.value:
            multiworld.local_early_items[player]["Wall Climb"] = 1
    if options.first_root_node.value == FirstRootNode.option_galactic_dock:
        # from GD you can only go to CH, and CH has two other single-item exits:
        early_item = random.choice(["Mystic Nymph: Scout Mode", "Tai-Chi Kick"])
        multiworld.local_early_items[player][early_item] = 1
    if options.first_root_node.value == FirstRootNode.option_yinglong_canal:
        if options.shuffle_ledge_grab.value:
            multiworld.local_early_items[player]["Ledge Grab"] = 1
        if options.shuffle_grapple.value:
            if options.shuffle_ledge_grab.value:
                pass  # since there's no "local_sphere_2_items", this has to be handled above when Grapple is created
            else:
                multiworld.local_early_items[player]["Grapple"] = 1
    if options.first_root_node.value == FirstRootNode.option_central_transport_hub:
        # the only non-dead end from CTH node is across the TCK tutorial pit, and TCK is its only single-item solution
        multiworld.local_early_items[player]["Tai-Chi Kick"] = 1
    if options.first_root_node.value == FirstRootNode.option_factory_underground:
        # Either go left with AD, or right with AD OR CL. Going down is a dead end and going up needs multiple items.
        early_item = random.choice(["Air Dash", "Cloud Leap"])
        multiworld.local_early_items[player][early_item] = 1
    if options.first_root_node.value == FirstRootNode.option_inner_warehouse:
        # Riding crates is the only way to progress from IW node.
        multiworld.local_early_items[player]["Wall Climb"] = 1
        # The last jump to upper IW needs a movement item
        second_early_item = random.choice(["Cloud Leap", "Air Dash", "Ledge Grab"])
        multiworld.local_early_items[player][second_early_item] = 1
    if options.first_root_node.value == FirstRootNode.option_power_reservoir_west:
        # PRW itself needs multiple items to progress, but you can go to AFD and use any of these movement items.
        early_item = random.choice(["Cloud Leap", "Air Dash", "Tai-Chi Kick"])
        multiworld.local_early_items[player][early_item] = 1

