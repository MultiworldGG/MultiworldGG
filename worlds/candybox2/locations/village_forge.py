from .cave import cave_exit_location
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, rule_location, can_farm_candies, rule_room
from .structs import CandyBox2LocationData

lollipop_on_exhaust_chute_location = CandyBox2LocationData(
    name="Forge: Inconspicuous Lollipop",
    id=2600,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once forge is unlocked"
        )
    ]
)
forge_wooden_sword_location = CandyBox2LocationData(
    name="Forge: Wooden Sword",
    id=2601,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once forge is unlocked"
        )
    ]
)
forge_iron_axe_location = CandyBox2LocationData(
    name="Forge: Iron Axe",
    id=2700,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_location(forge_wooden_sword_location),
            explanation="Available once wooden sword is purchased"
        )
    ]
)
forge_polished_silver_sword_location = CandyBox2LocationData(
    name="Forge: Polished Silver Sword",
    id=2800,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=can_farm_candies() & rule_location(forge_iron_axe_location),
            explanation="Available once iron axe is purchased, requires that you have enough a significant amount of candy production to purchase"
        )
    ]
)
forge_lightweight_body_armour_location = CandyBox2LocationData(
    name="Forge: Lightweight Body Armour",
    id=2900,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_farm_candies() &
                rule_location(cave_exit_location) &
                rule_location(forge_polished_silver_sword_location)
            ),
            explanation="Available once polished silver sword is purchased, requires that you have enough a significant amount of candy production to purchase and that the cave is accessible"
        )
    ]
)
forge_scythe_location = CandyBox2LocationData(
    name="Forge: Scythe",
    id=3000,
    parent_region=CandyBox2Room.VILLAGE_FORGE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_farm_candies() &
                rule_room(CandyBox2Room.DRAGON) &
                rule_location(forge_lightweight_body_armour_location)
            ),
            explanation="Available once lightweight body armour is purchased, requires that you have enough a significant amount of candy production to purchase and that the dragon is accessible"
        )
    ]
)

village_forge_locations = [
    lollipop_on_exhaust_chute_location,
    forge_wooden_sword_location,
    forge_iron_axe_location,
    forge_polished_silver_sword_location,
    forge_lightweight_body_armour_location,
    forge_scythe_location
]