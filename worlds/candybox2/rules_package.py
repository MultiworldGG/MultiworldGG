from json import JSONEncoder
from typing import TYPE_CHECKING

from .locations import CandyBox2LocationData, extra_location_count, generate_filter_categories, CandyBox2Location, \
    filler_locations, locations
from .locations.sea import purple_fin_location
from .regions import CandyBox2Region, CandyBox2RoomRegion
from .rooms import CandyBox2Room, entrance_friendly_names
from rule_builder.rules import Rule, True_, False_
from .rules import room_parents, rule_item, rule_room, weapon_is_at_least, can_brew, rule_location, CandyBox2RuleMethod
from .expected_client_version import EXPECTED_CLIENT_VERSION
from .goal_condition import GoalCondition
from .items import CandyBox2ItemName, items

if TYPE_CHECKING:
    from . import CandyBox2World

class CandyBox2RulesPackage(JSONEncoder):
    expected_client_version: str
    locations: dict[str, "CandyBox2LocationData"]
    location_rules: dict[str, list["CandyBox2RuleMethod"]]
    room_rules: dict["CandyBox2Room", Rule]
    location_parents: dict[str, CandyBox2Room]
    room_exits: dict["CandyBox2Room", list["CandyBox2Room"]]
    items: dict[str, str]
    regions: dict[str, str]
    goal_rules: dict[str, Rule]

    def __init__(
        self,
        expected_client_version: str = "",
        *,
        skipkeys=False,
        ensure_ascii=True,
        check_circular=True,
        allow_nan=True,
        sort_keys=False,
        indent=None,
        separators=None,
        default=None,
    ):
        super().__init__(
            skipkeys=skipkeys,
            ensure_ascii=ensure_ascii,
            check_circular=check_circular,
            allow_nan=allow_nan,
            sort_keys=sort_keys,
            indent=indent,
            separators=separators,
            default=default,
        )
        self.expected_client_version = expected_client_version
        self.locations = {location.name: location for location in locations}
        self.location_rules = {}
        self.room_rules = {}
        self.location_parents = {}
        self.room_exits = {}
        self.items = {}
        self.regions = {}
        self.goal_rules = {}

    def set_goal_rule(self, rule_name: str, goal_rule: Rule):
        self.goal_rules[rule_name] = goal_rule

    def add_location_rule(
        self,
        location: str,
        rule: list[CandyBox2RuleMethod],
        parent: CandyBox2Room | None,
    ):
        if len(rule) != 0:
            self.location_rules[location] = rule
        self.location_parents[location] = parent

    def add_room_rule(self, room: "CandyBox2Room", rule: Rule):
        self.room_rules[room] = rule

    def assign_room_exits(self, room: "CandyBox2Room", exits: list["CandyBox2Room"]):
        self.room_exits[room] = exits

    def default(self, o: "CandyBox2RulesPackage"):
        return {
            "expectedClientVersion": o.expected_client_version,
            "locations": {location.id: name for name, location in o.locations.items()},
            "locationParents": {
                o.locations[location].id: room.value
                for location, room in o.location_parents.items()
                if room is not None
            },
            "roomExits": {room.value: [exit.value for exit in exits] for room, exits in o.room_exits.items()},
            "rules": {
                "locations": {o.locations[location].id: [
                    {
                        "explanation": individual_rule.explanation,
                        "rule": individual_rule.rule.to_dict()
                    } for individual_rule in rule
                ] for location, rule in o.location_rules.items()},
                "rooms": {room: rule.to_dict() for room, rule in o.room_rules.items()},
            },
            "goal": {rule_name: rule.to_dict() for rule_name, rule in o.goal_rules.items()},
            "items": o.items,
            "regions": o.regions,
        }

    def apply_location_rules(self, world: "CandyBox2World", player: int):
        for target, rule in self.location_rules.items():
            try:
                rule_builder_rule = False_()
                for individual_rule in rule:
                    rule_builder_rule = rule_builder_rule | individual_rule.rule

                world.set_rule(
                    world.get_location(target),
                    rule_builder_rule,
                )
            except KeyError:
                pass

    def apply_room_rules(self, rooms: dict[str, CandyBox2Region], world: "CandyBox2World", player: int):
        generated_entrances = []
        selected_filler_locations = []

        # Add filler locations
        extra_location_num = extra_location_count(world)
        if extra_location_num > 0:
            current_filter_categories = generate_filter_categories()

            for i in range(extra_location_num):
                non_empty_filler_categories = [category for category in current_filter_categories if len(category) > 0]
                if len(non_empty_filler_categories) == 0:
                    world.raise_error("Not enough filler locations available. Please raise a bug in the Candy Box 2 channel. Include the YAML file for this player.")

                # Select a random category
                selected_filter_category = world.random.choice(non_empty_filler_categories)
                selected_location = world.random.choice(selected_filter_category)
                selected_filter_category.remove(selected_location)
                selected_filler_locations.append(selected_location.name)

        for target, region in rooms.items():
            rule = self.room_rules.get(target)
            if rule is None:
                rule = True_()

            region.locations += [
                CandyBox2Location(player, location_name, self.locations[location_name].id, region)
                for location_name in [
                    location
                    for location, room in self.location_parents.items()
                    if room == (None if target == "MENU" else target)
                ]
                if location_name in selected_filler_locations or (self.locations[location_name].is_included(world) and location_name not in filler_locations)
            ]

            parent = room_parents.get("MENU" if target is None else target)
            if parent is not None:
                entrance = rooms[parent].connect(
                    region,
                    None,
                )
                world.set_rule(entrance, rule)
                if type(region) is CandyBox2RoomRegion:
                    generated_entrances.append(entrance)
                # if rule is not None:
                #     for indirect_region in rule.indirection_required():
                #         world.multiworld.register_indirect_condition(rooms[indirect_region], entrance)

        return generated_entrances


