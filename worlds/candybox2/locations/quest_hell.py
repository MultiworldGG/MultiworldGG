from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item, armor_is_at_least, can_cast, CandyBox2Castable, has_weapon


quest_hell_clear_location = CandyBox2LocationData(
    name="Hell Quest: Devil Defeated",
    id=2300,
    parent_region=CandyBox2Room.QUEST_HELL,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_cast(CandyBox2Castable.BLACK_DEMONS) &
                rule_item(CandyBox2ItemName.UNICORN_HORN) &
                rule_item(CandyBox2ItemName.BOOTS_OF_INTROSPECTION) &
                armor_is_at_least(CandyBox2ItemName.ENCHANTED_KNIGHT_BODY_ARMOUR) &
                rule_item(CandyBox2ItemName.PINK_ENCHANTED_GLOVES) &
                has_weapon(CandyBox2ItemName.ENCHANTED_MONKEY_WIZARD_STAFF)
            ),
            explanation="Requires that you are strong enough to defeat the devil"
        )
    ]
)

quest_hell_locations = [
    quest_hell_clear_location
]