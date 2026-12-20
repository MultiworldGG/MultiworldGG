import dataclasses
from enum import IntEnum
from typing import TYPE_CHECKING, override

from BaseClasses import CollectionState
from NetUtils import JSONMessagePart
from rule_builder.rules import Has, Rule, True_, CanReachLocation, False_, CanReachRegion
from .items import CandyBox2ItemName, candy_box_2_base_id, items
from .rooms import CandyBox2Room, entrance_friendly_names

if TYPE_CHECKING:
    from . import CandyBox2World
    from .locations import CandyBox2LocationData

weapons = [
    CandyBox2ItemName.NOTHING_WEAPON,
    CandyBox2ItemName.WOODEN_SWORD,
    CandyBox2ItemName.IRON_AXE,
    CandyBox2ItemName.POLISHED_SILVER_SWORD,
    CandyBox2ItemName.TROLLS_BLUDGEON,
    CandyBox2ItemName.MONKEY_WIZARD_STAFF,
    CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF,
    CandyBox2ItemName.TRIBAL_SPEAR,
    CandyBox2ItemName.SUMMONING_TRIBAL_SPEAR,
    CandyBox2ItemName.GIANT_SPOON,
    CandyBox2ItemName.SCYTHE,
    CandyBox2ItemName.GIANT_SPOON_OF_DOOM,
]

weapon_strength = [
    CandyBox2ItemName.NOTHING_WEAPON,
    CandyBox2ItemName.WOODEN_SWORD,
    CandyBox2ItemName.IRON_AXE,
    CandyBox2ItemName.TRIBAL_SPEAR,
    CandyBox2ItemName.MONKEY_WIZARD_STAFF,
    CandyBox2ItemName.POLISHED_SILVER_SWORD,
    CandyBox2ItemName.TROLLS_BLUDGEON,
    CandyBox2ItemName.SUMMONING_TRIBAL_SPEAR,
    CandyBox2ItemName.GIANT_SPOON,
    CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF,
    CandyBox2ItemName.GIANT_SPOON_OF_DOOM,
    CandyBox2ItemName.SCYTHE,
]

armors = [
    CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR,
    CandyBox2ItemName.KNIGHT_BODY_ARMOUR,
    CandyBox2ItemName.ENCHANTED_KNIGHT_BODY_ARMOUR,
]

room_parents = {
    CandyBox2Room.CASTLE: "MENU",
    CandyBox2Room.TOWER: CandyBox2Room.CASTLE.value,
    CandyBox2Room.VILLAGE_SHOP: "MENU",
    CandyBox2Room.VILLAGE_FURNISHED_HOUSE: "MENU",
    CandyBox2Room.VILLAGE_QUEST_HOUSE: "MENU",
    CandyBox2Room.QUEST_THE_CELLAR: CandyBox2Room.VILLAGE_QUEST_HOUSE.value,
    CandyBox2Room.VILLAGE_FORGE: "MENU",
    CandyBox2Room.VILLAGE_MINIGAME: "MENU",
    CandyBox2Room.SQUIRREL_TREE: "MENU",
    CandyBox2Room.LONELY_HOUSE: "MENU",
    CandyBox2Room.QUEST_THE_DESERT: "MENU",
    CandyBox2Room.POGO_STICK_SPOT: "MENU",
    CandyBox2Room.LOLLIPOP_FARM: "MENU",
    CandyBox2Room.WISHING_WELL: "MENU",
    CandyBox2Room.CAVE: "MENU",
    CandyBox2Room.QUEST_THE_OCTOPUS_KING: CandyBox2Room.CAVE.value,
    CandyBox2Room.QUEST_THE_NAKED_MONKEY_WIZARD: CandyBox2Room.CAVE.value,
    CandyBox2Room.DIG_SPOT: "MENU",
    CandyBox2Room.QUEST_THE_BRIDGE: "MENU",
    CandyBox2Room.SORCERESS_HUT: "MENU",
    CandyBox2Room.PIER: "MENU",
    CandyBox2Room.QUEST_THE_SEA: CandyBox2Room.PIER.value,
    CandyBox2Room.LIGHTHOUSE: CandyBox2Room.PIER.value,
    CandyBox2Room.QUEST_THE_FOREST: "MENU",
    CandyBox2Room.HOLE: "MENU",
    CandyBox2Room.QUEST_THE_HOLE: CandyBox2Room.HOLE.value,
    CandyBox2Room.QUEST_THE_CASTLE_ENTRANCE: "MENU",
    CandyBox2Room.QUEST_THE_GIANT_NOUGAT_MONSTER: CandyBox2Room.CASTLE.value,
    CandyBox2Room.QUEST_THE_CASTLE_TRAP_ROOM: CandyBox2Room.CASTLE.value,
    CandyBox2Room.CASTLE_DARK_ROOM: CandyBox2Room.CASTLE.value,
    CandyBox2Room.CASTLE_BAKEHOUSE: CandyBox2Room.CASTLE.value,
    CandyBox2Room.QUEST_THE_CASTLE_EGG_ROOM: CandyBox2Room.CASTLE.value,
    CandyBox2Room.DRAGON: CandyBox2Room.CASTLE.value,
    CandyBox2Room.QUEST_HELL: CandyBox2Room.DRAGON.value,
    CandyBox2Room.QUEST_THE_DEVELOPER: CandyBox2Room.DRAGON.value,
    CandyBox2Room.DESERT_FORTRESS: "MENU",
    CandyBox2Room.QUEST_THE_XINOPHERYDON: CandyBox2Room.DESERT_FORTRESS.value,
    CandyBox2Room.QUEST_THE_TEAPOT: CandyBox2Room.DESERT_FORTRESS.value,
    CandyBox2Room.QUEST_THE_LEDGE_ROOM: CandyBox2Room.DESERT_FORTRESS.value,
    CandyBox2Room.QUEST_THE_X_POTION: "MENU",
}

