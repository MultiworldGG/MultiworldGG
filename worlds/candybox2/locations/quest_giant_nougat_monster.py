from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, can_cast, weapon_is_at_least, rule_item, CandyBox2Castable

quest_giant_nougat_monster_clear_location = CandyBox2LocationData(
    name="Nougat Monster Quest: Giant Nougat Monster Defeated",
    id=1600,
    parent_region=CandyBox2Room.QUEST_THE_GIANT_NOUGAT_MONSTER,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_cast(CandyBox2Castable.BLACK_HOLE) &
                weapon_is_at_least(CandyBox2ItemName.SUMMONING_TRIBAL_SPEAR) &
                rule_item(CandyBox2ItemName.BOOTS_OF_INTROSPECTION) &
                rule_item(CandyBox2ItemName.OCTOPUS_KING_CROWN_WITH_OBSIDIAN)
            ),
            explanation="Requires that you are strong enough to defeat the giant nougat monster"
        )
    ]
)

quest_giant_nougat_monster_locations = [
    quest_giant_nougat_monster_clear_location
]