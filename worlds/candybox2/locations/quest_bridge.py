from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions, can_farm_candies, weapon_is_at_least, rule_item
from .structs import CandyBox2LocationData


quest_bridge_clear_location = CandyBox2LocationData(
    name="Bridge Quest: Troll Defeated",
    id=1200,
    parent_region=CandyBox2Room.QUEST_THE_BRIDGE,
    rules=[
        CandyBox2RuleMethod(
            rule=weapon_is_at_least(CandyBox2ItemName.POLISHED_SILVER_SWORD),
            explanation="Vanilla expects you to defeat the troll with the Polished Silver Sword"
        ),
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.PURPLE_FIN),
            explanation="Purple Fin can spawn a black hole to defeat the troll"
        )
    ]
)
quest_troll_bludgeon_get_location = CandyBox2LocationData(
    name="Bridge Quest: Get Troll's Bludgeon",
    id=1201,
    parent_region=CandyBox2Room.QUEST_THE_BRIDGE,
    rules=[
        CandyBox2RuleMethod(
            rule=weapon_is_at_least(CandyBox2ItemName.POLISHED_SILVER_SWORD),
            explanation="Vanilla expects you to defeat the troll with the Polished Silver Sword"
        ),
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.PURPLE_FIN),
            explanation="Purple Fin can spawn a black hole to defeat the troll"
        )
    ]
)

quest_bridge_locations = [
    quest_bridge_clear_location,
    quest_troll_bludgeon_get_location
]