@dataclasses.dataclass()
class HasStartWeapon(Rule["CandyBox2World"], game="Candy Box 2"):
    weapon: "CandyBox2ItemName"

    @override
    def _instantiate(self, world: "CandyBox2World") -> Rule.Resolved:
        return self.Resolved(weapon=self.weapon, starting_weapon=world.resolved_options.starting_weapon, player=world.player, caching_enabled=getattr(world, "rule_caching_enabled", False))

    class Resolved(Rule.Resolved):
        weapon: "CandyBox2ItemName"
        starting_weapon: int

        @override
        def _evaluate(self, state: CollectionState) -> bool:
            for item in items:
                if items[item].code - candy_box_2_base_id == self.starting_weapon and item == self.weapon:
                    return True
            return False

        @override
        def item_dependencies(self) -> dict[str, set[int]]:
            return {self.weapon: {id(self)}}

        @override
        def explain_json(self, state: CollectionState | None = None) -> list[JSONMessagePart]:
            # this method can be overridden to display custom explanations
            return [
                {"type": "text", "text": "Has start weapon "},
                {"type": "color", "color": "green", "text": str(self.weapon)},
            ]

class RuleCountInequality(IntEnum):
    LESS_THAN = 0
    LESS_THAN_OR_EQUAL_TO = 1
    EQUAL_TO = 2
    GREATER_THAN_OR_EQUAL_TO = 3
    GREATER_THAN = 4

