from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, can_cast, CandyBox2Castable, can_farm_candies


quest_developer_clear_location = CandyBox2LocationData(
    name="Developer Quest: The Developer Defeated",
    id=2400,
    parent_region=CandyBox2Room.QUEST_THE_DEVELOPER,
    rules=[
        CandyBox2RuleMethod(
            rule=(
                can_farm_candies() &
                can_cast(CandyBox2Castable.BLACK_HOLE) &
                can_cast(CandyBox2Castable.TELEPORT)
            ),
            explanation="Requires that you can cause the developer to spawn a black hole on top of himself, while you escape unscathed"
        )
    ]
)

quest_developer_locations = [
    quest_developer_clear_location
]