def generate_rules_package():
    rules_package = CandyBox2RulesPackage(EXPECTED_CLIENT_VERSION)
    generate_rules_package_location_rules(rules_package)
    generate_rules_package_room_rules(rules_package)
    generate_rules_package_exits(rules_package)
    generate_rules_package_constants(rules_package)

    for condition in GoalCondition:
        rules_package.set_goal_rule(condition.name, generate_rules_package_rule_segment(condition))

    return rules_package


def generate_rules_package_location_rules(rules_package: CandyBox2RulesPackage):
    for location in locations:
        rules_package.add_location_rule(
            location.name,
            location.rules,
            location.parent_region
        )


def generate_rules_package_room_rules(rules_package: CandyBox2RulesPackage):
    rules_package.add_room_rule(CandyBox2Room.SQUIRREL_TREE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 1))
    rules_package.add_room_rule(CandyBox2Room.LONELY_HOUSE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 1))
    rules_package.add_room_rule(
        CandyBox2Room.DIG_SPOT, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 1) & rule_room(CandyBox2Room.CAVE)
    )
    rules_package.add_room_rule(CandyBox2Room.QUEST_THE_DESERT, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 1))
    rules_package.add_room_rule(CandyBox2Room.LOLLIPOP_FARM, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 2))
    rules_package.add_room_rule(CandyBox2Room.QUEST_THE_BRIDGE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 2))
    rules_package.add_room_rule(CandyBox2Room.WISHING_WELL, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 2))
    rules_package.add_room_rule(CandyBox2Room.POGO_STICK_SPOT, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 2))
    rules_package.add_room_rule(CandyBox2Room.CAVE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 2))
    rules_package.add_room_rule(CandyBox2Room.SORCERESS_HUT, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 3))
    rules_package.add_room_rule(CandyBox2Room.QUEST_THE_FOREST, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 4))
    rules_package.add_room_rule(CandyBox2Room.PIER, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 4))
    rules_package.add_room_rule(CandyBox2Room.HOLE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 5))
    rules_package.add_room_rule(
        CandyBox2Room.QUEST_THE_CASTLE_ENTRANCE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 5)
    )
    rules_package.add_room_rule(CandyBox2Room.CASTLE, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 6))
    rules_package.add_room_rule(CandyBox2Room.TOWER, rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 7))
    rules_package.add_room_rule(CandyBox2Room.VILLAGE_MINIGAME, rule_item(CandyBox2ItemName.THIRD_HOUSE_KEY))
    rules_package.add_room_rule(
        CandyBox2Room.DESERT_FORTRESS,
        rule_item(CandyBox2ItemName.DESERT_FORTRESS_KEY) & rule_item(CandyBox2ItemName.PROGRESSIVE_WORLD_MAP, 1),
    )
    rules_package.add_room_rule(CandyBox2Room.QUEST_THE_CELLAR, weapon_is_at_least(CandyBox2ItemName.WOODEN_SWORD))
    rules_package.add_room_rule(CandyBox2Room.QUEST_THE_X_POTION, can_brew(True))


