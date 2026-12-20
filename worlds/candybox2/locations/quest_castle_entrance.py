from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, can_fly, weapon_is_at_least, rule_item, armor_is_at_least
from .structs import CandyBox2LocationData


quest_castle_entrance_clear_location = CandyBox2LocationData(
    name="Castle Entrance Quest: Quest Cleared",
    id=1500,
    parent_region=CandyBox2Room.QUEST_THE_CASTLE_ENTRANCE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the knights"
        ),
        CandyBox2RuleMethod(
            rule=can_fly(),
            explanation="Can fly over the castle entrance"
        ),
    ]
)
quest_castle_knight_body_armour_get_location = CandyBox2LocationData(
    name="Castle Entrance Quest: Get Knight Body Armour",
    id=1501,
    parent_region=CandyBox2Room.QUEST_THE_CASTLE_ENTRANCE,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                weapon_is_at_least(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the knights"
        )
    ]
)

quest_castle_entrance_locations = [
    quest_castle_entrance_clear_location,
    quest_castle_knight_body_armour_get_location
]