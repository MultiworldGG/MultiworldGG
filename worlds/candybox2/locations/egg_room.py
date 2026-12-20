from .structs import CandyBox2LocationData
from ..items import CandyBox2ItemName
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, can_fly, has_weapon

egg_room_chest_opened_location = CandyBox2LocationData(
    name="Egg Room Quest: Chest Opened",
    id=2100,
    parent_region=CandyBox2Room.QUEST_THE_CASTLE_EGG_ROOM,
    rules=[
        CandyBox2RuleMethod(
            rule=has_weapon(CandyBox2ItemName.NOTHING_WEAPON),
            explanation="Can de-equip everything"
        ),
        CandyBox2RuleMethod(
            rule=can_fly(),
            explanation="Can fly over the eggs and underneath the spider"
        )
    ]
)

egg_room_locations = [
    egg_room_chest_opened_location
]