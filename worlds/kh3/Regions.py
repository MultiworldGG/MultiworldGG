from collections import defaultdict

from BaseClasses import Entrance, ItemClassification, MultiWorld, Region

from .ColiseumLogic import COLISEUM_WORLD_COMPLETION_SOURCES
from .Data import LEVEL_UP_XP_SOURCE_REGION_NAMES, LUCKY_EMBLEM_LOGIC_REQUIREMENTS_BY_WORLD, chest_source_key
from .Ingredients import INGREDIENT_WORLD_SOURCES
from .Adversaries import ADVERSARY_WORLDS
from .Locations import COMPLETION_LOCATION_NAME, KH3Location, location_name_to_id
from .LogicData import SHARED_SKEIN_CHESTS
from .Space import REGIONS as SPACE_REGIONS

HUB_REGION_NAME = "Garden of Assemblage"
KEYBLADE_GRAVEYARD_REMIND_SHARED_REGION_NAME = "Keyblade Graveyard / Re Mind Shared Chests"


# Original physical slots, even when boss randomization changes their occupants.
# A missing world means the portal has a special requirement in Rules.py.
DATA_BATTLE_PORTALS = {
    ("Event", "EVENT_DATAB_001"): ("Data Master Xehanort", "Re Mind"),
    ("Event", "EVENT_DATAB_002"): ("Data Ansem", "Dark World"),
    ("Event", "EVENT_DATAB_003"): ("Data Xemnas", "Twilight Town"),
    ("Event", "EVENT_DATAB_004"): ("Data Xigbar", "Olympus"),
    ("Event", "EVENT_DATAB_005"): ("Data Luxord", "The Caribbean"),
    ("Event", "EVENT_DATAB_006"): ("Data Larxene", "Arendelle"),
    ("Event", "EVENT_DATAB_007"): ("Data Marluxia", "Kingdom of Corona"),
    ("Event", "EVENT_DATAB_008"): ("Data Saïx", None),
    ("Event", "EVENT_DATAB_009"): ("Data Terra-Xehanort", "Keyblade Graveyard"),
    ("Event", "EVENT_DATAB_010"): ("Data Dark Riku", "San Fransokyo"),
    ("Event", "EVENT_DATAB_011"): ("Data Vanitas", "Monstropolis"),
    ("Event", "EVENT_DATAB_012"): ("Data Young Xehanort", "Toy Box"),
    ("Event", "EVENT_DATAB_013"): ("Data Xion", None),
}
DATA_BATTLE_REGIONS = frozenset(name for name, _ in DATA_BATTLE_PORTALS.values())


def create_regions(multiworld: MultiWorld, player: int, locations: list[dict],
                   logic_references: list[dict] = ()) -> None:
    menu = Region("Menu", player, multiworld)
    hub = Region(HUB_REGION_NAME, player, multiworld)

    entrance = Entrance(player, "Start KH3", menu)
    menu.exits.append(entrance)
    entrance.connect(hub)

    regions = [menu, hub]
    world_groups = defaultdict(list)
    for location in locations:
        source_key = chest_source_key(location)
        if source_key == ("VBonus", "Vbonus_082") or location.get("trigger_bridge_key") == "VBonus:Vbonus_082":
            # Opening Darkside precedes the hub and needs no portal keyblade.
            hub.locations.append(KH3Location(
                player, location["name"], location_name_to_id[location["name"]], hub))
            continue
        if source_key in DATA_BATTLE_PORTALS:
            # The room also exists without the optional all-fights Riku reward.
            world_groups.setdefault("Data Battles", [])
            battle, _ = DATA_BATTLE_PORTALS[source_key]
            world_groups[battle].append(location)
            continue
        region_name = (
            KEYBLADE_GRAVEYARD_REMIND_SHARED_REGION_NAME
            if source_key in SHARED_SKEIN_CHESTS
            else location.get('space_zone') or location["world"]
        )
        world_groups[region_name].append(location)

    for reference in logic_references:
        world_groups.setdefault(reference["world"], [])

    if "Space" in world_groups:
        from .Space import LANDING_WORLDS
        for world_name in LANDING_WORLDS:
            world_groups.setdefault(world_name, [])

    if "Level Ups" in world_groups:
        for world_name in LEVEL_UP_XP_SOURCE_REGION_NAMES:
            world_groups.setdefault(world_name, [])

    if "Lucky Emblems" in world_groups:
        # Every emblem world participates in milestone logic, even if no active
        # reward check created its region.
        for world_name, spot_requirements in LUCKY_EMBLEM_LOGIC_REQUIREMENTS_BY_WORLD.items():
            if spot_requirements:
                world_groups.setdefault(world_name, [])

    if "Olympus Coliseum" in world_groups or "Moogle Workshop" in world_groups:
        for world_name in COLISEUM_WORLD_COMPLETION_SOURCES:
            world_groups.setdefault(world_name, [])
    if any(row.get("type") == "photo_mission" for row in locations):
        world_groups.setdefault("100 Acre Wood", [])
    if "Ingredients" in world_groups:
        for alternatives in INGREDIENT_WORLD_SOURCES.values():
            for world_name in alternatives:
                world_groups.setdefault(world_name, [])
    if "Adversaries" in world_groups:
        for world_names in ADVERSARY_WORLDS.values():
            for world_name in world_names:
                world_groups.setdefault(world_name, [])

    world_regions = {name: Region(name, player, multiworld) for name in sorted(world_groups)}
    regions.extend(world_regions.values())
    for world_name, world_locations in sorted(world_groups.items()):
        region = world_regions[world_name]
        if world_name in DATA_BATTLE_REGIONS:
            parent = world_regions["Data Battles"]
        elif world_name in SPACE_REGIONS:
            parent = world_regions["Space"]
        else:
            parent = hub

        world_entrance = Entrance(player, f"To {world_name}", parent)
        parent.exits.append(world_entrance)
        world_entrance.connect(region)

        for location in sorted(world_locations, key=lambda entry: entry["name"]):
            region.locations.append(
                KH3Location(player, location["name"], location_name_to_id[location["name"]], region)
            )
            if location.get("type") == "adversary":
                # These optional checks have incomplete encounter/access logic.
                # Only filler and useful rewards are supported for every player.
                region.locations[-1].item_rule = lambda item: item.classification in (
                    ItemClassification.filler, ItemClassification.useful)

    final_door = Region("Final Door", player, multiworld)
    regions.append(final_door)

    final_entrance = Entrance(player, "To Final Door", hub)
    hub.exits.append(final_entrance)
    final_entrance.connect(final_door)

    final_door.locations.append(
        KH3Location(player, COMPLETION_LOCATION_NAME, None, final_door)
    )

    multiworld.regions.extend(regions)