@dataclasses.dataclass()
class HasCount(Rule["CandyBox2World"], game="Candy Box 2"):
    item: str
    required: int
    inequality: RuleCountInequality

    @override
    def _instantiate(self, world: "CandyBox2World") -> Rule.Resolved:
        return self.Resolved(item=self.item, required=self.required, inequality=self.inequality, player=world.player,
                             caching_enabled=getattr(world, "rule_caching_enabled", False))

    class Resolved(Rule.Resolved):
        item: str
        required: int
        inequality: RuleCountInequality

        @override
        def _evaluate(self, state: CollectionState) -> bool:
            if self.inequality == RuleCountInequality.EQUAL_TO:
                return self.item_count(state, self.player) == self.required
            if self.inequality == RuleCountInequality.LESS_THAN:
                return self.item_count(state, self.player) < self.required
            if self.inequality == RuleCountInequality.LESS_THAN_OR_EQUAL_TO:
                return self.item_count(state, self.player) <= self.required
            if self.inequality == RuleCountInequality.GREATER_THAN:
                return self.item_count(state, self.player) > self.required
            if self.inequality == RuleCountInequality.GREATER_THAN_OR_EQUAL_TO:
                return self.item_count(state, self.player) >= self.required
            raise Exception("Tried to evaluate a count expression with invalid inequality operator")

        def item_count(self, state: CollectionState, player: int):
            if self.item == "chocolate":
                return (
                    state.count(CandyBox2ItemName.CHOCOLATE_BAR.value, player)
                    + (4 * state.count(CandyBox2ItemName.FOUR_CHOCOLATE_BARS.value, player))
                    + (3 * state.count(CandyBox2ItemName.THREE_CHOCOLATE_BARS.value, player))
                )
            if self.item == "lollipop":
                return state.count(CandyBox2ItemName.THREE_LOLLIPOPS.value, player) * 3 + state.count(
                    CandyBox2ItemName.LOLLIPOP.value, player
                )
            raise Exception("Tried to evaluate a count expression with invalid item name")

        @override
        def item_dependencies(self) -> dict[str, set[int]]:
            return {
                CandyBox2ItemName.CHOCOLATE_BAR: {id(self)},
                CandyBox2ItemName.FOUR_CHOCOLATE_BARS: {id(self)},
                CandyBox2ItemName.THREE_CHOCOLATE_BARS: {id(self)},
                CandyBox2ItemName.THREE_LOLLIPOPS: {id(self)},
                CandyBox2ItemName.LOLLIPOP: {id(self)},
            }

        @override
        def explain_json(self, state: CollectionState | None = None) -> list[JSONMessagePart]:
            messages: list[JSONMessagePart] = [
                {"type": "text", "text": "Has "},
                self.json_ineq(),
                {"type": "color", "color": "salmon", "text": str(self.required)},
                {"type": "text", "text": " "},
                {"type": "color", "color": "blue", "text": self.item}
            ]
            if state is not None:
                messages += [
                    {"type": "text", "text": " (currently have "},
                    {"type": "color", "color": "salmon", "text": str(self.item_count(state, self.player))},
                    {"type": "text", "text": ")"}
                ]
            return messages

        def json_ineq(self) -> JSONMessagePart:
            match self.inequality:
                case RuleCountInequality.LESS_THAN:
                    return {"type": "text", "color": "green", "text": "less than "}
                case RuleCountInequality.LESS_THAN_OR_EQUAL_TO:
                    return {"type": "text", "color": "green", "text": "less than or equal to "}
                case RuleCountInequality.GREATER_THAN:
                    return {"type": "text", "color": "green", "text": "greater than "}
                case RuleCountInequality.GREATER_THAN_OR_EQUAL_TO:
                    return {"type": "text", "color": "green", "text": "greater than or equal to "}
                case RuleCountInequality.EQUAL_TO:
                    return {"type": "text", "color": "green", "text": "exactly "}


class CandyBox2RuleMethod:
    rule: Rule["CandyBox2World"]
    explanation: str

    def __init__(self, rule: Rule["CandyBox2World"], explanation: str):
        self.rule = rule
        self.explanation = explanation


class CandyBox2Castable(IntEnum):
    ACID_RAIN = 0
    FIREBALL = 1
    TELEPORT = 2
    ERASE_MAGIC = 3
    THORNS_SHIELD = 4
    OBSIDIAN_WALL = 5
    BLACK_DEMONS = 6
    BLACK_HOLE = 7


def rule_item(item: "CandyBox2ItemName", count: int = 1):
    return Has(item.value, count)


def rule_room(room: "CandyBox2Room"):
    return CanReachRegion(entrance_friendly_names[room])


def rule_location(location: "CandyBox2LocationData"):
    return CanReachLocation(location.name)


def no_conditions() -> Rule:
    return True_()


def has_weapon(weapon: CandyBox2ItemName):
    return (
        rule_item(weapon)
        | rule_item(CandyBox2ItemName.PROGRESSIVE_WEAPON, weapons.index(weapon))
        | HasStartWeapon(weapon=weapon)
    )


def weapon_is_at_least(minimum_weapon: CandyBox2ItemName):
    condition: Rule = False_()
    for weapon in weapon_strength[weapon_strength.index(minimum_weapon) :]:
        condition = condition | has_weapon(weapon)
    return condition


def armor_is_at_least(minimum_armor: CandyBox2ItemName):
    condition: Rule = False_()
    for armor in armors[armors.index(minimum_armor) :]:
        condition = condition | rule_item(armor)
    return condition


