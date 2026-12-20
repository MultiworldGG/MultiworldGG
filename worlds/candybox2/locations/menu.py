from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies
from .structs import CandyBox2LocationData

hp_bar_location = CandyBox2LocationData(
    name="Candy Box: HP Bar Unlock",
    id=1,
    parent_region=None,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available from the start"
        )
    ]
)
throw_1630_candies_location = CandyBox2LocationData(
    name="Candy Box: Throw 1630 candies",
    id=2,
    parent_region=None,
    rules=[
        CandyBox2RuleMethod(
            rule=can_farm_candies(),
            explanation="Once you can farm candies, you can throw them out"
        )
    ]
)

menu_locations = [
    hp_bar_location,
    throw_1630_candies_location
]