def generate_rules_package_exits(rules_package: CandyBox2RulesPackage):
    rules_package.assign_room_exits(
        CandyBox2Room.VILLAGE,
        [
            CandyBox2Room.VILLAGE_SHOP,
            CandyBox2Room.VILLAGE_FORGE,
            CandyBox2Room.VILLAGE_MINIGAME,
            CandyBox2Room.VILLAGE_QUEST_HOUSE,
            CandyBox2Room.VILLAGE_FURNISHED_HOUSE,
            CandyBox2Room.QUEST_THE_X_POTION,
        ],
    )
    rules_package.assign_room_exits(CandyBox2Room.VILLAGE_QUEST_HOUSE, [CandyBox2Room.QUEST_THE_CELLAR])
    rules_package.assign_room_exits(
        CandyBox2Room.WORLD_MAP,
        [
            CandyBox2Room.SQUIRREL_TREE,
            CandyBox2Room.LONELY_HOUSE,
            CandyBox2Room.DIG_SPOT,
            CandyBox2Room.QUEST_THE_DESERT,
            CandyBox2Room.DESERT_FORTRESS,
            CandyBox2Room.LOLLIPOP_FARM,
            CandyBox2Room.WISHING_WELL,
            CandyBox2Room.POGO_STICK_SPOT,
            CandyBox2Room.QUEST_THE_BRIDGE,
            CandyBox2Room.SORCERESS_HUT,
            CandyBox2Room.CAVE,
            CandyBox2Room.PIER,
            CandyBox2Room.QUEST_THE_FOREST,
            CandyBox2Room.HOLE,
            CandyBox2Room.QUEST_THE_CASTLE_ENTRANCE,
            CandyBox2Room.CASTLE,
        ],
    )
    rules_package.assign_room_exits(
        CandyBox2Room.DESERT_FORTRESS,
        [CandyBox2Room.QUEST_THE_LEDGE_ROOM, CandyBox2Room.QUEST_THE_XINOPHERYDON, CandyBox2Room.QUEST_THE_TEAPOT],
    )
    rules_package.assign_room_exits(
        CandyBox2Room.CAVE, [CandyBox2Room.QUEST_THE_NAKED_MONKEY_WIZARD, CandyBox2Room.QUEST_THE_OCTOPUS_KING]
    )
    rules_package.assign_room_exits(CandyBox2Room.PIER, [CandyBox2Room.QUEST_THE_SEA, CandyBox2Room.LIGHTHOUSE])
    rules_package.assign_room_exits(CandyBox2Room.HOLE, [CandyBox2Room.QUEST_THE_HOLE])
    rules_package.assign_room_exits(
        CandyBox2Room.CASTLE,
        [
            CandyBox2Room.CASTLE_DARK_ROOM,
            CandyBox2Room.CASTLE_BAKEHOUSE,
            CandyBox2Room.QUEST_THE_CASTLE_EGG_ROOM,
            CandyBox2Room.QUEST_THE_CASTLE_TRAP_ROOM,
            CandyBox2Room.QUEST_THE_GIANT_NOUGAT_MONSTER,
            CandyBox2Room.DRAGON,
            CandyBox2Room.TOWER,
        ],
    )
    rules_package.assign_room_exits(CandyBox2Room.DRAGON, [CandyBox2Room.QUEST_THE_DEVELOPER, CandyBox2Room.QUEST_HELL])


def generate_rules_package_rule_segment(rule_segment: GoalCondition):
    match rule_segment:
        case GoalCondition.PLAY_STONES:
            return rule_item(CandyBox2ItemName.TALKING_CANDY) & \
                rule_item(CandyBox2ItemName.LOCKED_CANDY_BOX)
        case GoalCondition.DIE_TO_CASTLE_TRAP_ROOM:
            return rule_room(CandyBox2Room.QUEST_THE_CASTLE_TRAP_ROOM) & \
                rule_item(CandyBox2ItemName.LOCKED_CANDY_BOX)
        case GoalCondition.SWIM_3000_METERS:
            return rule_room(CandyBox2Room.QUEST_THE_SEA) & \
                rule_location(purple_fin_location) & \
                rule_item(CandyBox2ItemName.LOCKED_CANDY_BOX)


def generate_rules_package_constants(rules_package: CandyBox2RulesPackage):
    rules_package.items = {item_data.code: item for item, item_data in items.items()}
    rules_package.regions = {code: name for code, name in entrance_friendly_names.items()}


def generate_rules_package_goal_rule(world: "CandyBox2World"):
    goal_rule = True_()

    goal_conditions = world.goal_conditions()

    for condition in goal_conditions:
        goal_rule &= generate_rules_package_rule_segment(condition)

    return goal_rule
