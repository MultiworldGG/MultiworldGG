from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item

quest_x_clear_location = CandyBox2LocationData(
    name="X Potion Quest: Yourself Defeated",
    id=4800,
    parent_region=CandyBox2Room.QUEST_THE_X_POTION,
    rules=[
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN),
            explanation="Requires that you have extra confidence"
        )
    ]
)

quest_x_locations = [
    quest_x_clear_location
]