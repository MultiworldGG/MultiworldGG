from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, rule_item, can_fly, can_jump, can_cast, CandyBox2Castable, has_weapon

quest_ledge_clear_location = CandyBox2LocationData(
    name="Ledge Quest: Chest Opened",
    id=4100,
    parent_region=CandyBox2Room.QUEST_THE_LEDGE_ROOM,
    rules=[
        CandyBox2RuleMethod(
            rule=can_fly(),
            explanation="Can fly to the chest to open it"
        ),
        CandyBox2RuleMethod(
            rule=(
                rule_item(CandyBox2ItemName.BOOTS_OF_INTROSPECTION) &
                can_jump() &
                can_cast(CandyBox2Castable.TELEPORT) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_OBSIDIAN)
            ),
            explanation="Can spawn octopus kings on top of each other to reach the chest"
        ),
        CandyBox2RuleMethod(
            rule=(
                rule_item(CandyBox2ItemName.BOOTS_OF_INTROSPECTION) &
                can_jump() &
                can_cast(CandyBox2Castable.TELEPORT) &
                has_weapon(CandyBox2ItemName.SUMMONING_TRIBAL_SPEAR)
            ),
            explanation="Can spawn tribal warriors on top of each other to reach the chest"
        )
    ]
)

quest_ledge_locations = [
    quest_ledge_clear_location
]