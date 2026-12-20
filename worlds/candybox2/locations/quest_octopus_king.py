from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, weapon_is_at_least, rule_item, armor_is_at_least

quest_octopus_king_clear_location = CandyBox2LocationData(
    name="Octopus King Quest: Octopus King Defeated",
    id=1900,
    parent_region=CandyBox2Room.QUEST_THE_OCTOPUS_KING,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                rule_item(CandyBox2ItemName.SORCERESS_CAULDRON) &
                weapon_is_at_least(CandyBox2ItemName.TROLLS_BLUDGEON) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the Octopus King"
        ),
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.PURPLE_FIN),
            explanation="Purple Fin can spawn a black hole to defeat the Octopus King"
        )
    ]
)

quest_octopus_king_locations = [
    quest_octopus_king_clear_location
]