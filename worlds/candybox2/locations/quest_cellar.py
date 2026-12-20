from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies
from .structs import CandyBox2LocationData


quest_cellar_clear_location = CandyBox2LocationData(
    name="Cellar Quest: Quest Cleared",
    id=300,
    parent_region=CandyBox2Room.QUEST_THE_CELLAR,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once cellar is unlocked"
        )
    ]
)

quest_cellar_locations = [
    quest_cellar_clear_location
]