def can_cast(castable: CandyBox2Castable):
    match castable:
        case CandyBox2Castable.ACID_RAIN:
            return (
                rule_item(CandyBox2ItemName.BEGINNERS_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 1)
                | rule_item(CandyBox2ItemName.ACID_RAIN_SPELL)
            )
        case CandyBox2Castable.FIREBALL:
            return (
                rule_item(CandyBox2ItemName.BEGINNERS_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 1)
                | rule_item(CandyBox2ItemName.FIREBALL_SPELL)
            )
        case CandyBox2Castable.TELEPORT:
            return (
                rule_item(CandyBox2ItemName.BEGINNERS_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 1)
                | rule_item(CandyBox2ItemName.TELEPORT_SPELL)
            )
        case CandyBox2Castable.ERASE_MAGIC:
            return (
                rule_item(CandyBox2ItemName.ADVANCED_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 2)
                | rule_item(CandyBox2ItemName.ERASE_MAGIC_SPELL)
            )
        case CandyBox2Castable.THORNS_SHIELD:
            return (
                rule_item(CandyBox2ItemName.ADVANCED_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 2)
                | rule_item(CandyBox2ItemName.THORNS_SHIELD_SPELL)
            )
        case CandyBox2Castable.OBSIDIAN_WALL:
            return (
                rule_item(CandyBox2ItemName.BLACK_MAGIC_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 3)
                | rule_item(CandyBox2ItemName.OBSIDIAN_WALL_SPELL)
            )
        case CandyBox2Castable.BLACK_DEMONS:
            return (
                rule_item(CandyBox2ItemName.BLACK_MAGIC_GRIMOIRE)
                | rule_item(CandyBox2ItemName.PROGRESSIVE_GRIMOIRE, 3)
                | rule_item(CandyBox2ItemName.BLACK_DEMONS_SPELL)
            )
        case CandyBox2Castable.BLACK_HOLE:
            return rule_item(CandyBox2ItemName.PURPLE_FIN)
    return None


def has_at_least_chocolates(chocolates: int):
    return HasCount(
        "chocolate", chocolates, RuleCountInequality.GREATER_THAN_OR_EQUAL_TO
    )


def has_all_chocolates():
    return has_at_least_chocolates(13)


# Allows the player to plant enough lollipops at the farm for 1/minute
def can_grow_lollipops():
    return (
        HasCount(
            "lollipop", 9, RuleCountInequality.GREATER_THAN_OR_EQUAL_TO
        )
        & rule_room(CandyBox2Room.LOLLIPOP_FARM)
    )


def can_farm_lollipops():
    return (
        can_grow_lollipops()
        & rule_item(CandyBox2ItemName.PITCHFORK)
        & rule_item(CandyBox2ItemName.SHELL_POWDER)
        & rule_item(CandyBox2ItemName.GREEN_FIN)
    )


# Ideally allows the player to stumble upon a quest they can use to farm candies
def can_farm_candies():
    return can_farm_lollipops()


def has_projectiles():
    return (
        rule_item(CandyBox2ItemName.RED_ENCHANTED_GLOVES)
        | rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS)
        | rule_item(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF)
    )


def can_jump():
    return (
        (rule_item(CandyBox2ItemName.ROCKET_BOOTS) | rule_item(CandyBox2ItemName.DESERT_BIRD_FEATHER))
        & rule_item(CandyBox2ItemName.POGO_STICK)
    ) | rule_item(CandyBox2ItemName.PROGRESSIVE_JUMP, 2)


def can_fly():
    return (rule_item(CandyBox2ItemName.ROCKET_BOOTS) & rule_item(CandyBox2ItemName.POGO_STICK)) | rule_item(
        CandyBox2ItemName.PROGRESSIVE_JUMP, 3
    )


def can_escape_hole():
    return can_fly() | can_cast(CandyBox2Castable.TELEPORT)


def can_brew(also_require_lollipops: bool):
    if also_require_lollipops:
        return rule_item(CandyBox2ItemName.SORCERESS_CAULDRON) & can_farm_candies() & can_farm_lollipops()

    return rule_item(CandyBox2ItemName.SORCERESS_CAULDRON) & can_farm_candies()


def can_heal():
    return can_brew(False) | rule_item(CandyBox2ItemName.PINK_ENCHANTED_GLOVES)


def sea_entrance():
    return (
        weapon_is_at_least(CandyBox2ItemName.SUMMONING_TRIBAL_SPEAR)
        & has_projectiles()
        & armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
        & can_heal()
    )

def can_beat_sharks():
    return sea_entrance() & weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF)

