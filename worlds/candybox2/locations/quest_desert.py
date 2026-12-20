from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, weapon_is_at_least, has_projectiles


quest_desert_clear_location = CandyBox2LocationData(
    name="Desert Quest: Quest Cleared",
    id=1100,
    parent_region=CandyBox2Room.QUEST_THE_DESERT,
    rules=[
        CandyBox2RuleMethod(
            rule=weapon_is_at_least(CandyBox2ItemName.IRON_AXE),
            explanation="Vanilla expects you to defeat the desert with only an axe"
        )
    ]
)
quest_desert_bird_feather_location = CandyBox2LocationData(
    name="Desert Quest: Get Desert Bird Feather",
    id=1101,
    parent_region=CandyBox2Room.QUEST_THE_DESERT,
    rules=[
        CandyBox2RuleMethod(
            rule=weapon_is_at_least(CandyBox2ItemName.IRON_AXE) & has_projectiles(),
            explanation="Desert birds can be defeated as long as you have projectiles"
        )
    ]
)

quest_desert_locations = [
    quest_desert_clear_location,
    quest_desert_bird_feather_location
]
