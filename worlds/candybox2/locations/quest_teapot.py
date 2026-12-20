from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, weapon_is_at_least, rule_item, armor_is_at_least


quest_teapot_clear_location = CandyBox2LocationData(
    name="Teapot Quest: Teapot Defeated",
    id=3900,
    parent_region=CandyBox2Room.QUEST_THE_TEAPOT,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                weapon_is_at_least(CandyBox2ItemName.SCYTHE) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_OBSIDIAN) &
                rule_item(CandyBox2ItemName.SORCERESS_CAULDRON) &
                rule_item(CandyBox2ItemName.XINOPHERYDON_CLAW)
            ),
            explanation="Probably powerful enough to defeat the teapot in a reasonable time"
        )
    ]
)

quest_teapot_locations = [
    quest_teapot_clear_location
]