from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, weapon_is_at_least, rule_item, armor_is_at_least, can_cast, CandyBox2Castable


quest_monkey_wizard_clear_location = CandyBox2LocationData(
    name="Monkey Wizard Quest: Monkey Wizard Defeated",
    id=2000,
    parent_region=CandyBox2Room.QUEST_THE_NAKED_MONKEY_WIZARD,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                rule_item(CandyBox2ItemName.BOOTS_OF_INTROSPECTION) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_JASPERS) &
                can_cast(CandyBox2Castable.TELEPORT) &
                weapon_is_at_least(CandyBox2ItemName.TROLLS_BLUDGEON) &
                armor_is_at_least(CandyBox2ItemName.LIGHTWEIGHT_BODY_ARMOUR)
            ),
            explanation="Requires that you are strong enough to defeat the Naked Monkey Wizard"
        ),
        CandyBox2RuleMethod(
            rule=rule_item(CandyBox2ItemName.PURPLE_FIN),
            explanation="Purple Fin can spawn a black hole to defeat the Octopus King"
        )
    ]
)

quest_monkey_wizard_locations = [
    quest_monkey_wizard_clear_location
]