from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies, can_fly, weapon_is_at_least, rule_item, \
    armor_is_at_least
from .structs import CandyBox2LocationData


quest_forest_clear_location = CandyBox2LocationData(
    name="Forest Quest: Quest Cleared",
    id=1400,
    parent_region=CandyBox2Room.QUEST_THE_FOREST,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the enemies in the forest"
        ),
        CandyBox2RuleMethod(
            rule=can_fly(),
            explanation="Can fly over all the enemies in the forest"
        ),
    ]
)

quest_forest_locations = [
    quest_forest_clear_location
]