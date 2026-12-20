from .structs import CandyBox2LocationData
from ..rooms import CandyBox2Room
from ..rules import CandyBox2RuleMethod, no_conditions

pitchfork_get_location = CandyBox2LocationData(
    name="Castle Dark Room: Get Pitchfork",
    id=4300,
    parent_region=CandyBox2Room.CASTLE_DARK_ROOM,
    rules=[
        CandyBox2RuleMethod(
            rule=no_conditions(),
            explanation="Available once dark room is unlocked"
        )
    ]
)

dark_room_locations = [
    pitchfork_get_location
]